from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.update_player_moderation_payload import UpdatePlayerModerationPayload
from ...models.update_player_moderation_response import UpdatePlayerModerationResponse
from typing import cast



def _get_kwargs(
    player_id: int,
    event_id: int,
    *,
    body: UpdatePlayerModerationPayload,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}


    

    

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api/v1/players/{player_id}/moderation/{event_id}".format(player_id=quote(str(player_id), safe=""),event_id=quote(str(event_id), safe=""),),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | UpdatePlayerModerationResponse | None:
    if response.status_code == 200:
        response_200 = UpdatePlayerModerationResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | UpdatePlayerModerationResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    player_id: int,
    event_id: int,
    *,
    client: AuthenticatedClient,
    body: UpdatePlayerModerationPayload,

) -> Response[ErrorEnvelope | UpdatePlayerModerationResponse]:
    """Patch Update Player Moderation Event
    
     Update the status (active, disputed, voided) of a player moderation event.
    
    :param player_id: Value supplied to the operation.
    :param event_id: Value supplied to the operation.
    :param body: Request payload for updating a moderation event's resolution status.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        player_id=player_id,
event_id=event_id,
body=body,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    player_id: int,
    event_id: int,
    *,
    client: AuthenticatedClient,
    body: UpdatePlayerModerationPayload,

) -> ErrorEnvelope | UpdatePlayerModerationResponse | None:
    """Patch Update Player Moderation Event
    
     Update the status (active, disputed, voided) of a player moderation event.
    
    :param player_id: Value supplied to the operation.
    :param event_id: Value supplied to the operation.
    :param body: Request payload for updating a moderation event's resolution status.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | UpdatePlayerModerationResponse"""


    return sync_detailed(
        player_id=player_id,
event_id=event_id,
client=client,
body=body,

    ).parsed

async def asyncio_detailed(
    player_id: int,
    event_id: int,
    *,
    client: AuthenticatedClient,
    body: UpdatePlayerModerationPayload,

) -> Response[ErrorEnvelope | UpdatePlayerModerationResponse]:
    """Patch Update Player Moderation Event
    
     Update the status (active, disputed, voided) of a player moderation event.
    
    :param player_id: Value supplied to the operation.
    :param event_id: Value supplied to the operation.
    :param body: Request payload for updating a moderation event's resolution status.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        player_id=player_id,
event_id=event_id,
body=body,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    player_id: int,
    event_id: int,
    *,
    client: AuthenticatedClient,
    body: UpdatePlayerModerationPayload,

) -> ErrorEnvelope | UpdatePlayerModerationResponse | None:
    """Patch Update Player Moderation Event
    
     Update the status (active, disputed, voided) of a player moderation event.
    
    :param player_id: Value supplied to the operation.
    :param event_id: Value supplied to the operation.
    :param body: Request payload for updating a moderation event's resolution status.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | UpdatePlayerModerationResponse"""


    return (await asyncio_detailed(
        player_id=player_id,
event_id=event_id,
client=client,
body=body,

    )).parsed
