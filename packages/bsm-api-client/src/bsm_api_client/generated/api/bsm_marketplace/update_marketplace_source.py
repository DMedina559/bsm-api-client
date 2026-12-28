from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.marketplace_source_response import MarketplaceSourceResponse
from ...models.marketplace_source_update_payload import MarketplaceSourceUpdatePayload
from typing import cast



def _get_kwargs(
    source_id: str,
    *,
    body: MarketplaceSourceUpdatePayload,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}


    

    

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api/v1/marketplace/sources/{source_id}".format(source_id=quote(str(source_id), safe=""),),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | MarketplaceSourceResponse | None:
    if response.status_code == 200:
        response_200 = MarketplaceSourceResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | MarketplaceSourceResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    source_id: str,
    *,
    client: AuthenticatedClient,
    body: MarketplaceSourceUpdatePayload,

) -> Response[ErrorEnvelope | MarketplaceSourceResponse]:
    """Patch Update Marketplace Source
    
     Update an existing BSM Marketplace source configuration or credentials.
    
    :param source_id: Value supplied to the operation.
    :param body: Request payload for updating an existing BSM Marketplace source.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        source_id=source_id,
body=body,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    source_id: str,
    *,
    client: AuthenticatedClient,
    body: MarketplaceSourceUpdatePayload,

) -> ErrorEnvelope | MarketplaceSourceResponse | None:
    """Patch Update Marketplace Source
    
     Update an existing BSM Marketplace source configuration or credentials.
    
    :param source_id: Value supplied to the operation.
    :param body: Request payload for updating an existing BSM Marketplace source.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | MarketplaceSourceResponse"""


    return sync_detailed(
        source_id=source_id,
client=client,
body=body,

    ).parsed

async def asyncio_detailed(
    source_id: str,
    *,
    client: AuthenticatedClient,
    body: MarketplaceSourceUpdatePayload,

) -> Response[ErrorEnvelope | MarketplaceSourceResponse]:
    """Patch Update Marketplace Source
    
     Update an existing BSM Marketplace source configuration or credentials.
    
    :param source_id: Value supplied to the operation.
    :param body: Request payload for updating an existing BSM Marketplace source.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        source_id=source_id,
body=body,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    source_id: str,
    *,
    client: AuthenticatedClient,
    body: MarketplaceSourceUpdatePayload,

) -> ErrorEnvelope | MarketplaceSourceResponse | None:
    """Patch Update Marketplace Source
    
     Update an existing BSM Marketplace source configuration or credentials.
    
    :param source_id: Value supplied to the operation.
    :param body: Request payload for updating an existing BSM Marketplace source.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | MarketplaceSourceResponse"""


    return (await asyncio_detailed(
        source_id=source_id,
client=client,
body=body,

    )).parsed
