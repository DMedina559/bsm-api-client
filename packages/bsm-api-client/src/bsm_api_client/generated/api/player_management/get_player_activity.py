from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_player_activity_response import GetPlayerActivityResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    *,
    server_name: None | str | Unset = UNSET,
    inactive_days: int | Unset = 30,
    inactive_limit: int | Unset = 50,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    json_server_name: None | str | Unset
    if isinstance(server_name, Unset):
        json_server_name = UNSET
    else:
        json_server_name = server_name
    params["server_name"] = json_server_name

    params["inactive_days"] = inactive_days

    params["inactive_limit"] = inactive_limit


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/players/analytics/activity",
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | GetPlayerActivityResponse | None:
    if response.status_code == 200:
        response_200 = GetPlayerActivityResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | GetPlayerActivityResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    server_name: None | str | Unset = UNSET,
    inactive_days: int | Unset = 30,
    inactive_limit: int | Unset = 50,

) -> Response[ErrorEnvelope | GetPlayerActivityResponse]:
    """Get Players Activity
    
     Return active unique player counts, peak concurrency, and inactive player candidates.
    
    :param server_name: Value supplied to the operation.
    :param inactive_days: Default: 30.
    :param inactive_limit: Default: 50.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        server_name=server_name,
inactive_days=inactive_days,
inactive_limit=inactive_limit,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    server_name: None | str | Unset = UNSET,
    inactive_days: int | Unset = 30,
    inactive_limit: int | Unset = 50,

) -> ErrorEnvelope | GetPlayerActivityResponse | None:
    """Get Players Activity
    
     Return active unique player counts, peak concurrency, and inactive player candidates.
    
    :param server_name: Value supplied to the operation.
    :param inactive_days: Default: 30.
    :param inactive_limit: Default: 50.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetPlayerActivityResponse"""


    return sync_detailed(
        client=client,
server_name=server_name,
inactive_days=inactive_days,
inactive_limit=inactive_limit,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    server_name: None | str | Unset = UNSET,
    inactive_days: int | Unset = 30,
    inactive_limit: int | Unset = 50,

) -> Response[ErrorEnvelope | GetPlayerActivityResponse]:
    """Get Players Activity
    
     Return active unique player counts, peak concurrency, and inactive player candidates.
    
    :param server_name: Value supplied to the operation.
    :param inactive_days: Default: 30.
    :param inactive_limit: Default: 50.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        server_name=server_name,
inactive_days=inactive_days,
inactive_limit=inactive_limit,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    server_name: None | str | Unset = UNSET,
    inactive_days: int | Unset = 30,
    inactive_limit: int | Unset = 50,

) -> ErrorEnvelope | GetPlayerActivityResponse | None:
    """Get Players Activity
    
     Return active unique player counts, peak concurrency, and inactive player candidates.
    
    :param server_name: Value supplied to the operation.
    :param inactive_days: Default: 30.
    :param inactive_limit: Default: 50.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetPlayerActivityResponse"""


    return (await asyncio_detailed(
        client=client,
server_name=server_name,
inactive_days=inactive_days,
inactive_limit=inactive_limit,

    )).parsed
