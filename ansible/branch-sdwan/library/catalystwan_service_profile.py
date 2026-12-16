#!/usr/bin/python
# -*- coding: utf-8 -*-

DOCUMENTATION = r"""
---
module: catalystwan_service_profile
short_description: Ensure a shared SD-WAN service feature profile exists
description:
  - Creates a service feature profile and its VPN/interface parcels when no profile
    with the requested name exists.
  - Reuses an existing profile with that name without modifying it.
options:
  service_profile:
    description: Service feature-profile definition in cisco.catalystwan parcel format.
    type: dict
    required: true
extends_documentation_fragment:
  - cisco.catalystwan.manager_authentication
"""

RETURN = r"""
id:
  description: Service feature profile ID.
  type: str
  returned: always
"""

from ansible_collections.cisco.catalystwan.plugins.module_utils.result import ModuleResult
from ansible_collections.cisco.catalystwan.plugins.module_utils.vmanage_module import AnsibleCatalystwanModule
from catalystwan.models.configuration.feature_profile.common import FeatureProfileCreationPayload
from catalystwan.models.configuration.feature_profile.sdwan.service import InterfaceEthernetParcel, LanVpnParcel


def _create_profile(module, profile):
    builder = module.session.api.builders.feature_profiles.create_builder("service")
    builder.add_profile_name_and_description(
        FeatureProfileCreationPayload(name=profile["name"], description=profile.get("description", ""))
    )
    for parcel in profile.get("parcels", []):
        if parcel.get("type") != "vpn":
            module.fail_json(msg="Shared branch service profiles may contain only VPN parcels.")
        vpn_tag = builder.add_parcel_vpn(LanVpnParcel(**parcel["config"]))
        for sub_parcel in parcel.get("sub_parcels", []):
            if sub_parcel.get("type") != "ethernet":
                module.fail_json(msg="Shared branch service VPNs may contain only Ethernet sub-parcels.")
            builder.add_parcel_vpn_subparcel(vpn_tag, InterfaceEthernetParcel(**sub_parcel["config"]))

    report = builder.build()
    if report.failed_parcels:
        module.fail_json(msg=f"Failed to create shared service profile: {report}")
    return str(report.profile_uuid)


def run_module():
    module = AnsibleCatalystwanModule(
        argument_spec=dict(
            service_profile=dict(type="dict", required=True),
        )
    )
    profile = module.params["service_profile"]
    name = profile.get("name")
    if not name or not profile.get("parcels"):
        module.fail_json(msg="service_profile requires a name and at least one parcel.")

    api = module.session.api.sdwan_feature_profiles.service
    matches = [item for item in api.get_profiles() if item.profile_name == name]
    if len(matches) > 1:
        module.fail_json(msg=f"Multiple service feature profiles named {name}.")

    result = ModuleResult()
    if matches:
        profile_id = str(matches[0].profile_id)
    else:
        profile_id = _create_profile(module, profile)
        result.changed = True

    module.exit_json(**result.model_dump(mode="json"), id=profile_id)


def main():
    run_module()


if __name__ == "__main__":
    main()
