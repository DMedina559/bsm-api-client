import asyncio

import pytest
import pytest_asyncio

from bsm_api_client.api_client import BedrockServerManagerApi
from bsm_api_client.models import (
    AddonInstallPayload,
    FileNamePayload,
)


@pytest_asyncio.fixture(scope="class")
async def content_files(server, server_data_dir):
    """
    Fixture to create dummy content files for testing world/addon installation.
    """
    from bsm_test_utils.addons import create_mcworld, create_resource_pack

    world = create_mcworld(server_data_dir / "content" / "worlds", name="Test World")
    addon = create_resource_pack(
        server_data_dir / "content" / "addons", name="Test Addon", as_zip=True
    )
    try:
        yield {"world_file": world.name, "addon_file": addon.name}
    finally:
        world.unlink(missing_ok=True)
        addon.unlink(missing_ok=True)


async def wait_for_action(client, response, *, allow_skipped=False):
    """Require background content operations to finish before the next action."""
    assert response.status in {"success", "pending", "accepted"}, response
    if not response.task_id:
        return
    for _ in range(90):
        task = await client.tasks.async_get_task_status(response.task_id)
        assert task["status"] not in {"error", "failed", "cancelled"}, task
        if task["status"] in {"success", "completed"}:
            result = task.get("result")
            if isinstance(result, dict):
                assert result.get("status") in (
                    {"success", "skipped"} if allow_skipped else {"success"}
                ), task
            return
        await asyncio.sleep(1)
    pytest.fail(f"Content task {response.task_id} did not complete in time.")


@pytest_asyncio.fixture
async def content_client(server, bedrock_server, wait_for_server_status):
    """
    Provides a client and ensures the server is stopped before and after each test.
    """
    client = BedrockServerManagerApi(server, "admin", "integration secure passphrase")
    server_name = bedrock_server
    try:
        status_res = await client.servers.async_get_server_running_status(server_name)
        if status_res.is_running:
            await client.servers.async_stop_server(server_name)
            await wait_for_server_status(
                client, server_name, is_running=False, timeout=90
            )
        yield client
    finally:
        status_res = await client.servers.async_get_server_running_status(server_name)
        if status_res.is_running:
            await client.servers.async_stop_server(server_name)
            await wait_for_server_status(
                client, server_name, is_running=False, timeout=90
            )
        await client.close()


