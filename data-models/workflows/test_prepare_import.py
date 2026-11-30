import copy
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock, patch

import prepare_import as setup


class PrepareImportTests(unittest.TestCase):
    def setUp(self):
        dispatcher = json.loads(
            (setup.TEMPLATES / "swim-gitops-dispatcher.workflow.json").read_text()
        )
        replacements = {
            "REPLACE_WITH_GITHUB_TARGET_ID": "definition_target_" + "A" * 35,
            "REPLACE_WITH_GITHUB_ACCOUNT_KEY_ID": "definition_runtime_user_" + "B" * 35,
            "REPLACE_WITH_SCRIPT_SERVER_TARGET_ID": "definition_target_" + "C" * 35,
            "REPLACE_WITH_SCRIPT_SERVER_ACCOUNT_KEY_ID": "definition_runtime_user_" + "D" * 35,
            "REPLACE_WITH_REMOTE_ID": "E" * 35,
            "REPLACE_WITH_REMOTE_META_ID": "remote_meta_" + "F" * 35,
        }
        text = json.dumps(dispatcher)
        for key, value in replacements.items():
            text = text.replace(key, value)
        populated = json.loads(text)
        self.references = replacements
        self.responses = {
            "targets": list(populated["targets"].values()),
            "runtime_users": list(populated["runtime_users"].values()),
            "remotes": list(populated["remotemetas"].values()),
        }
        for target in self.responses["targets"]:
            self.responses["targets/" + target["unique_name"]] = copy.deepcopy(target)
        self.client = Mock(spec=setup.Client)
        self.client.get.side_effect = lambda resource: self.responses[resource]

    def discover(self):
        return setup.discover(
            self.client, "GitHub API", "SWIM Script Server", "ansible-swim-as-code"
        )

    def test_discovery_and_render_preserve_all_workflow_dependencies(self):
        self.assertEqual(self.discover(), self.references)
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "imports"
            self.assertEqual(setup.render(self.references, output), 8)
            for template in setup.TEMPLATES.glob("*.json"):
                expected = template.read_text()
                for key, value in self.references.items():
                    expected = expected.replace(key, value)
                generated = output / template.name
                self.assertEqual(json.loads(generated.read_text()), json.loads(expected))
                self.assertEqual(generated.stat().st_mode & 0o777, 0o600)
            with self.assertRaisesRegex(setup.SetupError, "already exists"):
                setup.render(self.references, output)

    def test_missing_duplicate_and_wrong_type_objects_are_rejected(self):
        baseline = copy.deepcopy(self.responses)
        for variant in ("missing", "duplicate", "wrong type"):
            with self.subTest(variant=variant):
                self.responses = copy.deepcopy(baseline)
                if variant == "missing":
                    self.responses["targets"].pop(0)
                elif variant == "duplicate":
                    self.responses["targets"].append(self.responses["targets"][0])
                else:
                    self.responses["targets"][0]["type"] = "unexpected"
                with self.assertRaises(setup.SetupError):
                    self.discover()

    def test_missing_linked_account_or_remote_is_rejected(self):
        self.responses["runtime_users"] = []
        with self.assertRaisesRegex(setup.SetupError, "linked"):
            self.discover()
        self.setUp()
        server = self.references["REPLACE_WITH_SCRIPT_SERVER_TARGET_ID"]
        del self.responses["targets/" + server]["properties"]["ao_remote_id"]
        with self.assertRaisesRegex(setup.SetupError, "Remote ID"):
            self.discover()

    def test_singleton_remote_schema_is_supported_but_unknown_wrappers_fail(self):
        self.responses["remotes"] = self.responses["remotes"][0]
        self.assertEqual(self.discover(), self.references)
        self.responses["targets"] = {"items": self.responses["targets"]}
        with self.assertRaisesRegex(setup.SetupError, "Unexpected targets"):
            self.discover()

    def test_unresolved_placeholders_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "imports"
            del self.references["REPLACE_WITH_REMOTE_META_ID"]
            with self.assertRaisesRegex(setup.SetupError, "Unresolved placeholder"):
                setup.render(self.references, output)
            self.assertFalse(output.exists())

    def test_api_errors_omit_response_body_and_credentials(self):
        with patch.object(setup.urllib.request, "build_opener") as build:
            client = setup.Client("123", "test-only-not-a-real-key")
        build.return_value.open.side_effect = urllib.error.HTTPError(
            client.base, 403, "sensitive response text", {}, None
        )
        with self.assertRaisesRegex(setup.SetupError, "HTTP 403") as caught:
            client.get("targets")
        self.assertNotIn("sensitive", str(caught.exception))
        self.assertNotIn(client.api_key, str(caught.exception))
        request = build.return_value.open.call_args.args[0]
        self.assertEqual(request.method, "GET")
        with self.assertRaisesRegex(setup.SetupError, "redirected"):
            setup.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.com")


if __name__ == "__main__":
    unittest.main()
