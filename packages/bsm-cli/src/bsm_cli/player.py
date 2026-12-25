import click

from bsm_api_client.models import (
    AddPlayersPayload,
    PlayerPayload,
    RemovePlayersPayload,
    UpdatePlayerPayload,
)
from bsm_cli.allowlist import _print_batch_summary
from bsm_cli.output import emit, fail, get_client


def _parse_player_entry(raw: str) -> PlayerPayload:
    """Parse a ``Gamertag:XUID`` CLI argument into a :class:`PlayerPayload`."""
    name, sep, xuid = raw.rpartition(":")
    name = name.strip()
    xuid = xuid.strip()
    if not sep or not name or not xuid:
        raise click.BadParameter(
            f"Invalid player entry '{raw}'. Expected 'Gamertag:XUID' format."
        )
    return PlayerPayload(name=name, xuid=xuid)


@click.group()
def player():
    """Manages the central player database."""
    pass


@player.command("scan")
@click.pass_context
async def scan_for_players(ctx):
    """Scans all server logs to discover player gamertags and XUIDs."""
    client = get_client(ctx)

    try:
        click.echo("Scanning all server logs for player data...")
        response = await client.players.async_scan_players()
        if response.status == "success":
            click.secho("Player database updated successfully.", fg="green")
        else:
            click.secho(f"Failed to scan for players: {response.message}", fg="red")
    except Exception as e:
        fail(e)


@player.command("add")
@click.option(
    "-p",
    "--player",
    "players",
    multiple=True,
    required=True,
    help="Player to add in 'Gamertag:XUID' format. Use multiple times for multiple players.",
)
@click.pass_context
async def add_players(ctx, players):
    """Manually adds or updates player entries in the central player database."""
    client = get_client(ctx)

    try:
        entries = [_parse_player_entry(raw) for raw in players]
        if not ctx.obj.get("json_output"):
            click.echo(f"Adding/updating {len(entries)} player(s) in the database...")
        payload = AddPlayersPayload(players=entries)
        response = await client.players.async_add_players(payload)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        _print_batch_summary(
            response,
            applied_label="Added/updated XUIDs",
            skipped_label="Skipped (unchanged)",
        )
    except Exception as e:
        fail(e)


@player.command("update")
@click.argument("current_xuid")
@click.option("--name", required=True, help="Updated player gamertag.")
@click.option("--xuid", "new_xuid", required=True, help="Updated player XUID.")
@click.pass_context
async def update_player(ctx, current_xuid: str, name: str, new_xuid: str):
    """Updates an existing player's gamertag or XUID in the global database."""
    client = get_client(ctx)

    try:
        payload = UpdatePlayerPayload(name=name, xuid=new_xuid)
        response = await client.players.async_update_player(current_xuid, payload)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message
            or f"Updated player '{response.player.name}' ({response.player.xuid}).",
            fg="green",
        )
    except Exception as e:
        fail(e)


@player.command("remove")
@click.option(
    "-x",
    "--xuid",
    "xuids",
    multiple=True,
    required=True,
    help="XUID of the player to remove. Use multiple times for batch removal.",
)
@click.pass_context
async def remove_players(ctx, xuids):
    """Removes one or more players from the global player database by XUID."""
    client = get_client(ctx)

    try:
        payload = RemovePlayersPayload(players=list(xuids))
        response = await client.players.async_remove_players(payload)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        _print_batch_summary(
            response,
            applied_label="Removed XUIDs",
            skipped_label="Skipped (not found)",
        )
    except Exception as e:
        fail(e)
