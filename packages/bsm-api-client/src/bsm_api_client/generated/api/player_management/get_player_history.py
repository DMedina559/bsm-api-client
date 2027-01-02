from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_player_history_response import GetPlayerHistoryResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    player_id: int,
    *,
    limit: int | Unset = 50,
    offset: int | Unset = 0,
    server_name: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["offset"] = offset

    json_server_name: None | str | Unset
    if isinstance(server_name, Unset):
        json_server_name = UNSET
    else:
        json_server_name = server_name
    params["server_name"] = json_server_name

    json_since: None | str | Unset
    if isinstance(since, Unset):
        json_since = UNSET
    else:
        json_since = since
    params["since"] = json_since

    json_until: None | str | Unset
    if isinstance(until, Unset):
        json_until = UNSET
    else:
        json_until = until
    params["until"] = json_until


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/players/{player_id}/history".format(player_id=quote(str(player_id), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | GetPlayerHistoryResponse | None:
    if response.status_code == 200:
        response_200 = GetPlayerHistoryResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | GetPlayerHistoryResponse]:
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
    limit: int | Unset = 50,
    offset: int | Unset = 0,
    server_name: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,

) -> Response[ErrorEnvelope | GetPlayerHistoryResponse]:
    """Get Single Player History
    
     Return lifetime playtime totals and paginated/filtered session history for a player.
    
    :param player_id: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    :param server_name: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        player_id=player_id,
limit=limit,
offset=offset,
server_name=server_name,
since=since,
until=until,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    player_id: int,
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 50,
    offset: int | Unset = 0,
    server_name: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,

) -> ErrorEnvelope | GetPlayerHistoryResponse | None:
    """Get Single Player History
    
     Return lifetime playtime totals and paginated/filtered session history for a player.
    
    :param player_id: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    :param server_name: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetPlayerHistoryResponse"""


    return sync_detailed(
        player_id=player_id,
client=client,
limit=limit,
offset=offset,
server_name=server_name,
since=since,
until=until,

    ).parsed

async def asyncio_detailed(
    player_id: int,
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 50,
    offset: int | Unset = 0,
    server_name: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,

) -> Response[ErrorEnvelope | GetPlayerHistoryResponse]:
    """Get Single Player History
    
     Return lifetime playtime totals and paginated/filtered session history for a player.
    
    :param player_id: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    :param server_name: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        player_id=player_id,
limit=limit,
offset=offset,
server_name=server_name,
since=since,
until=until,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    player_id: int,
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 50,
    offset: int | Unset = 0,
    server_name: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,

) -> ErrorEnvelope | GetPlayerHistoryResponse | None:
    """Get Single Player History
    
     Return lifetime playtime totals and paginated/filtered session history for a player.
    
    :param player_id: Value supplied to the operation.
    :param limit: Default: 50.
    :param offset: Default: 0.
    :param server_name: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetPlayerHistoryResponse"""


    return (await asyncio_detailed(
        player_id=player_id,
client=client,
limit=limit,
offset=offset,
server_name=server_name,
since=since,
until=until,

    )).parsed
