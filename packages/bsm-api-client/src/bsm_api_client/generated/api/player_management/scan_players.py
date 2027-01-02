from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.scan_and_update_player_db_response import ScanAndUpdatePlayerDbResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    *,
    include_allowlist: bool | Unset = True,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    params["include_allowlist"] = include_allowlist


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/api/v1/players/scan",
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | ScanAndUpdatePlayerDbResponse | None:
    if response.status_code == 200:
        response_200 = ScanAndUpdatePlayerDbResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | ScanAndUpdatePlayerDbResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    include_allowlist: bool | Unset = True,

) -> Response[ErrorEnvelope | ScanAndUpdatePlayerDbResponse]:
    """Put Scan Players
    
     Scans all server logs (and optionally allowlists) to discover and update the central player
    database.
    
    :param include_allowlist: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        include_allowlist=include_allowlist,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    include_allowlist: bool | Unset = True,

) -> ErrorEnvelope | ScanAndUpdatePlayerDbResponse | None:
    """Put Scan Players
    
     Scans all server logs (and optionally allowlists) to discover and update the central player
    database.
    
    :param include_allowlist: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | ScanAndUpdatePlayerDbResponse"""


    return sync_detailed(
        client=client,
include_allowlist=include_allowlist,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    include_allowlist: bool | Unset = True,

) -> Response[ErrorEnvelope | ScanAndUpdatePlayerDbResponse]:
    """Put Scan Players
    
     Scans all server logs (and optionally allowlists) to discover and update the central player
    database.
    
    :param include_allowlist: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        include_allowlist=include_allowlist,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    include_allowlist: bool | Unset = True,

) -> ErrorEnvelope | ScanAndUpdatePlayerDbResponse | None:
    """Put Scan Players
    
     Scans all server logs (and optionally allowlists) to discover and update the central player
    database.
    
    :param include_allowlist: Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | ScanAndUpdatePlayerDbResponse"""


    return (await asyncio_detailed(
        client=client,
include_allowlist=include_allowlist,

    )).parsed
