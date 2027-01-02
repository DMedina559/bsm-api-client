from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_server_bans_response import GetServerBansResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    server_name: str,
    *,
    include_global: bool | Unset = False,
    include_expired: bool | Unset = True,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    params["include_global"] = include_global

    params["include_expired"] = include_expired


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/server/{server_name}/bans/get".format(server_name=quote(str(server_name), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | GetServerBansResponse | None:
    if response.status_code == 200:
        response_200 = GetServerBansResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | GetServerBansResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    server_name: str,
    *,
    client: AuthenticatedClient,
    include_global: bool | Unset = False,
    include_expired: bool | Unset = True,

) -> Response[ErrorEnvelope | GetServerBansResponse]:
    """Get Server Bans
    
     Get all bans for a specific server.
    
    :param server_name: Value supplied to the operation.
    :param include_global: Default: False.
    :param include_expired: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        server_name=server_name,
include_global=include_global,
include_expired=include_expired,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    server_name: str,
    *,
    client: AuthenticatedClient,
    include_global: bool | Unset = False,
    include_expired: bool | Unset = True,

) -> ErrorEnvelope | GetServerBansResponse | None:
    """Get Server Bans
    
     Get all bans for a specific server.
    
    :param server_name: Value supplied to the operation.
    :param include_global: Default: False.
    :param include_expired: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetServerBansResponse"""


    return sync_detailed(
        server_name=server_name,
client=client,
include_global=include_global,
include_expired=include_expired,

    ).parsed

async def asyncio_detailed(
    server_name: str,
    *,
    client: AuthenticatedClient,
    include_global: bool | Unset = False,
    include_expired: bool | Unset = True,

) -> Response[ErrorEnvelope | GetServerBansResponse]:
    """Get Server Bans
    
     Get all bans for a specific server.
    
    :param server_name: Value supplied to the operation.
    :param include_global: Default: False.
    :param include_expired: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        server_name=server_name,
include_global=include_global,
include_expired=include_expired,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    server_name: str,
    *,
    client: AuthenticatedClient,
    include_global: bool | Unset = False,
    include_expired: bool | Unset = True,

) -> ErrorEnvelope | GetServerBansResponse | None:
    """Get Server Bans
    
     Get all bans for a specific server.
    
    :param server_name: Value supplied to the operation.
    :param include_global: Default: False.
    :param include_expired: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetServerBansResponse"""


    return (await asyncio_detailed(
        server_name=server_name,
client=client,
include_global=include_global,
include_expired=include_expired,

    )).parsed
