import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import yaml
from ansible.plugins.filter.core import FilterModule
from jinja2 import Environment

PIPELINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PIPELINE / "library"))
import catalystwan_config_group as config_group  # noqa: E402
import catalystwan_service_profile as service_profile  # noqa: E402


def fail_json(**kwargs):
    raise ValueError(kwargs["msg"])


def parcel(config):
    return {
        "parcelId": "parcel-id",
        "parcelType": "config",
        "payload": {"data": {"config": config}},
    }


class CliAddonTests(unittest.TestCase):
    def setUp(self):
        self.module = Mock()
        self.module.params = {
            "name": "edge",
            "cli_addon": "interface GigabitEthernet5\n cdp enable\nexit",
        }
        self.module.fail_json.side_effect = fail_json
        self.api = self.module.session.api.sdwan_feature_profiles.cli
        self.api.get_profiles.return_value = []
        self.api.create_profile.return_value.id = "private-cli"
        self.source = {"profiles": [{"id": "baseline-cli", "type": "cli"}]}
        self.baseline = "platform console serial\n"
        self.desired = self.baseline.rstrip() + "\n!\n" + self.module.params["cli_addon"] + "\n"

    def test_creates_private_cli_preserving_baseline(self):
        with patch.object(config_group, "_cli_parcels", side_effect=[[parcel(self.baseline)], []]):
            profile, changed = config_group._cli_addon_profile(self.module, self.source)
        self.assertTrue(changed)
        self.assertEqual(profile["id"], "private-cli")
        profile_id, payload = self.api.create_parcel.call_args.args
        self.assertEqual(profile_id, "private-cli")
        self.assertEqual(payload.config, self.desired)
        self.api.update_parcel.assert_not_called()

    def test_unchanged_cli_is_idempotent(self):
        self.api.get_profiles.return_value = [SimpleNamespace(profile_name="edge_cli", profile_id="private-cli")]
        with patch.object(
            config_group, "_cli_parcels", side_effect=[[parcel(self.baseline)], [parcel(self.desired)]]
        ):
            _, changed = config_group._cli_addon_profile(self.module, self.source)
        self.assertFalse(changed)
        self.api.create_profile.assert_not_called()
        self.api.create_parcel.assert_not_called()
        self.api.update_parcel.assert_not_called()

    def test_disabled_cdp_updates_only_private_cli(self):
        self.api.get_profiles.return_value = [SimpleNamespace(profile_name="edge_cli", profile_id="private-cli")]
        self.module.params["cli_addon"] = "interface GigabitEthernet5\n no cdp enable\nexit"
        with patch.object(
            config_group, "_cli_parcels", side_effect=[[parcel(self.baseline)], [parcel(self.desired)]]
        ):
            _, changed = config_group._cli_addon_profile(self.module, self.source)
        self.assertTrue(changed)
        profile_id, payload, parcel_id = self.api.update_parcel.call_args.args
        self.assertEqual((profile_id, parcel_id), ("private-cli", "parcel-id"))
        self.assertTrue(payload.config.startswith(self.baseline))
        self.assertIn(" no cdp enable\n", payload.config)
        self.api.create_profile.assert_not_called()

    def test_invalid_baseline_fails_before_writes(self):
        with patch.object(config_group, "_cli_parcels", return_value=[]):
            with self.assertRaisesRegex(ValueError, "exactly one baseline config parcel"):
                config_group._cli_addon_profile(self.module, self.source)
        self.api.create_profile.assert_not_called()
        self.api.create_parcel.assert_not_called()

    def test_group_replaces_baseline_cli_and_preserves_other_profiles(self):
        self.module.params.update(
            state="present",
            include_profiles_from={"group": "baseline", "types": ["cli", "transport"]},
            release_devices=[],
        )
        self.module.params["manager_credentials"] = {}
        group = {
            "id": "edge-group",
            "name": "edge",
            "profiles": [
                {"id": "service", "type": "service"},
                {"id": "baseline-cli", "type": "cli"},
            ],
        }
        self.source["profiles"].append({"id": "transport", "type": "transport"})
        groups = {"edge": group, "baseline": self.source}
        private = {"id": "private-cli", "name": "edge_cli", "type": "cli"}
        with (
            patch.object(config_group, "AnsibleCatalystwanModule", return_value=self.module),
            patch.object(config_group, "_groups", return_value=groups),
            patch.object(config_group, "_devices", return_value=[]),
            patch.object(config_group, "_cli_addon_profile", return_value=(private, True)),
        ):
            config_group.run_module()
        self.assertEqual(
            self.module.session.api.config_group.edit.call_args.args[-1],
            ["service", "private-cli", "transport"],
        )

    def test_group_replaces_edge_service_profile_with_shared_profile(self):
        self.module.params.update(
            state="present",
            include_profiles_from={"group": "baseline", "types": ["cli", "transport"]},
            service_profile_id="shared-service",
            delete_profiles=["edge_lan"],
            release_devices=[],
        )
        self.module.params["manager_credentials"] = {}
        group = {
            "id": "edge-group",
            "name": "edge",
            "profiles": [
                {"id": "edge-service", "type": "service"},
                {"id": "baseline-cli", "type": "cli"},
            ],
        }
        source = {
            "profiles": [
                {"id": "baseline-cli", "type": "cli"},
                {"id": "transport", "type": "transport"},
            ]
        }
        groups = {"edge": group, "baseline": source}
        self.module.session.api.sdwan_feature_profiles.service.get_profiles.return_value = [
            SimpleNamespace(profile_id="shared-service", profile_name="branch_sdwan_lan")
        ]
        with (
            patch.object(config_group, "AnsibleCatalystwanModule", return_value=self.module),
            patch.object(config_group, "_groups", return_value=groups),
            patch.object(config_group, "_devices", return_value=[]),
            patch.object(
                config_group,
                "_cli_addon_profile",
                return_value=({"id": "private-cli", "name": "edge_cli", "type": "cli"}, True),
            ),
            patch.object(config_group, "_delete_profiles", return_value=[{"name": "edge_lan", "type": "service"}]) as delete,
        ):
            config_group.run_module()

        profile_ids = self.module.session.api.config_group.edit.call_args.args[-1]
        self.assertIn("shared-service", profile_ids)
        self.assertNotIn("edge-service", profile_ids)
        self.assertIn("transport", profile_ids)
        delete.assert_called_once_with(self.module, ["edge_lan"], groups)

    def test_missing_group_is_created_with_shared_profile(self):
        self.module.params.update(
            name="edge",
            state="present",
            include_profiles_from={"group": "baseline", "types": ["cli", "system"]},
            service_profile_id="shared-service",
            release_devices=[],
        )
        self.module.params["manager_credentials"] = {}
        baseline = {
            "id": "baseline-id",
            "profiles": [
                {"id": "system", "type": "system"},
                {"id": "baseline-cli", "type": "cli"},
            ],
        }
        new_group = {
            "id": "edge-id",
            "name": "edge",
            "profiles": [
                {"id": "system", "type": "system"},
                {"id": "baseline-cli", "type": "cli"},
                {"id": "shared-service", "type": "service"},
            ],
        }
        self.module.session.api.sdwan_feature_profiles.service.get_profiles.return_value = [
            SimpleNamespace(profile_id="shared-service", profile_name="branch_sdwan_lan")
        ]
        with (
            patch.object(config_group, "AnsibleCatalystwanModule", return_value=self.module),
            patch.object(config_group, "_groups", side_effect=[{"baseline": baseline}, {"baseline": baseline, "edge": new_group}, {"baseline": baseline, "edge": new_group}]),
            patch.object(config_group, "_devices", return_value=[]),
            patch.object(
                config_group,
                "_cli_addon_profile",
                return_value=({"id": "private-cli", "name": "edge_cli", "type": "cli"}, True),
            ),
        ):
            config_group.run_module()

        self.module.session.api.config_group.create.assert_called_once_with(
            "edge", "", "sdwan", ["system", "baseline-cli", "shared-service"]
        )
        self.module.session.api.config_group.edit.assert_called_once_with(
            "edge-id", "edge", "", "sdwan", ["system", "shared-service", "private-cli"]
        )


