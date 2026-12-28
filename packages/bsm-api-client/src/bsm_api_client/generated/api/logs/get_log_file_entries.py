from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_log_file_entries_order import GetLogFileEntriesOrder
from ...models.get_log_file_entries_scope import GetLogFileEntriesScope
from ...models.log_entries_page_response import LogEntriesPageResponse
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    filename: str,
    *,
    scope: GetLogFileEntriesScope | Unset = GetLogFileEntriesScope.APP,
    server_name: None | str | Unset = UNSET,
    levels: list[str] | None | Unset = UNSET,
    logger: None | str | Unset = UNSET,
    entry_server: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,
    order: GetLogFileEntriesOrder | Unset = GetLogFileEntriesOrder.DESC,
    offset: int | Unset = 0,
    limit: int | Unset = 200,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    json_scope: str | Unset = UNSET
    if not isinstance(scope, Unset):
        json_scope = scope.value

    params["scope"] = json_scope

    json_server_name: None | str | Unset
    if isinstance(server_name, Unset):
        json_server_name = UNSET
    else:
        json_server_name = server_name
    params["server_name"] = json_server_name

    json_levels: list[str] | None | Unset
    if isinstance(levels, Unset):
        json_levels = UNSET
    elif isinstance(levels, list):
        json_levels = levels


    else:
        json_levels = levels
    params["levels"] = json_levels

    json_logger: None | str | Unset
    if isinstance(logger, Unset):
        json_logger = UNSET
    else:
        json_logger = logger
    params["logger"] = json_logger

    json_entry_server: None | str | Unset
    if isinstance(entry_server, Unset):
        json_entry_server = UNSET
    else:
        json_entry_server = entry_server
    params["entry_server"] = json_entry_server

    json_search: None | str | Unset
    if isinstance(search, Unset):
        json_search = UNSET
    else:
        json_search = search
    params["search"] = json_search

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

    json_order: str | Unset = UNSET
    if not isinstance(order, Unset):
        json_order = order.value

    params["order"] = json_order

    params["offset"] = offset

    params["limit"] = limit


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/logs/files/{filename}/entries".format(filename=quote(str(filename), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | LogEntriesPageResponse | None:
    if response.status_code == 200:
        response_200 = LogEntriesPageResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | LogEntriesPageResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    filename: str,
    *,
    client: AuthenticatedClient,
    scope: GetLogFileEntriesScope | Unset = GetLogFileEntriesScope.APP,
    server_name: None | str | Unset = UNSET,
    levels: list[str] | None | Unset = UNSET,
    logger: None | str | Unset = UNSET,
    entry_server: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,
    order: GetLogFileEntriesOrder | Unset = GetLogFileEntriesOrder.DESC,
    offset: int | Unset = 0,
    limit: int | Unset = 200,

) -> Response[ErrorEnvelope | LogEntriesPageResponse]:
    """Get Log File Entries
    
     Parse and filter structured entries from a specific log file.
    
    :param filename: Value supplied to the operation.
    :param scope: Default: GetLogFileEntriesScope.APP.
    :param server_name: Value supplied to the operation.
    :param levels: Value supplied to the operation.
    :param logger: Value supplied to the operation.
    :param entry_server: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    :param order: Default: GetLogFileEntriesOrder.DESC.
    :param offset: Default: 0.
    :param limit: Default: 200.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        filename=filename,
scope=scope,
server_name=server_name,
levels=levels,
logger=logger,
entry_server=entry_server,
search=search,
since=since,
until=until,
order=order,
offset=offset,
limit=limit,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    filename: str,
    *,
    client: AuthenticatedClient,
    scope: GetLogFileEntriesScope | Unset = GetLogFileEntriesScope.APP,
    server_name: None | str | Unset = UNSET,
    levels: list[str] | None | Unset = UNSET,
    logger: None | str | Unset = UNSET,
    entry_server: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,
    order: GetLogFileEntriesOrder | Unset = GetLogFileEntriesOrder.DESC,
    offset: int | Unset = 0,
    limit: int | Unset = 200,

) -> ErrorEnvelope | LogEntriesPageResponse | None:
    """Get Log File Entries
    
     Parse and filter structured entries from a specific log file.
    
    :param filename: Value supplied to the operation.
    :param scope: Default: GetLogFileEntriesScope.APP.
    :param server_name: Value supplied to the operation.
    :param levels: Value supplied to the operation.
    :param logger: Value supplied to the operation.
    :param entry_server: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    :param order: Default: GetLogFileEntriesOrder.DESC.
    :param offset: Default: 0.
    :param limit: Default: 200.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | LogEntriesPageResponse"""


    return sync_detailed(
        filename=filename,
client=client,
scope=scope,
server_name=server_name,
levels=levels,
logger=logger,
entry_server=entry_server,
search=search,
since=since,
until=until,
order=order,
offset=offset,
limit=limit,

    ).parsed

async def asyncio_detailed(
    filename: str,
    *,
    client: AuthenticatedClient,
    scope: GetLogFileEntriesScope | Unset = GetLogFileEntriesScope.APP,
    server_name: None | str | Unset = UNSET,
    levels: list[str] | None | Unset = UNSET,
    logger: None | str | Unset = UNSET,
    entry_server: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,
    order: GetLogFileEntriesOrder | Unset = GetLogFileEntriesOrder.DESC,
    offset: int | Unset = 0,
    limit: int | Unset = 200,

) -> Response[ErrorEnvelope | LogEntriesPageResponse]:
    """Get Log File Entries
    
     Parse and filter structured entries from a specific log file.
    
    :param filename: Value supplied to the operation.
    :param scope: Default: GetLogFileEntriesScope.APP.
    :param server_name: Value supplied to the operation.
    :param levels: Value supplied to the operation.
    :param logger: Value supplied to the operation.
    :param entry_server: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    :param order: Default: GetLogFileEntriesOrder.DESC.
    :param offset: Default: 0.
    :param limit: Default: 200.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        filename=filename,
