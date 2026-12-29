import asyncio
import time

import click

from bsm_api_client.models import ServerSettingItemPayload
from bsm_cli.completion import complete_server
from bsm_cli.output import get_client
from bsm_cli.presentation import screen_header


@click.group()
def system():
    """Manages server OS-level resource monitoring and settings."""
    pass


@system.command("settings")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to configure.",
    shell_complete=complete_server,
)
@click.option(
    "--set",
    "updates",
    multiple=True,
    metavar="KEY=VALUE",
    help="Set a server setting (VALUE parsed as JSON when valid, otherwise string).",
)
@click.pass_context
async def server_settings(ctx, server_name: str, updates):
    """View or update Bedrock server settings."""
    import json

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
            res = await client.servers.async_set_server_setting(
                server_name,
                ServerSettingItemPayload(key=key.strip(), value=value),
            )
            results.append(res)
            if not ctx.obj.get("json_output"):
                click.echo(f"Saved {key.strip()}")
        if ctx.obj.get("json_output"):
            return results[-1] if len(results) == 1 else results
        return
    response = await client.servers.async_get_server_settings(server_name)
    if ctx.obj.get("json_output"):
        return response
    click.echo(json.dumps(response.settings or {}, indent=2, sort_keys=True))


@system.command("monitor")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to monitor.",
    shell_complete=complete_server,
)
@click.pass_context
async def monitor_usage(ctx, server_name: str):
    """Continuously monitors CPU and memory usage of a specific server process."""
    client = get_client(ctx)

    if ctx.obj.get("json_output"):
        return await client.servers.async_get_server_process_info(server_name)

    click.secho(
        f"Starting resource monitoring for server '{server_name}'. Press CTRL+C to exit.",
        fg="cyan",
    )
    await asyncio.sleep(1)

    try:
        while True:
            response = await client.servers.async_get_server_process_info(server_name)

            screen_header("Server monitor")
            click.secho(
                f"--- Monitoring Server: {server_name} ---", fg="magenta", bold=True
            )
            click.echo(
                f"(Last updated: {time.strftime('%H:%M:%S')}, Press CTRL+C to exit)\n"
            )

            if response.status == "error":
                click.secho(f"Error: {response.message}", fg="red")
            elif response.process_info is None:
                click.secho("Server process not found (is it running?).", fg="yellow")
            else:
                info = response.process_info
                pid_str = info.get("pid", "N/A")
                cpu_str = f"{info.get('cpu_percent', 0.0):.1f}%"
                from bsm_cli.appearance import preferred_unit
                from bsm_cli.manager import memory

                mem_str = memory(info.memory_mb, preferred_unit(ctx, None))
                uptime_str = info.get("uptime", "N/A")

                click.echo(f"  {'PID':<15}: {click.style(str(pid_str), fg='cyan')}")
                click.echo(f"  {'CPU Usage':<15}: {click.style(cpu_str, fg='green')}")
                click.echo(
                    f"  {'Memory Usage':<15}: {click.style(mem_str, fg='green')}"
                )
                click.echo(f"  {'Uptime':<15}: {click.style(uptime_str, fg='white')}")

            await asyncio.sleep(2)
    except (KeyboardInterrupt, click.Abort):
        click.secho("\nMonitoring stopped.", fg="green")
