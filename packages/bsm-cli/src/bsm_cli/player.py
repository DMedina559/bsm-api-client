import json

import click

from bsm_api_client.models import (
    AddPlayersPayload,
    LinkPlayerUserPayload,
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
    return PlayerPayload(name=name, xuid=xuid, alias=None, notes=None)


def _format_presence(entry) -> str:
    """Format online/last-seen presence for table display."""
    if getattr(entry, "is_online", False):
        servers = getattr(entry, "online_servers", None) or []
        return f"Online ({', '.join(servers)})" if servers else "Online"
    last_seen = getattr(entry, "last_seen_at", None)
    last_server = getattr(entry, "last_server", None)
    if last_seen:
        return f"Last seen {last_seen}" + (f" ({last_server})" if last_server else "")
    return "Offline"


@click.group()
def player():
    """Manages the central player database."""
    pass


@player.command("list")
@click.pass_context
async def list_players(ctx):
    """Lists all known players with aliases, presence, and linked users."""
    client = get_client(ctx)

    try:
        response = await client.players.async_get_players()
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        players = response.players or []
        if not players:
            click.secho("No known players found.", fg="yellow")
            return
        headings = ("ID", "Name", "Alias", "XUID", "Presence", "Linked User")
        rows = [
            (
                str(p.id),
                p.name,
                p.alias or "-",
                p.xuid,
                _format_presence(p),
                p.linked_username or (str(p.user_id) if p.user_id is not None else "-"),
            )
            for p in players
        ]
        widths = [
            max(len(row[i]) for row in [headings, *rows]) for i in range(len(headings))
        ]
        click.echo(
            " | ".join(value.ljust(width) for value, width in zip(headings, widths))
        )
        click.echo("-+-".join("-" * width for width in widths))
        for row in rows:
            click.echo(
                " | ".join(value.ljust(width) for value, width in zip(row, widths))
            )
    except Exception as e:
        fail(e)


@player.command("show")
@click.argument("player_id", type=int)
@click.option(
    "--history",
    is_flag=True,
    help="Include session count, playtime, and recent activity summary.",
)
@click.pass_context
async def show_player(ctx, player_id: int, history: bool):
    """Displays full metadata, presence, notes, and custom data for a player."""
    client = get_client(ctx)

    try:
        response = await client.players.async_get_player(player_id)
        history_res = (
            await client.players.async_get_player_history(player_id)
            if history
            else None
        )
        if ctx.obj.get("json_output"):
            if history_res is not None:
                return emit(
                    ctx,
                    {
                        "player": response.player.model_dump(mode="json"),
                        "history": history_res.model_dump(mode="json"),
                    },
                )
            return emit(ctx, response)

        p = response.player
        click.echo(f"ID:          {p.id}")
        click.echo(f"Name:        {p.name}")
        click.echo(f"Alias:       {p.alias or '-'}")
        click.echo(f"XUID:        {p.xuid}")
        click.echo(f"Presence:    {_format_presence(p)}")
        linked = p.linked_username or (
            f"User #{p.user_id}" if p.user_id is not None else "-"
        )
        click.echo(f"Linked User: {linked}")
        if p.first_seen_at:
            click.echo(f"First Seen:  {p.first_seen_at}")
        if p.notes:
            click.echo(f"Notes:       {p.notes}")
        if p.custom:
            click.echo(f"Custom Data: {json.dumps(p.custom, sort_keys=True)}")
        if history_res is not None:
            click.echo(
                f"History:     {history_res.total_sessions} session(s), "
                f"{history_res.total_playtime_seconds}s total playtime"
            )
    except Exception as e:
        fail(e)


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
@click.argument("player_id", type=int)
@click.option("--name", default=None, help="Updated player gamertag.")
@click.option("--xuid", "new_xuid", default=None, help="Updated player XUID.")
@click.option("--alias", default=None, help="Optional player display alias.")
@click.option("--notes", default=None, help="Optional player notes.")
@click.option(
    "--user-id",
    type=int,
    default=None,
    help="Link this player to a BSM user account by numeric user ID.",
)
@click.option(
    "--unlink-user",
    is_flag=True,
    help="Unlink any BSM user account from this player.",
)
@click.pass_context
async def update_player(
    ctx,
    player_id: int,
    name: str | None,
    new_xuid: str | None,
    alias: str | None,
    notes: str | None,
    user_id: int | None,
    unlink_user: bool,
):
    """Updates an existing player's metadata or linked user in the global database."""
    if user_id is not None and unlink_user:
        raise click.UsageError("Choose either --user-id or --unlink-user, not both.")
    has_metadata = any(v is not None for v in (name, new_xuid, alias, notes))
    has_link = user_id is not None or unlink_user
    if not has_metadata and not has_link:
        raise click.UsageError(
            "Provide at least one update option (--name, --xuid, --alias, --notes, --user-id, or --unlink-user)."
        )

    client = get_client(ctx)

    try:
        response = None
        if has_metadata:
            resolved_name = name
            if resolved_name is None:
                existing = await client.players.async_get_player(player_id)
                resolved_name = existing.player.name
            payload = UpdatePlayerPayload(
                name=resolved_name, xuid=new_xuid, alias=alias, notes=notes
            )
            response = await client.players.async_update_player(player_id, payload)
        if has_link:
            link_payload = LinkPlayerUserPayload(
                user_id=None if unlink_user else user_id
            )
            response = await client.players.async_link_player_user(
                player_id, link_payload
            )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            (response.message if response else None)
            or f"Updated player ID {player_id}.",
            fg="green",
        )
    except Exception as e:
        fail(e)


@player.command("remove")
@click.option(
    "--id",
    "player_ids",
    type=int,
    multiple=True,
    required=True,
    help="Numeric ID of the player to remove. Use multiple times for batch removal.",
)
@click.pass_context
async def remove_players(ctx, player_ids):
    """Removes one or more players from the global player database by ID."""
    client = get_client(ctx)

    try:
        payload = RemovePlayersPayload(player_ids=list(player_ids))
        response = await client.players.async_remove_players(payload)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        _print_batch_summary(
            response,
            applied_label="Removed player IDs",
            skipped_label="Skipped (not found)",
        )
    except Exception as e:
        fail(e)
