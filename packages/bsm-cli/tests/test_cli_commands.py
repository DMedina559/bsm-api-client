"""Command smoke tests through the real facade and generated HTTP serializers."""

import json
import re
from unittest.mock import AsyncMock

import click
import httpx
import pytest
from click.testing import CliRunner

from bsm_api_client import BedrockServerManagerApi
from bsm_api_client.openapi import generated_schema, resolve
from bsm_cli.__main__ import cli
from bsm_cli.config import Config


def response_for(method, path, values):
    document = generated_schema()
    for template, routes in document["paths"].items():
        pattern = re.sub(r"\{[^}]+\}", "[^/]+", template)
        if re.fullmatch(pattern, path) and method.lower() in routes:
            operation = routes[method.lower()]
            code, response = next(
                (code, value)
                for code, value in operation["responses"].items()
                if str(code).startswith("2")
            )
            spec = (
                response.get("content", {})
                .get("application/json", {})
                .get("schema", {})
            )
            return int(code), shape(document, spec, values)
    return 200, values


def _sample_player(document, spec):
    item_spec = resolve(
        document,
        resolve(document, spec.get("properties", {}).get("players", {})).get(
            "items", {}
        ),
    )
    entry = {"name": "Test Player", "xuid": "123"}
    if "id" in item_spec.get("properties", {}):
        entry["id"] = 1
    return entry


def shape(document, spec, values):
    spec = resolve(document, spec)
    if "anyOf" in spec:
        spec = next(
            (
                resolve(document, option)
                for option in spec["anyOf"]
                if "task_id" in resolve(document, option).get("properties", {})
            ),
            resolve(document, spec["anyOf"][0]),
        )
    if spec.get("type") == "array":
        return [shape(document, spec["items"], values)]
    if spec.get("type") != "object":
        return values
    result = {
        key: value for key, value in values.items() if key in spec.get("properties", {})
    }
    for key, field in spec.get("properties", {}).items():
        field = resolve(document, field)
        if key == "status" and (
            field.get("enum") == ["accepted"] or field.get("const") == "accepted"
        ):
            result[key] = "accepted"
        if key == "task_id":
            result[key] = "test-task"
    if "task_id" in result:
        result["status"] = "accepted"
    if "details" in result and "details" not in spec.get("required", []):
        result["details"] = None
    if "players" in result:
        result["players"] = [_sample_player(document, spec)]
    return result


SUCCESS = {
    "backups": [],
    "files": ["world.mcworld"],
    "filename": "world.mcworld",
    "content_type": "worlds",
    "instance_id": "test-instance",
    "pid": 123,
    "phase": "ready",
    "shutdown_requested": False,
    "events": [],
    "accepting": True,
    "emitted": 0,
    "suppressed": 0,
    "failed_listeners": 0,
    "subscriptions": 0,
    "active": [],
    "recent": [],
    "status": "success",
    "message": "Done",
    "added_count": 1,
    "server_name": "test",
    "outcome": "started",
    "servers": [
        {"name": "test", "status": "STOPPED", "version": "1", "player_count": 0}
    ],
    "players": [{"name": "Test Player", "xuid": "123", "ignoresPlayerLimit": False}],
    "permissions": [
        {"name": "Test Player", "xuid": "123", "permission_level": "member"}
    ],
    "raw_content": "server-name=Test Server",
    "properties": {"server-name": "Test Server"},
    "settings": {"settings": {"autostart": False, "autoupdate": False}},
    "plugins": {"demo": {"enabled": True, "version": "1"}},
    "bans": [{"player_name": "Test Player", "xuid": "123", "reason": None}],
    "details": {"removed": ["Test Player"], "not_found": []},
    "addons": {"behavior_packs": [], "resource_packs": []},
    "id": 1,
    "username": "admin",
    "identity_type": "local",
    "role": "admin",
    "permission_mode": "role",
    "user_id": 1,
    "mode": "custom",
    "effective_permissions": ["account:manage", "account:read", "servers:read"],
    "requested_permissions": ["servers:read"],
    "unavailable_permissions": [],
    "server_permissions": {},
    "policy_revision": "rev-1",
    "is_active": True,
    "registration_url": "http://localhost/register?token=test",
    "process_info": None,
}

