from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.body_upload_custom_zip import BodyUploadCustomZip
from ...models.custom_zip_upload_response import CustomZipUploadResponse
from ...models.error_envelope import ErrorEnvelope
from ...types import UNSET, Unset
from typing import cast



def _get_kwargs(
    *,
    body: BodyUploadCustomZip,
    overwrite: bool | Unset = False,

) -> dict[str, Any]:
    headers: dict[str, Any] = {}


    

    params: dict[str, Any] = {}

    params["overwrite"] = overwrite


    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}


    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/downloads/custom/upload",
        "params": params,
    }

    _kwargs["files"] = body.to_multipart()


    _kwargs["headers"] = headers
    return _kwargs



def _parse_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> CustomZipUploadResponse | ErrorEnvelope | None:
    if response.status_code == 200:
        response_200 = CustomZipUploadResponse.from_dict(response.json())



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


def _build_response(*, client: AuthenticatedClient | Client, response: httpx.Response) -> Response[CustomZipUploadResponse | ErrorEnvelope]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: BodyUploadCustomZip,
    overwrite: bool | Unset = False,

) -> Response[CustomZipUploadResponse | ErrorEnvelope]:
    """Post Upload Custom Zip
    
     Stream and validate a custom Bedrock server installer ZIP into ``paths.downloads/custom``.
    
    :param overwrite: Overwrite an existing custom ZIP with the same filename.
    :param Default: False.
    :param body: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        body=body,
overwrite=overwrite,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    *,
    client: AuthenticatedClient,
    body: BodyUploadCustomZip,
    overwrite: bool | Unset = False,

) -> CustomZipUploadResponse | ErrorEnvelope | None:
    """Post Upload Custom Zip
    
     Stream and validate a custom Bedrock server installer ZIP into ``paths.downloads/custom``.
    
    :param overwrite: Overwrite an existing custom ZIP with the same filename.
    :param Default: False.
    :param body: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: CustomZipUploadResponse | ErrorEnvelope"""


    return sync_detailed(
        client=client,
body=body,
overwrite=overwrite,

    ).parsed

async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: BodyUploadCustomZip,
    overwrite: bool | Unset = False,

) -> Response[CustomZipUploadResponse | ErrorEnvelope]:
    """Post Upload Custom Zip
    
     Stream and validate a custom Bedrock server installer ZIP into ``paths.downloads/custom``.
    
    :param overwrite: Overwrite an existing custom ZIP with the same filename.
    :param Default: False.
    :param body: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: The parsed response."""


    kwargs = _get_kwargs(
        body=body,
overwrite=overwrite,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    *,
    client: AuthenticatedClient,
    body: BodyUploadCustomZip,
    overwrite: bool | Unset = False,

) -> CustomZipUploadResponse | ErrorEnvelope | None:
    """Post Upload Custom Zip
    
     Stream and validate a custom Bedrock server installer ZIP into ``paths.downloads/custom``.
    
    :param overwrite: Overwrite an existing custom ZIP with the same filename.
    :param Default: False.
    :param body: Value supplied to the operation.
    
    :raises errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
    :raises httpx.TimeoutException: If the request takes longer than Client.timeout.
    
    :returns: CustomZipUploadResponse | ErrorEnvelope"""


    return (await asyncio_detailed(
        client=client,
body=body,
overwrite=overwrite,

    )).parsed
