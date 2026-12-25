from typing import Literal

import click
import questionary

from bsm_api_client.exceptions import NotFoundError
from bsm_api_client.models import (
    PermissionsRemovePayload,
    PermissionsSetPayload,
    PlayerPermissionPayload,
)
from bsm_cli.allowlist import _print_batch_summary
from bsm_cli.completion import complete_server
from bsm_cli.output import emit, fail, get_client


@click.group()
def permissions():
    """Manages player permission levels on a server."""
    pass


@permissions.command("set")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="The name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--player",
    "player_names",
    multiple=True,
    help="The gamertag of the player. Use multiple times for batch updates. Skips interactive mode.",
)
@click.option(
    "-l",
    "--level",
    type=click.Choice(["visitor", "member", "operator"], case_sensitive=False),
    help="The permission level to grant. Skips interactive mode.",
)
@click.pass_context
async def set_perm(
    ctx,
    server_name: str,
    player_names: tuple[str, ...],
    level: Literal["visitor", "member", "operator"] | None,
):
    """Sets permission levels for one or more players on a specific server."""
    client = get_client(ctx)

    try:
        if not player_names or not level:
            click.secho(
                f"Player or level not specified; starting interactive editor for '{server_name}'...",
                fg="yellow",
            )
            await interactive_permissions_workflow(client, server_name)
            return

        click.echo("Looking up player(s) in global database...")
        all_players_resp = await client.players.async_get_players()
        known_by_name = {
            p.get("name", "").lower(): p
            for p in (all_players_resp.players or [])
            if p.get("name") and p.get("xuid")
        }

        entries: list[PlayerPermissionPayload] = []
        for player_name in player_names:
            player_data = known_by_name.get(player_name.lower())
            if not player_data or not player_data.get("xuid"):
                raise NotFoundError(
                    f"Player '{player_name}' not found in the global player database."
                )
            entries.append(
                PlayerPermissionPayload(
                    name=player_data["name"],
                    xuid=player_data["xuid"],
                    permission=level.lower(),  # type: ignore[arg-type]
                )
            )

        click.echo(
            f"Setting permission to '{level.lower()}' for {len(entries)} player(s) on '{server_name}'..."
        )
        payload = PermissionsSetPayload(players=entries)
        response = await client.servers.async_set_server_permissions(
            server_name, payload
        )
        _print_batch_summary(
            response,
            applied_label="Updated XUIDs",
            skipped_label="Skipped (unchanged)",
        )
    except Exception as e:
        fail(e)


@permissions.command("remove")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="The name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--player",
    "players",
    multiple=True,
    required=True,
    help="Player gamertag or XUID to remove from permissions. Use multiple times for batch removal.",
)
@click.pass_context
async def remove_perm(
    ctx,
    server_name: str,
    players: tuple[str, ...],
):
    """Removes one or more players from a server's permissions file."""
    client = get_client(ctx)

    try:
        xuids: list[str] = []
        unresolved: list[str] = []
        for entry in players:
            cleaned = entry.strip()
            if cleaned.isdigit():
                xuids.append(cleaned)
            else:
                unresolved.append(cleaned)

        if unresolved:
            all_players_resp = await client.players.async_get_players()
            known_by_name = {
                p.get("name", "").lower(): p.get("xuid")
                for p in (all_players_resp.players or [])
                if p.get("name") and p.get("xuid")
            }
            for player_name in unresolved:
                xuid = known_by_name.get(player_name.lower())
                if not xuid:
                    raise NotFoundError(
                        f"Player '{player_name}' not found in the global player database."
                    )
                xuids.append(xuid)

        payload = PermissionsRemovePayload(players=xuids)
        response = await client.servers.async_remove_server_permissions(
            server_name, payload
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        _print_batch_summary(
            response,
            applied_label="Removed XUIDs",
            skipped_label="Skipped (not found)",
        )
    except Exception as e:
        fail(e)


@permissions.command("list")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="The name of the server.",
    shell_complete=complete_server,
)
@click.pass_context
async def list_perms(ctx, server_name: str):
    """Lists all configured player permissions for a specific server."""
    client = get_client(ctx)

    response = await client.servers.async_get_server_permissions_data(server_name)

    if response.status == "success":
        permissions_list = response.permissions
        if not permissions_list:
            click.secho(
                f"The permissions file for server '{server_name}' is empty.",
                fg="yellow",
            )
            return

        click.secho(f"\nPermissions for '{server_name}':", bold=True)
        for p in permissions_list:
            level = p.get("permission_level", "unknown").lower()
            level_color = {"operator": "red", "member": "green", "visitor": "blue"}.get(
                level, "white"
            )
            level_styled = click.style(level.capitalize(), fg=level_color, bold=True)

            name = p.get("name", "Unknown Player")
            xuid = p.get("xuid", "N/A")
            click.echo(f"  - {name:<20} (XUID: {xuid:<18}) {level_styled}")
    else:
        click.secho(f"Failed to list permissions: {response.message}", fg="red")


async def interactive_permissions_workflow(client, server_name: str):
    """Guides the user through an interactive workflow to set player permission levels."""
    click.secho("\n--- Interactive Permission Configuration ---", bold=True)

    while True:
        player_response = await client.players.async_get_players()
        all_players = player_response.players or []

        if not all_players:
            click.secho(
                "No players found in the global player database (players.json).",
                fg="yellow",
            )
            return

        player_map = {f"{p['name']} (XUID: {p['xuid']})": p for p in all_players}
        choices = sorted(list(player_map.keys())) + ["Cancel"]

        player_choice_str = await questionary.select(
            "Select a player to configure permissions for:", choices=choices
        ).ask_async()

        if not player_choice_str or player_choice_str == "Cancel":
            click.secho("Exiting interactive permissions editor.", fg="blue")
            break

        selected_player = player_map[player_choice_str]
        permission = await questionary.select(
            f"Select permission level for {selected_player['name']}:",
            choices=["member", "operator", "visitor", "Cancel"],
            default="member",
        ).ask_async()

        if not permission or permission == "Cancel":
            click.secho("Operation cancelled.", fg="blue")
            continue

        payload = PermissionsSetPayload(
            players=[
                PlayerPermissionPayload(
                    name=selected_player["name"],
                    xuid=selected_player["xuid"],
                    permission=permission,
                )
            ]
        )
        perm_response = await client.servers.async_set_server_permissions(
            server_name, payload
        )
        _print_batch_summary(
            perm_response,
            applied_label="Updated XUIDs",
            skipped_label="Skipped (unchanged)",
        )

        if (
            await questionary.confirm(
                "Configure another player?", default=True
            ).ask_async()
            is False
        ):
            break
