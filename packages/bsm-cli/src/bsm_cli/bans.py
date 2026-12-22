import click
import questionary

from bsm_api_client.models import BanAddRequest, BanPlayerPayload, BanRemoveRequest
from bsm_cli.allowlist import _print_batch_summary
from bsm_cli.completion import complete_server
from bsm_cli.output import fail, get_client


@click.group()
def bans():
    """Manages the server ban list."""
    pass


@bans.command("list")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server.",
    shell_complete=complete_server,
)
@click.pass_context
async def list_bans(ctx, server_name: str):
    """Lists all players on the server's ban list."""
    client = get_client(ctx)

    click.echo(f"Fetching ban list for server '{server_name}'...")
    response = await client.servers.async_get_server_bans(server_name)

    if response.get("status") == "success":
        bans_list = response.get("bans", [])
        if not bans_list:
            click.secho("The ban list is empty.", fg="green")
        else:
            click.secho(f"\n--- Ban List for '{server_name}' ---", bold=True)
            for entry in bans_list:
                click.echo(
                    f"- {click.style(entry.get('player_name', 'Unknown'), fg='cyan')} (XUID: {entry.get('xuid')}) - Reason: {entry.get('reason', 'N/A')}"
                )
    else:
        click.secho(
            f"Failed to fetch ban list: {response.get('message', 'Unknown Error')}",
            fg="red",
        )


@bans.command("add")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--player",
    "players",
    multiple=True,
    help="Player entry as 'name:xuid'. Use multiple times for batch bans. Omit for interactive mode.",
)
@click.option(
    "-r",
    "--reason",
    default=None,
    help="Optional ban reason applied to all specified players.",
)
@click.pass_context
async def add_ban(ctx, server_name: str, players: tuple[str, ...], reason: str | None):
    """Adds one or more players to the server ban list."""
    client = get_client(ctx)

    try:
        if not players:
            await interactive_ban_workflow(client, server_name)
            return

        entries: list[BanPlayerPayload] = []
        for raw in players:
            if ":" not in raw:
                raise click.BadParameter(
                    f"Invalid player entry '{raw}'. Expected 'name:xuid'."
                )
            name, xuid = [part.strip() for part in raw.split(":", 1)]
            if not name or not xuid:
                raise click.BadParameter(
                    f"Invalid player entry '{raw}'. Both name and xuid are required."
                )
            entries.append(BanPlayerPayload(xuid=xuid, name=name, reason=reason))

        payload = BanAddRequest(players=entries)
        response = await client.servers.async_add_server_ban(server_name, payload)
        _print_batch_summary(
            response,
            applied_label="Banned XUIDs",
            skipped_label="Skipped (unchanged)",
        )
    except Exception as e:
        fail(e)


@bans.command("remove")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the server.",
    shell_complete=complete_server,
)
@click.option(
    "-x",
    "--xuid",
    "xuids",
    multiple=True,
    help="XUID of the player to unban. Use multiple times for batch removal. Omit for interactive mode.",
)
@click.pass_context
async def remove_ban(ctx, server_name: str, xuids: tuple[str, ...]):
    """Removes one or more players from the server ban list."""
    client = get_client(ctx)

    try:
        if xuids:
            payload = BanRemoveRequest(players=list(xuids))
            rem_response = await client.servers.async_remove_server_ban(
                server_name, payload
            )
            _print_batch_summary(
                rem_response,
                applied_label="Unbanned XUIDs",
                skipped_label="Not found on ban list",
            )
            return

        response = await client.servers.async_get_server_bans(server_name)
        if response.get("status") != "success":
            click.secho(
                f"Failed to fetch ban list: {response.get('message', 'Unknown Error')}",
                fg="red",
            )
            return

        bans_list = response.get("bans", [])
        if not bans_list:
            click.secho("The ban list is currently empty.", fg="yellow")
            return

        choices = [
            questionary.Choice(
                title=f"{entry.get('player_name', 'Unknown')} ({entry.get('xuid')})",
                value=entry.get("xuid"),
            )
            for entry in bans_list
        ]

        selected_xuids = await questionary.checkbox(
            "Select player(s) to remove from the ban list:", choices=choices
        ).ask_async()

        if not selected_xuids:
            return

        confirm = await questionary.confirm(
            f"Are you sure you want to remove {len(selected_xuids)} player(s) from the ban list?"
        ).ask_async()
        if not confirm:
            click.secho("Operation cancelled.", fg="yellow")
            return

        payload = BanRemoveRequest(players=list(selected_xuids))
        click.echo(
            f"Removing {len(selected_xuids)} player(s) from the ban list for '{server_name}'..."
        )
        rem_response = await client.servers.async_remove_server_ban(
            server_name, payload
        )
        _print_batch_summary(
            rem_response,
            applied_label="Unbanned XUIDs",
            skipped_label="Not found on ban list",
        )
    except Exception as e:
        fail(e)


async def interactive_ban_workflow(client, server_name: str):
    """Guides the user through an interactive session to view and add players to the ban list."""
    response = await client.servers.async_get_server_bans(server_name)
    existing_bans = response.get("bans", [])

    click.secho("\n--- Interactive Ban List Configuration ---", bold=True)
    if existing_bans:
        click.echo("Current players in ban list:")
        for b in existing_bans:
            click.echo(
                f"  - {b.get('player_name')} (XUID: {b.get('xuid')}) - Reason: {b.get('reason', 'N/A')}"
            )
    else:
        click.secho("Ban list is currently empty.", fg="yellow")

    entries: list[BanPlayerPayload] = []
    click.echo("\nEnter players to ban. Leave Gamertag empty to finish.")
    while True:
        player_name = await questionary.text("Player gamertag:").ask_async()
        if not player_name or not player_name.strip():
            break

        xuid = await questionary.text("Player XUID:").ask_async()
        if not xuid or not xuid.strip():
            click.secho("XUID is required to ban a player.", fg="red")
            continue

        reason = await questionary.text("Reason (optional):").ask_async()
        if reason is None:
            return

        cleaned_xuid = xuid.strip()
        if any(b.get("xuid") == cleaned_xuid for b in existing_bans) or any(
            e.xuid == cleaned_xuid for e in entries
        ):
            click.secho(
                f"Player with XUID '{cleaned_xuid}' is already in the list. Skipping.",
                fg="yellow",
            )
            continue

        entries.append(
            BanPlayerPayload(
                name=player_name.strip(),
                xuid=cleaned_xuid,
                reason=reason.strip() if reason.strip() else None,
            )
        )

    if entries:
        payload = BanAddRequest(players=entries)
        res = await client.servers.async_add_server_ban(server_name, payload)
        _print_batch_summary(
            res,
            applied_label="Banned XUIDs",
            skipped_label="Skipped (unchanged)",
        )
    else:
        click.secho("No players were banned.", fg="cyan")
