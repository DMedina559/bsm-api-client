"""Runtime OpenAPI discovery and dynamic endpoint invocation."""

from __future__ import annotations

import asyncio
import copy
import logging
import re
from contextlib import asynccontextmanager
from typing import (
    TYPE_CHECKING,
    Any,
    AsyncIterator,
    Dict,
    Literal,
    Mapping,
    Optional,
    cast,
    overload,
)
from urllib.parse import quote

import httpx

from .exceptions import (
    APIError,
    AuthError,
    CannotConnectError,
    InvalidInputError,
    NotFoundError,
)
from .generated_adapter import GeneratedOperationMethods, SharedTransport
from .openapi import (
    ApiCapabilities,
    DiscoveredOperation,
    diff_schemas,
    generated_schema,
    index_operations,
    schema_fingerprint,
    serialize_headers,
    serialize_query,
)
from .validation import validate_input

_PATH_PARAMETER_RE = re.compile(r"{([^}]+)}")
_LOGGER = logging.getLogger(__name__)


class DynamicOpenAPIMixin(GeneratedOperationMethods):
    """Discover and invoke API operations unknown at package build time."""

    if TYPE_CHECKING:
        _default_headers: Mapping[str, str]
        _jwt_token: Optional[str]
        _trusted_device_token: Optional[str]
        _base_url: str
        _server_root_url: str
        _api_base_segment: str
        _api_version: str
        _api_versions: Any
        _last_api_version: Optional[str]
        _last_deprecation_warning: Optional[Dict[str, str]]
        _logged_deprecations: set[tuple[str, str, str]]
        _request_timeout: Any
        _verify_ssl: bool
        _session: Any
        _http_client: httpx.AsyncClient
        _generated_clients: Dict[bool, Any]

        _auth_lock: asyncio.Lock

        async def authenticate(self, *, otp: Optional[str] = None) -> Any: ...
        async def _handle_api_error(self, response: Any, path: str) -> Any: ...

    if TYPE_CHECKING:
        from .generated.client import AuthenticatedClient, Client

    _openapi_schema: Optional[Dict[str, Any]] = None
    _openapi_fingerprint: Optional[str] = None
    _discovered_operations: Dict[str, DiscoveredOperation]

    @property
    def schema(self) -> Optional[Mapping[str, Any]]:
        """Return the last validated OpenAPI snapshot, or None before discovery."""
        return self._openapi_schema

    @property
    def schema_fingerprint(self) -> Optional[str]:
        """Return the fingerprint of the last validated schema."""
        return self._openapi_fingerprint

    @property
    def operations(self) -> Mapping[str, DiscoveredOperation]:
        """Return discovered operations indexed by operation ID."""
        return getattr(self, "_discovered_operations", {})

    @property
    def discovered_operations(self) -> Mapping[str, DiscoveredOperation]:
        """Return the current discovered operation metadata."""
        return self.operations

    @property
    def capabilities(self) -> ApiCapabilities:
        """Describe capabilities from the current discovered contract."""
        return ApiCapabilities(self.operations)

    @property
    def plugin_operations(self) -> Mapping[str, tuple[DiscoveredOperation, ...]]:
        """Return discovered operations grouped by plugin identity."""
        return self.capabilities.plugins

    def api_diff(
        self, against: Optional[Mapping[str, Any]] = None
    ) -> Dict[str, list[str]]:
        """Compare the discovered and supplied OpenAPI contracts."""
        if self.schema is None:
            raise InvalidInputError("Discover the API before comparing schemas.")
        try:
            build_schema = generated_schema()
        except InvalidInputError:
            if against is None:
                raise
            build_schema = {"paths": {}}
        return diff_schemas(
            against if against is not None else build_schema,
            self.schema,
            generated_ids=set(index_operations(build_schema)),
        )

    async def async_get_generated_client(self) -> "AuthenticatedClient":
        """Return the shared generated client with managed authentication."""
        if not self._jwt_token:
            await self._ensure_authenticated()
        return self._generated_client(True)

    @overload
    def _generated_client(
        self, authenticated: Literal[True]
    ) -> "AuthenticatedClient": ...

    @overload
    def _generated_client(self, authenticated: Literal[False]) -> "Client": ...

    @overload
    def _generated_client(
        self, authenticated: bool
    ) -> "Client | AuthenticatedClient": ...

    def _generated_client(self, authenticated: bool) -> "Client | AuthenticatedClient":
        if getattr(self, "_closed", False):
            raise APIError("The API client is closed.")
        from .generated.client import AuthenticatedClient, Client

        clients = getattr(self, "_generated_clients", None)
        if clients is None:
            clients = self._generated_clients = {}
        if authenticated not in clients:
            kwargs: Dict[str, Any] = {
                "base_url": self._server_root_url,
                "verify_ssl": self._verify_ssl,
            }
            generated = (
                AuthenticatedClient(token=self._jwt_token or "", **kwargs)
                if authenticated
                else Client(**kwargs)
            )
            transport = httpx.AsyncClient(
                base_url=self._server_root_url,
                transport=SharedTransport(self, authenticated),
                trust_env=False,
            )
            generated.set_async_httpx_client(transport)
            clients[authenticated] = generated
            if not hasattr(self, "_generated_http_clients"):
                self._generated_http_clients = []
            self._generated_http_clients.append(transport)
        return cast("Client | AuthenticatedClient", clients[authenticated])

    async def async_discover_api(
        self, *, force: bool = False, schema: Optional[Mapping[str, Any]] = None
    ) -> Mapping[str, DiscoveredOperation]:
        """Index the live API or an explicitly supplied OpenAPI document.

        :param schema: Optional local contract. Server URLs in it are ignored;
            requests continue to use this client's configured backend.
        """
        if self._openapi_schema is not None and not force and schema is None:
            return self.operations
        if not hasattr(self, "_discovery_lock"):
            self._discovery_lock = asyncio.Lock()
        previous = self._openapi_schema
        async with self._discovery_lock:
            # Coalesce refreshes that were waiting for the same snapshot.
            if (
                schema is None
                and self._openapi_schema is not None
                and (not force or self._openapi_schema is not previous)
            ):
                return self.operations
            schema = (
                copy.deepcopy(schema)
                if schema is not None
                else await self._fetch_openapi_schema()
            )
            try:
                generated_ids = set(
                    index_operations(await asyncio.to_thread(generated_schema))
                )
            except InvalidInputError:
                generated_ids = set()
            operations = index_operations(schema, generated_ids)
            fingerprint = schema_fingerprint(schema)
            # Publish only after the entire document has been validated.
            self._openapi_schema = dict(schema)
            self._openapi_fingerprint = fingerprint
            self._discovered_operations = operations
            _LOGGER.debug(
                "OpenAPI discovery completed",
                extra={
                    "operation_count": len(operations),
                    "schema_fingerprint": fingerprint,
                },
            )
            return self.operations

    async def async_refresh_api(self) -> bool:
        """Refresh discovery and return True when the server schema changed."""
        previous = self._openapi_fingerprint
        await self.async_discover_api(force=True)
        return previous is not None and previous != self._openapi_fingerprint

    async def async_call_operation(
        self,
        operation_id: str,
        *,
        path_params: Optional[Mapping[str, Any]] = None,
        query: Optional[Mapping[str, Any]] = None,
        json_data: Any = None,
        form_data: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        files: Optional[Mapping[str, Any]] = None,
        authenticated: bool = True,
        detailed: bool = False,
    ) -> Any:
        """Invoke an operation discovered from the live OpenAPI schema.

        :param detailed: Include status_code, headers and data in a response envelope.
            The default returns only the response body for compatibility.
        """
        details: Dict[str, Any] = {"detailed": True} if detailed else {}
        if not self.operations:
            await self.async_discover_api()
        try:
            operation = self.operations[operation_id]
        except KeyError as exc:
            raise NotFoundError(
                f"Unknown OpenAPI operationId {operation_id!r}. "
                "Refresh discovery to check for newly registered routes."
            ) from exc
        if json_data is not None and (form_data is not None or files):
            raise InvalidInputError("Choose either JSON or form data.")
        self._validate_operation_inputs(
            operation,
            operation_id,
            path_params,
            query,
            headers,
            json_data,
            form_data,
            files,
        )
        path = self._render_path(operation.path, path_params or {})
        path = self._normalize_api_path(path)
        query = serialize_query(operation.parameters, query or {})
        if headers is not None:
            headers = serialize_headers(operation.parameters, headers)
        content = operation.request_body.get("content", {})
        if (
            form_data is not None
            and "multipart/form-data" in content
            and "application/x-www-form-urlencoded" not in content
        ):
            return await self._dynamic_request(
                operation.method,
                path,
                query=query,
                form_data=form_data,
                files=files,
                headers=headers,
                authenticated=authenticated,
                multipart=True,
                **details,
            )
        if files:
            return await self._dynamic_request(
                operation.method,
                path,
                query=query,
                form_data=form_data,
                headers=headers,
                authenticated=authenticated,
                files=files,
                **details,
            )
        return await self._dynamic_request(
            operation.method,
            path,
            query=query,
            json_data=json_data,
            form_data=form_data,
            headers=headers,
            authenticated=authenticated,
            **details,
        )

    def _validate_operation_inputs(
        self,
        operation: DiscoveredOperation,
        operation_id: str,
        path_params: Optional[Mapping[str, Any]],
        query: Optional[Mapping[str, Any]],
        headers: Optional[Mapping[str, str]],
        json_data: Any,
        form_data: Optional[Mapping[str, Any]],
        files: Optional[Mapping[str, Any]],
    ) -> None:
        self._validate_parameters(operation, path_params, query, headers)
        content = operation.request_body.get("content", {})
        if (
            json_data is not None
            and content
            and not any(
                kind == "application/json" or kind.endswith("+json") for kind in content
            )
        ):
            raise InvalidInputError(
                f"Operation {operation_id} does not advertise a JSON request body."
            )
        if (form_data is not None or files) and content:
            expected = (
                "multipart/form-data" if files else "application/x-www-form-urlencoded"
            )
            if expected not in content and not (
                form_data is not None and "multipart/form-data" in content
            ):
                raise InvalidInputError(
                    f"Operation {operation_id} does not advertise {expected}."
                )
        if (
            operation.request_body.get("required")
            and json_data is None
            and form_data is None
            and not files
        ):
            raise InvalidInputError(
                f"Operation {operation_id} requires a request body."
            )
        if json_data is not None:
            media: Mapping[str, Any] = next(
                (
                    value
                    for kind, value in content.items()
                    if kind == "application/json" or kind.endswith("+json")
                ),
                {},
            )
            validate_input(
                self.schema or {}, media.get("schema", {}), json_data, "request body"
            )

    def _validate_parameters(self, operation, path_params, query, headers):
        supplied = {
            "path": path_params or {},
            "query": query or {},
            "header": headers or {},
        }
        for parameter in operation.parameters:
            location = parameter.get("in")
            name = parameter.get("name")
            if location == "header" and isinstance(name, str):
                name = next(
                    (key for key in supplied["header"] if key.lower() == name.lower()),
                    name,
                )
            if location == "cookie":
                raise InvalidInputError(
                    f"Cookie parameter {name} is not supported by this client."
                )
            if not isinstance(name, str):
                raise InvalidInputError("OpenAPI parameter is missing a name.")
            if (
                parameter.get("required")
                and location in supplied
                and (name not in supplied[location] or supplied[location][name] is None)
            ):
                raise InvalidInputError(
                    f"Missing required {location} parameter: {name}"
                )
            if location in supplied and name in supplied[location]:
                validate_input(
                    self.schema or {},
                    parameter.get("schema", {}),
                    supplied[location][name],
                    f"{location} parameter {name}",
                )

    async def async_call_path(
        self,
        method: str,
        path: str,
        *,
        path_params: Optional[Mapping[str, Any]] = None,
        query: Optional[Mapping[str, Any]] = None,
        json_data: Any = None,
        form_data: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
    ) -> Any:
        """Invoke a path directly, including endpoints without operationId."""
        return await self._dynamic_request(
            method.upper(),
            self._normalize_api_path(self._render_path(path, path_params or {})),
            query=query,
            json_data=json_data,
            form_data=form_data,
            headers=headers,
            authenticated=authenticated,
        )

    async def _ensure_authenticated(
        self, stale_token: Optional[str] = None, stale_generation: Optional[int] = None
    ) -> None:
        async with self._auth_lock:
            if self._jwt_token is None or (
                self._jwt_token == stale_token
                and (
                    stale_generation is None
                    or getattr(self, "_auth_generation", 0) == stale_generation
                )
            ):
                if (self._jwt_token or stale_token or "").startswith("bsm_it_"):
                    raise AuthError(
                        "Integration credential expired or revoked; replace it explicitly."
                    )
                self._jwt_token = None
                await self.authenticate()
                if not self._jwt_token:
                    raise AuthError("Authentication did not provide a token.")

    async def _fetch_openapi_schema(self) -> Dict[str, Any]:
        api_version = getattr(self, "_api_version", "v1")
        openapi_path = f"{self._api_base_segment}/{api_version}/openapi.json"
        versions = getattr(self, "_api_versions", None)
        if versions is not None:
            info = versions.versions.get(api_version)
            if info is not None and info.openapi:
                openapi_path = self._normalize_api_path(info.openapi)
        data = await self._dynamic_request("GET", openapi_path, authenticated=True)
        if not isinstance(data, dict) or not isinstance(data.get("paths"), dict):
            raise APIError("Server returned an invalid OpenAPI document.")
        return data

    def _request_headers(self, headers, raw_request, authenticated):
        result = dict(self._default_headers)
        if raw_request is not None:
            result.update(raw_request.headers)
        result.update(headers or {})
        result = {
            key: _form_value(value)
            for key, value in result.items()
            if key.lower()
            not in {"host", "content-length", "transfer-encoding", "authorization"}
        }
        if authenticated and self._jwt_token:
            result["Authorization"] = f"Bearer {self._jwt_token}"
        return result

    async def _reject_invalid_session(self, response):
        if (
            response.status_code == 401
            and response.headers.get("X-BSM-Session-Invalid") == "1"
        ):
            await response.aclose()
            raise AuthError(
                "Login session expired or revoked; sign in explicitly.",
                status_code=401,
                response_headers=dict(response.headers),
            )

    def _record_api_version_headers(self, response: httpx.Response, path: str) -> None:
        api_version = response.headers.get("X-BSM-API-Version")
        if api_version:
            self._last_api_version = api_version
        deprecation = response.headers.get("Deprecation")
        sunset = response.headers.get("Sunset")
        link = response.headers.get("Link")
        if deprecation or sunset:
            warning: Dict[str, str] = {}
            if api_version:
                warning["api_version"] = api_version
            if deprecation:
                warning["deprecation"] = deprecation
            if sunset:
                warning["sunset"] = sunset
            if link:
                warning["link"] = link
            self._last_deprecation_warning = warning
            logged = getattr(self, "_logged_deprecations", None)
            key = (api_version or path, deprecation or "", sunset or "")
            if logged is None or key not in logged:
                if logged is not None:
                    logged.add(key)
                _LOGGER.warning(
                    "Backend reported API deprecation on %s (version=%s, Deprecation=%s, Sunset=%s, Link=%s)",
                    path,
                    api_version or "unknown",
                    deprecation or "",
                    sunset or "",
                    link or "",
                )

    def _add_trusted_device_header(self, headers, path, authenticated):
        """Never disclose the remembered factor to unrelated or plugin operations."""
        api_version = getattr(self, "_api_version", "v1")
        security_paths = (
            f"{self._api_base_segment}/{api_version}/account/security",
            f"{self._api_base_segment}/account/security",
        )
        operation = httpx.URL(path)
        if (
            authenticated
            and operation.is_relative_url
            and any(
                operation.path == security_path
                or operation.path.startswith(security_path + "/")
                for security_path in security_paths
            )
            and not any(part in {".", ".."} for part in operation.path.split("/"))
            and not (self._jwt_token or "").startswith("bsm_it_")
            and getattr(self, "_trusted_device_token", None)
            and not any(key.lower() == "x-bsm-trusted-device-token" for key in headers)
        ):
            headers["X-BSM-Trusted-Device-Token"] = self._trusted_device_token

    @asynccontextmanager
    async def _open_response(
        self,
        method,
        path,
        *,
        query=None,
        json_data=None,
        form_data=None,
        headers=None,
        authenticated=True,
        is_retry=False,
        raw_request=None,
        files=None,
        multipart=False,
    ) -> AsyncIterator[httpx.Response]:
        """Own connections, authentication, and bounded replay for every transport."""
        if getattr(self, "_closed", False):
            raise APIError("The API client is closed.")
        if authenticated and not self._jwt_token:
            await self._ensure_authenticated()
        url = f"{self._server_root_url}{path if path.startswith('/') else '/' + path}"
        replayable = (
            not files
            and not multipart
            and (
                raw_request is None or isinstance(raw_request.stream, httpx.ByteStream)
            )
        )
        for attempt in range(1 if is_retry or not replayable else 2):
            token_used = self._jwt_token
            generation_used = getattr(self, "_auth_generation", 0)
            request_headers = self._request_headers(headers, raw_request, authenticated)
            self._add_trusted_device_header(request_headers, path, authenticated)
            try:
                upload: list[Any] = [
                    (
                        key,
                        (
                            entry[0],
                            (
                                UploadStream(entry[1])
                                if hasattr(entry[1], "read")
                                else entry[1]
                            ),
                            entry[2],
                        ),
                    )
                    for key, value in (files or {}).items()
                    for entry in (value if isinstance(value, list) else [value])
                ]
                if multipart or files:
                    upload[0:0] = [
                        (key, (None, _form_value(item)))
                        for key, value in (form_data or {}).items()
                        for item in (
                            value if isinstance(value, (list, tuple)) else [value]
                        )
                    ]
                raw_content = _request_content(raw_request)
                request = self._http_client.build_request(
                    method.upper(),
                    url,
                    params=(
                        raw_request.url.params.multi_items()
                        if raw_request is not None
                        else _query_values(query or {})
                    ),
                    json=json_data,
                    content=raw_content,
                    data=(
                        _query_values(form_data)
                        if form_data and not multipart and not files
                        else None
                    ),
                    files=upload or None,
                    headers=request_headers,
                )
                request.headers.pop("Authorization", None)
                if authenticated and self._jwt_token:
                    request.headers["Authorization"] = f"Bearer {self._jwt_token}"
                response = await self._http_client.send(
                    request, stream=True, follow_redirects=False, auth=None
                )
            except (httpx.HTTPError, asyncio.TimeoutError, OSError) as exc:
                raise CannotConnectError(
                    "Unable to connect to the API.", original_exception=exc
                ) from exc
            _LOGGER.debug(
                "API response received",
                extra={
                    "http_method": method.upper(),
                    "http_status": response.status_code,
                    "auth_retry": bool(attempt),
                },
            )
            self._record_api_version_headers(response, path)
            await self._reject_invalid_session(response)
            refresh = (
                response.status_code == 401
                and authenticated
                and replayable
                and attempt == 0
                and not is_retry
            )
            try:
                if not refresh:
                    await self._check_response(response, path)
                    yield response
                    return
                await response.aclose()
            finally:
                await response.aclose()
            await self._ensure_authenticated(
                stale_token=token_used, stale_generation=generation_used
            )

    async def _check_response(self, response, path):
        if response.status_code >= 400:
            await self._handle_api_error(response, path)
        if 300 <= response.status_code < 400:
            raise APIError(
                "API redirects are not followed.", status_code=response.status_code
            )

    async def _dynamic_request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[Mapping[str, Any]] = None,
        json_data: Any = None,
        authenticated: bool = True,
        form_data: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        is_retry: bool = False,
        raw_request: Optional[httpx.Request] = None,
        files: Optional[Mapping[str, Any]] = None,
        multipart: bool = False,
        detailed: bool = False,
    ) -> Any:
        async with self._open_response(
            method,
            path,
            query=query,
            json_data=json_data,
            authenticated=authenticated,
            form_data=form_data,
            headers=headers,
            is_retry=is_retry,
            raw_request=raw_request,
            files=files,
            multipart=multipart,
        ) as response:
            if raw_request is not None:
                return httpx.Response(
                    response.status_code,
                    headers={
                        key: value
                        for key, value in response.headers.items()
                        if key.lower() not in {"content-encoding", "content-length"}
                    },
                    content=await response.aread(),
                    request=raw_request,
                )
            if (
                response.status_code == 204
                or response.headers.get("content-length") == "0"
            ):
                data = None
            else:
                data = await _read_response(response)
            if detailed:
                return {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "data": data,
                }
            return data

    @asynccontextmanager
    async def async_stream_operation(
        self,
        operation_id: str,
        *,
        path_params: Optional[Mapping[str, Any]] = None,
        query: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: Optional[bool] = None,
    ) -> AsyncIterator[httpx.Response]:
        """Stream a discovered GET response without buffering the entire file.

        Use ``async with client.async_stream_operation(id) as response`` and
        iterate ``response.aiter_bytes(65536)``. Exiting the context
        releases the connection, including on cancellation or partial reads.
        """
        if not self.operations:
            await self.async_discover_api()
        operation = self.operations.get(operation_id)
        if operation is None:
            raise NotFoundError(f"Unknown OpenAPI operationId {operation_id!r}.")
        if operation.method != "GET":
            raise InvalidInputError("Streaming downloads require a GET operation.")
        self._validate_operation_inputs(
            operation, operation_id, path_params, query, headers, None, None, None
        )
        async with self._open_response(
            "GET",
            self._normalize_api_path(
                self._render_path(operation.path, path_params or {})
            ),
            query=serialize_query(operation.parameters, query or {}),
            headers=serialize_headers(operation.parameters, headers or {}),
            authenticated=(
                operation.requires_authentication
                if authenticated is None
                else authenticated
            ),
        ) as response:
            yield response

    def _normalize_api_path(self, path: str) -> str:
        if path == "/api" or path.startswith("/api/"):
            return self._api_base_segment + path[4:]
        return path

    @staticmethod
    def _index_operations(schema: Mapping[str, Any]) -> Dict[str, DiscoveredOperation]:
        return index_operations(schema)

    @staticmethod
    def _render_path(path: str, values: Mapping[str, Any]) -> str:
        required = set(_PATH_PARAMETER_RE.findall(path))
        missing = {
            name for name in required if name not in values or values[name] is None
        }
        if missing:
            raise InvalidInputError(
                f"Missing path parameters: {', '.join(sorted(missing))}"
            )
        rendered = path
        for name in required:
            rendered = rendered.replace(
                "{" + name + "}", quote(str(values[name]), safe="")
            )
        return rendered


