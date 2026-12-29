"""Manager overview, health, metrics, and background operations."""

import click

from bsm_cli.output import get_client
from bsm_cli.presentation import screen_header, table


def memory(mb, unit="auto"):
    if mb is None:
        return "Unavailable"
    if unit == "auto":
        unit = "TB" if mb >= 1024**2 else "GB" if mb >= 1024 else "MB"
    divisor = {"MB": 1, "GB": 1024, "TB": 1024**2}[unit]
    return f"{mb / divisor:.2f} {unit}"


def outcome(value, prefix=""):
    """Render nested task outcomes without exposing an unstyled JSON blob."""
    if isinstance(value, dict):
        for key, item in value.items():
            outcome(item, f"{prefix} / {key}" if prefix else key)
    elif isinstance(value, list):
        for index, item in enumerate(value, 1):
            outcome(item, f"{prefix} {index}")
    elif value is not None:
        click.echo(f"{prefix.replace('_', ' ').capitalize()}: {value}")


@click.group()
def manager():
    """Overview, health checks, monitoring, and background tasks."""


async def overview(client, unit):
    health = await client.application.async_get_application_health()
    metrics = (await client.application.async_get_application_metrics()).latest
    fleet = await client.servers.async_get_servers()
    click.secho("Bedrock Server Manager", bold=True)
    click.echo(
        f"Connection: Connected | Health: {health.health} | Lifecycle: {health.lifecycle}"
    )
    table(
        "Resources",
        ("Scope", "CPU", "Memory", "Background operations"),
        [
            (
                "Application",
                f"{metrics.app_cpu_percent}%",
                memory(metrics.app_ram_mb, unit),
                metrics.background_task_count,
            ),
            (
                "System",
                f"{metrics.sys_cpu_percent}%",
                f"{memory(metrics.sys_ram_mb, unit)} / {memory(metrics.sys_ram_total_mb, unit)}",
                "—",
            ),
        ],
    )
    table(
        "Servers",
        ("Server", "Status", "Bedrock version", "Players"),
        [
            (
                server.name,
                server.status,
                server.version,
                (
                    "Unavailable"
                    if server.players_available is False
                    else server.player_count
                ),
            )
            for server in fleet.servers or []
        ],
    )


@manager.command("overview")
@click.option("--unit", type=click.Choice(["auto", "MB", "GB", "TB"]), default=None)
@click.pass_context
async def show_overview(ctx, unit):
    """Show fleet status and separate application and system statistics."""
    from bsm_cli.appearance import preferred_unit

    await overview(get_client(ctx), preferred_unit(ctx, unit))


@manager.command("health")
@click.pass_context
async def health(ctx):
    """Show component health checks and their current details."""
    response = await get_client(ctx).application.async_get_application_health()
    click.echo(f"{response.health} ({response.lifecycle})")
    for name, check in response.checks.items():
        outcome(check.model_dump(exclude_none=True), name)


@manager.command("monitor")
@click.option(
    "--interval", type=click.FloatRange(min=0.1), default=3.0, show_default=True
)
@click.option("--unit", type=click.Choice(["auto", "MB", "GB", "TB"]), default=None)
@click.option("--once", is_flag=True, help="Print a single metrics snapshot.")
@click.pass_context
async def monitor(ctx, interval, unit, once):
    """Monitor application and system metrics, including sample history."""
    if ctx.obj.get("json_output") and not once:
        raise click.UsageError("Use --once with --json.")
    from bsm_cli.appearance import preferred_unit

    unit = preferred_unit(ctx, unit)
    from bsm_api_client.models import MetricsSample
    from bsm_cli.live import watch_resource

    client = get_client(ctx)

    def update(current, data):
        sample = MetricsSample.model_validate(data)
        limit = current.history_limit
        history = [*current.history, sample]
        history = history[-limit:]
        return current.model_copy(
            update={
                "latest": sample,
                "history": history,
                "epoch": sample.epoch,
                "revision": sample.revision,
            }
        )

    if once:
        response = await client.application.async_get_application_metrics()
        render_metrics(response, unit)
        return
    async for response, live in watch_resource(
        client,
        client.application.async_get_application_metrics,
        ("application-metrics",),
        interval=interval,
        transform=update,
    ):
        screen_header("Monitor")
        click.echo(
            f"WebSocket: {'Live' if live else 'Offline'} | Connection: Connected"
        )
        render_metrics(response, unit)


