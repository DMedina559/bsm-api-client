import os
from typing import Literal

import click
import questionary
from questionary import Separator

from bsm_api_client.models import (
    AddonActionItem,
    AddonBatchActionPayload,
    AddonInstallPayload,
    AddonReorderPayload,
    AddonSubpackPayload,
)
from bsm_cli.completion import complete_server
from bsm_cli.decorators import monitor_task, pass_async_context
from bsm_cli.output import fail, get_client
from bsm_cli.presentation import screen_header


@click.group()
def addon():
    """Manages server addons."""
    pass


@addon.command("install")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "-f",
    "--file",
    "addon_file_paths",
    multiple=True,
    help=(
        "Filename in the backend content/addons directory (repeatable for batch "
        "install); skips interactive menu."
    ),
)
@click.option(
    "--stop-start-server",
    is_flag=True,
    default=False,
    help="Stop the server before installing addons and restart it afterward.",
)
@pass_async_context
async def install_addon(
    ctx,
    server_name: str,
    addon_file_paths: tuple[str, ...],
    stop_start_server: bool,
):
    """Installs one or more behavior or resource pack addons to a specified server."""
    client = get_client(ctx)

    try:
        selected_paths = list(addon_file_paths)

        if not selected_paths:
            click.secho(
                f"Entering interactive addon installation for server: {server_name}",
                fg="yellow",
            )
            response = await client.content.async_get_content_addons()
            available_files = response.files

            if not available_files:
                click.secho(
                    "No addon files found in the content/addons directory. Nothing to install.",
                    fg="yellow",
                )
                return

            file_map = {os.path.basename(f): f for f in available_files}
            choices = sorted(list(file_map.keys()))
            selections = await questionary.checkbox(
                "Select one or more addons to install:", choices=choices
            ).ask_async()

            if not selections:
                raise click.Abort()
            selected_paths = [file_map[selection] for selection in selections]

        addon_filenames = [os.path.basename(p) for p in selected_paths]
        label = (
            f"addon '{addon_filenames[0]}'"
            if len(addon_filenames) == 1
            else f"{len(addon_filenames)} addons"
        )
        click.echo(f"Installing {label} to server '{server_name}'...")

        payload = AddonInstallPayload(
            files=addon_filenames,
            stop_start_server=stop_start_server,
            restart_only_on_success=True,
        )
        response = await client.content.async_install_server_addon(server_name, payload)
        if getattr(response, "task_id", None):
            await monitor_task(
                client,
                str(getattr(response, "task_id", "")),
                f"Installed {label} successfully",
                "Failed to install addon(s)",
            )
        elif response.status == "success":
            click.secho(f"Installed {label} successfully.", fg="green")
        else:
            click.secho(f"Failed to install addon(s): {response.message}", fg="red")

    except Exception as e:
        fail(e)


def _parse_pack_specs(pack_specs: tuple[str, ...]) -> list[AddonActionItem]:
    items: list[AddonActionItem] = []
    for spec in pack_specs:
        if ":" not in spec:
            raise click.BadParameter(
                f"Invalid pack spec '{spec}'. Expected '<behavior|resource>:<uuid>'."
            )
        raw_type, raw_uuid = spec.split(":", 1)
        pack_type = raw_type.strip().lower()
        pack_uuid = raw_uuid.strip()
        if pack_type not in ("behavior", "resource") or not pack_uuid:
            raise click.BadParameter(
                f"Invalid pack spec '{spec}'. Expected '<behavior|resource>:<uuid>'."
            )
        typed_pack: Literal["behavior", "resource"] = (
            "behavior" if pack_type == "behavior" else "resource"
        )
        items.append(AddonActionItem(pack_uuid=pack_uuid, pack_type=typed_pack))
    return items


