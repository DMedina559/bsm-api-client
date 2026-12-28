from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.log_raw_search_response import LogRawSearchResponse
from ...models.search_log_file_scope import SearchLogFileScope
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    filename: str,
    *,
    search: str,
    scope: SearchLogFileScope | Unset = SearchLogFileScope.SERVER,
    server_name: None | str | Unset = UNSET,
    max_matches: int | Unset = 500,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    params["search"] = search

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

    params["max_matches"] = max_matches


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/logs/files/{filename}/search".format(filename=quote(str(filename), safe=""),),
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | LogRawSearchResponse | None:
    if response.status_code == 200:
        response_200 = LogRawSearchResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | LogRawSearchResponse]:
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
    search: str,
    scope: SearchLogFileScope | Unset = SearchLogFileScope.SERVER,
    server_name: None | str | Unset = UNSET,
    max_matches: int | Unset = 500,

) -> Response[ErrorEnvelope | LogRawSearchResponse]:
    """Search Log File
    
     Search a raw application or server log file case-insensitively.
    
    :param filename: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param scope: Default: SearchLogFileScope.SERVER.
    :param server_name: Value supplied to the operation.
    :param max_matches: Default: 500.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        filename=filename,
search=search,
scope=scope,
server_name=server_name,
max_matches=max_matches,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    filename: str,
    *,
    client: AuthenticatedClient,
    search: str,
    scope: SearchLogFileScope | Unset = SearchLogFileScope.SERVER,
    server_name: None | str | Unset = UNSET,
    max_matches: int | Unset = 500,

) -> ErrorEnvelope | LogRawSearchResponse | None:
    """Search Log File
    
     Search a raw application or server log file case-insensitively.
    
    :param filename: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param scope: Default: SearchLogFileScope.SERVER.
    :param server_name: Value supplied to the operation.
    :param max_matches: Default: 500.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | LogRawSearchResponse"""


    return sync_detailed(
        filename=filename,
client=client,
search=search,
scope=scope,
server_name=server_name,
max_matches=max_matches,

    ).parsed

async def asyncio_detailed(
    filename: str,
    *,
    client: AuthenticatedClient,
    search: str,
    scope: SearchLogFileScope | Unset = SearchLogFileScope.SERVER,
    server_name: None | str | Unset = UNSET,
    max_matches: int | Unset = 500,

) -> Response[ErrorEnvelope | LogRawSearchResponse]:
    """Search Log File
    
     Search a raw application or server log file case-insensitively.
    
    :param filename: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param scope: Default: SearchLogFileScope.SERVER.
    :param server_name: Value supplied to the operation.
    :param max_matches: Default: 500.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        filename=filename,
search=search,
scope=scope,
server_name=server_name,
max_matches=max_matches,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    filename: str,
    *,
    client: AuthenticatedClient,
    search: str,
    scope: SearchLogFileScope | Unset = SearchLogFileScope.SERVER,
    server_name: None | str | Unset = UNSET,
    max_matches: int | Unset = 500,

) -> ErrorEnvelope | LogRawSearchResponse | None:
    """Search Log File
    
     Search a raw application or server log file case-insensitively.
    
    :param filename: Value supplied to the operation.
    :param search: Value supplied to the operation.
    :param scope: Default: SearchLogFileScope.SERVER.
    :param server_name: Value supplied to the operation.
    :param max_matches: Default: 500.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | LogRawSearchResponse"""


    return (await asyncio_detailed(
        filename=filename,
client=client,
search=search,
scope=scope,
server_name=server_name,
max_matches=max_matches,

    )).parsed
