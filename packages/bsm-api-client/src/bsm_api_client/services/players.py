import logging
from typing import cast

from ..models import (
    AddGlobalBanResponse,
    AddPlayersManuallyResponse,
    AddPlayersPayload,
    AddPlayerWarningPayload,
    AddPlayerWarningResponse,
    ApplyPlayerGroupPayload,
    ApplyPlayerGroupResponse,
    BanAddRequest,
    BanRemoveRequest,
    CreatePlayerGroupPayload,
    CreatePlayerGroupResponse,
    DeletePlayerCustomValueResponse,
    DeletePlayerGroupResponse,
    GetAllKnownPlayersResponse,
    GetGlobalBansResponse,
    GetMyPlayerProfileResponse,
    GetPlayerAccessResponse,
    GetPlayerActivityResponse,
    GetPlayerCustomValueResponse,
    GetPlayerHistoryResponse,
    GetPlayerLeaderboardResponse,
    GetPlayerModerationResponse,
    GetPlayerResponse,
    KickPlayersPayload,
    KickPlayersResponse,
    LinkPlayerUserPayload,
    LinkPlayerUserResponse,
    ListPlayerGroupsResponse,
    MergePlayerPayload,
    MergePlayerResponse,
    MessagePlayersPayload,
    MessagePlayersResponse,
    PlayerCustomValuePayload,
    PrunePlayerModerationPayload,
    PrunePlayerModerationResponse,
    RemoveGlobalBanResponse,
    RemovePlayersPayload,
    RemovePlayersResponse,
    ScanAndUpdatePlayerDbResponse,
    SetPlayerCustomValueResponse,
    SetPlayerGroupMembersPayload,
    SetPlayerGroupMembersResponse,
    TransferPlayersPayload,
    TransferPlayersResponse,
    UpdatePlayerAccessPayload,
    UpdatePlayerAccessResponse,
    UpdatePlayerGroupPayload,
    UpdatePlayerGroupResponse,
    UpdatePlayerModerationPayload,
    UpdatePlayerModerationResponse,
    UpdatePlayerPayload,
    UpdatePlayerResponse,
)
from ..validation import parse_response
from .base import Service

_LOGGER = logging.getLogger(__name__.split(".")[0] + ".client.manager")