SUCCESS.update(
    {
        "snapshot_id": "snapshot",
        "instance_id": "a" * 32,
        "collected_at": 100,
        "sections": [],
        "summary": {
            "status": "ok",
            "ready": True,
            "counts_by_status": {},
            "findings": [],
        },
        "registry": {
            "registered": 9,
            "pending": 0,
            "max_providers": 128,
            "max_providers_per_owner": 8,
        },
        "environment": {
            "backend_version": "4.0",
            "python_version": "3.14",
            "operating_system": "Test",
        },
        "persistence": {
            "queued": 0,
            "queue_limit": 256,
            "dropped": 0,
            "write_failures": 0,
            "accepting": True,
            "history_limit": 1000,
            "retention_days": 7,
        },
        "records": [],
        "available": False,
        "truncated": True,
        "next_cursor": "next",
        "runs": [],
        "correlation_id": "trace",
        "tasks": [],
        "tasks_available": True,
        "events_available": False,
        "history": {"records": [], "available": False, "truncated": False},
        "same_instance": False,
        "before_snapshot_id": "before",
        "after_snapshot_id": "after",
        "elapsed_seconds": 1,
        "changes": [],
    }
)

# Every curated noninteractive command goes through request serialization and
# response validation, rather than mocking its facade method.
CASES = [
    ("scheduler", "list"),
    ("scheduler", "list", "--server-name", "TestServer"),
    ("scheduler", "tasks"),
    ("scheduler", "remove", "nightly"),
    (
        "diagnostics",
        "activity",
        "--server-name",
        "alpha",
        "--event-name",
        "sample",
        "--limit",
        "5",
    ),
    (
        "api",
        "call",
        "get_event_activity",
        "--param",
        "server_name=alpha",
        "--param",
        "sequence_id=sequence",
        "--param",
        "phase=before",
    ),
    ("diagnostics", "snapshot"),
    ("diagnostics", "snapshot", "--subsystem", "runtime"),
    (
        "api",
        "call",
        "get_diagnostic_history",
        "--param",
        "limit=2",
        "--param",
        "outcome=failed",
        "--param",
        "cursor=next",
    ),
    ("api", "call", "get_diagnostic_runs", "--param", "limit=5"),
    (
        "api",
        "call",
        "get_diagnostic_trace",
        "--param",
        "correlation_id=trace",
        "--param",
        "cursor=next",
    ),
    ("api", "call", "get_web_runtime"),
    ("api", "call", "restart_web_runtime"),
    ("shutdown", "--yes"),
    ("api", "call", "list_application_events"),
    (
        "api",
        "call",
        "get_event_activity",
        "--param",
        "limit=5",
        "--param",
        "status=partial",
    ),
    ("server", "list"),
    ("server", "list", "--server-name", "test"),
    ("server", "start", "-s", "test"),
    ("server", "stop", "-s", "test"),
    ("server", "restart", "-s", "test"),
    ("server", "update", "-s", "test"),
    ("server", "delete", "-s", "test", "--yes"),
    ("server", "send-command", "-s", "test", "say", "hello world"),
    ("auth", "whoami"),
    ("api", "call", "update_account_theme", "--json", '{"theme": "dark"}'),
    (
        "api",
        "call",
        "update_account_profile",
        "--json",
        '{"full_name": "Test User", "email": "test@example.com"}',
    ),
    (
        "auth",
        "change-password",
        "--current-password",
        "old-password",
        "--new-password",
        "new secure passphrase",
    ),
    ("api", "call", "list_users"),
    ("api", "call", "delete_user", "--param", "user_id=1"),
    (
        "api",
        "call",
        "update_user_role",
        "--param",
        "user_id=1",
        "--json",
        '{"role": "moderator"}',
    ),
    ("api", "call", "enable_user", "--param", "user_id=1"),
    ("api", "call", "disable_user", "--param", "user_id=1"),
    ("api", "call", "generate_registration_token", "--json", '{"role": "user"}'),
    (
        "api",
        "call",
        "generate_registration_token",
        "--json",
        '{"role": "user", "permission_mode": "custom", "permissions": ["servers:read"]}',
    ),
    ("api", "call", "get_account_permissions", "--param", "user_id=1"),
    (
        "api",
        "call",
        "set_account_permissions",
        "--param",
        "user_id=1",
        "--json",
        '{"mode": "custom", "permissions": ["servers:read"]}',
    ),
    (
        "api",
        "call",
        "preview_account_permissions",
        "--param",
        "user_id=1",
        "--json",
        '{"mode": "custom", "permissions": ["servers:read"]}',
    ),
    ("plugin", "list"),
    ("plugin", "enable", "demo"),
    ("plugin", "disable", "demo"),
    ("plugin", "reload"),
    (
        "api",
        "call",
        "trigger_plugin_event",
        "--json",
        '{"event_name": "demo", "payload": {"value": 1}}',
    ),
    ("player", "scan"),
    ("player", "add", "-p", "Test Player:123"),
    ("allowlist", "list", "-s", "test"),
    ("allowlist", "add", "-s", "test", "-p", "Test Player", "--ignore-limit"),
    (
        "allowlist",
        "add",
        "-s",
        "test",
        "-p",
        "Test Player",
        "-p",
        "Second Player",
        "--ignore-limit",
    ),
    ("allowlist", "remove", "-s", "test", "-p", "Test Player"),
    ("allowlist", "remove", "-s", "test", "-p", "Test Player", "-p", "Second Player"),
    ("bans", "list", "-s", "test"),
    (
        "bans",
        "add",
        "-s",
        "test",
        "-p",
        "BadPlayer:111",
        "-p",
        "OtherPlayer:222",
        "-r",
        "griefing",
    ),
    ("bans", "remove", "-s", "test", "-x", "111", "-x", "222"),
    ("permissions", "list", "-s", "test"),
    ("permissions", "set", "-s", "test", "-p", "Test Player", "-l", "operator"),
    ("properties", "get", "-s", "test"),
    ("properties", "raw", "-s", "test"),
    ("properties", "get", "-s", "test", "-p", "server-name"),
    ("properties", "set", "-s", "test", "-p", "server-name=Test Server"),
    ("backup", "create", "-s", "test"),
    ("backup", "create", "-s", "test", "--encrypted"),
    ("backup", "list", "-s", "test"),
    ("backup", "prune", "-s", "test"),
    ("world", "install", "-s", "test", "-f", "world.mcworld", "--yes"),
    ("world", "export", "-s", "test"),
    ("world", "reset", "-s", "test", "--yes"),
    ("addon", "install", "-s", "test", "-f", "addon.mcaddon"),
    (
        "addon",
        "install",
        "-s",
        "test",
        "-f",
        "pack-a.mcpack",
        "-f",
        "pack-b.mcaddon",
        "--stop-start-server",
    ),
    (
        "addon",
        "enable",
        "-s",
        "test",
        "-p",
        "behavior:uuid-1",
        "-p",
        "resource:uuid-2",
    ),
    (
        "addon",
        "disable",
        "-s",
        "test",
        "-p",
        "behavior:uuid-1",
        "--stop-start-server",
    ),
    ("addon", "uninstall", "-s", "test", "-p", "resource:uuid-2"),
    ("content", "list"),
    ("content", "list", "-c", "worlds"),
    ("content", "delete", "-c", "worlds", "-f", "world.mcworld", "--yes"),
    ("backup", "delete", "-s", "test", "-f", "backup-1", "--yes"),
    ("api", "call", "list_passkeys"),
    ("api", "call", "list_account_passkeys", "--param", "user_id=2"),
    (
        "api",
        "call",
        "rename_passkey",
        "--param",
        "passkey_id=pk-1",
        "--json",
        '{"name": "Hardware key"}',
    ),
    ("api", "call", "revoke_passkey", "--param", "passkey_id=pk-1"),
    ("api", "call", "reset_account_mfa", "--param", "user_id=2"),
    ("api", "call", "revoke_trusted_devices", "--json", '{"mode": "others"}'),
]