class SharedServiceProfileTests(unittest.TestCase):
    def test_profile_template_uses_stable_vpn_parcel_and_device_variable_names(self):
        env = Environment(trim_blocks=True, lstrip_blocks=True)
        env.filters.update(FilterModule().filters())
        template = env.from_string(
            (PIPELINE / "roles/branch_sdwan_day1/templates/shared_branch_service_profile.yml.j2").read_text()
        )
        vpns = [
            {"vrf": "red", "vpn": 10},
            {"vrf": "green", "vpn": 20},
            {"vrf": "blue", "vpn": 30},
        ]
        profile = yaml.safe_load(template.render(vpns=vpns, profile_name="branch_sdwan_lan"))

        self.assertEqual(
            [parcel["config"]["name"] for parcel in profile["parcels"]],
            ["branch_sdwan_lan_vpn10", "branch_sdwan_lan_vpn20", "branch_sdwan_lan_vpn30"],
        )
        for parcel, vpn in zip(profile["parcels"], (10, 20, 30)):
            service_profile.LanVpnParcel(**parcel["config"])
            interface = parcel["sub_parcels"][0]["config"]
            service_profile.InterfaceEthernetParcel(**interface)
            primary = interface["data"]["intfIpAddress"]["static"]["staticIpV4AddressPrimary"]
            self.assertEqual(interface["data"]["interfaceName"], {
                "optionType": "variable",
                "value": f"{{{{vpn_{vpn}_if_0}}}}",
            })
            self.assertEqual(primary["ipAddress"]["value"], f"{{{{vpn_{vpn}_if_0_static_ipaddr}}}}")
            self.assertEqual(primary["subnetMask"]["value"], f"{{{{vpn_{vpn}_if_0_static_subnet}}}}")

    def test_device_variables_are_merged_into_one_deployment_item(self):
        env = Environment()
        env.filters.update(FilterModule().filters())
        rendered = env.from_string(
            "{{ [{'uuid': 'edge-id'} | combine(service_variables)] | to_json }}"
        ).render(service_variables={"vpn_10_if_0": "GigabitEthernet5"})

        self.assertEqual(
            json.loads(rendered),
            [{"uuid": "edge-id", "vpn_10_if_0": "GigabitEthernet5"}],
        )

    def test_existing_named_profile_is_reused_without_recreation(self):
        module = Mock()
        module.params = {
            "service_profile": {
                "name": "branch_sdwan_lan",
                "description": "shared",
                "parcels": [{"type": "vpn", "config": {}}],
            }
        }
        module.session.api.sdwan_feature_profiles.service.get_profiles.return_value = [
            SimpleNamespace(profile_id="shared-id", profile_name="branch_sdwan_lan")
        ]
        with patch.object(service_profile, "AnsibleCatalystwanModule", return_value=module):
            service_profile.run_module()

        module.exit_json.assert_called_once()
        self.assertEqual(module.exit_json.call_args.kwargs["id"], "shared-id")
        self.assertFalse(module.exit_json.call_args.kwargs["changed"])
        module.session.api.builders.feature_profiles.create_builder.assert_not_called()

    def test_missing_profile_is_created_with_each_vpn_and_ethernet_parcel(self):
        module = Mock()
        module.params = {
            "service_profile": {
                "name": "branch_sdwan_lan",
                "description": "shared",
                "parcels": [
                    {
                        "type": "vpn",
                        "config": {"name": f"vpn{vpn}"},
                        "sub_parcels": [{"type": "ethernet", "config": {"name": f"if{vpn}"}}],
                    }
                    for vpn in (10, 20, 30)
                ],
            }
        }
        builder = module.session.api.builders.feature_profiles.create_builder.return_value
        builder.build.return_value = SimpleNamespace(failed_parcels=[], profile_uuid="new-shared-id")
        module.session.api.sdwan_feature_profiles.service.get_profiles.return_value = []
        with (
            patch.object(service_profile, "AnsibleCatalystwanModule", return_value=module),
            patch.object(service_profile, "FeatureProfileCreationPayload", side_effect=lambda **kwargs: kwargs),
            patch.object(service_profile, "LanVpnParcel", side_effect=lambda **kwargs: kwargs),
            patch.object(service_profile, "InterfaceEthernetParcel", side_effect=lambda **kwargs: kwargs),
        ):
            service_profile.run_module()

        builder.add_parcel_vpn.assert_has_calls([unittest.mock.call({"name": f"vpn{vpn}"}) for vpn in (10, 20, 30)])
        self.assertEqual(builder.add_parcel_vpn_subparcel.call_count, 3)
        self.assertEqual(module.exit_json.call_args.kwargs["id"], "new-shared-id")
        self.assertTrue(module.exit_json.call_args.kwargs["changed"])


