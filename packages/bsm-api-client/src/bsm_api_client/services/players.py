import logging
from typing import cast

from ..models import (
    AddPlayersManuallyResponse,
    AddPlayersPayload,
    DeletePlayerCustomValueResponse,
    GetAllKnownPlayersResponse,
    GetPlayerCustomValueResponse,
    GetPlayerHistoryResponse,
    GetPlayerResponse,
    LinkPlayerUserPayload,
    LinkPlayerUserResponse,
    PlayerCustomValuePayload,
    RemovePlayersPayload,
    RemovePlayersResponse,
    ScanAndUpdatePlayerDbResponse,
    SetPlayerCustomValueResponse,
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

    async def async_get_players(self) -> GetAllKnownPlayersResponse:
        """Gets the global list of known players.

        :returns: `GetAllKnownPlayersResponse`.
        """
        _LOGGER.debug("Fetching global player list from /players/get")
        response = await self.async_call_generated(
            "list_players", authenticated=True, typed=True
        )
        return cast(
            GetAllKnownPlayersResponse,
            parse_response(GetAllKnownPlayersResponse, response),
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
        self, player_id: int, *, limit: int | None = None
    ) -> GetPlayerHistoryResponse:
        """Gets presence, session, and name history for a player.

        :param player_id: The player's numeric database ID.
        :param limit: Optional maximum number of recent sessions to return.
        :returns: ``GetPlayerHistoryResponse``.
        :raises ValueError: If ``player_id`` is less than ``1``.
        """
        if player_id < 1:
            raise ValueError("Player ID must be a positive integer.")
        parameters: dict[str, int] = {"player_id": player_id}
        if limit is not None:
            parameters["limit"] = limit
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
