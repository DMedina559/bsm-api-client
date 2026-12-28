import click
import questionary

from bsm_api_client.models import (
    AllowlistAddPayload,
    AllowlistPlayerPayload,
    AllowlistRemovePayload,
)
from bsm_cli.completion import complete_server
from bsm_cli.output import fail, get_client


def _print_batch_summary(response, *, applied_label: str, skipped_label: str) -> None:
    status = getattr(response, "status", None)
    message = getattr(response, "message", "")
    applied = list(getattr(response, "applied", None) or [])
    skipped = list(getattr(response, "skipped", None) or [])
    failed = dict(getattr(response, "failed", None) or {})

    color = (
        "red"
        if status == "failed" or failed
        else (
            "yellow"
            if status == "partial"
            else "cyan" if status == "skipped" else "green"
        )
    )
    if message:
        click.secho(message, fg=color)
    if applied:
        click.secho(f"\n{applied_label} ({len(applied)}):", fg="green")
        for key in applied:
            click.echo(f"  - {key}")
    if skipped:
        click.secho(f"\n{skipped_label} ({len(skipped)}):", fg="yellow")
        for key in skipped:
            click.echo(f"  - {key}")
    if failed:
        click.secho(f"\nFailed ({len(failed)}):", fg="red")
        for key, err in failed.items():
            err_msg = getattr(err, "message", str(err))
            click.echo(f"  - {key}: {err_msg}")


@click.group()
def allowlist():
    """Manages a server's player allowlist."""
    pass


@allowlist.command("add")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="The name of the server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--player",
    "players",
    multiple=True,
    help="Gamertag of the player to add. Use multiple times for multiple players.",
)
@click.option(
    "--ignore-limit",
    is_flag=True,
    help="Allow player(s) to join even if the server is full.",
)
@click.pass_context
async def add(ctx, server_name: str, players: tuple[str, ...], ignore_limit: bool):
    """Adds one or more players to a server's allowlist."""
    client = get_client(ctx)

    try:
        if not players:
            click.secho(
                f"No player specified; starting interactive editor for '{server_name}'...",
                fg="yellow",
            )
            await interactive_allowlist_workflow(client, server_name)
            return

        payload = AllowlistAddPayload(
            players=[
                AllowlistPlayerPayload(
                    name=p, ignoresPlayerLimit=ignore_limit, xuid=None, alias=None
                )
                for p in players
            ]
        )
        response = await client.servers.async_add_server_allowlist(server_name, payload)
        _print_batch_summary(
            response,
            applied_label="Added players",
            skipped_label="Skipped (already allowlisted)",
        )
    except Exception as e:
        fail(e)


@allowlist.command("remove")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="The name of the server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--player",
    "players",
    multiple=True,
    required=True,
    help="Gamertag of the player to remove. Use multiple times for multiple players.",
)
@click.pass_context
async def remove(ctx, server_name: str, players: tuple[str, ...]):
    """Removes one or more players from a server's allowlist."""
    client = get_client(ctx)

    player_list = list(players)
    click.echo(
        f"Removing {len(player_list)} player(s) from '{server_name}' allowlist..."
    )

    try:
        payload = AllowlistRemovePayload(players=player_list)
        response = await client.servers.async_remove_server_allowlist_players(
            server_name, payload
        )
        _print_batch_summary(
            response,
            applied_label="Removed players",
            skipped_label="Not found in allowlist",
        )
    except Exception as e:
        fail(e)


@allowlist.command("list")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="The name of the server.",
    shell_complete=complete_server,
)
@click.pass_context
async def list_players(ctx, server_name: str):
    """Lists all players currently on a server's allowlist."""
    client = get_client(ctx)

    response = await client.servers.async_get_server_allowlist(server_name)

    if response.status == "success":
        players = response.players
        if not players:
            click.secho(
                f"The allowlist for server '{server_name}' is empty.", fg="yellow"
            )
            return

        click.secho(f"\nAllowlist for '{server_name}':", bold=True)
        for p in players:
            limit_str = (
                click.style(" (Ignores Player Limit)", fg="yellow")
                if p.get("ignoresPlayerLimit")
                else ""
            )
            click.echo(f"  - {p.get('name')}{limit_str}")
    else:
        click.secho(f"Failed to list allowlist: {response.message}", fg="red")


async def interactive_allowlist_workflow(client, server_name: str):  # noqa: C901
    """Guides the user through an interactive session to view and add players to the allowlist."""
    response = await client.servers.async_get_server_allowlist(server_name)
    existing_players = response.players or []

    click.secho("\n--- Interactive Allowlist Configuration ---", bold=True)
    if existing_players:
        click.echo("Current players in allowlist:")
        for p in existing_players:
            limit_str = (
                click.style(" (Ignores Limit)", fg="yellow")
                if p.get("ignoresPlayerLimit")
                else ""
            )
            click.echo(f"  - {p.get('name')}{limit_str}")
    else:
        click.secho("Allowlist is currently empty.", fg="yellow")

    new_players_to_add: list[AllowlistPlayerPayload] = []
    click.echo("\nEnter new players to add. Press Enter on an empty line to finish.")
    while True:
        player_name = await questionary.text("Player gamertag:").ask_async()
        if not player_name or not player_name.strip():
            break

        cleaned = player_name.strip()
        if any(p["name"].lower() == cleaned.lower() for p in existing_players) or any(
            p.name.lower() == cleaned.lower() for p in new_players_to_add
        ):
            click.secho(
                f"Player '{cleaned}' is already in the list. Skipping.", fg="yellow"
            )
            continue

        ignore_limit = await questionary.confirm(
            f"Should '{cleaned}' ignore the player limit?", default=False
        ).ask_async()
        if ignore_limit is None:
            return
        new_players_to_add.append(
            AllowlistPlayerPayload(
                name=cleaned, ignoresPlayerLimit=ignore_limit, xuid=None, alias=None
            )
        )

    if new_players_to_add:
        payload = AllowlistAddPayload(players=new_players_to_add)
        add_response = await client.servers.async_add_server_allowlist(
            server_name, payload
        )
        _print_batch_summary(
            add_response,
            applied_label="Added players",
            skipped_label="Skipped (already allowlisted)",
        )
    else:
        click.secho("No new players were added.", fg="cyan")
