import json

import click

from bsm_api_client.models import (
    AddPlayersPayload,
    AddPlayerWarningPayload,
    ApplyPlayerGroupPayload,
    BanAddRequest,
    BanPlayerPayload,
    BanRemoveRequest,
    CreatePlayerGroupPayload,
    KickPlayersPayload,
    LinkPlayerUserPayload,
    MessagePlayersPayload,
    PlayerPayload,
    PlayerServerAccessUpdate,
    RemovePlayersPayload,
    SetPlayerGroupMembersPayload,
    TransferPlayersPayload,
    UpdatePlayerAccessPayload,
    UpdatePlayerModerationPayload,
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


@player.command("warn")
@click.argument("player_id", type=int)
@click.argument("reason")
@click.option("--server", "server_name", default=None, help="Optional server scope.")
@click.pass_context
async def warn_player(ctx, player_id: int, reason: str, server_name: str | None):
    """Issues an administrative warning/strike against a known player."""
    client = get_client(ctx)
    try:
        response = await client.players.async_add_player_warning(
            player_id, AddPlayerWarningPayload(reason=reason, server_name=server_name)
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message or f"Recorded warning for player ID {player_id}.",
            fg="green",
        )
    except Exception as e:
        fail(e)


@player.command("moderation-status")
@click.argument("player_id", type=int)
@click.argument("event_id", type=int)
@click.option(
    "--status",
    "new_status",
    required=True,
    type=click.Choice(["active", "disputed", "voided"]),
    help="New moderation status (active, disputed, or voided).",
)
@click.option(
    "--note",
    "resolution_note",
    default=None,
    help="Optional resolution note explaining why the status changed.",
)
@click.pass_context
async def update_player_moderation_status(
    ctx,
    player_id: int,
    event_id: int,
    new_status: str,
    resolution_note: str | None,
):
    """Updates the status (active, disputed, voided) of a player moderation event."""
    client = get_client(ctx)
    try:
        response = await client.players.async_update_player_moderation_event(
            player_id,
            event_id,
            UpdatePlayerModerationPayload(
                status=new_status,
                resolution_note=resolution_note,
            ),
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message
            or f"Updated moderation event #{event_id} to '{new_status}'.",
            fg="green",
        )
    except Exception as e:
        fail(e)


@player.command("moderation")
@click.argument("player_id", type=int)
@click.option(
    "--action",
    type=click.Choice(["ban", "unban", "kick", "warn", "dispute", "void", "restore"]),
    default=None,
    help="Filter events by moderation action type.",
)
@click.option("--limit", type=int, default=50, show_default=True)
@click.pass_context
async def show_player_moderation(ctx, player_id: int, action: str | None, limit: int):
    """Displays recorded moderation history for a known player."""
    client = get_client(ctx)
    try:
        response = await client.players.async_get_player_moderation(
            player_id, action=action, limit=limit
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        if not response.events:
            click.secho("No moderation events found.", fg="yellow")
            return
        for ev in response.events:
            scope = ev.server_name or "Global"
            actor = ev.actor_username or "-"
            click.echo(
                f"[{ev.created_at}] {ev.action.upper()} ({scope}) by {actor}: "
                f"{ev.reason or '-'}"
            )
    except Exception as e:
        fail(e)


@player.group("global-ban")
def global_ban():
    """Manages global (all-server) player bans."""
    pass


@global_ban.command("list")
@click.option(
    "--active-only",
    is_flag=True,
    help="Only show non-expired global bans.",
)
@click.pass_context
async def list_global_bans(ctx, active_only: bool):
    """Lists all global player bans."""
    client = get_client(ctx)
    try:
        response = await client.players.async_get_global_bans(
            include_expired=not active_only
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        if not response.bans:
            click.secho("No global bans found.", fg="yellow")
            return
        for b in response.bans:
            exp = b.expires_at or "Permanent"
            click.echo(
                f"{b.player_name} ({b.xuid}) | Reason: {b.reason or '-'} | Expires: {exp}"
            )
    except Exception as e:
        fail(e)


@global_ban.command("add")
@click.argument("entries", nargs=-1, required=True)
@click.option("--reason", default=None, help="Optional ban reason.")
@click.option(
    "--duration-seconds",
    type=int,
    default=None,
    help="Optional temporary ban duration in seconds (auto-schedules unban).",
)
@click.pass_context
async def add_global_ban(
    ctx, entries: tuple[str, ...], reason: str | None, duration_seconds: int | None
):
    """Adds one or more players (Gamertag:XUID) to the global ban list."""
    client = get_client(ctx)
    try:
        parsed = [_parse_player_entry(raw) for raw in entries]
        payload = BanAddRequest(
            players=[
                BanPlayerPayload(
                    name=p.name,
                    xuid=p.xuid or "",
                    reason=reason,
                    duration_seconds=duration_seconds,
                )
                for p in parsed
            ]
        )
        response = await client.players.async_add_global_ban(payload)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        _print_batch_summary(
            response,
            applied_label="Globally banned XUIDs",
            skipped_label="Skipped (unchanged)",
        )
    except Exception as e:
        fail(e)


@global_ban.command("remove")
@click.argument("xuids", nargs=-1, required=True)
@click.option("--reason", default=None, help="Optional unban reason.")
@click.pass_context
async def remove_global_ban(ctx, xuids: tuple[str, ...], reason: str | None):
    """Removes one or more XUIDs from the global ban list."""
    client = get_client(ctx)
    try:
        response = await client.players.async_remove_global_ban(
            BanRemoveRequest(players=list(xuids), reason=reason)
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        _print_batch_summary(
            response,
            applied_label="Unbanned XUIDs",
            skipped_label="Skipped (not found)",
        )
    except Exception as e:
        fail(e)


@player.command("kick")
@click.argument("server_name")
@click.argument("players", nargs=-1, required=True)
@click.option("--reason", default=None, help="Optional kick reason.")
@click.pass_context
async def kick_server_players(
    ctx, server_name: str, players: tuple[str, ...], reason: str | None
):
    """Kicks one or more online players from a running server."""
    client = get_client(ctx)
    try:
        response = await client.players.async_kick_server_players(
            server_name, KickPlayersPayload(players=list(players), reason=reason)
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(response.message or "Kick command executed.", fg="green")
    except Exception as e:
        fail(e)


@player.command("message")
@click.argument("server_name")
@click.argument("players", nargs=-1, required=True)
@click.option("--message", "text", required=True, help="Message text to send.")
@click.option(
    "--mode",
    type=click.Choice(["tell", "title", "actionbar"]),
    default="tell",
    show_default=True,
)
@click.pass_context
async def message_server_players(
    ctx, server_name: str, players: tuple[str, ...], text: str, mode: str
):
    """Sends a whisper, title, or actionbar message to online players."""
    client = get_client(ctx)
    try:
        response = await client.players.async_message_server_players(
            server_name,
            MessagePlayersPayload(players=list(players), message=text, mode=mode),
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(response.message or "Message sent.", fg="green")
    except Exception as e:
        fail(e)


@player.command("transfer")
@click.argument("server_name")
@click.argument("players", nargs=-1, required=True)
@click.option("--target-server", default=None, help="Target BSM server name.")
@click.option("--host", default=None, help="Target hostname or IP.")
@click.option("--port", type=int, default=None, help="Target port (1-65535).")
@click.pass_context
async def transfer_server_players(
    ctx,
    server_name: str,
    players: tuple[str, ...],
    target_server: str | None,
    host: str | None,
    port: int | None,
):
    """Transfers one or more online players to another server or host:port."""
    client = get_client(ctx)
    try:
        response = await client.players.async_transfer_server_players(
            server_name,
            TransferPlayersPayload(
                players=list(players),
                target_server=target_server,
                host=host,
                port=port,
            ),
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(response.message or "Transfer initiated.", fg="green")
    except Exception as e:
        fail(e)


@player.group("group")
def player_group():
    """Manages player groups and bulk-apply operations."""
    pass


@player_group.command("list")
@click.pass_context
async def list_player_groups(ctx):
    """Lists all managed player groups."""
    client = get_client(ctx)
    try:
        response = await client.players.async_list_player_groups()
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        if not response.groups:
            click.secho("No player groups found.", fg="yellow")
            return
        for g in response.groups:
            vis = " [public]" if getattr(g, "is_public", False) else ""
            click.echo(
                f"#{g.id} {g.name}{vis} ({g.member_count} member(s))"
                + (f" - {g.description}" if g.description else "")
            )
    except Exception as e:
        fail(e)


@player_group.command("create")
@click.argument("name")
@click.option("--color", default=None, help="Hex color (e.g. #3b82f6).")
@click.option("--description", default=None, help="Optional group description.")
@click.option(
    "--public/--private",
    "is_public",
    default=False,
    show_default=True,
    help="Whether this group badge is visible on player self-service profiles.",
)
@click.option(
    "--member",
    "player_ids",
    type=int,
    multiple=True,
    help="Initial member player ID (repeatable).",
)
@click.pass_context
async def create_player_group(
    ctx,
    name: str,
    color: str | None,
    description: str | None,
    is_public: bool,
    player_ids: tuple[int, ...],
):
    """Creates a managed player group."""
    client = get_client(ctx)
    try:
        response = await client.players.async_create_player_group(
            CreatePlayerGroupPayload(
                name=name,
                color=color,
                description=description,
                is_public=is_public,
                player_ids=list(player_ids),
            )
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message or f"Created group #{response.group.id} '{name}'.",
            fg="green",
        )
    except Exception as e:
        fail(e)


@player_group.command("delete")
@click.argument("group_id", type=int)
@click.pass_context
async def delete_player_group(ctx, group_id: int):
    """Deletes a managed player group by ID."""
    client = get_client(ctx)
    try:
        response = await client.players.async_delete_player_group(group_id)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(response.message or f"Deleted group #{group_id}.", fg="green")
    except Exception as e:
        fail(e)


@player_group.command("members")
@click.argument("group_id", type=int)
@click.option("--add", "add_ids", type=int, multiple=True, help="Player IDs to add.")
@click.option(
    "--remove", "remove_ids", type=int, multiple=True, help="Player IDs to remove."
)
@click.pass_context
async def update_group_members(
    ctx, group_id: int, add_ids: tuple[int, ...], remove_ids: tuple[int, ...]
):
    """Adds or removes player IDs on a player group."""
    if not add_ids and not remove_ids:
        raise click.UsageError("Provide at least one --add or --remove player ID.")
    client = get_client(ctx)
    try:
        response = await client.players.async_set_player_group_members(
            group_id,
            SetPlayerGroupMembersPayload(
                add_player_ids=list(add_ids) or None,
                remove_player_ids=list(remove_ids) or None,
            ),
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(response.message or "Updated group members.", fg="green")
    except Exception as e:
        fail(e)


@player_group.command("apply")
@click.argument("group_id", type=int)
@click.option(
    "--action",
    type=click.Choice(
        [
            "allowlist_add",
            "allowlist_remove",
            "permissions_set",
            "permissions_remove",
            "ban_add",
            "ban_remove",
        ]
    ),
    required=True,
)
@click.option("--server", "servers", multiple=True, required=True)
@click.option(
    "--permission",
    type=click.Choice(["visitor", "member", "operator"]),
    default=None,
)
@click.option("--ignores-player-limit", is_flag=True, default=False)
@click.option("--reason", default=None)
@click.option("--duration-seconds", type=int, default=None)
@click.pass_context
async def apply_player_group(
    ctx,
    group_id: int,
    action: str,
    servers: tuple[str, ...],
    permission: str | None,
    ignores_player_limit: bool,
    reason: str | None,
    duration_seconds: int | None,
):
    """Bulk-applies a player group to one or more servers."""
    client = get_client(ctx)
    try:
        response = await client.players.async_apply_player_group(
            group_id,
            ApplyPlayerGroupPayload(
                servers=list(servers),
                action=action,
                ignores_player_limit=ignores_player_limit,
                permission=permission,
                reason=reason,
                duration_seconds=duration_seconds,
            ),
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        for item in response.results:
            click.echo(
                f"{item.server_name}: {item.status} "
                f"(applied={len(item.applied)}, skipped={len(item.skipped)})"
                + (f" - {item.error}" if item.error else "")
            )
    except Exception as e:
        fail(e)


@player.group("access")
def player_access():
    """Inspects and updates a player's cross-server access matrix."""
    pass


@player_access.command("show")
@click.argument("player_id", type=int)
@click.pass_context
async def show_player_access(ctx, player_id: int):
    """Displays a player's allowlist, permission, and ban status across all servers."""
    client = get_client(ctx)
    try:
        response = await client.players.async_get_player_access(player_id)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        if response.global_ban:
            click.secho(
                f"GLOBALLY BANNED: {response.global_ban.reason or 'No reason'}",
                fg="red",
            )
        for srv in response.servers:
            click.echo(
                f"{srv.server_name}: allowlist={'yes' if srv.allowlisted else 'no'} | "
                f"perm={srv.permission_level or '-'} | "
                f"banned={'yes' if srv.banned else 'no'}"
            )
    except Exception as e:
        fail(e)


@player_access.command("set")
@click.argument("player_id", type=int)
@click.option("--server", "server_name", required=True)
@click.option("--allowlist/--no-allowlist", default=None)
@click.option("--ignores-player-limit", is_flag=True, default=None)
@click.option(
    "--permission",
    type=click.Choice(["visitor", "member", "operator", "none"]),
    default=None,
)
@click.option("--ban/--unban", "banned", default=None)
@click.option("--reason", default=None)
@click.pass_context
async def set_player_access(
    ctx,
    player_id: int,
    server_name: str,
    allowlist: bool | None,
    ignores_player_limit: bool | None,
    permission: str | None,
    banned: bool | None,
    reason: str | None,
):
    """Updates a player's access settings on a target server."""
    client = get_client(ctx)
    try:
        response = await client.players.async_update_player_access(
            player_id,
            UpdatePlayerAccessPayload(
                servers=[
                    PlayerServerAccessUpdate(
                        server_name=server_name,
                        allowlisted=allowlist,
                        ignores_player_limit=ignores_player_limit,
                        permission_level=permission,
                        banned=banned,
                        ban_reason=reason,
                    )
                ]
            ),
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(response.message or "Updated player access.", fg="green")
    except Exception as e:
        fail(e)


@player.command("leaderboard")
@click.option(
    "--metric",
    type=click.Choice(["playtime", "sessions"]),
    default="playtime",
    show_default=True,
    help="Ranking metric.",
)
@click.option("--server", "server_name", default=None, help="Filter by server name.")
@click.option(
    "--days",
    "window_days",
    type=int,
    default=None,
    help="Time window in days (omit for all-time).",
)
@click.option("--limit", type=int, default=25, show_default=True)
@click.pass_context
async def player_leaderboard(
    ctx, metric: str, server_name: str | None, window_days: int | None, limit: int
):
    """Displays top players ranked by playtime or session count."""
    client = get_client(ctx)
    try:
        response = await client.players.async_get_player_leaderboard(
            metric=metric,
            server_name=server_name,
            window_days=window_days,
            limit=limit,
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        if not response.entries:
            click.secho("No leaderboard data found.", fg="yellow")
            return
        for entry in response.entries:
            hours = entry.total_playtime_seconds / 3600.0
            click.echo(
                f"#{entry.rank:>2}  {entry.name:<20}  {hours:>6.1f}h  "
                f"({entry.total_sessions} sessions)"
            )
    except Exception as e:
        fail(e)


@player.command("activity")
@click.option("--server", "server_name", default=None, help="Filter by server name.")
@click.option("--inactive-days", type=int, default=30, show_default=True)
@click.option("--inactive-limit", type=int, default=50, show_default=True)
@click.pass_context
async def player_activity(
    ctx, server_name: str | None, inactive_days: int, inactive_limit: int
):
    """Displays active player counts, peak concurrency, and inactive players."""
    client = get_client(ctx)
    try:
        response = await client.players.async_get_player_activity(
            server_name=server_name,
            inactive_days=inactive_days,
            inactive_limit=inactive_limit,
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        hours = response.total_playtime_seconds / 3600.0
        click.secho(
            f"Activity Summary ({response.server_name or 'All Servers'}):",
            fg="cyan",
            bold=True,
        )
        click.echo(f"  Known Players:       {response.total_known_players}")
        click.echo(
            f"  Active (7d / 30d):   {response.active_7d} / {response.active_30d}"
        )
        click.echo(
            f"  Lifetime Playtime:   {hours:.1f}h ({response.total_sessions} sessions)"
        )
        click.echo(
            f"  Peak Concurrent 30d: {response.peak_concurrent_30d}"
            + (
                f" ({response.peak_concurrent_at})"
                if response.peak_concurrent_at
                else ""
            )
        )
        if response.inactive_players:
            click.secho(
                f"\nInactive > {response.inactive_days}d ({len(response.inactive_players)}):",
                fg="yellow",
            )
            for p in response.inactive_players:
                click.echo(
                    f"  - {p.name} ({p.days_inactive}d inactive, last on {p.last_server or 'unknown'})"
                )
    except Exception as e:
        fail(e)


@player.command("merge")
@click.argument("source_player_id", type=int)
@click.argument("target_player_id", type=int)
@click.pass_context
async def merge_players_cmd(ctx, source_player_id: int, target_player_id: int):
    """Merges a duplicate source player record into a target player record."""
    client = get_client(ctx)
    try:
        response = await client.players.async_merge_players(
            source_player_id, target_player_id
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message
            or f"Merged player #{source_player_id} into #{target_player_id}.",
            fg="green",
        )
    except Exception as e:
        fail(e)


def _format_server_access_flags(srv) -> str:
    flags = [
        label
        for cond, label in (
            (srv.allowlisted, "allowlisted"),
            (bool(srv.permission_level), str(srv.permission_level or "")),
            (srv.banned, "BANNED"),
        )
        if cond
    ]
    return ", ".join(flags) or "default"


@player.command("me")
@click.pass_context
async def my_player_profile_cmd(ctx):
    """Displays the authenticated user's linked Bedrock player profile(s) and stats."""
    client = get_client(ctx)
    try:
        response = await client.players.async_get_my_player_profile()
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        if not response.players:
            click.secho("No Bedrock players are linked to your account.", fg="yellow")
            return
        for prof in response.players:
            hours = prof.total_playtime_seconds / 3600.0
            status_str = (
                f"ONLINE ({', '.join(prof.player.online_servers)})"
                if prof.player.is_online
                else "offline"
            )
            click.secho(
                f"{prof.player.name} [{status_str}]",
                fg="green" if prof.player.is_online else "cyan",
                bold=True,
            )
            click.echo(
                f"  Playtime: {hours:.1f}h ({prof.total_sessions} sessions)  "
                f"Active warnings: {prof.player.active_warnings}"
            )
            for srv in prof.server_access:
                click.echo(
                    f"    - {srv.server_name}: {_format_server_access_flags(srv)}"
                )
    except Exception as e:
        fail(e)


@player.command("moderation-prune")
@click.option(
    "--days",
    "older_than_days",
    type=int,
    default=0,
    show_default=True,
    help="Prune moderation events older than N days (0 = ignore age).",
)
@click.option(
    "--voided-only",
    is_flag=True,
    default=False,
    help="Only prune permanently voided moderation events.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Preview how many events would be pruned without deleting.",
)
@click.pass_context
async def prune_moderation_cmd(
    ctx, older_than_days: int, voided_only: bool, dry_run: bool
):
    """Previews or prunes old/voided player moderation log entries."""
    client = get_client(ctx)
    try:
        response = await client.players.async_prune_player_moderation_events(
            older_than_days=older_than_days,
            voided_only=voided_only,
            dry_run=dry_run,
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message
            or f"{'Would prune' if dry_run else 'Pruned'} {response.pruned_count} event(s).",
            fg="yellow" if dry_run else "green",
        )
    except Exception as e:
        fail(e)
