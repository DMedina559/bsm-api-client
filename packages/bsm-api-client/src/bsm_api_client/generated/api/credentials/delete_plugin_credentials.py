from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.delete_plugin_credentials_response import DeletePluginCredentialsResponse
from ...models.error_envelope import ErrorEnvelope
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    plugin_name: str,
    *,
    field: None | str | Unset = UNSET,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    json_field: None | str | Unset
    if isinstance(field, Unset):
        json_field = UNSET
    else:
        json_field = field
    params["field"] = json_field


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/credentials/plugins/{plugin_name}".format(plugin_name=quote(str(plugin_name), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> DeletePluginCredentialsResponse | ErrorEnvelope | None:
    if response.status_code == 200:
        response_200 = DeletePluginCredentialsResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[DeletePluginCredentialsResponse | ErrorEnvelope]:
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
    field: None | str | Unset = UNSET,

) -> Response[DeletePluginCredentialsResponse | ErrorEnvelope]:
    """Delete Plugin Credentials
    
     Delete all managed credentials or a single credential field for a plugin.
    
    :param plugin_name: Value supplied to the operation.
    :param field: Optional single credential field to remove; omit to delete all managed credentials.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        plugin_name=plugin_name,
field=field,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    field: None | str | Unset = UNSET,

) -> DeletePluginCredentialsResponse | ErrorEnvelope | None:
    """Delete Plugin Credentials
    
     Delete all managed credentials or a single credential field for a plugin.
    
    :param plugin_name: Value supplied to the operation.
    :param field: Optional single credential field to remove; omit to delete all managed credentials.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: DeletePluginCredentialsResponse | ErrorEnvelope"""


    return sync_detailed(
        plugin_name=plugin_name,
client=client,
field=field,

    ).parsed

async def asyncio_detailed(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    field: None | str | Unset = UNSET,

) -> Response[DeletePluginCredentialsResponse | ErrorEnvelope]:
    """Delete Plugin Credentials
    
     Delete all managed credentials or a single credential field for a plugin.
    
    :param plugin_name: Value supplied to the operation.
    :param field: Optional single credential field to remove; omit to delete all managed credentials.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        plugin_name=plugin_name,
field=field,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    plugin_name: str,
    *,
    client: AuthenticatedClient,
    field: None | str | Unset = UNSET,

) -> DeletePluginCredentialsResponse | ErrorEnvelope | None:
    """Delete Plugin Credentials
    
     Delete all managed credentials or a single credential field for a plugin.
    
    :param plugin_name: Value supplied to the operation.
    :param field: Optional single credential field to remove; omit to delete all managed credentials.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: DeletePluginCredentialsResponse | ErrorEnvelope"""


    return (await asyncio_detailed(
        plugin_name=plugin_name,
client=client,
field=field,

    )).parsed
