from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_marketplace_catalog_kind_type_0 import GetMarketplaceCatalogKindType0
from ...models.marketplace_catalog_response import MarketplaceCatalogResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    *,
    source_id: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    kind: GetMarketplaceCatalogKindType0 | None | Unset = UNSET,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    json_source_id: None | str | Unset
    if isinstance(source_id, Unset):
        json_source_id = UNSET
    else:
        json_source_id = source_id
    params["source_id"] = json_source_id

    json_search: None | str | Unset
    if isinstance(search, Unset):
        json_search = UNSET
    else:
        json_search = search
    params["search"] = json_search

    json_kind: None | str | Unset
    if isinstance(kind, Unset):
        json_kind = UNSET
    elif isinstance(kind, GetMarketplaceCatalogKindType0):
        json_kind = kind.value
    else:
        json_kind = kind
    params["kind"] = json_kind


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/marketplace/catalog",
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | MarketplaceCatalogResponse | None:
    if response.status_code == 200:
        response_200 = MarketplaceCatalogResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | MarketplaceCatalogResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    source_id: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    kind: GetMarketplaceCatalogKindType0 | None | Unset = UNSET,

) -> Response[ErrorEnvelope | MarketplaceCatalogResponse]:
    """Get Marketplace Catalog
    
     Return the aggregated BSM Marketplace catalog enriched with install/update status.
    
    :param source_id: Optional source ID to filter marketplace entries.
    :param search: Optional text search across name, author, description, and tags.
    :param kind: Optional item kind filter ('plugin' or 'theme').
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        source_id=source_id,
search=search,
kind=kind,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    source_id: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    kind: GetMarketplaceCatalogKindType0 | None | Unset = UNSET,

) -> ErrorEnvelope | MarketplaceCatalogResponse | None:
    """Get Marketplace Catalog
    
     Return the aggregated BSM Marketplace catalog enriched with install/update status.
    
    :param source_id: Optional source ID to filter marketplace entries.
    :param search: Optional text search across name, author, description, and tags.
    :param kind: Optional item kind filter ('plugin' or 'theme').
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | MarketplaceCatalogResponse"""


    return sync_detailed(
        client=client,
source_id=source_id,
search=search,
kind=kind,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    source_id: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    kind: GetMarketplaceCatalogKindType0 | None | Unset = UNSET,

) -> Response[ErrorEnvelope | MarketplaceCatalogResponse]:
    """Get Marketplace Catalog
    
     Return the aggregated BSM Marketplace catalog enriched with install/update status.
    
    :param source_id: Optional source ID to filter marketplace entries.
    :param search: Optional text search across name, author, description, and tags.
    :param kind: Optional item kind filter ('plugin' or 'theme').
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        source_id=source_id,
search=search,
kind=kind,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    source_id: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    kind: GetMarketplaceCatalogKindType0 | None | Unset = UNSET,

) -> ErrorEnvelope | MarketplaceCatalogResponse | None:
    """Get Marketplace Catalog
    
     Return the aggregated BSM Marketplace catalog enriched with install/update status.
    
    :param source_id: Optional source ID to filter marketplace entries.
    :param search: Optional text search across name, author, description, and tags.
    :param kind: Optional item kind filter ('plugin' or 'theme').
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | MarketplaceCatalogResponse"""


    return (await asyncio_detailed(
        client=client,
source_id=source_id,
search=search,
kind=kind,

    )).parsed
