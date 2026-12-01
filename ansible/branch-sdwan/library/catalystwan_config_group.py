#!/usr/bin/python
# -*- coding: utf-8 -*-
# Local module for the branch-sdwan pipeline. Fills the gaps of the cisco.catalystwan
# collection (0.3.4) around config groups with the same catalystwan SDK session:
# look a group up by name, share existing feature profiles with it, move devices out
# of other config groups, and delete it with its own feature profiles.
DOCUMENTATION = r"""
---
module: catalystwan_config_group
short_description: Look up and adjust SD-WAN Manager config groups by name
description:
  - Returns the id, profiles and associated devices of the config group C(name).
  - With I(state=present) and I(include_profiles_from), adds the profiles of another
    config group (filtered by type) to this group, keeping its own profiles.
  - With I(state=present) and I(release_devices), removes those devices from every
    other config group so cisco.catalystwan.config_group_deployment can associate
    them here.
  - With I(cli_addon), uses a private CLI profile containing the source group's
    baseline CLI followed by the supplied commands, without editing the baseline.
  - With I(state=absent), deletes the group (it must have no devices) and then the
    feature profiles named in I(delete_profiles) that no other config group uses.
options:
  name:
    description: Config group name.
    type: str
    required: true
  state:
    description: C(info) only reads, C(present) applies changes, C(absent) deletes.
    type: str
    choices: [info, present, absent]
    default: info
  include_profiles_from:
    description: Share profiles from another config group.
    type: dict
    suboptions:
      group:
        description: Source config group name.
        type: str
        required: true
      types:
        description: Profile types to share, e.g. system, transport, cli, policy-object.
        type: list
        elements: str
        required: true
  release_devices:
    description: Device UUIDs to disassociate from any other config group.
    type: list
    elements: str
  cli_addon:
    description:
      - Commands to append to the CLI profile from I(include_profiles_from.group).
      - Requires exactly one baseline CLI profile and one config parcel.
      - Creates or updates a private CLI profile named C(<name>_cli).
    type: str
  delete_profiles:
    description:
      - With I(state=absent), SD-WAN feature profile names to delete after the group.
      - A profile still used by another config group is kept, so shared baseline
        profiles are never removed. Also cleans up a profile left by an earlier run
        whose group is already gone.
    type: list
    elements: str
extends_documentation_fragment:
  - cisco.catalystwan.manager_authentication
"""

RETURN = r"""
exists:
  description: Whether the config group exists after the run.
  type: bool
  returned: always
id:
  description: Config group id.
  type: str
  returned: when the group exists
profiles:
  description: Profiles of the group (id, name, type).
  type: list
  returned: when the group exists
devices:
  description: UUIDs of the devices associated with the group.
  type: list
  returned: when the group exists
device_status:
  description: Config status per associated device UUID (e.g. In Sync).
  type: dict
  returned: when the group exists
released:
  description: Devices removed from other config groups, by group name.
  type: dict
  returned: always
deleted_profiles:
  description: Feature profiles deleted (name, type).
  type: list
  returned: with state=absent
"""

from ansible_collections.cisco.catalystwan.plugins.module_utils.result import ModuleResult  # noqa: E402
from ansible_collections.cisco.catalystwan.plugins.module_utils.vmanage_module import (  # noqa: E402
    AnsibleCatalystwanModule,
)
from catalystwan.models.configuration.feature_profile.sdwan.cli import ConfigParcel  # noqa: E402


def _groups(module):
    return {
        g["name"]: g
        for g in (x.model_dump(by_alias=True, mode="json") for x in module.session.api.config_group.get())
    }


def _devices(module, group_id):
    # The SDK has no getter for associations; use its session on the same endpoint.
    response = module.session.get(f"dataservice/v1/config-group/{group_id}/device/associate")
    return response.json().get("devices", [])


# Feature profile types of the SDK's sdwan_feature_profiles API, as config groups name them.
_PROFILE_APIS = {
    "service": "service",
    "system": "system",
    "transport": "transport",
    "cli": "cli",
    "policy-object": "policy_object",
    "other": "other",
}


def _delete_profiles(module, names, groups):
    in_use = {p["id"] for g in groups.values() for p in g.get("profiles", [])}
    deleted = []
    for ptype, attr in _PROFILE_APIS.items():
        api = getattr(module.session.api.sdwan_feature_profiles, attr)
        for profile in api.get_profiles():
            if profile.profile_name in names and str(profile.profile_id) not in in_use:
                api.delete_profile(profile.profile_id)
                deleted.append({"name": profile.profile_name, "type": ptype})
    return deleted


def _cli_parcels(module, profile_id):
    # The SDK's typed list reader does not unwrap Manager 20.18's data envelope.
    response = module.session.get(f"dataservice/v1/feature-profile/sdwan/cli/{profile_id}/config")
    response.raise_for_status()
    data = response.json().get("data")
    if not isinstance(data, list):
        module.fail_json(msg="Manager returned an invalid CLI parcel list.")
    return data