@pytest.fixture
def command_client(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "bsm_cli.config.get_config_path", lambda: tmp_path / "config.json"
    )
    config = Config()
    config.update(jwt_token="token")
    clients = []

    def create(**kwargs):
        client = BedrockServerManagerApi(**kwargs)
        from bsm_api_client.openapi import generated_schema

        client._fetch_openapi_schema = AsyncMock(return_value=generated_schema())

        async def request(method, path, **kwargs):
            status = (
                202
                if path in {"/api/v1/runtime/shutdown", "/api/v1/runtime/restart"}
                else 200
            )
            body = dict(SUCCESS)
            if path == "/api/v1/server/install":
                body.update(status="accepted", task_id="test-task")
            if "restart" in path:
                body["outcome"] = "restarted"
            elif "stop" in path:
                body["outcome"] = "stopped"
            if path.startswith("/api/v1/diagnostics"):
                body["recent"] = None
            if path.startswith("/api/v1/diagnostics/trace/"):
                body["events"] = None
            body.update(
                {
                    "/api/v1/runtime/shutdown": {
                        "phase": "stopping",
                        "shutdown_requested": True,
                        "shutdown_reason": "administrator",
                        "status": "accepted",
                    },
                    "/api/v1/runtime/restart": {
                        "phase": "stopping",
                        "restart_supported": True,
                        "restart_requested": True,
                        "restart_reason": "administrator",
                        "status": "accepted",
                    },
                    "/api/v1/players/scan": {
                        "details": {
                            "total_entries_in_logs": 1,
                            "unique_players_submitted_for_saving": 1,
                            "actually_saved_or_updated_in_db": 1,
                            "scan_errors": [],
                        }
                    },
                    "/api/v1/players/add": {
                        "count": 1,
                        "submitted_count": 1,
                        "parsed_count": 1,
                        "unique_count": 1,
                    },
                    "/api/v1/account": {
                        "permissions": ["account:read", "servers:read"]
                    },
                    "/api/v1/scheduler/schedules": {
                        "schedules": [],
                        "task_types": ["backup:create", "backup:verify"],
                        "task_definitions": {
                            "backup:create": {
                                "owner": "application",
                                "timeout_seconds": None,
                                "requires_server_lock": True,
                                "description": "Create a scheduled server snapshot archive.",
                            }
                        },
                    },
                    "/api/v1/diagnostics/activity": {
                        "events": None,
                        "operations": None,
                        "subscriptions": None,
                        "scope": "application",
                    },
                }.get(path, {})
            )
            if path.startswith("/api/v1/tasks/"):
                body = {
                    "id": "test-task",
                    "status": "completed",
                    "message": "Done",
                    "result": {"status": "success", "deleted": True},
                    "error": None,
                }
            else:
                status, body = response_for(method, path, body)
            return (
                httpx.Response(status, json=body)
                if kwargs.get("raw_request") is not None
                else body
            )

        client._dynamic_request = AsyncMock(side_effect=request)
        clients.append(client)
        return client

    monkeypatch.setattr("bsm_cli.__main__.BedrockServerManagerApi", create)
    return clients


