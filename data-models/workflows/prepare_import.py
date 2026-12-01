#!/usr/bin/env python3
"""Discover Workflows object references and render local import definitions."""

import argparse
import getpass
import json
import re
import sys
import urllib.error
import urllib.request
import warnings
from pathlib import Path
from typing import Any


TEMPLATES = Path(__file__).resolve().parent
MAX_RESPONSE = 10 * 1024 * 1024


class SetupError(Exception):
    """A setup prerequisite or API contract could not be verified."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise SetupError("API redirected the request; refusing to forward credentials.")


class Client:
    def __init__(self, organization: str, api_key: str):
        if not re.fullmatch(r"[0-9]+", organization):
            raise SetupError("Organization ID must contain only digits.")
        if not api_key or any(character.isspace() for character in api_key):
            raise SetupError("API key must be nonempty and contain no whitespace.")
        self.base = (
            "https://api.meraki.com/api/automate/organizations/"
            f"{organization}/v1"
        )
        self.api_key = api_key
        self.opener = urllib.request.build_opener(NoRedirect())

    def get(self, resource: str) -> Any:
        request = urllib.request.Request(
            f"{self.base}/{resource}",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "application/json",
            },
            method="GET",
        )
        try:
            with self.opener.open(request, timeout=30) as response:
                body = response.read(MAX_RESPONSE + 1)
        except urllib.error.HTTPError as error:
            raise SetupError(
                f"GET {resource} failed (HTTP {error.code}); check API access, "
                "organization ID and permissions. Response body omitted."
            ) from None
        except (urllib.error.URLError, TimeoutError) as error:
            raise SetupError(
                f"GET {resource} failed ({type(error).__name__}); "
                "check connectivity and TLS trust."
            ) from None
        if len(body) > MAX_RESPONSE:
            raise SetupError(f"GET {resource} exceeded the response size limit.")
        try:
            return json.loads(body)
        except (ValueError, UnicodeDecodeError):
            raise SetupError(f"GET {resource} returned invalid JSON.") from None


def objects(value: Any, resource: str) -> list[dict[str, Any]]:
    # The published Remote GET schema describes a singleton, unlike targets.
    if resource == "remotes" and isinstance(value, dict) and "unique_name" in value:
        value = [value]
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise SetupError(f"Unexpected {resource} response; expected object definitions.")
    if any(
        "properties" in item and not isinstance(item["properties"], dict)
        for item in value
    ):
        raise SetupError(f"Unexpected {resource} properties; expected objects.")
    return value


def identifier(value: Any, prefix: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(
        re.escape(prefix) + r"[0-9A-Za-z]{35}", value
    ):
        raise SetupError(f"Missing or invalid {prefix or 'Remote ID'} reference.")
    return value


def select(
    items: list[dict[str, Any]], name: str, kind: str
) -> dict[str, Any]:
    matches = [
        item for item in items
        if name in (item.get("name"), item.get("title"),
                    item.get("properties", {}).get("display_name"))
    ]
    if len(matches) != 1:
        raise SetupError(f"Expected one {kind} named {name!r}; found {len(matches)}.")
    if matches[0].get("type") != kind:
        raise SetupError(f"Object named {name!r} is not a {kind}.")
    return matches[0]


def discover(
    client: Client, github_name: str, server_name: str, remote_name: str
) -> dict[str, str]:
    targets = objects(client.get("targets"), "targets")
    accounts = objects(client.get("runtime_users"), "runtime_users")
    remotes = objects(client.get("remotes"), "remotes")
    github = select(targets, github_name, "web-service.endpoint")
    server = select(targets, server_name, "terminal.unix_linux_endpoint")
    remote = select(remotes, remote_name, "generic.remote_meta")
    result = {}
    for label, target, account_type in (
        ("GITHUB", github, "runtime_user.web-service_bearer_credentials"),
        ("SCRIPT_SERVER", server, "runtime_user.terminal_key_credentials"),
    ):
        target_id = identifier(target.get("unique_name"), "definition_target_")
        detail = client.get(f"targets/{target_id}")
        if not isinstance(detail, dict) or detail.get("unique_name") != target_id:
            raise SetupError("Target detail response does not match the selected target.")
        properties = detail.get("properties")
        if not isinstance(properties, dict):
            raise SetupError("Target detail response has no properties.")
        account_id = identifier(
            properties.get("default_runtime_user_id"), "definition_runtime_user_"
        )
        linked = [item for item in accounts if item.get("unique_name") == account_id]
        if len(linked) != 1 or linked[0].get("type") != account_type:
            raise SetupError(f"{label} target must have one linked {account_type}.")
        result[f"REPLACE_WITH_{label}_TARGET_ID"] = target_id
        result[f"REPLACE_WITH_{label}_ACCOUNT_KEY_ID"] = account_id
        if label == "SCRIPT_SERVER":
            result["REPLACE_WITH_REMOTE_ID"] = identifier(properties.get("ao_remote_id"), "")
    result["REPLACE_WITH_REMOTE_META_ID"] = identifier(
        remote.get("unique_name"), "remote_meta_"
    )
    return result


def render(references: dict[str, str], output: Path) -> int:
    output = output.expanduser().resolve()
    repository = TEMPLATES.parents[1]
    if output == repository or repository in output.parents:
        raise SetupError("Output must be outside the repository.")
    if output.exists():
        raise SetupError("Output directory already exists; choose a fresh directory.")
    rendered = {}
    for template in sorted(TEMPLATES.glob("*.json")):
        text = template.read_text(encoding="utf-8")
        for placeholder, value in references.items():
            text = text.replace(placeholder, value)
        if "REPLACE_WITH_" in text:
            raise SetupError(f"Unresolved placeholder in {template.name}.")
        definition = json.loads(text)
        # Never copy API response properties: account responses may contain secrets.
        for account in definition.get("runtime_users", {}).values():
            for field in ("bearer_token", "key"):
                if field in account["properties"] and account["properties"][field] != "*****":
                    raise SetupError(f"Unmasked credential in {template.name}.")
        rendered[template.name] = text
    if len(rendered) != 9:
        raise SetupError("Expected the six atomic and three workflow JSON templates.")
    output.mkdir(mode=0o700, parents=True)
    for name, text in rendered.items():
        with (output / name).open("x", encoding="utf-8") as destination:
            (output / name).chmod(0o600)
            destination.write(text)
    return len(rendered)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--organization-id", required=True)
    parser.add_argument("--output", type=Path, default=Path.home() / "workflows-import")
    parser.add_argument("--github-target", default="GitHub API")
    parser.add_argument("--server-target", default="SWIM Script Server")
    parser.add_argument("--remote-name", default="ansible-swim-as-code")
    args = parser.parse_args()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            api_key = getpass.getpass("Meraki Dashboard API key (not saved): ")
        references = discover(
            Client(args.organization_id, api_key),
            args.github_target, args.server_target, args.remote_name,
        )
        count = render(references, args.output)
    except getpass.GetPassWarning:
        print("Setup failed: a secure interactive terminal is required.", file=sys.stderr)
        return 1
    except (SetupError, OSError, ValueError, EOFError) as error:
        print(f"Setup failed: {error}", file=sys.stderr)
        return 1
    print(f"Prepared {count} definitions in {args.output.expanduser().resolve()}.")
    print("No tenant objects were changed. Import atomics before parent workflows.")
    print(
        "Review target settings and confirm the selected Remote metadata belongs "
        "to the server target's Remote; the API does not document that association."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
