import copy
import json
import re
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
            self.assertEqual(setup.render(self.references, output), 9)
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

    def test_publisher_commits_three_files_atomically_before_acknowledging(self):
        definition = json.loads(
            (setup.TEMPLATES / "swim-evidence-publisher.workflow.json").read_text()
        )

        def walk(actions):
            for action in actions:
                yield action
                yield from walk(action.get("actions", []))
                yield from walk(action.get("blocks", []))

        actions = list(walk(definition["workflow"]["actions"]))
        by_title = {action["title"]: action for action in actions}
        identifiers = [action["unique_name"] for action in actions]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        for identifier in identifiers + [definition["workflow"]["unique_name"]]:
            self.assertRegex(identifier, r"_[0-9A-Z]{13}[0-9A-Za-z]{22}$")
        for action in actions:
            self.assertIn(action["type"], {
                "web-service.http_request", "corejava.jsonpathquery",
                "terminal.ssh_command", "logic.if_else",
                "logic.condition_block", "logic.completed",
            })
            if action["type"] == "web-service.http_request":
                self.assertFalse(action["properties"]["continue_on_error_status_code"])
                self.assertFalse(action["properties"]["continue_on_failure"])

        # Substitute fixture activity outputs into the actual native HTTP bodies.
        values = {}
        for index, action in enumerate(actions):
            for query in action["properties"].get("jsonpath_queries", []):
                name = query["jsonpath_query_name"]
                value = {
                    "path": "evidence/campus-swim/fixture-run",
                    "pipeline": "campus-swim", "runId": "fixture-run",
                    "generation": "f" * 64, "pre": "cHJl",
                    "post": "cG9zdA==", "html": "aHRtbA==",
                }.get(name, f"{index:040x}")
                values[f"activity.{action['unique_name']}.output.jsonpath_queries.{name}"] = value

        def body(title):
            return json.loads(re.sub(
                r"\$(activity\.[^$]+)\$",
                lambda match: values[match.group(1)],
                by_title[title]["properties"]["body"],
            ))

        def sha(title):
            return values[f"activity.{by_title[title]['unique_name']}.output.jsonpath_queries.sha"]

        tree = body("Create Atomic Three File Tree")
        self.assertEqual(tree["base_tree"], sha("Extract Base Tree"))
        self.assertEqual(
            [(entry["path"], entry["sha"]) for entry in tree["tree"]],
            [(f"evidence/campus-swim/fixture-run/{filename}", sha(title))
             for filename, title in [
                 ("swim-pre.json", "Read Pre Blob SHA"),
                 ("swim-post.json", "Read Post Blob SHA"),
                 ("report.html", "Read Report Blob SHA"),
             ]],
        )
        commit = body("Create Evidence Commit")
        self.assertEqual(commit["tree"], sha("Read New Tree SHA"))
        self.assertEqual(commit["parents"], [sha("Read Parent Commit")])
        self.assertEqual(body("Advance Evidence Branch Without Force"),
                         {"sha": sha("Read New Commit SHA"), "force": False})
        self.assertLess(actions.index(by_title["Read Evidence Head Before Retrieval"]),
                        actions.index(by_title["Retrieve Exact Completed Run"]))
        self.assertLess(actions.index(by_title["Advance Evidence Branch Without Force"]),
                        actions.index(by_title["Acknowledge Published Generation"]))
        for action in actions:
            for reference in re.findall(r"\$activity\.([^.]+)\.", json.dumps(action["properties"])):
                self.assertIn(reference, identifiers)

    def test_completion_identifiers_are_filtered_before_any_shell_interpolation(self):
        definition = json.loads(
            (setup.TEMPLATES / "swim-evidence-publisher.workflow.json").read_text()
        )
        validation = definition["workflow"]["actions"][0]
        self.assertEqual(validation["title"], "Validate Completion Event Before SSH")
        query = validation["properties"]["jsonpath_queries"][0]["jsonpath_query"]
        self.assertIn("@.event == 'swim.completed'", query)
        patterns = dict(re.findall(r"@\.(\w+) =~ /([^/]+)/", query))
        valid = {"pipeline": "campus-swim", "run_id": "fixture-run_01", "generation": "f" * 64}
        for field, pattern in patterns.items():
            regex = re.compile(pattern.replace(r"\z", r"\Z"))
            self.assertIsNotNone(regex.fullmatch(valid[field]))
            for unsafe in ("../escape", "$(touch /tmp/unsafe)", "good; command", "x\n", "'quoted'"):
                self.assertIsNone(regex.fullmatch(unsafe), (field, unsafe))
        self.assertEqual(set(patterns), set(valid))
        for item in validation["properties"]["jsonpath_queries"]:
            self.assertEqual(dict(re.findall(r"@\.(\w+) =~ /([^/]+)/", item["jsonpath_query"])), patterns)
        get = next(action for action in definition["workflow"]["actions"]
                   if action["title"] == "Retrieve Exact Completed Run")
        command = get["properties"]["command"]
        self.assertIn("swim-evidence.sh get ", command)
        self.assertNotIn("$workflow.", command)
        self.assertEqual(command.count(validation["unique_name"]), 3)


if __name__ == "__main__":
    unittest.main()