@pytest.mark.parametrize("args", CASES, ids=lambda args: " ".join(args))
@pytest.mark.parametrize("machine", [False, True], ids=["human", "json"])
def test_curated_commands(command_client, args, machine):
    result = CliRunner().invoke(cli, (["--json"] if machine else []) + list(args))
    assert result.exit_code == 0, result.output
    assert command_client[0]._dynamic_request.await_count
    if machine:
        assert json.loads(result.stdout) is not None
        assert not result.stderr


def command_paths(group, prefix=()):
    yield prefix
    if isinstance(group, click.Group):
        for name, command in group.commands.items():
            yield from command_paths(command, (*prefix, name))


@pytest.mark.parametrize("path", list(command_paths(cli)))
def test_every_command_help(path):
    result = CliRunner().invoke(cli, [*path, "--help"])
    assert result.exit_code == 0, result.output
    assert "Usage:" in result.stdout


@pytest.mark.parametrize(
    "args,code",
    [
        (("properties", "set", "-s", "test", "-p", "broken"), 2),
        (("properties", "set", "-s", "test", "-p", "=value"), 2),
        (("properties", "set", "-s", "test", "-p", "x=1", "-p", "x=2"), 2),
        (("properties", "get", "-s", "test", "-p", "missing"), 5),
        (("permissions", "set", "-s", "test", "-p", "missing", "-l", "member"), 5),
        (("backup", "create", "-s", "test", "-t", "config"), 2),
        (("server", "list", "--loop"), 2),
    ],
)
def test_command_input_errors(command_client, args, code):
    result = CliRunner().invoke(cli, ["--json", *args])
    assert result.exit_code == code, result.output
    assert not result.stdout
    assert json.loads(result.stderr)["exit_code"] == code


