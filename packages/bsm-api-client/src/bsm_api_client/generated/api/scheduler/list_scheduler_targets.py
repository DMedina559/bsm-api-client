from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.list_target_options_response import ListTargetOptionsResponse
from typing import cast



def _get_kwargs(
    resource_type: str,

) -> dict[str, Any]:
    

    

    

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/scheduler/targets/{resource_type}".format(resource_type=quote(str(resource_type), safe=""),),
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | ListTargetOptionsResponse | None:
    if response.status_code == 200:
        response_200 = ListTargetOptionsResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | ListTargetOptionsResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    resource_type: str,
    *,
    client: AuthenticatedClient,

) -> Response[ErrorEnvelope | ListTargetOptionsResponse]:
    """List Scheduler Targets
    
     Enumerate selectable options for a registered target resource adapter.
    
    :param resource_type: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        resource_type=resource_type,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    resource_type: str,
    *,
    client: AuthenticatedClient,

) -> ErrorEnvelope | ListTargetOptionsResponse | None:
    """List Scheduler Targets
    
     Enumerate selectable options for a registered target resource adapter.
    
    :param resource_type: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | ListTargetOptionsResponse"""


    return sync_detailed(
        resource_type=resource_type,
client=client,

    ).parsed

async def asyncio_detailed(
    resource_type: str,
    *,
    client: AuthenticatedClient,

) -> Response[ErrorEnvelope | ListTargetOptionsResponse]:
    """List Scheduler Targets
    
     Enumerate selectable options for a registered target resource adapter.
    
    :param resource_type: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        resource_type=resource_type,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    resource_type: str,
    *,
    client: AuthenticatedClient,

) -> ErrorEnvelope | ListTargetOptionsResponse | None:
    """List Scheduler Targets
    
     Enumerate selectable options for a registered target resource adapter.
    
    :param resource_type: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | ListTargetOptionsResponse"""


    return (await asyncio_detailed(
        resource_type=resource_type,
client=client,

    )).parsed
