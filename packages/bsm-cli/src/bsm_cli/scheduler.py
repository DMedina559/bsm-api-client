"""Manage persistent multi-target application schedules and execution groups."""

import json
from pathlib import Path

import click

from bsm_api_client.models import ScheduledTask

from .output import get_client
from .presentation import table


def _format_targets(targets) -> str:
    if not targets:
        return "Global"
    parts = []
    for key, value in targets.items():
        if isinstance(value, list):
            if len(value) <= 3:
                parts.append(f"{key}: {', '.join(str(v) for v in value)}")
            else:
                head = ", ".join(str(v) for v in value[:2])
                parts.append(f"{key}: {head} (+{len(value) - 2})")
        else:
            parts.append(f"{key}: {value}")
    return "; ".join(parts) if parts else "Global"


def _format_group_progress(group) -> str:
    total = group.total_targets or 0
    completed = group.completed_targets or 0
    failed = group.failed_targets or 0
    skipped = group.skipped_targets or 0
    summary = f"{group.status} ({completed}/{total})"
    extras = []
    if failed:
        extras.append(f"{failed} failed")
    if skipped:
        extras.append(f"{skipped} skipped")
    return f"{summary} [{', '.join(extras)}]" if extras else summary


@click.group()
def scheduler():
    """Manage scheduled multi-target tasks, execution groups, and target adapters."""


@scheduler.command("list")
@click.option("--server-name", help="Filter schedules targeting a specific server.")
@click.pass_context
async def list_schedules(ctx, server_name):
    """Show schedules, targets, execution mode, availability, and latest group status."""
    result = await get_client(ctx).scheduler.async_list_schedules(server_name)
    if not ctx.obj.get("json_output"):
        rows = []
        for s in result.schedules or []:
            mode = (
                s.configuration.execution.mode
                if s.configuration.execution is not None
                else "parallel"
            )
            recent = s.recent_groups or []
            last_result = (
                _format_group_progress(recent[0]) if recent else (s.last_status or "-")
            )
            rows.append(
                [
                    s.schedule_id,
                    _format_targets(s.configuration.targets),
                    s.configuration.task,
                    mode,
                    f"{s.configuration.time} {s.configuration.timezone}",
                    s.available,
                    s.next_run_at,
                    last_result,
                ]
            )
        table(
            "Schedules",
            [
                "Name",
                "Targets",
                "Task",
                "Mode",
                "Local time",
                "Available",
                "Next run",
                "Last result",
            ],
            rows,
        )
    return result


@scheduler.command("tasks")
@click.pass_context
async def list_tasks(ctx):
    """Show registered scheduled task types, target resources, and execution modes."""
    result = await get_client(ctx).scheduler.async_list_schedules()
    if not ctx.obj.get("json_output"):
        definitions = result.task_definitions or {}
        names = sorted(set(result.task_types or []) | set(definitions))
        rows = []
        for name in names:
            meta = definitions.get(name) or {}
            resources = meta.get("target_resources") or {}
            target_desc = (
                ", ".join(f"{k}:{v}" for k, v in resources.items())
                if resources
                else "Global (none)"
            )
            modes = ", ".join(meta.get("execution_modes") or ["parallel"])
            rows.append(
                [
                    name,
                    meta.get("owner", "application"),
                    target_desc,
                    modes,
                    meta.get("timeout_seconds"),
                    meta.get("description", ""),
                ]
            )
        table(
            "Scheduled Tasks",
            ["Task", "Owner", "Targets", "Modes", "Timeout (s)", "Description"],
            rows,
        )
    return result