@pytest.mark.parametrize("args", CASES, ids=lambda args: " ".join(args))
@pytest.mark.parametrize("machine", [False, True], ids=["human", "json"])
def test_curated_api_failures(monkeypatch, tmp_path, args, machine):
    from bsm_api_client.exceptions import AuthError

    monkeypatch.setattr(
        "bsm_cli.config.get_config_path", lambda: tmp_path / "config.json"
    )
    Config().update(jwt_token="token")

    def create(**kwargs):
        client = BedrockServerManagerApi(**kwargs)
        client._dynamic_request = AsyncMock(side_effect=AuthError("Permission denied"))
        return client

    monkeypatch.setattr("bsm_cli.__main__.BedrockServerManagerApi", create)
    result = CliRunner().invoke(cli, (["--json"] if machine else []) + list(args))
    assert result.exit_code == 3, result.output
    if machine:
        assert not result.stdout
        assert json.loads(result.stderr)["exit_code"] == 3


@pytest.mark.parametrize(
    "args,text,select,checkbox,confirm",
    [
        (("bans", "add", "-s", "test"), ["New Player", "456", "", ""], [], [], []),
        (("bans", "remove", "-s", "test"), [], [], [["123"]], [True]),
        (("allowlist", "add", "-s", "test"), ["New Player", ""], [], [], [True]),
        (
            ("permissions", "set", "-s", "test"),
            [],
            ["Test Player (XUID: 123)", "operator"],
            [],
            [False],
        ),
        (("addon", "manage", "-s", "test"), [], ["Back"], [], []),
        (("server", "settings", "-s", "test"), [], ["cancel"], [], []),
    ],
)
def test_interactive_workflows(
    command_client, monkeypatch, args, text, select, checkbox, confirm
):
    from bsm_cli import menu_registry

    class Answer:
        def __init__(self, value):
            self.value = value

        async def ask_async(self):
            return self.value

    for method, values in (
        ("text", text),
        ("select", select),
        ("checkbox", checkbox),
        ("confirm", confirm),
    ):
        answers = iter(values)
        monkeypatch.setattr(
            menu_registry.questionary,
            method,
            lambda *a, answers=answers, **k: Answer(next(answers)),
        )
    result = CliRunner().invoke(cli, list(args))
    assert result.exit_code == 0, result.output
    assert command_client[0]._dynamic_request.await_count


def test_content_upload_requires_advertised_endpoint(
    command_client, monkeypatch, tmp_path
):
    import copy

    from bsm_api_client.openapi import generated_schema

    file = tmp_path / "world.mcworld"
    file.write_bytes(b"content")
    # Default backend advertises upload_content_file in core OpenAPI.
    ok_result = CliRunner().invoke(cli, ["--json", "content", "upload", str(file)])
    assert ok_result.exit_code == 0, ok_result.output

    # Simulate an older backend without a public upload endpoint.
    schema = copy.deepcopy(generated_schema())
    schema["paths"].pop("/api/v1/content/upload", None)
    monkeypatch.setattr("bsm_api_client.openapi.generated_schema", lambda: schema)
    result = CliRunner().invoke(cli, ["--json", "content", "upload", str(file)])
    assert result.exit_code == 5, result.output
    assert "upload_content_file" in json.loads(result.stderr)["error"]


def test_server_install_interactive(command_client, monkeypatch):
    from bsm_cli import menu_registry

    class Answer:
        def __init__(self, value):
            self.value = value

        async def ask_async(self):
            return self.value

    values = iter(["new-server", "LATEST"])
    choices = iter([False, False, False, False])
    monkeypatch.setattr(
        menu_registry.questionary, "text", lambda *a, **k: Answer(next(values))
    )
    monkeypatch.setattr(
        menu_registry.questionary, "confirm", lambda *a, **k: Answer(next(choices))
    )
    monkeypatch.setattr("bsm_cli.server.interactive_properties_workflow", AsyncMock())
    monkeypatch.setattr("bsm_cli.server.monitor_task", AsyncMock())
    result = CliRunner().invoke(cli, ["server", "install"])
    assert result.exit_code == 0, result.output
    request = command_client[0]._dynamic_request.call_args.kwargs["raw_request"]
    assert json.loads(request.content)["server_name"] == "new-server"


