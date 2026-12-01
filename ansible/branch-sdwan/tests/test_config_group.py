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