@addon.command("enable")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--pack",
    "pack_specs",
    multiple=True,
    required=True,
    help="Pack to enable in '<behavior|resource>:<uuid>' format (repeatable).",
)
@click.option(
    "--stop-start-server",
    is_flag=True,
    default=False,
    help="Stop the server before enabling addons and restart it afterward.",
)
@pass_async_context
async def enable_addons(
    ctx,
    server_name: str,
    pack_specs: tuple[str, ...],
    stop_start_server: bool,
):
    """Enables one or more installed addons on a server in a single batch."""
    client = get_client(ctx)
    try:
        items = _parse_pack_specs(pack_specs)
        payload = AddonBatchActionPayload(
            addons=items,
            stop_start_server=stop_start_server,
            restart_only_on_success=True,
        )
        res = await client.content.async_enable_server_addon(server_name, payload)
        if res.task_id:
            await monitor_task(
                client, res.task_id, "Enabled addon(s) successfully", "Failed to enable"
            )
        else:
            click.secho("Enabled addon(s) successfully.", fg="green")
    except Exception as e:
        fail(e)


@addon.command("disable")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--pack",
    "pack_specs",
    multiple=True,
    required=True,
    help="Pack to disable in '<behavior|resource>:<uuid>' format (repeatable).",
)
@click.option(
    "--stop-start-server",
    is_flag=True,
    default=False,
    help="Stop the server before disabling addons and restart it afterward.",
)
@pass_async_context
async def disable_addons(
    ctx,
    server_name: str,
    pack_specs: tuple[str, ...],
    stop_start_server: bool,
):
    """Disables one or more installed addons on a server in a single batch."""
    client = get_client(ctx)
    try:
        items = _parse_pack_specs(pack_specs)
        payload = AddonBatchActionPayload(
            addons=items,
            stop_start_server=stop_start_server,
            restart_only_on_success=True,
        )
        res = await client.content.async_disable_server_addon(server_name, payload)
        if res.task_id:
            await monitor_task(
                client,
                res.task_id,
                "Disabled addon(s) successfully",
                "Failed to disable",
            )
        else:
            click.secho("Disabled addon(s) successfully.", fg="green")
    except Exception as e:
        fail(e)


@addon.command("uninstall")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "-p",
    "--pack",
    "pack_specs",
    multiple=True,
    required=True,
    help="Pack to uninstall in '<behavior|resource>:<uuid>' format (repeatable).",
)
@click.option(
    "--stop-start-server",
    is_flag=True,
    default=False,
    help="Stop the server before uninstalling addons and restart it afterward.",
)
@pass_async_context
async def uninstall_addons(
    ctx,
    server_name: str,
    pack_specs: tuple[str, ...],
    stop_start_server: bool,
):
    """Uninstalls one or more installed addons on a server in a single batch."""
    client = get_client(ctx)
    try:
        items = _parse_pack_specs(pack_specs)
        payload = AddonBatchActionPayload(
            addons=items,
            stop_start_server=stop_start_server,
            restart_only_on_success=True,
        )
        res = await client.content.async_uninstall_server_addon(server_name, payload)
        if res.task_id:
            await monitor_task(
                client,
                res.task_id,
                "Uninstalled addon(s) successfully",
                "Failed to uninstall",
            )
        else:
            click.secho("Uninstalled addon(s) successfully.", fg="green")
    except Exception as e:
        fail(e)