def test_cancelled_ban_reason_does_not_ban(command_client, monkeypatch):
    from bsm_cli import menu_registry

    class Answer:
        async def ask_async(self):
            return next(answers)

    answers = iter(["New Player", "456", None])
    monkeypatch.setattr(menu_registry.questionary, "text", lambda *a, **k: Answer())
    result = CliRunner().invoke(cli, ["bans", "add", "-s", "test"])
    assert result.exit_code == 0, result.output
    assert command_client[0]._dynamic_request.await_count == 1


def test_cancelled_allowlist_confirmation_does_not_add(command_client, monkeypatch):
    from bsm_cli import menu_registry

    class Answer:
        def __init__(self, value):
            self.value = value

        async def ask_async(self):
            return self.value

    monkeypatch.setattr(
        menu_registry.questionary, "text", lambda *a, **k: Answer("New Player")
    )
    monkeypatch.setattr(
        menu_registry.questionary, "confirm", lambda *a, **k: Answer(None)
    )
    result = CliRunner().invoke(cli, ["allowlist", "add", "-s", "test"])
    assert result.exit_code == 0, result.output
    assert command_client[0]._dynamic_request.await_count == 1


@pytest.mark.asyncio
async def test_registry_blank_property_name(command_client, monkeypatch, capsys):
    from bsm_cli.menu_registry import command_menu

    class Answer:
        def __init__(self, value):
            self.value = value

        async def ask_async(self):
            return self.value

    # Initialize the real facade used by the command smoke tests.
    client = BedrockServerManagerApi(
        base_url="http://localhost", jwt_token="test-token"
    )
    client._dynamic_request = AsyncMock(
        return_value=httpx.Response(
            200,
            json={
                "status": "success",
                "properties": {"server-name": "Test Server"},
                "raw_content": "server-name=Test Server",
            },
        )
    )
    answers = iter(["test", ""])
    selections = iter(["get", "Back"])
    monkeypatch.setattr("click.pause", lambda *a, **k: None)
    monkeypatch.setattr(
        "bsm_cli.menu_registry._resource_choices", AsyncMock(return_value=[])
    )
    monkeypatch.setattr(
        "bsm_cli.menu_registry.questionary.select",
        lambda *a, **k: Answer(next(selections)),
    )
    monkeypatch.setattr(
        "bsm_cli.menu_registry.questionary.text", lambda *a, **k: Answer(next(answers))
    )
    try:
        with click.Context(cli, obj={"client": client}) as ctx:
            await command_menu(ctx, cli.commands["properties"])
        assert "server-name = Test Server" in capsys.readouterr().out
    finally:
        await client.close()


@pytest.mark.parametrize("machine", [False, True], ids=["human", "json"])
def test_partial_player_scan_preserves_details_and_fails(command_client, machine):
    clients = command_client
    # Replace the transport after construction while keeping generated response parsing.
    original_create = __import__(
        "bsm_cli.__main__", fromlist=["BedrockServerManagerApi"]
    ).BedrockServerManagerApi
    from unittest.mock import patch

    body = {
        "status": "partial",
        "message": "One server could not be scanned.",
        "details": {
            "total_entries_in_logs": 1,
            "unique_players_submitted_for_saving": 1,
            "actually_saved_or_updated_in_db": 1,
            "scan_errors": [
                {
                    "server": "test",
                    "error": {
                        "code": "file_error",
                        "message": "Log unavailable",
                        "details": {},
                    },
                }
            ],
        },
    }

    def create(**kwargs):
        client = original_create(**kwargs)
        client._dynamic_request = AsyncMock(return_value=httpx.Response(200, json=body))
        return client

    with patch("bsm_cli.__main__.BedrockServerManagerApi", create):
        result = CliRunner().invoke(
            cli, (["--json"] if machine else []) + ["player", "scan"]
        )
    assert result.exit_code == 1
    assert "successfully" not in result.output
    if machine:
        assert not result.stdout
        assert (
            json.loads(result.stderr)["response"]["details"]["scan_errors"][0]["error"][
                "code"
            ]
            == "file_error"
        )
    else:
        assert "Log unavailable" in result.stdout
    assert clients[0]._dynamic_request.await_count == 1


