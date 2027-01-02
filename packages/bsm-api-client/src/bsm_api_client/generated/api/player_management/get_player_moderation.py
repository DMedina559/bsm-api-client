from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_player_moderation_action_type_0 import GetPlayerModerationActionType0
from ...models.get_player_moderation_response import GetPlayerModerationResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    player_id: int,
    *,
    action: GetPlayerModerationActionType0 | None | Unset = UNSET,
    limit: int | Unset = 50,
    offset: int | Unset = 0,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    json_action: None | str | Unset
    if isinstance(action, Unset):
        json_action = UNSET
    elif isinstance(action, GetPlayerModerationActionType0):
        json_action = action.value
    else:
        json_action = action
    params["action"] = json_action

    params["limit"] = limit

    params["offset"] = offset


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/players/{player_id}/moderation".format(player_id=quote(str(player_id), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | GetPlayerModerationResponse | None:
    if response.status_code == 200:
        response_200 = GetPlayerModerationResponse.from_dict(response.json())



        return response_200

    if response.status_code == 400:
        response_400 = ErrorEnvelope.from_dict(response.json())



        return response_400

    if response.status_code == 401:
        response_401 = ErrorEnvelope.from_dict(response.json())



        return response_401

    if response.status_code == 403:
        response_403 = ErrorEnvelope.from_dict(response.json())



        return response_403

    if response.status_code == 404:
        response_404 = ErrorEnvelope.from_dict(response.json())



        return response_404

    if response.status_code == 409:
        response_409 = ErrorEnvelope.from_dict(response.json())



        return response_409

    if response.status_code == 422:
        response_422 = ErrorEnvelope.from_dict(response.json())



        return response_422

    if response.status_code == 429:
        response_429 = ErrorEnvelope.from_dict(response.json())



        return response_429

    if response.status_code == 500:
        response_500 = ErrorEnvelope.from_dict(response.json())



        return response_500

    if response.status_code == 503:
        response_503 = ErrorEnvelope.from_dict(response.json())



        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | GetPlayerModerationResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    player_id: int,
    *,
    client: AuthenticatedClient,
    action: GetPlayerModerationActionType0 | None | Unset = UNSET,
    limit: int | Unset = 50,
    offset: int | Unset = 0,

) -> Response[ErrorEnvelope | GetPlayerModerationResponse]:
    """Get Single Player Moderation
    
     Return moderation history (bans, unbans, kicks, warnings) for a player.
    
    :param player_id: Value supplied to the operation.
    :param action: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        player_id=player_id,
action=action,
limit=limit,
offset=offset,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    player_id: int,
    *,
    client: AuthenticatedClient,
    action: GetPlayerModerationActionType0 | None | Unset = UNSET,
    limit: int | Unset = 50,
    offset: int | Unset = 0,

) -> ErrorEnvelope | GetPlayerModerationResponse | None:
    """Get Single Player Moderation
    
     Return moderation history (bans, unbans, kicks, warnings) for a player.
    
    :param player_id: Value supplied to the operation.
    :param action: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetPlayerModerationResponse"""


    return sync_detailed(
        player_id=player_id,
client=client,
action=action,
limit=limit,
offset=offset,

    ).parsed

async def asyncio_detailed(
    player_id: int,
    *,
    client: AuthenticatedClient,
    action: GetPlayerModerationActionType0 | None | Unset = UNSET,
    limit: int | Unset = 50,
    offset: int | Unset = 0,

) -> Response[ErrorEnvelope | GetPlayerModerationResponse]:
    """Get Single Player Moderation
    
     Return moderation history (bans, unbans, kicks, warnings) for a player.
    
    :param player_id: Value supplied to the operation.
    :param action: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        player_id=player_id,
action=action,
limit=limit,
offset=offset,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    player_id: int,
    *,
    client: AuthenticatedClient,
    action: GetPlayerModerationActionType0 | None | Unset = UNSET,
    limit: int | Unset = 50,
    offset: int | Unset = 0,

) -> ErrorEnvelope | GetPlayerModerationResponse | None:
    """Get Single Player Moderation
    
     Return moderation history (bans, unbans, kicks, warnings) for a player.
    
    :param player_id: Value supplied to the operation.
    :param action: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetPlayerModerationResponse"""


    return (await asyncio_detailed(
        player_id=player_id,
client=client,
action=action,
limit=limit,
offset=offset,

    )).parsed