@pytest.mark.asyncio
@pytest.mark.usefixtures("content_files")
class TestContentManagement:
    """
    Integration tests for content management methods.
    """

    async def test_backup_and_restore(
        self, bedrock_server, wait_for_server_status, content_client, tmp_path
    ):
        """
        Tests creating a backup, listing it, and then restoring it.
        """
        client = content_client
        server_name = bedrock_server
        created = await client.backups.async_wait(
            await client.backups.async_create(server_name)
        )
        identifier = created["backup"]["backup_id"]
        import io

        archive = await client.backups.async_download(server_name, identifier)
        assert archive
        downloaded = await client.backups.async_download_to(
            server_name, identifier, tmp_path / "download.bsmbackup"
        )
        assert downloaded.read_bytes() == archive
        imported = await client.backups.async_import(
            server_name, io.BytesIO(archive), "portable.bsmbackup"
        )
        assert len(imported["backups"]) >= 2
        listing = await client.backups.async_list(server_name)
        assert identifier in {item["backup_id"] for item in listing["backups"]}
        inspected = await client.backups.async_wait(
            await client.backups.async_inspect(server_name, identifier)
        )
        components = [
            name
            for name, state in inspected["backup"]["manifest"]["components"].items()
            if state == "included"
        ]
        planned = await client.backups.async_wait(
            await client.backups.async_plan(server_name, identifier, components)
        )
        dry_run = await client.backups.async_wait(
            await client.backups.async_dry_run(server_name, identifier, components)
        )
        assert dry_run["plan"]["dry_run"] and dry_run["plan"]["checked_files"] > 0
        restored = await client.backups.async_wait(
            await client.backups.async_restore(
                server_name, identifier, components, planned["plan"]["token"]
            )
        )
        assert restored["result"]["committed"]
        assert restored["result"]["safety_backup_id"]
        await client.backups.async_wait(
            await client.backups.async_manage(
                server_name,
                identifier,
                "annotate",
                label="Before upgrade",
                notes="Integration checkpoint",
            )
        )
        labelled = await client.backups.async_list(server_name)
        assert any(item["label"] == "Before upgrade" for item in labelled["backups"])
        from bsm_api_client.models import ScheduledTask

        await client.scheduler.async_save_schedule(
            f"backup-{server_name}",
            ScheduledTask(
                task="backup:create",
                targets={"servers": [server_name]},
                enabled=False,
                time="03:00",
                timezone="UTC",
            ),
        )
        schedules = await client.scheduler.async_list_schedules(server_name)
        assert (
            schedules.schedules
            and schedules.schedules[0].configuration.enabled is False
            and schedules.schedules[0].configuration.task == "backup:create"
        )
        health = await client.backups.async_health(server_name)
        assert health["health"]["last_verified_at"]
        report = await client.backups.async_recovery_report(server_name)
        assert report["report"]["report_version"] == 1
        assert report["report"]["last_restore"]["committed"]
        import json

        assert identifier not in json.dumps(report)
        assert "Integration checkpoint" not in json.dumps(report)
        for action in ("verify", "pin", "unpin", "drill"):
            await client.backups.async_wait(
                await client.backups.async_manage(server_name, identifier, action)
            )

    async def test_destination_cleanup_preview(
        self, bedrock_server, content_client, tmp_path
    ):
        destination = tmp_path / "external-copies"
        destination.mkdir()
        client = content_client
        await client.backups.async_call_generated(
            "set_setting",
            body={
                "key": "backups.destinations",
                "value": {"nas": {"path": str(destination), "keep_count": 1}},
            },
            authenticated=True,
        )
        first = await client.backups.async_wait(
            await client.backups.async_create(bedrock_server)
        )
        await client.backups.async_wait(
            await client.backups.async_create(bedrock_server)
        )
        preview = await client.backups.async_wait(
            await client.backups.async_cleanup_destination(bedrock_server, "nas")
        )
        assert first["backup"]["backup_id"] in preview["plan"]["delete"]
        applied = await client.backups.async_wait(
            await client.backups.async_cleanup_destination(
                bedrock_server, "nas", preview["plan"]["token"]
            )
        )
        assert applied["plan"]["applied"]

    async def test_custom_zips(self, content_client):
        zips = await content_client.application.async_get_custom_zips()
        assert zips.status == "success"

    async def test_world_and_addon_management(
        self, bedrock_server, content_files, content_client, wait_for_server_status
    ):
        """
        Tests listing and installing worlds and addons.
        """
        client = content_client
        server_name = bedrock_server

        dummy_world_file = content_files["world_file"]
        dummy_addon_file = content_files["addon_file"]
        worlds_list = await client.content.async_get_content_worlds()
        assert worlds_list.status == "success"
        assert dummy_world_file in worlds_list.files
        install_world_payload = FileNamePayload(filename=dummy_world_file)
        install_world_result = await client.content.async_install_server_world(
            server_name, install_world_payload
        )
        await wait_for_action(client, install_world_result)
        addons_list = await client.content.async_get_content_addons()
        assert addons_list.status == "success"
        assert dummy_addon_file in addons_list.files
        install_addon_payload = AddonInstallPayload(files=[dummy_addon_file])
        install_addon_result = await client.content.async_install_server_addon(
            server_name, install_addon_payload
        )
        await wait_for_action(client, install_addon_result)

        await client.servers.async_start_server(server_name)
        await wait_for_server_status(client, server_name, is_running=True, timeout=90)
        await client.servers.async_stop_server(server_name)
        await wait_for_server_status(client, server_name, is_running=False, timeout=90)

        addons_res = await client.content.async_get_server_addons(server_name)
        assert addons_res.status == "success"

    async def test_other_content_actions(
        self, bedrock_server, wait_for_server_status, content_client
    ):
        """
        Tests other content-related actions like export, prune, and reset.
        """
        client = content_client
        server_name = bedrock_server
        worlds_before_list = await client.content.async_get_content_worlds()
        worlds_before = worlds_before_list.files or []
        export_result = await client.content.async_export_server_world(server_name)
        assert export_result.status in ["success", "pending", "accepted"]
        await wait_for_action(client, export_result)
        for _ in range(90):  # Increased timeout
            worlds_after_list = await client.content.async_get_content_worlds()
            worlds_after = worlds_after_list.files or []
            if len(worlds_after) > len(worlds_before):
                break
            await asyncio.sleep(1)
        else:
            pytest.fail("World export did not result in a new file in time.")
        await client.servers.async_stop_server(server_name)
        await wait_for_server_status(client, server_name, is_running=False, timeout=90)
        prune_result = await client.content.async_prune_server_backups(server_name)
        await wait_for_action(client, prune_result, allow_skipped=True)
        reset_result = await client.content.async_reset_server_world(server_name)
        await wait_for_action(client, reset_result)