class PlayersService(Service):

    async def async_scan_players(self) -> ScanAndUpdatePlayerDbResponse:
        """Triggers a scan of player logs across all servers.

        :returns: `ScanAndUpdatePlayerDbResponse`.
        """
        _LOGGER.info("Triggering player log scan")
        response = await self.async_call_generated(
            "scan_players", authenticated=True, typed=True
        )
        return cast(
            ScanAndUpdatePlayerDbResponse,
            parse_response(ScanAndUpdatePlayerDbResponse, response),
        )

    async def async_get_players(
        self,
        *,
        q: str | None = None,
        status: str | None = None,
        group_id: int | None = None,
        server_name: str | None = None,
        linked_only: bool | None = None,
        sort: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> GetAllKnownPlayersResponse:
        """Gets the global list of known players with optional search, filtering, and pagination."""
        params: dict[str, str | int | bool] = {}
        if q is not None:
            params["q"] = q
        if status is not None:
            params["status"] = status
        if group_id is not None:
            params["group_id"] = group_id
        if server_name is not None:
            params["server_name"] = server_name
        if linked_only is not None:
            params["linked_only"] = linked_only
        if sort is not None:
            params["sort"] = sort
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        _LOGGER.debug("Fetching global player list from /players/get")
        if params:
            response = await self.async_call_generated(
                "list_players",
                parameters=params,
                authenticated=True,
                typed=True,
            )
        else:
            response = await self.async_call_generated(
                "list_players", authenticated=True, typed=True
            )
        return cast(
            GetAllKnownPlayersResponse,
            parse_response(GetAllKnownPlayersResponse, response),
        )

    async def async_merge_players(
        self, source_player_id: int, target_player_id: int
    ) -> MergePlayerResponse:
        """Atomically merges a duplicate source player record into a target player record."""
        if source_player_id < 1 or target_player_id < 1:
            raise ValueError("Player IDs must be positive integers.")
        response = await self.async_call_generated(
            "merge_players",
            parameters={"player_id": source_player_id},
            body=MergePlayerPayload(target_player_id=target_player_id).model_dump(
                mode="json"
            ),
            authenticated=True,
            typed=True,
        )
        return cast(
            MergePlayerResponse,
            parse_response(MergePlayerResponse, response),
        )

    async def async_get_my_player_profile(self) -> GetMyPlayerProfileResponse:
        """Returns the authenticated user's linked player profile(s), stats, and access summary."""
        response = await self.async_call_generated(
            "get_my_player_profile",
            authenticated=True,
            typed=True,
        )
        return cast(
            GetMyPlayerProfileResponse,
            parse_response(GetMyPlayerProfileResponse, response),
        )

    async def async_prune_player_moderation_events(
        self,
        *,
        older_than_days: int = 0,
        voided_only: bool = False,
        dry_run: bool = False,
    ) -> PrunePlayerModerationResponse:
        """Previews or prunes old/voided player moderation log entries."""
        response = await self.async_call_generated(
            "prune_player_moderation_events",
            body=PrunePlayerModerationPayload(
                older_than_days=older_than_days,
                voided_only=voided_only,
                dry_run=dry_run,
            ).model_dump(mode="json"),
            authenticated=True,
            typed=True,
        )
        return cast(
            PrunePlayerModerationResponse,
            parse_response(PrunePlayerModerationResponse, response),
        )

    async def async_add_players(
        self, payload: AddPlayersPayload
    ) -> AddPlayersManuallyResponse:
        """Adds or updates players in the global list.

        :param payload: The AddPlayersPayload request model.

        :returns: `AddPlayersManuallyResponse`.
        """
        _LOGGER.info("Adding/updating global players: %s", payload.players)
        response = await self.async_call_generated(
            "add_players", body=payload.model_dump(), authenticated=True, typed=True
        )
        return cast(
            AddPlayersManuallyResponse,
            parse_response(AddPlayersManuallyResponse, response),
        )

    async def async_update_player(
        self, player_id: int, payload: UpdatePlayerPayload
    ) -> UpdatePlayerResponse:
        """Updates an existing player's metadata in the global database.

        :param player_id: The player's numeric database ID.
        :param payload: The `UpdatePlayerPayload` request model.
        :returns: `UpdatePlayerResponse`.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        _LOGGER.info("Updating global player ID %s", player_id)
        response = await self.async_call_generated(
            "update_player",
            parameters={"player_id": player_id},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            UpdatePlayerResponse,
            parse_response(UpdatePlayerResponse, response),
        )

    async def async_remove_players(
        self, payload: RemovePlayersPayload
    ) -> RemovePlayersResponse:
        """Removes one or more players from the global database by ID.

        :param payload: The `RemovePlayersPayload` request model.
        :returns: `RemovePlayersResponse`.
        """
        _LOGGER.info("Removing global players: %s", payload.player_ids)
        response = await self.async_call_generated(
            "remove_players",
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            RemovePlayersResponse,
            parse_response(RemovePlayersResponse, response),
        )

    async def async_get_player(self, player_id: int) -> GetPlayerResponse:
        """Gets a single known player record by numeric ID.

        :param player_id: The player's numeric database ID.
        :returns: ``GetPlayerResponse``.
        :raises ValueError: If ``player_id`` is less than ``1``.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        _LOGGER.debug("Fetching global player ID %s", player_id)
        response = await self.async_call_generated(
            "get_player",
            parameters={"player_id": player_id},
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerResponse,
            parse_response(GetPlayerResponse, response),
        )

    async def async_link_player_user(
        self, player_id: int, payload: LinkPlayerUserPayload
    ) -> LinkPlayerUserResponse:
        """Links or unlinks a BSM user account on a player record.

        :param player_id: The player's numeric database ID.
        :param payload: The ``LinkPlayerUserPayload`` (set ``user_id=None`` to unlink).
        :returns: ``LinkPlayerUserResponse``.
        :raises ValueError: If ``player_id`` is less than ``1``.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        _LOGGER.info(
            "Updating linked user for player ID %s to %s", player_id, payload.user_id
        )
        response = await self.async_call_generated(
            "link_player_user",
            parameters={"player_id": player_id},
            body=payload.model_dump(mode="json"),
            authenticated=True,
            typed=True,
        )
        return cast(
            LinkPlayerUserResponse,
            parse_response(LinkPlayerUserResponse, response),
        )

    async def async_get_player_history(
        self,
        player_id: int,
        *,
        limit: int | None = None,
        offset: int | None = None,
        server_name: str | None = None,
        since: str | None = None,
        until: str | None = None,
    ) -> GetPlayerHistoryResponse:
        """Gets lifetime playtime rollups and paginated/filtered session history for a player.

        :param player_id: The player's numeric database ID.
        :param limit: Optional maximum number of sessions to return.
        :param offset: Optional pagination offset.
        :param server_name: Optional server filter.
        :param since: Optional ISO-8601 lower bound for session start time.
        :param until: Optional ISO-8601 upper bound for session start time.
        :returns: ``GetPlayerHistoryResponse``.
        :raises ValueError: If ``player_id`` is less than ``1``.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        parameters: dict[str, int | str] = {"player_id": player_id}
        if limit is not None:
            parameters["limit"] = limit
        if offset is not None:
            parameters["offset"] = offset
        if server_name is not None:
            parameters["server_name"] = server_name
        if since is not None:
            parameters["since"] = since
        if until is not None:
            parameters["until"] = until
        _LOGGER.debug("Fetching history for player ID %s", player_id)
        response = await self.async_call_generated(
            "get_player_history",
            parameters=parameters,
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerHistoryResponse,
            parse_response(GetPlayerHistoryResponse, response),
        )

    async def async_get_player_leaderboard(
        self,
        *,
        metric: str = "playtime",
        server_name: str | None = None,
        window_days: int | None = None,
        limit: int = 25,
    ) -> GetPlayerLeaderboardResponse:
        """Returns top players ranked by playtime or session count."""
        parameters: dict[str, int | str] = {"metric": metric, "limit": limit}
        if server_name is not None:
            parameters["server_name"] = server_name
        if window_days is not None:
            parameters["window_days"] = window_days
        response = await self.async_call_generated(
            "get_player_leaderboard",
            parameters=parameters,
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerLeaderboardResponse,
            parse_response(GetPlayerLeaderboardResponse, response),
        )

    async def async_get_player_activity(
        self,
        *,
        server_name: str | None = None,
        inactive_days: int = 30,
        inactive_limit: int = 50,
    ) -> GetPlayerActivityResponse:
        """Returns active unique player counts, peak concurrency, and inactive players."""
        parameters: dict[str, int | str] = {
            "inactive_days": inactive_days,
            "inactive_limit": inactive_limit,
        }
        if server_name is not None:
            parameters["server_name"] = server_name
        response = await self.async_call_generated(
            "get_player_activity",
            parameters=parameters,
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerActivityResponse,
            parse_response(GetPlayerActivityResponse, response),
        )

    async def async_get_player_custom_value(
        self, player_id: int, key: str
    ) -> GetPlayerCustomValueResponse:
        """Gets a plugin custom data value stored on a player record.

        :param player_id: The player's numeric database ID.
        :param key: The custom data key.
        :returns: ``GetPlayerCustomValueResponse``.
        :raises ValueError: If ``player_id`` is less than ``1`` or ``key`` is blank.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        if not key or not key.strip():
            raise ValueError("Custom value key cannot be empty.")
        response = await self.async_call_generated(
            "get_player_custom_value",
            parameters={"player_id": player_id, "key": key},
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerCustomValueResponse,
            parse_response(GetPlayerCustomValueResponse, response),
        )

    async def async_set_player_custom_value(
        self, player_id: int, payload: PlayerCustomValuePayload
    ) -> SetPlayerCustomValueResponse:
        """Sets a plugin custom data value on a player record.

        :param player_id: The player's numeric database ID.
        :param payload: The ``PlayerCustomValuePayload`` request model.
        :returns: ``SetPlayerCustomValueResponse``.
        :raises ValueError: If ``player_id`` is less than ``1``.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        response = await self.async_call_generated(
            "set_player_custom_value",
            parameters={"player_id": player_id},
            body=payload.model_dump(mode="json"),
            authenticated=True,
            typed=True,
        )
        return cast(
            SetPlayerCustomValueResponse,
            parse_response(SetPlayerCustomValueResponse, response),
        )

    async def async_delete_player_custom_value(
        self, player_id: int, key: str
    ) -> DeletePlayerCustomValueResponse:
        """Deletes a plugin custom data value from a player record.

        :param player_id: The player's numeric database ID.
        :param key: The custom data key to delete.
        :returns: ``DeletePlayerCustomValueResponse``.
        :raises ValueError: If ``player_id`` is less than ``1`` or ``key`` is blank.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        if not key or not key.strip():
            raise ValueError("Custom value key cannot be empty.")
        response = await self.async_call_generated(
            "delete_player_custom_value",
            parameters={"player_id": player_id, "key": key},
            authenticated=True,
            typed=True,
        )
        return cast(
            DeletePlayerCustomValueResponse,
            parse_response(DeletePlayerCustomValueResponse, response),
        )

    async def async_get_player_moderation(
        self,
        player_id: int,
        *,
        action: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> GetPlayerModerationResponse:
        """Returns moderation history (bans, unbans, kicks, warnings) for a player."""
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        params: dict[str, object] = {
            "player_id": player_id,
            "limit": limit,
            "offset": offset,
        }
        if action is not None:
            params["action"] = action
        response = await self.async_call_generated(
            "get_player_moderation",
            parameters=params,
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerModerationResponse,
            parse_response(GetPlayerModerationResponse, response),
        )

    async def async_add_player_warning(
        self, player_id: int, payload: AddPlayerWarningPayload
    ) -> AddPlayerWarningResponse:
        """Records an administrative warning/strike against a known player."""
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        response = await self.async_call_generated(
            "add_player_warning",
            parameters={"player_id": player_id},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            AddPlayerWarningResponse,
            parse_response(AddPlayerWarningResponse, response),
        )

    async def async_update_player_moderation_event(
        self,
        player_id: int,
        event_id: int,
        payload: UpdatePlayerModerationPayload,
    ) -> UpdatePlayerModerationResponse:
        """Updates the resolution status (active, disputed, voided) of a moderation event."""
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        if event_id < 1:
            raise ValueError("Event ID must be a positive integer.")
        response = await self.async_call_generated(
            "update_player_moderation_event",
            parameters={"player_id": player_id, "event_id": event_id},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            UpdatePlayerModerationResponse,
            parse_response(UpdatePlayerModerationResponse, response),
        )

    async def async_get_global_bans(
        self, *, include_expired: bool = True
    ) -> GetGlobalBansResponse:
        """Returns all global (all-server) player bans."""
        response = await self.async_call_generated(
            "get_global_bans",
            parameters={"include_expired": include_expired},
            authenticated=True,
            typed=True,
        )
        return cast(
            GetGlobalBansResponse,
            parse_response(GetGlobalBansResponse, response),
        )

    async def async_add_global_ban(
        self, payload: BanAddRequest
    ) -> AddGlobalBanResponse:
        """Adds or updates one or more global (all-server) player bans."""
        response = await self.async_call_generated(
            "add_global_ban",
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            AddGlobalBanResponse,
            parse_response(AddGlobalBanResponse, response),
        )

    async def async_remove_global_ban(
        self, payload: BanRemoveRequest
    ) -> RemoveGlobalBanResponse:
        """Removes one or more global player bans by XUID."""
        response = await self.async_call_generated(
            "remove_global_ban",
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            RemoveGlobalBanResponse,
            parse_response(RemoveGlobalBanResponse, response),
        )

    async def async_kick_server_players(
        self, server_name: str, payload: KickPlayersPayload
    ) -> KickPlayersResponse:
        """Kicks one or more online players from a running server."""
        response = await self.async_call_generated(
            "kick_server_players",
            parameters={"server_name": server_name},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            KickPlayersResponse,
            parse_response(KickPlayersResponse, response),
        )

    async def async_message_server_players(
        self, server_name: str, payload: MessagePlayersPayload
    ) -> MessagePlayersResponse:
        """Sends a private whisper, title, or actionbar message to online players."""
        response = await self.async_call_generated(
            "message_server_players",
            parameters={"server_name": server_name},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            MessagePlayersResponse,
            parse_response(MessagePlayersResponse, response),
        )

    async def async_transfer_server_players(
        self, server_name: str, payload: TransferPlayersPayload
    ) -> TransferPlayersResponse:
        """Transfers one or more online players to another server or host:port."""
        response = await self.async_call_generated(
            "transfer_server_players",
            parameters={"server_name": server_name},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            TransferPlayersResponse,
            parse_response(TransferPlayersResponse, response),
        )

    async def async_list_player_groups(self) -> ListPlayerGroupsResponse:
        """Returns all managed player groups with member IDs."""
        response = await self.async_call_generated(
            "list_player_groups", authenticated=True, typed=True
        )
        return cast(
            ListPlayerGroupsResponse,
            parse_response(ListPlayerGroupsResponse, response),
        )

    async def async_create_player_group(
        self, payload: CreatePlayerGroupPayload
    ) -> CreatePlayerGroupResponse:
        """Creates a managed player group."""
        response = await self.async_call_generated(
            "create_player_group",
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            CreatePlayerGroupResponse,
            parse_response(CreatePlayerGroupResponse, response),
        )

    async def async_update_player_group(
        self, group_id: int, payload: UpdatePlayerGroupPayload
    ) -> UpdatePlayerGroupResponse:
        """Updates a managed player group's metadata."""
        if group_id < 1:
            raise ValueError("Group ID must be a positive integer.")
        response = await self.async_call_generated(
            "update_player_group",
            parameters={"group_id": group_id},
            body=payload.model_dump(mode="json", exclude_unset=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            UpdatePlayerGroupResponse,
            parse_response(UpdatePlayerGroupResponse, response),
        )

    async def async_delete_player_group(
        self, group_id: int
    ) -> DeletePlayerGroupResponse:
        """Deletes a managed player group by ID."""
        if group_id < 1:
            raise ValueError("Group ID must be a positive integer.")
        response = await self.async_call_generated(
            "delete_player_group",
            parameters={"group_id": group_id},
            authenticated=True,
            typed=True,
        )
        return cast(
            DeletePlayerGroupResponse,
            parse_response(DeletePlayerGroupResponse, response),
        )

    async def async_set_player_group_members(
        self, group_id: int, payload: SetPlayerGroupMembersPayload
    ) -> SetPlayerGroupMembersResponse:
        """Replaces, adds, or removes members on a managed player group."""
        if group_id < 1:
            raise ValueError("Group ID must be a positive integer.")
        response = await self.async_call_generated(
            "set_player_group_members",
            parameters={"group_id": group_id},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            SetPlayerGroupMembersResponse,
            parse_response(SetPlayerGroupMembersResponse, response),
        )

    async def async_apply_player_group(
        self, group_id: int, payload: ApplyPlayerGroupPayload
    ) -> ApplyPlayerGroupResponse:
        """Bulk-applies a player group to selected servers."""
        if group_id < 1:
            raise ValueError("Group ID must be a positive integer.")
        response = await self.async_call_generated(
            "apply_player_group",
            parameters={"group_id": group_id},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            ApplyPlayerGroupResponse,
            parse_response(ApplyPlayerGroupResponse, response),
        )

    async def async_get_player_access(self, player_id: int) -> GetPlayerAccessResponse:
        """Returns a player's cross-server allowlist, permission, and ban matrix."""
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        response = await self.async_call_generated(
            "get_player_access",
            parameters={"player_id": player_id},
            authenticated=True,
            typed=True,
        )
        return cast(
            GetPlayerAccessResponse,
            parse_response(GetPlayerAccessResponse, response),
        )

    async def async_update_player_access(
        self, player_id: int, payload: UpdatePlayerAccessPayload
    ) -> UpdatePlayerAccessResponse:
        """Updates a player's allowlist, permission level, or ban status across servers."""
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        response = await self.async_call_generated(
            "update_player_access",
            parameters={"player_id": player_id},
            body=payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            UpdatePlayerAccessResponse,
            parse_response(UpdatePlayerAccessResponse, response),
        )