@scheduler.command("save")
@click.argument("schedule_id")
@click.argument(
    "configuration",
    required=False,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--task", help="Task name (e.g. backup:create, server:restart, player:scan)."
)
@click.option(
    "--server",
    "servers",
    multiple=True,
    help="Target server name (repeatable for multi-server schedules).",
)
@click.option(
    "--targets-json",
    help='JSON object of task targets (e.g. \'{"servers": ["s1", "s2"]}\') or "null" for global tasks.',
)
@click.option(
    "--mode",
    type=click.Choice(["parallel", "sequential", "staggered"]),
    help="Multi-target execution strategy.",
)
@click.option(
    "--delay",
    "delay_seconds",
    type=click.IntRange(0, 86400),
    help="Delay in seconds between targets (sequential pause or staggered launch interval).",
)
@click.option(
    "--max-concurrency",
    type=click.IntRange(1, 32),
    help="Optional per-schedule concurrency limit.",
)
@click.option(
    "--continue-on-failure/--fail-fast",
    default=None,
    help="Continue running remaining targets after a failure or skip pending targets.",
)
@click.option(
    "--overlap-policy",
    type=click.Choice(["skip", "queue", "allow"]),
    help="Behavior when a new occurrence fires while a prior group is active.",
)
@click.option("--time", "run_time", help="24-hour local run time (HH:MM).")
@click.option(
    "--timezone", help="IANA timezone name (defaults to application timezone)."
)
@click.option(
    "--enabled/--disabled",
    default=None,
    help="Enable or pause the schedule.",
)
@click.option(
    "--catch-up/--no-catch-up",
    default=None,
    help="Run the latest missed occurrence after downtime.",
)
@click.option(
    "--options-json",
    help="JSON object of task options.",
)
@click.pass_context
async def save_schedule(  # noqa: C901
    ctx,
    schedule_id,
    configuration,
    task,
    servers,
    targets_json,
    mode,
    delay_seconds,
    max_concurrency,
    continue_on_failure,
    overlap_policy,
    run_time,
    timezone,
    enabled,
    catch_up,
    options_json,
):
    """Create or replace SCHEDULE_ID using a JSON file or CLI options."""
    try:
        payload = (
            json.loads(configuration.read_text(encoding="utf-8"))
            if configuration is not None
            else {}
        )
        if not isinstance(payload, dict):
            raise ValueError("Schedule configuration must be a JSON object.")
        if task is not None:
            payload["task"] = task
        if targets_json is not None:
            parsed_targets = json.loads(targets_json)
            if parsed_targets is not None and not isinstance(parsed_targets, dict):
                raise ValueError("--targets-json must be a JSON object or null.")
            payload["targets"] = parsed_targets
        if servers:
            existing_targets = payload.get("targets")
            merged_targets = (
                dict(existing_targets) if isinstance(existing_targets, dict) else {}
            )
            merged_targets["servers"] = list(servers)
            payload["targets"] = merged_targets

        execution = (
            dict(payload["execution"])
            if isinstance(payload.get("execution"), dict)
            else {}
        )
        if mode is not None:
            execution["mode"] = mode
        if delay_seconds is not None:
            execution["delay_seconds"] = delay_seconds
        if max_concurrency is not None:
            execution["max_concurrency"] = max_concurrency
        if continue_on_failure is not None:
            execution["continue_on_failure"] = continue_on_failure
        if overlap_policy is not None:
            execution["overlap_policy"] = overlap_policy
        if execution:
            payload["execution"] = execution

        if run_time is not None:
            payload["time"] = run_time
        if timezone is not None:
            payload["timezone"] = timezone
        if enabled is not None:
            payload["enabled"] = enabled
        if catch_up is not None:
            payload["catch_up"] = catch_up
        if options_json is not None:
            parsed_options = json.loads(options_json)
            if not isinstance(parsed_options, dict):
                raise ValueError("--options-json must be a JSON object.")
            payload["options"] = parsed_options
        config = ScheduledTask.model_validate_json(json.dumps(payload))
    except (ValueError, OSError) as error:
        raise click.ClickException(str(error)) from error
    result = await get_client(ctx).scheduler.async_save_schedule(schedule_id, config)
    if not ctx.obj.get("json_output"):
        click.echo(result.message)
    return result


@scheduler.command("remove")
@click.argument("schedule_id")
@click.pass_context
async def remove_schedule(ctx, schedule_id):
    """Remove a schedule without deleting backup archives."""
    result = await get_client(ctx).scheduler.async_delete_schedule(schedule_id)
    if not ctx.obj.get("json_output"):
        click.echo(result.message)
    return result


@scheduler.command("control")
@click.argument("schedule_id")
@click.argument("action", type=click.Choice(["run-now", "pause", "resume", "retry"]))
@click.option("--revision", help="Revision from the most recent schedule listing.")
@click.option(
    "--yes", is_flag=True, help="Confirm immediate execution without prompting."
)
@click.pass_context
async def control_schedule(ctx, schedule_id, action, revision, yes):
    """Run, retry, pause or resume a persistent schedule."""
    if action in ("run-now", "retry") and not yes:
        click.confirm(f"{action} for {schedule_id}?", abort=True)
    result = await get_client(ctx).scheduler.async_control_schedule(
        schedule_id, action.replace("-", "_"), revision=revision
    )
    if not ctx.obj.get("json_output"):
        click.echo(result.message)
    return result