@addon.command("manage")
@click.option(
    "-s",
    "--server",
    "server_name",
    required=True,
    help="Name of the target server.",
    shell_complete=complete_server,
)
@click.option(
    "--stop-start-server",
    is_flag=True,
    default=False,
    help="Stop the server before applying addon changes and restart it afterward.",
)
@pass_async_context
async def manage_addons(ctx, server_name: str, stop_start_server: bool):  # noqa: C901
    """Interactively manages installed addons on a specified server."""
    client = get_client(ctx)

    while True:
        try:
            response = await client.content.async_get_server_addons(server_name)
            addons = response.addons
            if not addons:
                click.secho(
                    "Failed to fetch installed addons or no addons returned.", fg="red"
                )
                return

            bp = addons.behavior_packs or []
            rp = addons.resource_packs or []

            screen_header("Addons")
            click.secho(
                f"--- Manage Addons for {server_name} ---", fg="magenta", bold=True
            )

            from questionary import Choice

            menu_choices: list[Choice | Separator | str] = [
                Separator("--- Behavior Packs ---")
            ]

            for idx, pack in enumerate(bp, 1):
                status = "🟢" if pack.status == "ACTIVE" else "⚪"
                menu_choices.append(
                    Choice(
                        f"{idx}. {status} [BP] {pack.name} (v{'.'.join(map(str, pack.version))})",
                        value=f"{idx}. {status} [BP] {pack.name} (v{'.'.join(map(str, pack.version))})",
                    )
                )

            menu_choices.append(Separator("--- Resource Packs ---"))
            for idx, pack in enumerate(rp, 1):
                status = "🟢" if pack.status == "ACTIVE" else "⚪"
                menu_choices.append(
                    Choice(
                        f"{idx}. {status} [RP] {pack.name} (v{'.'.join(map(str, pack.version))})",
                        value=f"{idx}. {status} [RP] {pack.name} (v{'.'.join(map(str, pack.version))})",
                    )
                )

            menu_choices.extend(
                [
                    Separator("--- Actions ---"),
                    Choice("Reorder Behavior Packs", value="Reorder Behavior Packs"),
                    Choice("Reorder Resource Packs", value="Reorder Resource Packs"),
                    Choice("Back", value="Back"),
                ]
            )

            choice = await questionary.select(
                "Select an addon to manage or an action:", choices=menu_choices
            ).ask_async()

            if not choice or choice == "Back":
                return

            if choice == "Reorder Behavior Packs":
                active_bp = [p for p in bp if p.status == "ACTIVE"]
                if not active_bp:
                    click.secho("No active behavior packs to reorder.", fg="yellow")
                    await questionary.press_any_key_to_continue().ask_async()
                    continue

                from typing import List

                ordered_uuids: List[str] = []
                remaining_bp = list(active_bp)

                while remaining_bp:
                    choices = [f"{p.name} ({p.uuid})" for p in remaining_bp]
                    selected_str = await questionary.select(
                        f"Select pack for position {len(ordered_uuids) + 1}:",
                        choices=choices,
                    ).ask_async()
                    if not selected_str:
                        break

                    uuid = selected_str.split("(")[-1].replace(")", "")
                    ordered_uuids.append(uuid)
                    remaining_bp = [p for p in remaining_bp if p.uuid != uuid]

                if len(ordered_uuids) == len(active_bp):
                    payload = AddonReorderPayload(
                        pack_type="behavior",
                        uuids=ordered_uuids,
                        stop_start_server=stop_start_server,
                        restart_only_on_success=True,
                    )
                    res = await client.content.async_reorder_server_addon(
                        server_name, payload
                    )
                    if res.task_id:
                        await monitor_task(
                            client,
                            res.task_id,
                            "Reorder successful",
                            "Failed to reorder",
                        )
                    else:
                        click.secho("Reordered successfully.", fg="green")
                else:
                    click.secho("Reorder cancelled.", fg="yellow")

                await questionary.press_any_key_to_continue().ask_async()
                continue

            if choice == "Reorder Resource Packs":
                active_rp = [p for p in rp if p.status == "ACTIVE"]
                if not active_rp:
                    click.secho("No active resource packs to reorder.", fg="yellow")
                    await questionary.press_any_key_to_continue().ask_async()
                    continue

                ordered_uuids = []
                remaining_rp = list(active_rp)

                while remaining_rp:
                    choices = [f"{p.name} ({p.uuid})" for p in remaining_rp]
                    selected_str = await questionary.select(
                        f"Select pack for position {len(ordered_uuids) + 1}:",
                        choices=choices,
                    ).ask_async()
                    if not selected_str:
                        break

                    uuid = selected_str.split("(")[-1].replace(")", "")
                    ordered_uuids.append(uuid)
                    remaining_rp = [p for p in remaining_rp if p.uuid != uuid]

                if len(ordered_uuids) == len(active_rp):
                    payload = AddonReorderPayload(
                        pack_type="resource",
                        uuids=ordered_uuids,
                        stop_start_server=stop_start_server,
                        restart_only_on_success=True,
                    )
                    res = await client.content.async_reorder_server_addon(
                        server_name, payload
                    )
                    if res.task_id:
                        await monitor_task(
                            client,
                            res.task_id,
                            "Reorder successful",
                            "Failed to reorder",
                        )
                    else:
                        click.secho("Reordered successfully.", fg="green")
                else:
                    click.secho("Reorder cancelled.", fg="yellow")

                await questionary.press_any_key_to_continue().ask_async()
                continue

            # Handle specific pack
            is_bp = "[BP]" in choice
            pack_type: Literal["behavior", "resource"] = (
                "behavior" if is_bp else "resource"
            )
            pack_name = choice.split("] ")[1].split(" (v")[0]

            pack = next((p for p in (bp if is_bp else rp) if p.name == pack_name), None)

            if not pack:
                continue

            pack_menu = []
            if pack.status == "ACTIVE":
                pack_menu.append("Disable")
                if pack.subpacks:
                    pack_menu.append("Change Subpack")
            else:
                pack_menu.append("Enable")

            pack_menu.extend(["Uninstall", "Back"])

            action_choice = await questionary.select(
                f"Actions for {pack.name}:", choices=pack_menu
            ).ask_async()

            if not action_choice or action_choice == "Back":
                continue

            if action_choice == "Enable":
                res = await client.content.async_enable_server_addon(
                    server_name,
                    AddonBatchActionPayload(
                        addons=[
                            AddonActionItem(pack_uuid=pack.uuid, pack_type=pack_type)
                        ],
                        stop_start_server=stop_start_server,
                        restart_only_on_success=True,
                    ),
                )
                if res.task_id:
                    await monitor_task(
                        client, res.task_id, "Enabled successfully", "Failed to enable"
                    )
            elif action_choice == "Disable":
                res = await client.content.async_disable_server_addon(
                    server_name,
                    AddonBatchActionPayload(
                        addons=[
                            AddonActionItem(pack_uuid=pack.uuid, pack_type=pack_type)
                        ],
                        stop_start_server=stop_start_server,
                        restart_only_on_success=True,
                    ),
                )
                if res.task_id:
                    await monitor_task(
                        client,
                        res.task_id,
                        "Disabled successfully",
                        "Failed to disable",
                    )
            elif action_choice == "Uninstall":
                if await questionary.confirm(
                    f"Are you sure you want to uninstall {pack.name}?"
                ).ask_async():
                    res = await client.content.async_uninstall_server_addon(
                        server_name,
                        AddonBatchActionPayload(
                            addons=[
                                AddonActionItem(
                                    pack_uuid=pack.uuid, pack_type=pack_type
                                )
                            ],
                            stop_start_server=stop_start_server,
                            restart_only_on_success=True,
                        ),
                    )
                    if res.task_id:
                        await monitor_task(
                            client,
                            res.task_id,
                            "Uninstalled successfully",
                            "Failed to uninstall",
                        )
            elif action_choice == "Change Subpack":
                subpack_choices = []
                default_sp = None
                for sp in pack.subpacks:
                    sp_name = sp.get("name") or sp.get("folder_name")
                    if pack.active_subpack == sp.get("folder_name"):
                        sp_name += " (Active)"
                        default_sp = sp_name
                    subpack_choices.append(sp_name)

                sp_choice = await questionary.select(
                    "Select new subpack:", choices=subpack_choices, default=default_sp
                ).ask_async()

                if sp_choice:
                    clean_sp_choice = sp_choice.replace(" (Active)", "")
                    selected_sp = next(
                        (
                            sp
                            for sp in pack.subpacks
                            if sp.get("name") == clean_sp_choice
                            or sp.get("folder_name") == clean_sp_choice
                        ),
                        None,
                    )
                    if selected_sp:
                        subpack_payload = AddonSubpackPayload(
                            pack_uuid=pack.uuid,
                            pack_type=pack_type,
                            subpack_name=selected_sp.get("folder_name"),
                            stop_start_server=stop_start_server,
                            restart_only_on_success=True,
                        )

                        res = await client.content.async_update_server_addon_subpack(
                            server_name, subpack_payload
                        )
                        if res.task_id:
                            await monitor_task(
                                client,
                                res.task_id,
                                "Subpack updated successfully",
                                "Failed to update subpack",
                            )

        except Exception as e:
            click.secho(f"An error occurred: {e}", fg="red")
            await questionary.press_any_key_to_continue().ask_async()