def test_diagnostic_compare_reads_snapshots_and_reports(command_client, tmp_path):
    _, current = response_for("GET", "/api/v1/diagnostics", {**SUCCESS, "recent": None})
    before = tmp_path / "before.json"
    after = tmp_path / "after.json"
    before.write_text(json.dumps(current))
    after.write_text(json.dumps({"snapshot": current}))
    result = CliRunner().invoke(
        cli,
        [
            "--json",
            "api",
            "call",
            "compare_diagnostic_snapshots",
            "--json",
            json.dumps({"before": current, "after": current}),
        ],
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["same_instance"] is False
    request = command_client[0]._dynamic_request.call_args
    assert request.args[:2] == ("POST", "/api/v1/diagnostics/compare")
    assert request.kwargs["json_data"]["after"]["snapshot_id"] == "snapshot"


def test_recovery_report_writes_new_file_and_preserves_existing(
    command_client, monkeypatch, tmp_path
):
    from bsm_api_client.services.backups import BackupsService

    report = {"status": "success", "report": {"report_version": 1, "archives": []}}
    monkeypatch.setattr(
        BackupsService, "async_recovery_report", AsyncMock(return_value=report)
    )
    output = tmp_path / "report.json"
    args = ["backup", "report", "--server", "test", "--output", str(output)]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert json.loads(output.read_text()) == report
    original = output.read_bytes()
    result = CliRunner().invoke(cli, args)
    assert result.exit_code != 0
    assert output.read_bytes() == original


def test_scheduler_save_json(command_client, tmp_path):
    config = tmp_path / "schedule.json"
    config.write_text(
        json.dumps(
            {
                "task": "backup:verify",
                "targets": {"servers": ["TestServer"]},
                "enabled": False,
            }
        )
    )
    result = CliRunner().invoke(
        cli, ["--json", "scheduler", "save", "weekly", str(config)]
    )
    assert result.exit_code == 0, result.output
    request = command_client[0]._dynamic_request.call_args
    assert request.args[:2] == ("PUT", "/api/v1/scheduler/schedules/weekly")
    assert json.loads(request.kwargs["raw_request"].content)["task"] == "backup:verify"

    result_flags = CliRunner().invoke(
        cli,
        [
            "--json",
            "scheduler",
            "save",
            "nightly",
            "--task",
            "backup:create",
            "--server",
            "TestServer",
            "--server",
            "SecondServer",
            "--mode",
            "staggered",
            "--delay",
            "120",
            "--fail-fast",
            "--overlap-policy",
            "queue",
            "--time",
            "04:00",
            "--disabled",
            "--options-json",
            '{"mode": "world"}',
        ],
    )
    assert result_flags.exit_code == 0, result_flags.output
    request_flags = command_client[-1]._dynamic_request.call_args
    assert request_flags.args[:2] == ("PUT", "/api/v1/scheduler/schedules/nightly")
    sent_flags = json.loads(request_flags.kwargs["raw_request"].content)
    assert sent_flags["task"] == "backup:create"
    assert sent_flags["targets"] == {"servers": ["TestServer", "SecondServer"]}
    assert sent_flags["execution"]["mode"] == "staggered"
    assert sent_flags["execution"]["delay_seconds"] == 120
    assert sent_flags["execution"]["continue_on_failure"] is False
    assert sent_flags["execution"]["overlap_policy"] == "queue"
    assert sent_flags["options"] == {"mode": "world"}


@pytest.mark.parametrize("machine", [False, True])
def test_audit_page_flags_are_serialized(command_client, machine, monkeypatch):
    for key, value in {
        "action": "login",
        "timestamp": "2026-10-31T12:00:00Z",
        "user_id": 1,
    }.items():
        monkeypatch.setitem(SUCCESS, key, value)
    result = CliRunner().invoke(
        cli,
        (["--json"] if machine else []) + ["audit", "--limit", "25", "--offset", "100"],
    )
    assert result.exit_code == 0, result.output
    call = command_client[0]._dynamic_request.call_args
    assert call.args[:2] == ("GET", "/api/v1/audit-log/list")
    assert str(call.kwargs["raw_request"].url).endswith("?limit=25&offset=100")
    if machine:
        assert isinstance(json.loads(result.stdout), list)


@pytest.mark.parametrize(
    "flag, value", [("--limit", "501"), ("--limit", "0"), ("--offset", "-1")]
)
def test_audit_invalid_pages_are_rejected(command_client, flag, value):
    result = CliRunner().invoke(cli, ["audit", flag, value])
    assert result.exit_code != 0
    assert "Invalid value" in result.output
    assert not command_client or command_client[0]._dynamic_request.await_count == 0
