import logging
from typing import cast

from ..models import (
    AddPlayersManuallyResponse,
    AddPlayersPayload,
    GetAllKnownPlayersResponse,
    RemovePlayersPayload,
    RemovePlayersResponse,
    ScanAndUpdatePlayerDbResponse,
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
