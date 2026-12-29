"""Typed administrator scheduler configuration, execution groups, and target queries."""

from typing import Literal

from ..models import (
    ControlExecutionGroupPayload,
    ControlSchedulePayload,
    ExecutionGroupDetail,
    ListExecutionGroupsResponse,
    ListSchedulesResponse,
    ListTargetOptionsResponse,
    ScheduledTask,
    SuccessResponse,
)
from ..validation import parse_response
from .base import Service


class SchedulerService(Service):
    """Manage multi-target scheduled tasks, execution groups, and target adapters."""

    async def async_list_schedules(
        self, server_name: str | None = None
    ) -> ListSchedulesResponse:
        """Read schedules, task metadata, target adapters, and recent execution groups.

        :param server_name: Optional server filter matching schedules targeting this server.
        :returns: Durable schedules, task definitions, target adapters, and recent groups.
        """
        return parse_response(
            ListSchedulesResponse,
            await self.async_call_generated(
                "list_schedules",
                parameters=(
                    {"server_name": server_name} if server_name is not None else {}
                ),
                authenticated=True,
                typed=True,
            ),
        )

    async def async_save_schedule(
        self, schedule_id: str, configuration: ScheduledTask
    ) -> SuccessResponse:
        """Create or replace a schedule. New definitions start at the next occurrence.

        If the configuration omits ``timezone``, supporting backends use the
        application default for a new job and preserve an existing job's timezone.

        :param schedule_id: Stable schedule identifier.
        :param configuration: Validated task, targets, execution policy, timing, and options.
        :returns: Save confirmation.
        """
        return parse_response(
            SuccessResponse,
            await self.async_call_generated(
                "save_schedule",
                parameters={"schedule_id": schedule_id},
                body=configuration,
                authenticated=True,
                typed=True,
            ),
        )

    async def async_delete_schedule(self, schedule_id: str) -> SuccessResponse:
        """Remove a schedule without deleting its server's backup archives.

        :param schedule_id: Stable schedule identifier.
        :returns: Removal confirmation.
        """
        return parse_response(
            SuccessResponse,
            await self.async_call_generated(
                "delete_schedule",
                parameters={"schedule_id": schedule_id},
                authenticated=True,
                typed=True,
            ),
        )

    async def async_control_schedule(
        self,
        schedule_id: str,
        action: Literal["run_now", "pause", "resume", "retry"],
        *,
        revision: str | None = None,
    ) -> SuccessResponse:
        """Queue a run/retry or pause/resume a schedule without replacing its definition.

        :param schedule_id: Stable schedule identifier.
        :param action: Explicit scheduler action.
        :param revision: Optional revision from the last schedule listing.
        :returns: Control acknowledgement.
        """
        return parse_response(
            SuccessResponse,
            await self.async_call_generated(
                "control_schedule",
                parameters={"schedule_id": schedule_id},
                body=ControlSchedulePayload(action=action, revision=revision),
                authenticated=True,
                typed=True,
            ),
        )

    async def async_list_schedule_groups(
        self,
        schedule_id: str,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> ListExecutionGroupsResponse:
        """List execution group summaries for a schedule.

        :param schedule_id: Stable schedule identifier.
        :param limit: Maximum number of groups to return.
        :param offset: Pagination offset.
        :returns: Paginated execution group summaries.
        """
        return parse_response(
            ListExecutionGroupsResponse,
            await self.async_call_generated(
                "list_schedule_groups",
                parameters={
                    "schedule_id": schedule_id,
                    "limit": limit,
                    "offset": offset,
                },
                authenticated=True,
                typed=True,
            ),
        )

    async def async_get_execution_group(self, group_id: str) -> ExecutionGroupDetail:
        """Read detailed per-target execution state for an execution group.

        :param group_id: Execution group identifier.
        :returns: Execution group detail with ordered child target executions.
        """
        return parse_response(
            ExecutionGroupDetail,
            await self.async_call_generated(
                "get_execution_group",
                parameters={"group_id": group_id},
                authenticated=True,
                typed=True,
            ),
        )

    async def async_retry_execution_group(self, group_id: str) -> ExecutionGroupDetail:
        """Retry failed, interrupted, skipped, or cancelled targets in an execution group in-place.

        :param group_id: Execution group identifier.
        :returns: Updated execution group detail with retried targets reset to pending.
        """
        return parse_response(
            ExecutionGroupDetail,
            await self.async_call_generated(
                "retry_execution_group",
                parameters={"group_id": group_id},
                authenticated=True,
                typed=True,
            ),
        )

    async def async_control_execution_group(
        self,
        group_id: str,
        action: Literal["pause", "resume", "cancel"],
    ) -> ExecutionGroupDetail:
        """Pause, resume, or cancel an active or paused execution group.

        :param group_id: Execution group identifier.
        :param action: Group control action (``pause``, ``resume``, or ``cancel``).
        :returns: Updated execution group detail.
        """
        return parse_response(
            ExecutionGroupDetail,
            await self.async_call_generated(
                "control_execution_group",
                parameters={"group_id": group_id},
                body=ControlExecutionGroupPayload(action=action),
                authenticated=True,
                typed=True,
            ),
        )

    async def async_list_scheduler_targets(
        self, resource_type: str
    ) -> ListTargetOptionsResponse:
        """Enumerate selectable resource options for a registered target adapter.

        :param resource_type: Built-in or plugin-namespaced resource adapter key.
        :returns: Available target options for the resource type.
        """
        return parse_response(
            ListTargetOptionsResponse,
            await self.async_call_generated(
                "list_scheduler_targets",
                parameters={"resource_type": resource_type},
                authenticated=True,
                typed=True,
            ),
        )
