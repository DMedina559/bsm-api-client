from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error_envelope import ErrorEnvelope
from ...models.rotate_host_credential_credential_kind import RotateHostCredentialCredentialKind
from ...models.rotate_host_credential_response import RotateHostCredentialResponse
from typing import cast



def _get_kwargs(
    credential_kind: RotateHostCredentialCredentialKind,

) -> dict[str, Any]:
    

    

    

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/credentials/host/{credential_kind}/rotate".format(credential_kind=quote(str(credential_kind), safe=""),),
    }


    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> ErrorEnvelope | RotateHostCredentialResponse | None:
    if response.status_code == 200:
        response_200 = RotateHostCredentialResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[ErrorEnvelope | RotateHostCredentialResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    credential_kind: RotateHostCredentialCredentialKind,
    *,
    client: AuthenticatedClient,

) -> Response[ErrorEnvelope | RotateHostCredentialResponse]:
    """Post Rotate Host Credential
    
     Rotate a host credential (``jwt``, ``mfa``, or ``backup``) with step-up verification.
    
    :param credential_kind: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        credential_kind=credential_kind,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    credential_kind: RotateHostCredentialCredentialKind,
    *,
    client: AuthenticatedClient,

) -> ErrorEnvelope | RotateHostCredentialResponse | None:
    """Post Rotate Host Credential
    
     Rotate a host credential (``jwt``, ``mfa``, or ``backup``) with step-up verification.
    
    :param credential_kind: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | RotateHostCredentialResponse"""


    return sync_detailed(
        credential_kind=credential_kind,
client=client,

    ).parsed

async def asyncio_detailed(
    credential_kind: RotateHostCredentialCredentialKind,
    *,
    client: AuthenticatedClient,

) -> Response[ErrorEnvelope | RotateHostCredentialResponse]:
    """Post Rotate Host Credential
    
     Rotate a host credential (``jwt``, ``mfa``, or ``backup``) with step-up verification.
    
    :param credential_kind: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        credential_kind=credential_kind,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    credential_kind: RotateHostCredentialCredentialKind,
    *,
    client: AuthenticatedClient,

) -> ErrorEnvelope | RotateHostCredentialResponse | None:
    """Post Rotate Host Credential
    
     Rotate a host credential (``jwt``, ``mfa``, or ``backup``) with step-up verification.
    
    :param credential_kind: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: ErrorEnvelope | RotateHostCredentialResponse"""


    return (await asyncio_detailed(
        credential_kind=credential_kind,
client=client,

    )).parsed