scope=scope,
server_name=server_name,
levels=levels,
logger=logger,
entry_server=entry_server,
search=search,
since=since,
until=until,
order=order,
offset=offset,
limit=limit,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    filename: str,
    *,
    client: AuthenticatedClient,
    scope: GetLogFileEntriesScope | Unset = GetLogFileEntriesScope.APP,
    server_name: None | str | Unset = UNSET,
    levels: list[str] | None | Unset = UNSET,
    logger: None | str | Unset = UNSET,
    entry_server: None | str | Unset = UNSET,
    search: None | str | Unset = UNSET,
    since: None | str | Unset = UNSET,
    until: None | str | Unset = UNSET,
    order: GetLogFileEntriesOrder | Unset = GetLogFileEntriesOrder.DESC,
    offset: int | Unset = 0,
    limit: int | Unset = 200,

) -> ErrorEnvelope | LogEntriesPageResponse | None:
    """Get Log File Entries
    
     Parse and filter structured entries from a specific log file.
    
    :param filename: Value supplied to the operation.
    :param scope: Default: GetLogFileEntriesScope.APP.
    :param server_name: Value supplied to the operation.
    :param levels: Value supplied to the operation.
    :param logger: Value supplied to the operation.
    :param entry_server: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param since: Value supplied to the operation.
    :param until: Value supplied to the operation.
    :param order: Default: GetLogFileEntriesOrder.DESC.
    :param offset: Default: 0.
    :param limit: Default: 200.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | LogEntriesPageResponse"""


    return (await asyncio_detailed(
        filename=filename,
client=client,
scope=scope,
server_name=server_name,
levels=levels,
logger=logger,
entry_server=entry_server,
search=search,
since=since,
until=until,
order=order,
offset=offset,
limit=limit,

    )).parsed
