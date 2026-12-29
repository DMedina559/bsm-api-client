from bsm_api_client.models import GetPluginStatusesResponse
from bsm_cli.plugins import _print_plugin_table


def test_plugin_permissions_and_runtime_survive_typed_response(capsys):
    response = GetPluginStatusesResponse.model_validate(
        {
            "status": "success",
            "plugins": {
                "broken": {
                    "enabled": True,
                    "status": "ERROR",
                    "permissions": ["path:servers", "custom:future"],
                },
                "idle": {"enabled": False, "status": "DISABLED"},
            },
        }
    )
    assert response.plugins["broken"].permissions == ["path:servers", "custom:future"]
    assert not response.plugins["idle"].permissions
    _print_plugin_table(response.plugins)
    output = capsys.readouterr().out
    broken = next(line for line in output.splitlines() if "broken" in line)
    assert "Enabled" in broken and "ERROR" in broken
    assert "path:servers, custom:future" in broken
    assert "UNKNOWN" not in broken


def test_plugin_api_version_and_compatibility_displayed(capsys):
    response = GetPluginStatusesResponse.model_validate(
        {
            "status": "success",
            "plugins": {
                "modern": {
                    "enabled": True,
                    "status": "ACTIVE",
                    "plugin_api_version": "1.0",
                    "api_compatibility": "compatible",
                },
                "legacy": {
                    "enabled": True,
                    "status": "ACTIVE",
                    "api_compatibility": "legacy_deprecated",
                },
            },
        }
    )
    _print_plugin_table(response.plugins)
    output = capsys.readouterr().out
    modern = next(line for line in output.splitlines() if "modern" in line)
    legacy = next(line for line in output.splitlines() if "legacy" in line)
    assert "1.0 (compatible)" in modern
    assert "legacy_deprecated" in legacy
