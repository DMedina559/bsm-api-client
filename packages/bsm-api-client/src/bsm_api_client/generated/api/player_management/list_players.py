from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.get_all_known_players_response import GetAllKnownPlayersResponse
from ...models.list_players_sort_type_0 import ListPlayersSortType0
from ...models.list_players_status_type_0 import ListPlayersStatusType0
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    *,
    q: None | str | Unset = UNSET,
    status: ListPlayersStatusType0 | None | Unset = UNSET,
    group_id: int | None | Unset = UNSET,
    server_name: None | str | Unset = UNSET,
    linked_only: bool | Unset = False,
    sort: ListPlayersSortType0 | None | Unset = UNSET,
    limit: int | None | Unset = UNSET,
    offset: int | Unset = 0,

) -> dict[str, Any]:
    

    

    params: dict[str, Any] = {}

    json_q: None | str | Unset
    if isinstance(q, Unset):
        json_q = UNSET
    else:
        json_q = q
    params["q"] = json_q

    json_status: None | str | Unset
    if isinstance(status, Unset):
        json_status = UNSET
    elif isinstance(status, ListPlayersStatusType0):
        json_status = status.value
    else:
        json_status = status
    params["status"] = json_status

    json_group_id: int | None | Unset
    if isinstance(group_id, Unset):
        json_group_id = UNSET
    else:
        json_group_id = group_id
    params["group_id"] = json_group_id

    json_server_name: None | str | Unset
    if isinstance(server_name, Unset):
        json_server_name = UNSET
    else:
        json_server_name = server_name
    params["server_name"] = json_server_name

    params["linked_only"] = linked_only

    json_sort: None | str | Unset
    if isinstance(sort, Unset):
        json_sort = UNSET
    elif isinstance(sort, ListPlayersSortType0):
        json_sort = sort.value
    else:
        json_sort = sort
    params["sort"] = json_sort

    json_limit: int | None | Unset
    if isinstance(limit, Unset):
        json_limit = UNSET
    else:
        json_limit = limit
    params["limit"] = json_limit

    params["offset"] = offset


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/players/get",
        "params": params,
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | GetAllKnownPlayersResponse | None:
    if response.status_code == 200:
        response_200 = GetAllKnownPlayersResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | GetAllKnownPlayersResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    q: None | str | Unset = UNSET,
    status: ListPlayersStatusType0 | None | Unset = UNSET,
    group_id: int | None | Unset = UNSET,
    server_name: None | str | Unset = UNSET,
    linked_only: bool | Unset = False,
    sort: ListPlayersSortType0 | None | Unset = UNSET,
    limit: int | None | Unset = UNSET,
    offset: int | Unset = 0,

) -> Response[ErrorEnvelope | GetAllKnownPlayersResponse]:
    """Get All Players
    
     Return known and pending players with optional search, filtering, sorting, and pagination.
    
    :param q: Value supplied to the operation.
    :param status: Value supplied to the operation.
    :param group_id: Value supplied to the operation.
    :param server_name: Value supplied to the operation.
    :param linked_only: Default: False.
    :param sort: Value supplied to the operation.
    :param limit: Value supplied to the operation.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        q=q,
status=status,
group_id=group_id,
server_name=server_name,
linked_only=linked_only,
sort=sort,
limit=limit,
offset=offset,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    q: None | str | Unset = UNSET,
    status: ListPlayersStatusType0 | None | Unset = UNSET,
    group_id: int | None | Unset = UNSET,
    server_name: None | str | Unset = UNSET,
    linked_only: bool | Unset = False,
    sort: ListPlayersSortType0 | None | Unset = UNSET,
    limit: int | None | Unset = UNSET,
    offset: int | Unset = 0,

) -> ErrorEnvelope | GetAllKnownPlayersResponse | None:
    """Get All Players
    
     Return known and pending players with optional search, filtering, sorting, and pagination.
    
    :param q: Value supplied to the operation.
    :param status: Value supplied to the operation.
    :param group_id: Value supplied to the operation.
    :param server_name: Value supplied to the operation.
    :param linked_only: Default: False.
    :param sort: Value supplied to the operation.
    :param limit: Value supplied to the operation.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetAllKnownPlayersResponse"""


    return sync_detailed(
        client=client,
q=q,
status=status,
group_id=group_id,
server_name=server_name,
linked_only=linked_only,
sort=sort,
limit=limit,
offset=offset,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    q: None | str | Unset = UNSET,
    status: ListPlayersStatusType0 | None | Unset = UNSET,
    group_id: int | None | Unset = UNSET,
    server_name: None | str | Unset = UNSET,
    linked_only: bool | Unset = False,
    sort: ListPlayersSortType0 | None | Unset = UNSET,
    limit: int | None | Unset = UNSET,
    offset: int | Unset = 0,

) -> Response[ErrorEnvelope | GetAllKnownPlayersResponse]:
    """Get All Players
    
     Return known and pending players with optional search, filtering, sorting, and pagination.
    
    :param q: Value supplied to the operation.
    :param status: Value supplied to the operation.
    :param group_id: Value supplied to the operation.
    :param server_name: Value supplied to the operation.
    :param linked_only: Default: False.
    :param sort: Value supplied to the operation.
    :param limit: Value supplied to the operation.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        q=q,
status=status,
group_id=group_id,
server_name=server_name,
linked_only=linked_only,
sort=sort,
limit=limit,
offset=offset,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    q: None | str | Unset = UNSET,
    status: ListPlayersStatusType0 | None | Unset = UNSET,
    group_id: int | None | Unset = UNSET,
    server_name: None | str | Unset = UNSET,
    linked_only: bool | Unset = False,
    sort: ListPlayersSortType0 | None | Unset = UNSET,
    limit: int | None | Unset = UNSET,
    offset: int | Unset = 0,

) -> ErrorEnvelope | GetAllKnownPlayersResponse | None:
    """Get All Players
    
     Return known and pending players with optional search, filtering, sorting, and pagination.
    
    :param q: Value supplied to the operation.
    :param status: Value supplied to the operation.
    :param group_id: Value supplied to the operation.
    :param server_name: Value supplied to the operation.
    :param linked_only: Default: False.
    :param sort: Value supplied to the operation.
    :param limit: Value supplied to the operation.
    :param offset: Default: 0.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | GetAllKnownPlayersResponse"""


    return (await asyncio_detailed(
        client=client,
q=q,
status=status,
group_id=group_id,
server_name=server_name,
linked_only=linked_only,
sort=sort,
limit=limit,
offset=offset,

    )).parsed