def _cli_addon_profile(module, source):
    baseline = [p for p in source.get("profiles", []) if p["type"] == "cli"]
    if len(baseline) != 1:
        module.fail_json(msg="CLI add-on requires exactly one baseline CLI profile.")
    parcels = _cli_parcels(module, baseline[0]["id"])
    if len(parcels) != 1 or parcels[0].get("parcelType") != "config":
        module.fail_json(msg="CLI add-on requires exactly one baseline config parcel.")
    baseline_config = parcels[0].get("payload", {}).get("data", {}).get("config")
    if not isinstance(baseline_config, str):
        module.fail_json(msg="Baseline CLI parcel has no config text.")

    name = f"{module.params['name']}_cli"
    config = baseline_config.rstrip() + "\n!\n" + module.params["cli_addon"].strip() + "\n"
    api = module.session.api.sdwan_feature_profiles.cli
    profiles = [p for p in api.get_profiles() if p.profile_name == name]
    if len(profiles) > 1:
        module.fail_json(msg=f"Multiple CLI profiles named {name}.")
    changed = False
    if profiles:
        profile_id = profiles[0].profile_id
    else:
        profile_id = api.create_profile(name, "Baseline CLI and day-1 discovery").id
        changed = True
    existing = _cli_parcels(module, profile_id)
    if len(existing) > 1 or (existing and existing[0].get("parcelType") != "config"):
        module.fail_json(msg=f"Expected at most one config parcel in {name}.")
    payload = ConfigParcel(
        name=name,
        description="Baseline CLI and day-1 discovery",
        data={"config": config},
    )
    if not existing:
        api.create_parcel(profile_id, payload)
        changed = True
    elif existing[0].get("payload", {}).get("data", {}).get("config") != config:
        api.update_parcel(profile_id, payload, existing[0]["parcelId"])
        changed = True
    return {"id": str(profile_id), "name": name, "type": "cli"}, changed


def run_module():
    module_args = dict(
        name=dict(type="str", required=True),
        state=dict(type="str", choices=["info", "present", "absent"], default="info"),
        include_profiles_from=dict(
            type="dict",
            options=dict(
                group=dict(type="str", required=True),
                types=dict(type="list", elements="str", required=True),
            ),
        ),
        release_devices=dict(type="list", elements="str"),
        cli_addon=dict(type="str", no_log=True),
        delete_profiles=dict(type="list", elements="str"),
    )
    module = AnsibleCatalystwanModule(argument_spec=module_args)
    params = module.params
    if params["cli_addon"] is not None and (
        params["state"] != "present" or not params.get("include_profiles_from")
    ):
        module.fail_json(msg="cli_addon requires state=present and include_profiles_from.")
    result = ModuleResult()
    released = {}

    groups = _groups(module)
    group = groups.get(params["name"])

    if params["state"] == "absent":
        if group:
            devices = _devices(module, group["id"])
            if devices:
                module.fail_json(
                    msg=f"Config group {params['name']} still has devices "
                    f"{[d['id'] for d in devices]}; move them to another group first."
                )
            module.session.api.config_group.delete(group["id"])
            del groups[params["name"]]
            result.changed = True
        deleted = _delete_profiles(module, params.get("delete_profiles") or [], groups)
        if deleted:
            result.changed = True
        module.exit_json(
            **result.model_dump(mode="json"), exists=False, released=released, deleted_profiles=deleted
        )

    if group and params["state"] == "present":
        source = params.get("include_profiles_from")
        if source:
            src = groups.get(source["group"])
            if not src:
                module.fail_json(msg=f"Config group {source['group']} not found.")
            current = [p["id"] for p in group.get("profiles", [])]
            desired = list(group.get("profiles", []))
            types = source["types"]
            if params["cli_addon"] is not None:
                cli_profile, changed = _cli_addon_profile(module, src)
                result.changed = result.changed or changed
                desired = [p for p in desired if p["type"] != "cli"] + [cli_profile]
                types = [t for t in types if t != "cli"]
            missing = [
                p["id"] for p in src.get("profiles", []) if p["type"] in types and p["id"] not in current
            ]
            profile_ids = [p["id"] for p in desired] + missing
            if set(profile_ids) != set(current):
                module.session.api.config_group.edit(
                    group["id"], group["name"], group.get("description") or "", "sdwan", profile_ids
                )
                result.changed = True

        for uuid in params.get("release_devices") or []:
            for other in groups.values():
                if other["name"] != params["name"] and uuid in [d["id"] for d in _devices(module, other["id"])]:
                    module.session.api.config_group.disassociate(other["id"], [uuid])
                    released.setdefault(other["name"], []).append(uuid)
                    result.changed = True

        group = _groups(module)[params["name"]]

    if not group:
        module.exit_json(**result.model_dump(mode="json"), exists=False, released=released)

    devices = _devices(module, group["id"])
    module.exit_json(
        **result.model_dump(mode="json"),
        exists=True,
        id=group["id"],
        profiles=[{k: p.get(k) for k in ("id", "name", "type")} for p in group.get("profiles", [])],
        devices=[d["id"] for d in devices],
        device_status={d["id"]: d.get("configStatusMessage") for d in devices},
        released=released,
    )


def main():
    run_module()


if __name__ == "__main__":
    main()