@scheduler.command("groups")
@click.argument("schedule_id")
@click.option("--limit", default=20, type=click.IntRange(1, 100))
@click.option("--offset", default=0, type=click.IntRange(0, 100000))
@click.pass_context
async def list_groups(ctx, schedule_id, limit, offset):
    """List execution groups and aggregate target status counts for a schedule."""
    result = await get_client(ctx).scheduler.async_list_schedule_groups(
        schedule_id, limit=limit, offset=offset
    )
    if not ctx.obj.get("json_output"):
        table(
            f"Execution Groups ({schedule_id})",
            [
                "Group ID",
                "Trigger",
                "Mode",
                "Status",
                "Progress",
                "Failed",
                "Skipped",
                "Created",
                "Finished",
            ],
            [
                [
                    g.group_id,
                    g.trigger_type,
                    g.execution_mode,
                    g.status,
                    f"{g.completed_targets or 0}/{g.total_targets or 0}",
                    g.failed_targets or 0,
                    g.skipped_targets or 0,
                    g.created_at,
                    g.finished_at or "-",
                ]
                for g in (result.groups or [])
            ],
        )
    return result


@scheduler.command("group")
@click.argument("group_id")
@click.pass_context
async def show_group(ctx, group_id):
    """Inspect per-target execution status, retries, and errors for GROUP_ID."""
    result = await get_client(ctx).scheduler.async_get_execution_group(group_id)
    if not ctx.obj.get("json_output"):
        click.echo(
            f"Group {result.group_id} ({result.schedule_id}) — "
            f"{_format_group_progress(result)} [mode={result.execution_mode}]"
        )
        table(
            "Target Executions",
            [
                "#",
                "Target",
                "Status",
                "Attempts",
                "Retries",
                "Not before",
                "Finished",
                "Error",
            ],
            [
                [
                    t.sequence_index,
                    t.target_key,
                    t.status,
                    t.attempts,
                    t.retry_count,
                    t.not_before or "-",
                    t.finished_at or "-",
                    t.error or "",
                ]
                for t in (result.targets or [])
            ],
        )
    return result


@scheduler.command("retry-group")
@click.argument("group_id")
@click.option("--yes", is_flag=True, help="Confirm retry without prompting.")
@click.pass_context
async def retry_group(ctx, group_id, yes):
    """Retry failed, interrupted, skipped, or cancelled targets in GROUP_ID in-place."""
    if not yes:
        click.confirm(
            f"Retry failed targets in execution group {group_id}?", abort=True
        )
    result = await get_client(ctx).scheduler.async_retry_execution_group(group_id)
    if not ctx.obj.get("json_output"):
        click.echo(
            f"Group {result.group_id} re-queued: {_format_group_progress(result)}"
        )
    return result


@scheduler.command("control-group")
@click.argument("group_id")
@click.argument("action", type=click.Choice(["pause", "resume", "cancel"]))
@click.option("--yes", is_flag=True, help="Confirm cancel without prompting.")
@click.pass_context
async def control_group(ctx, group_id, action, yes):
    """Pause, resume, or cancel an active or paused execution group."""
    if action == "cancel" and not yes:
        click.confirm(f"Cancel execution group {group_id}?", abort=True)
    result = await get_client(ctx).scheduler.async_control_execution_group(
        group_id, action
    )
    if not ctx.obj.get("json_output"):
        click.echo(
            f"Group {result.group_id} {action}: {_format_group_progress(result)}"
        )
    return result


@scheduler.command("targets")
@click.argument("resource_type")
@click.pass_context
async def list_targets(ctx, resource_type):
    """Enumerate available target IDs for RESOURCE_TYPE (e.g. servers, players)."""
    result = await get_client(ctx).scheduler.async_list_scheduler_targets(resource_type)
    if not ctx.obj.get("json_output"):
        table(
            f"Target Options ({result.label or result.resource_type})",
            ["ID", "Label", "Description"],
            [[o.id, o.label, o.description or ""] for o in (result.options or [])],
        )
    return result
