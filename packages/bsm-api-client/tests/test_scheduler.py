"""Generated serialization and public scheduler service coverage."""

import json

import httpx
import pytest

from bsm_api_client import BedrockServerManagerApi
from bsm_api_client.models import ExecutionPolicy, ScheduledTask


@pytest.mark.asyncio
async def test_schedule_crud_and_groups():
    seen = []

    def handler(request):
        seen.append(request)
        assert request.headers["authorization"] == "Bearer test"
        path = request.url.path
        if path == "/api/v1/scheduler/schedules":
            return httpx.Response(
                200,
                json={
                    "schedules": [],
                    "task_types": ["backup:create", "backup:verify"],
                    "task_definitions": {
                        "backup:create": {
                            "options_schema": {"type": "object", "properties": {}},
                            "target_schema": {
                                "type": "object",
                                "properties": {
                                    "servers": {
                                        "type": "array",
                                        "x-bsm-resource": "servers",
                                    }
                                },
                            },
                            "target_resources": {"servers": "servers"},
                            "execution_modes": ["parallel", "sequential", "staggered"],
                            "fan_out": True,
                            "timeout_seconds": None,
                            "requires_server_lock": True,
                            "with_context": True,
                            "description": "Create a scheduled server snapshot archive.",
                            "owner": "application",
                        }
                    },
                    "target_adapters": {
                        "servers": {
                            "resource_type": "servers",
                            "label": "Servers",
                            "description": "Managed Bedrock servers.",
                            "owner": "application",
                        }
                    },
                    "timezones": ["UTC", "America/Los_Angeles"],
                    "timezone_database_available": True,
                    "host_timezone": "UTC",
                },
            )
        if path == "/api/v1/scheduler/schedules/weekly/groups":
            return httpx.Response(
                200,
                json={
                    "schedule_id": "weekly",
                    "groups": [
                        {
                            "group_id": "g1",
                            "schedule_id": "weekly",
                            "slot": "manual:1",
                            "trigger_type": "manual",
                            "status": "partial",
                            "execution_mode": "staggered",
                            "delay_seconds": 30,
                            "total_targets": 2,
                            "completed_targets": 1,
                            "failed_targets": 1,
                            "skipped_targets": 0,
                            "created_at": "2026-12-28T03:00:00+00:00",
                        }
                    ],
                },
            )
        if path in ("/api/v1/scheduler/groups/g1", "/api/v1/scheduler/groups/g1/retry"):
            return httpx.Response(
                200,
                json={
                    "group_id": "g1",
                    "schedule_id": "weekly",
                    "slot": "manual:1",
                    "trigger_type": "manual",
                    "status": "pending" if path.endswith("/retry") else "partial",
                    "execution_mode": "staggered",
                    "delay_seconds": 30,
                    "total_targets": 2,
                    "completed_targets": 1,
                    "failed_targets": 0 if path.endswith("/retry") else 1,
                    "skipped_targets": 0,
                    "created_at": "2026-12-28T03:00:00+00:00",
                    "targets": [
                        {
                            "execution_id": "e1",
                            "group_id": "g1",
                            "schedule_id": "weekly",
                            "target_key": "servers:alpha",
                            "sequence_index": 0,
                            "status": "completed",
                            "attempts": 1,
                            "retry_count": 0,
                            "idempotency_key": "manual:1:servers:alpha",
                        },
                        {
                            "execution_id": "e2",
                            "group_id": "g1",
                            "schedule_id": "weekly",
                            "target_key": "servers:beta",
                            "sequence_index": 1,
                            "status": (
                                "pending" if path.endswith("/retry") else "failed"
                            ),
                            "attempts": 0 if path.endswith("/retry") else 1,
                            "retry_count": 1 if path.endswith("/retry") else 0,
                            "idempotency_key": "manual:1:servers:beta",
                        },
                    ],
                },
            )
        if path == "/api/v1/scheduler/targets/servers":
            return httpx.Response(
                200,
                json={
                    "resource_type": "servers",
                    "label": "Servers",
                    "description": "Managed servers.",
                    "options": [{"id": "alpha", "label": "alpha"}],
                },
            )
        return httpx.Response(200, json={"status": "success", "message": "Saved"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://test", jwt_token="test", http_client=transport
        ) as client:
            result = await client.scheduler.async_list_schedules("alpha")
            assert result.task_types == ["backup:create", "backup:verify"]
            assert result.task_definitions["backup:create"]["timeout_seconds"] is None
            assert result.target_adapters["servers"]["label"] == "Servers"
            assert result.timezone_database_available
            assert "America/Los_Angeles" in result.timezones
            assert seen[-1].url.params["server_name"] == "alpha"

            config = ScheduledTask(
                task="backup:verify",
                targets={"servers": ["alpha", "beta"]},
                execution=ExecutionPolicy(
                    mode="staggered",
                    delay_seconds=30,
                    continue_on_failure=False,
                    overlap_policy="queue",
                ),
                enabled=False,
            )
            await client.scheduler.async_save_schedule("weekly", config)
            assert seen[-1].method == "PUT"
            sent = json.loads(seen[-1].content)
            assert sent["task"] == "backup:verify"
            assert sent["targets"] == {"servers": ["alpha", "beta"]}
            assert sent["execution"]["mode"] == "staggered"
            assert "timezone" not in sent

            await client.scheduler.async_save_schedule(
                "weekly", config.model_copy(update={"timezone": "America/Los_Angeles"})
            )
            assert json.loads(seen[-1].content)["timezone"] == "America/Los_Angeles"

            groups = await client.scheduler.async_list_schedule_groups("weekly")
            assert len(groups.groups) == 1
            assert groups.groups[0].status == "partial"

            detail = await client.scheduler.async_get_execution_group("g1")
            assert len(detail.targets) == 2

            retried = await client.scheduler.async_retry_execution_group("g1")
            assert retried.status == "pending"
            assert retried.targets[1].retry_count == 1

            targets = await client.scheduler.async_list_scheduler_targets("servers")
            assert [o.id for o in targets.options] == ["alpha"]

            await client.scheduler.async_delete_schedule("weekly")
            assert seen[-1].method == "DELETE"