class CdpTemplateTests(unittest.TestCase):
    def test_scope_and_disable_for_every_modeled_edge(self):
        env = Environment(trim_blocks=True, lstrip_blocks=True)
        env.filters.update(FilterModule().filters())
        template = env.from_string(
            (PIPELINE / "roles/branch_sdwan_day1/templates/cli_addon.txt.j2").read_text()
        )
        model = PIPELINE.parents[1] / "data-models/branch-sdwan"
        edges = [
            edge
            for path in sorted((model / "edges").glob("*.yaml"))
            for edge in yaml.safe_load(path.read_text())["branch_sdwan"]["edges"]
        ]
        for edge in edges:
            expected = {up["interface"] for up in edge.get("uplinks", [])} | {
                lan["interface"] for lan in edge.get("lan_interfaces", {}).values()
            }
            for enabled in (True, False):
                with self.subTest(edge=edge["name"], enabled=enabled):
                    cli = template.render(edge=edge, branch_sdwan_day1_cdp_enabled=enabled)
                    interfaces = {line.split()[1] for line in cli.splitlines() if line.startswith("interface ")}
                    self.assertEqual(interfaces, expected)
                    self.assertTrue(interfaces)
                    self.assertNotIn(edge["mgmt_interface"], interfaces)
                    self.assertTrue(interfaces.isdisjoint(v["interface"] for v in edge["transport"].values()))
                    command = " cdp enable" if enabled else " no cdp enable"
                    self.assertEqual(cli.splitlines().count(command), len(expected))


if __name__ == "__main__":
    unittest.main()
