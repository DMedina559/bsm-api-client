import os

import click
import questionary

from bsm_api_client.models import CommandPayload, InstallServerPayload
from bsm_cli.allowlist import interactive_allowlist_workflow
from bsm_cli.completion import complete_server
from bsm_cli.decorators import monitor_task, pass_async_context
from bsm_cli.output import emit, fail, get_client
from bsm_cli.permissions import interactive_permissions_workflow
from bsm_cli.presentation import screen_header
from bsm_cli.properties import interactive_properties_workflow


def _print_server_table(servers):
    """Prints a formatted table of server information to the console."""
    header = f"  {'SERVER NAME':<25} {'STATUS':<15} {'VERSION'}"
    click.secho(header, bold=True)
    click.echo("-" * 65)

    if not servers:
        click.echo("  No servers found.")
    else:
        for server_data in servers:
            name = getattr(server_data, "name", "N/A")
            status = getattr(server_data, "status", "UNKNOWN").upper()
            version = getattr(server_data, "version", "UNKNOWN")

            color_map = {
                "RUNNING": "green",
                "STOPPED": "red",
                "STARTING": "yellow",
                "STOPPING": "yellow",
                "INSTALLING": "bright_cyan",
                "UPDATING": "bright_cyan",
                "INSTALLED": "bright_magenta",
                "UPDATED": "bright_magenta",
                "UNKNOWN": "bright_black",
            }
            status_color = color_map.get(status, "red")

            status_styled = click.style(f"{status:<15}", fg=status_color)
            name_styled = click.style(f"{name:<25}", fg="cyan")
            version_styled = click.style(str(version), fg="bright_white")

            click.echo(f"  {name_styled} {status_styled} {version_styled}")
    click.echo("-" * 65)


@click.group()
def server():
    """Manages servers."""
    pass


@server.command("list")
@click.option(
    "--loop", is_flag=True, help="Continuously refresh server statuses every 5 seconds."
)
@click.option(
    "--server-name",
    help="Display status for only a specific server.",
    shell_complete=complete_server,
)
@pass_async_context
async def list_servers(ctx, loop, server_name):  # noqa: C901
    """Lists all configured Bedrock servers and their current operational status."""
    client = get_client(ctx)
    if ctx.obj.get("json_output"):
        if loop:
            raise click.UsageError("Use server list without --loop for JSON output.")
        response = await client.servers.async_get_servers()
        if server_name:
            return {
                "servers": [
                    item.model_dump(mode="json")
                    for item in response.servers or []
                    if item.name == server_name
                ]
            }
        return response

    async def _display_status():
        response = await client.servers.async_get_servers()
        all_servers = response.servers or []

        if server_name:
            servers_to_show = [
                s for s in all_servers if getattr(s, "name", "") == server_name
            ]
        else:
            servers_to_show = all_servers

        _print_server_table(servers_to_show)

    try:
        if loop:
            from bsm_cli.live import watch_resource

            topics = (
                "event:after_server_statuses_updated",
                "event:after_server_start",
                "event:after_server_stop",
                "event:after_server_updated",
                "event:after_delete_server_data",
                "event:after_server_installed",
            )
            async for response, live in watch_resource(
                client, client.servers.async_get_servers, topics
            ):
                screen_header("Servers")
                click.secho(
                    f"Bedrock servers | {'Live' if live else 'Offline'} (Ctrl+C to exit)",
                    bold=True,
                )
                servers = response.servers or []
                _print_server_table(
                    [
                        item
                        for item in servers
                        if not server_name or item.name == server_name
                    ]
                )
        else:
            if not server_name:
                click.secho("--- Bedrock Servers Status ---", fg="magenta", bold=True)
            await _display_status()

    except (KeyboardInterrupt, click.Abort):
        click.secho("\nExiting status monitor.", fg="green")
    except Exception as e:
        fail(e)