def render_metrics(response, unit):  # noqa: C901
    from bsm_cli.appearance import comfortable

    values = response.latest.model_dump(exclude_none=True)
    groups = {"Application": {}, "System": {}}
    for key, value in values.items():
        if key in ("servers", "epoch", "revision", "timestamp"):
            continue
        group = "System" if key.startswith(("sys_", "disk_", "net_")) else "Application"
        label = key.removeprefix("app_").removeprefix("sys_").replace("_", " ")
        if key.endswith("_mb"):
            value = memory(value, unit)
            label = label.removesuffix(" mb")
        elif key.endswith("_percent"):
            value = f"{value:.1f}%"
            label = label.removesuffix(" percent")
            if key == "sys_ram_percent":
                label = "ram usage"
        elif key.endswith("_kib_s"):
            value = f"{value:.2f} KiB/s"
            label = label.removesuffix(" kib s")
        elif key.endswith("_seconds"):
            value = f"{value:.0f}s"
            label = label.removesuffix(" seconds")
        groups[group][label] = value
    for name, rows in groups.items():
        table(
            name,
            ("Metric", "Value"),
            [(label.capitalize(), value) for label, value in rows.items()],
        )
        if comfortable():
            click.echo()
    if response.latest.servers:
        table(
            "Running servers",
            ("Server", "CPU", "Memory"),
            [
                (
                    server.server_name,
                    f"{server.cpu_percent}%",
                    memory(server.memory_mb, unit),
                )
                for server in response.latest.servers
            ],
        )
    for label, key in (
        ("App CPU", "app_cpu_percent"),
        ("System CPU", "sys_cpu_percent"),
    ):
        samples = [getattr(sample, key) for sample in response.history]
        samples = [sample for sample in samples if sample is not None]
        if samples:
            bars = "▁▂▃▄▅▆▇█"
            click.echo(
                f"{label}: "
                + "".join(
                    bars[min(7, max(0, int(value / 100 * 7)))]
                    for value in samples[-60:]
                )
            )


@manager.group("tasks")
def tasks():
    """List retained tasks and inspect their outcomes."""


@tasks.command("list")
@click.pass_context
async def list_tasks(ctx):
    operations = await get_client(ctx).tasks.async_list_tasks()
    table(
        "Operations",
        ("ID", "Status", "Message"),
        [(task.id, task.status, task.message) for task in operations],
    )


@tasks.command("show")
@click.argument("task_id")
@click.pass_context
async def show_task(ctx, task_id):
    task = await get_client(ctx).tasks.async_get_task_status(task_id)
    click.echo(f"{task.id}: {task.status} — {task.message}")
    outcome(task.result)
    if task.error:
        outcome(task.error.model_dump(exclude_none=True), "Error")


@manager.command("settings")
@click.option(
    "--set",
    "updates",
    multiple=True,
    metavar="KEY=VALUE",
    help="Set a global setting (VALUE parsed as JSON when valid, otherwise string).",
)
@click.pass_context
async def settings(ctx, updates):
    """View or update global application settings."""
    import json

    from bsm_api_client.models import SettingItemPayload

    client = get_client(ctx)
    if updates:
        results = []
        for item in updates:
            if "=" not in item:
                raise click.BadParameter(f"Expected KEY=VALUE, got '{item}'.")
            key, raw_value = item.split("=", 1)
            try:
                value = json.loads(raw_value)
            except json.JSONDecodeError:
                value = raw_value
            res = await client.application.async_set_setting(
                SettingItemPayload(key=key.strip(), value=value)
            )
            results.append(res)
            if not ctx.obj.get("json_output"):
                click.echo(f"Saved {key.strip()}")
        if ctx.obj.get("json_output"):
            return results[-1] if len(results) == 1 else results
        return
    response = await client.application.async_get_all_settings()
    if ctx.obj.get("json_output"):
        return response
    click.echo(json.dumps(response.settings or {}, indent=2, sort_keys=True))


@manager.command("audit")
@click.option(
    "--limit",
    type=click.IntRange(1, 500),
    default=100,
    show_default=True,
    help="Maximum audit records per page.",
)
@click.option(
    "--offset",
    type=click.IntRange(min=0),
    default=0,
    show_default=True,
    help="Skip this many newest records.",
)
@click.pass_context
async def audit(ctx, limit, offset):
    """Show audit records with time, actor, action, and structured details."""
    records = await get_client(ctx).async_call_generated(
        "list_audit_logs",
        parameters={"limit": limit, "offset": offset},
        authenticated=True,
    )
    if ctx.obj.get("json_output"):
        return records
    for record in records:
        click.echo(
            f"{record['timestamp']} | User {record['user_id']} | {record['action']}"
        )
        if record.get("details"):
            outcome(record["details"])
    if len(records) == limit:
        click.echo(
            f"More records may be available: bsm-cli audit --limit {limit} --offset {offset + limit}",
            err=True,
        )


@manager.command("logs")
@click.option(
    "--topic",
    default="app_logs",
    show_default=True,
    help="Log topic, such as server_log:example.",
)
@click.option(
    "--before",
    type=click.IntRange(min=0),
    help="Byte cursor from the previous page's start.",
)
@click.option(
    "--file-id", help="Log file identity from the previous page, to detect rotation."
)
@click.pass_context
async def logs(ctx, topic, before, file_id):
    """Read a log-history page; use the cursor to request older content."""
    parameters = {"topic": topic}
    if before is not None:
        parameters["before"] = before
    if file_id is not None:
        parameters["file_id"] = file_id
    page = await get_client(ctx).async_call_generated(
        "get_log_history", parameters=parameters, authenticated=True
    )
    click.echo(page["data"], nl=False)
    if page["has_more"]:
        click.echo(
            f"\nOlder logs: --before {page['start']} --file-id {page['file_id']}"
        )


@manager.command("shutdown")
@click.option("--yes", is_flag=True, help="Confirm shutdown without prompting.")
@click.pass_context
async def shutdown(ctx, yes):
    """Request graceful manager shutdown, including its server cleanup."""
    if not yes:
        click.confirm("Shut down the manager and run server cleanup?", abort=True)
    result = await get_client(ctx).application.async_shutdown_web_runtime()
    if not ctx.obj.get("json_output"):
        click.echo(
            f"Shutdown accepted for instance {result.instance_id}; cleanup is still in progress."
        )
    return result
