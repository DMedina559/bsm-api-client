from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.purge_plugin_data_response import PurgePluginDataResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    plugin_name: str,
    *,
    dry_run: bool | Unset = True,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    params["dry_run"] = dry_run


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/storage/plugins/{plugin_name}/data".format(plugin_name=quote(str(plugin_name), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | PurgePluginDataResponse | None:
    if response.status_code == 200:
        response_200 = PurgePluginDataResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | PurgePluginDataResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    dry_run: bool | Unset = True,

) -> Response[ErrorEnvelope | PurgePluginDataResponse]:
    """Purge Plugin Data
    
     Preview or delete a plugin's data directory (requires step-up auth for active plugins).
    
    :param plugin_name: Value supplied to the operation.
    :param dry_run: Preview files and bytes to be deleted without removing data.
    :param Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        plugin_name=plugin_name,
dry_run=dry_run,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    dry_run: bool | Unset = True,

) -> ErrorEnvelope | PurgePluginDataResponse | None:
    """Purge Plugin Data
    
     Preview or delete a plugin's data directory (requires step-up auth for active plugins).
    
    :param plugin_name: Value supplied to the operation.
    :param dry_run: Preview files and bytes to be deleted without removing data.
    :param Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | PurgePluginDataResponse"""


    return sync_detailed(
        plugin_name=plugin_name,
client=client,
dry_run=dry_run,

    ).parsed

async def asyncio_detailed(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    dry_run: bool | Unset = True,

) -> Response[ErrorEnvelope | PurgePluginDataResponse]:
    """Purge Plugin Data
    
     Preview or delete a plugin's data directory (requires step-up auth for active plugins).
    
    :param plugin_name: Value supplied to the operation.
    :param dry_run: Preview files and bytes to be deleted without removing data.
    :param Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        plugin_name=plugin_name,
dry_run=dry_run,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    dry_run: bool | Unset = True,

) -> ErrorEnvelope | PurgePluginDataResponse | None:
    """Purge Plugin Data
    
     Preview or delete a plugin's data directory (requires step-up auth for active plugins).
    
    :param plugin_name: Value supplied to the operation.
    :param dry_run: Preview files and bytes to be deleted without removing data.
    :param Default: True.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | PurgePluginDataResponse"""


    return (await asyncio_detailed(
        plugin_name=plugin_name,
client=client,
dry_run=dry_run,

    )).parsed