@server.command("start")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to start.",
    shell_complete=complete_server,
)
@pass_async_context
async def start_server(ctx, server_name: str):
    """Starts a specific Bedrock server instance."""
    client = get_client(ctx)

    click.echo(f"Attempting to start server '{server_name}'...")
    try:
        response = await client.servers.async_start_server(server_name)
        if getattr(response, "task_id", None):
            await monitor_task(
                client,
                str(getattr(response, "task_id", "")),
                "Server started successfully",
                "Failed to start server",
            )
        elif response.status == "success":
            click.secho(f"Server '{server_name}' started successfully.", fg="green")
        else:
            click.secho(f"Failed to start server: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@server.command("stop")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to stop.",
    shell_complete=complete_server,
)
@pass_async_context
async def stop_server(ctx, server_name: str):
    """Sends a graceful stop command to a running Bedrock server."""
    client = get_client(ctx)

    click.echo(f"Attempting to stop server '{server_name}'...")
    try:
        response = await client.servers.async_stop_server(server_name)
        if getattr(response, "task_id", None):
            await monitor_task(
                client,
                str(getattr(response, "task_id", "")),
                "Server stopped successfully",
                "Failed to stop server",
            )
        elif response.status == "success":
            click.secho(f"Stop signal sent to server '{server_name}'.", fg="green")
        else:
            click.secho(f"Failed to stop server: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@server.command("restart")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to restart.",
    shell_complete=complete_server,
)
@pass_async_context
async def restart_server(ctx, server_name: str):
    """Gracefully restarts a specific Bedrock server."""
    client = get_client(ctx)

    click.echo(f"Attempting to restart server '{server_name}'...")
    try:
        response = await client.servers.async_restart_server(server_name)
        if getattr(response, "task_id", None):
            await monitor_task(
                client,
                str(getattr(response, "task_id", "")),
                "Server restarted successfully",
                "Failed to restart server",
            )
        elif response.status == "success":
            click.secho(f"Restart signal sent to server '{server_name}'.", fg="green")
        else:
            click.secho(f"Failed to restart server: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@server.command("install")
@click.pass_context
async def install(ctx):  # noqa: C901
    """Guides you through installing and configuring a new Bedrock server instance."""
    client = get_client(ctx)

    try:
        click.secho("--- New Bedrock Server Installation ---", bold=True)
        server_name = await questionary.text(
            "Enter a name for the new server:"
        ).ask_async()
        if not server_name:
            raise click.Abort()

        target_version = await questionary.text(
            "Enter server version (e.g., LATEST, PREVIEW, CUSTOM, 1.20.81.01):",
            default="LATEST",
        ).ask_async()
        if not target_version:
            raise click.Abort()

        server_zip_path = None
        if target_version.upper() == "CUSTOM":
            response = await client.application.async_get_custom_zips()
            items = response.items or []
            available_files = response.custom_zips or []

            upload_choice = "Upload a new custom ZIP..."
            file_map: dict[str, str] = {}
            choices: list[str] = []
            if items:
                for item in sorted(items, key=lambda entry: entry.filename):
                    version_label = item.detected_version or "unknown"
                    size_mb = item.size_bytes / (1024 * 1024)
                    label = f"{item.filename} (v{version_label}, {size_mb:.1f} MiB)"
                    file_map[label] = item.filename
                    choices.append(label)
            else:
                for entry in sorted(available_files):
                    basename = os.path.basename(entry)
                    file_map[basename] = entry
                    choices.append(basename)

            choices.extend([upload_choice, "Cancel"])
            selection = await questionary.select(
                "Select a custom server ZIP to install:", choices=choices
            ).ask_async()

            if not selection or selection == "Cancel":
                raise click.Abort()
            if selection == upload_choice:
                zip_file = await questionary.path(
                    "Enter the path to the custom Bedrock server ZIP:"
                ).ask_async()
                if not zip_file:
                    raise click.Abort()
                overwrite_zip = await questionary.confirm(
                    "Overwrite if a custom ZIP with the same filename already exists?",
                    default=False,
                ).ask_async()
                if overwrite_zip is None:
                    raise click.Abort()
                uploaded = await client.application.async_upload_custom_zip(
                    zip_file, overwrite=overwrite_zip
                )
                click.secho(
                    f"Uploaded '{uploaded.filename}' (detected version: {uploaded.detected_version}).",
                    fg="green",
                )
                server_zip_path = uploaded.filename
            else:
                server_zip_path = file_map[selection]

        overwrite = await questionary.confirm(
            "Overwrite existing server if it exists?", default=False
        ).ask_async()

        if overwrite is None:
            raise click.Abort()

        click.echo(f"\nInstalling server '{server_name}' version '{target_version}'...")

        payload = InstallServerPayload(
            server_name=server_name,
            server_version=target_version,
            overwrite=overwrite,
            server_zip_path=server_zip_path,
        )
        install_result = await client.servers.async_install_new_server(payload)

        if install_result.task_id:
            await monitor_task(
                client,
                install_result.task_id,
                "Server installation completed successfully",
                "Installation failed",
            )
        elif install_result.status == "success":
            click.secho("Server files installed successfully.", fg="green")
        else:
            click.secho(f"Failed to install server: {install_result.message}", fg="red")
            return

        await interactive_properties_workflow(client, server_name)
        if await questionary.confirm(
            "\nConfigure the allowlist now?", default=False
        ).ask_async():
            await interactive_allowlist_workflow(client, server_name)
        if await questionary.confirm(
            "\nConfigure player permissions now?", default=False
        ).ask_async():
            await interactive_permissions_workflow(client, server_name)

        click.secho(
            "\nInstallation and initial configuration complete!", fg="green", bold=True
        )

        if await questionary.confirm(
            f"Start server '{server_name}' now?", default=True
        ).ask_async():
            await ctx.invoke(start_server, server_name=server_name)

    except Exception as e:
        fail(e)


@server.command("update")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to update.",
    shell_complete=complete_server,
)
@pass_async_context
async def update(ctx, server_name: str):
    """Checks for and applies updates to an existing Bedrock server."""
    client = get_client(ctx)

    click.echo(f"Checking for updates for server '{server_name}'...")
    try:
        response = await client.servers.async_update_server(server_name)
        if getattr(response, "task_id", None):
            await monitor_task(
                client,
                str(getattr(response, "task_id", "")),
                "Server update completed successfully",
                "Failed to update server",
            )
        elif response.status == "success":
            click.secho("Update check complete.", fg="green")
        else:
            click.secho(f"Failed to update server: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@server.command("delete")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server to delete.",
    shell_complete=complete_server,
)
@click.option("-y", "--yes", is_flag=True, help="Bypass the confirmation prompt.")
@pass_async_context
async def delete_server(ctx, server_name: str, yes: bool):
    """Deletes all data for a server, including world, configs, and backups."""
    client = get_client(ctx)

    if not yes:
        click.secho(
            f"WARNING: This will permanently delete all data for server '{server_name}',\n"
            "including the installation, worlds, and all associated backups.",
            fg="red",
            bold=True,
        )
        click.confirm(
            f"\nAre you absolutely sure you want to delete '{server_name}'?", abort=True
        )

    click.echo(f"Proceeding with deletion of server '{server_name}'...")
    try:
        response = await client.servers.async_delete_server(server_name)
        if getattr(response, "task_id", None):
            await monitor_task(
                client,
                str(getattr(response, "task_id", "")),
                "Server deleted successfully",
                "Failed to delete server",
            )
        elif response.status == "success":
            click.secho(
                f"Server '{server_name}' and all its data have been deleted.",
                fg="green",
            )
        else:
            click.secho(f"Failed to delete server: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@server.command("send-command")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the target server.",
    shell_complete=complete_server,
)
@click.argument("command_parts", nargs=-1, required=True)
@click.pass_context
async def send_command(ctx, server_name: str, command_parts: str):
    """Sends a command to a running Bedrock server's console."""
    client = get_client(ctx)

    command_string = " ".join(command_parts)
    click.echo(f"Sending command to '{server_name}': {command_string}")
    try:
        payload = CommandPayload(command=command_string)
        response = await client.servers.async_send_server_command(server_name, payload)
        if response.status == "success":
            click.secho("Command sent successfully.", fg="green")
        else:
            click.secho(f"Failed to send command: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@server.group("custom-zips")
def custom_zips():
    """Manage custom Bedrock server install ZIP archives."""


@custom_zips.command("list")
@pass_async_context
async def list_custom_zips(ctx):
    """List available custom Bedrock server install ZIPs."""
    try:
        response = await get_client(ctx).application.async_get_custom_zips()
        return emit(ctx, response)
    except Exception as error:
        fail(error)


@custom_zips.command("upload")
@click.argument("file_path", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--overwrite",
    is_flag=True,
    default=False,
    help="Overwrite an existing custom ZIP with the same filename.",
)
@pass_async_context
async def upload_custom_zip(ctx, file_path: str, overwrite: bool):
    """Upload a custom Bedrock server install ZIP archive."""
    try:
        response = await get_client(ctx).application.async_upload_custom_zip(
            file_path, overwrite=overwrite
        )
        return emit(ctx, response)
    except Exception as error:
        fail(error)


@custom_zips.command("delete")
@click.argument("filename")
@click.option("-y", "--yes", is_flag=True, help="Bypass the confirmation prompt.")
@pass_async_context
async def delete_custom_zip(ctx, filename: str, yes: bool):
    """Delete a custom Bedrock server install ZIP archive."""
    try:
        if (
            not yes
            and not await questionary.confirm(
                f"Permanently delete custom install ZIP '{filename}'?",
                default=False,
            ).ask_async()
        ):
            raise click.Abort()
        response = await get_client(ctx).application.async_delete_custom_zip(filename)
        return emit(ctx, response)
    except Exception as error:
        fail(error)