def _request_content(
    request: httpx.Request | None,
) -> bytes | AsyncIterator[bytes] | None:
    if request is None:
        return None
    try:
        return cast(bytes, request.content)
    except httpx.RequestNotRead:
        stream = request.stream
        if not isinstance(stream, httpx.AsyncByteStream):
            raise InvalidInputError("Generated upload requires an asynchronous stream.")

        async def chunks() -> AsyncIterator[bytes]:
            async for chunk in stream:
                yield chunk

        return chunks()


class UploadStream:
    """Read caller-owned uploads from their current position without rewinding."""

    def __init__(self, stream):
        self.stream = stream

    def read(self, size=-1):
        return self.stream.read(size)


def _query_values(query: Mapping[str, Any]) -> Dict[str, Any]:
    def value(item: Any) -> Any:
        if isinstance(item, bool):
            return "true" if item else "false"
        if isinstance(item, (list, tuple)):
            return [value(child) for child in item]
        return item

    return {key: value(item) for key, item in query.items() if item is not None}


def _form_value(value: Any) -> str:
    return str(value).lower() if isinstance(value, bool) else str(value)


async def _read_response(response: httpx.Response) -> Any:
    await response.aread()
    content_type = response.headers.get("content-type", "").split(";", 1)[0]
    if content_type == "application/json" or content_type.endswith("+json"):
        try:
            return response.json()
        except (ValueError, UnicodeDecodeError) as exc:
            raise APIError(
                "API returned malformed JSON.", status_code=response.status_code
            ) from exc
    if content_type.startswith("text/"):
        return response.text
    return response.content
