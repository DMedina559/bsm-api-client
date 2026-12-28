# src/bsm_api_client/client_base.py
"""Base class for the Bedrock Server Manager API Client.

This module provides the `ClientBase` class, which handles common API client
functionality such as session management, authentication, and a core request
method for interacting with the Bedrock Server Manager API.
"""

import asyncio
import logging
import re
from typing import Any, Dict, Mapping, Optional, Tuple, cast
from urllib.parse import urlparse

import aiohttp
import httpx

# Import exceptions from the same package level
from .exceptions import (
    APIError,
    APIServerSideError,
    AuthError,
    InvalidInputError,
    NotFoundError,
    OperationFailedError,
    ServerNotFoundError,
    ServerNotRunningError,
    UnsupportedApiVersionError,
)
from .models import ApiVersionInfo, ApiVersionsResponse, TokenResponse
from .validation import parse_response
from .websocket_client import WebSocketClient

_LOGGER = logging.getLogger(__name__.split(".")[0] + ".client.base")
DEFAULT_API_VERSION = "v1"
_API_VERSION_RE = re.compile(r"^v([1-9]\d*)$")


class ClientBase:
    """Share authentication, transport ownership and error handling across services.

    Use BedrockServerManagerApi rather than constructing this base directly.
    """

    async def async_call_generated(
        self,
        operation_id: str,
        *,
        parameters: Optional[Dict[str, Any]] = None,
        body: Any = None,
        authenticated: bool = True,
        detailed: bool = False,
        typed: bool = False,
    ) -> Any:
        """Implemented by DynamicOpenAPIMixin."""
        raise NotImplementedError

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
    ) -> Any:
        """Implemented by DynamicOpenAPIMixin on BedrockServerManagerApi."""
        raise NotImplementedError

    def __init__(
        self,
        base_url: str,
        username: Optional[str] = None,
        password: Optional[str] = None,
        jwt_token: Optional[str] = None,
        session: Optional[aiohttp.ClientSession] = None,
        base_path: str = "/api",
        api_version: str = DEFAULT_API_VERSION,
        request_timeout: float = 90,
        verify_ssl: bool = True,
        http_client: Optional[httpx.AsyncClient] = None,
        remember_me: bool = False,
        otp: str = "",
        remember_device: bool = False,
        trusted_device_token: Optional[str] = None,
        client_name: Optional[str] = None,
    ):
        """Initializes the base API client.
        :param base_url: The base URL of the Bedrock Server Manager (e.g., http://localhost:8080).
        :param username: The username for authentication.
        :param password: The password for authentication.
        :param jwt_token: An optional JWT token to use for authentication.
        :param session: A caller-owned aiohttp session used only for WebSockets.
        :param base_path: The base path for the API.
        :param request_timeout: The timeout for requests in seconds.
        :param verify_ssl: Whether owned transports verify TLS certificates.
        :param http_client: A caller-owned HTTPX client for REST connections.
            Its pool and TLS settings are retained; SDK authentication and request
            timeouts apply to each request.
        :param remember_me: Request the backend-configured longer token lifetime
            on credential login and subsequent reauthentication; defaults to False.
            This does not change the expiry of a supplied JWT.
        """
        if not base_url:
            raise ValueError("base_url must be provided.")
        if request_timeout <= 0:
            raise ValueError("request_timeout must be positive.")
        if (
            not isinstance(api_version, str)
            or _API_VERSION_RE.match(api_version) is None
        ):
            raise ValueError(
                f"Invalid api_version '{api_version}'; expected 'v1', 'v2', etc."
            )

        if not jwt_token and not (username and password):
            raise ValueError(
                "Either a JWT token or a username and password must be provided."
            )

        # Robustly parse the input base_url string
        parsed_uri = urlparse(base_url)
        if parsed_uri.scheme not in {"http", "https"} or not parsed_uri.hostname:
            raise ValueError(
                f"Invalid base_url provided: '{base_url}'. Must include scheme (http/https) and hostname."
            )
        if (
            parsed_uri.username
            or parsed_uri.password
            or parsed_uri.query
            or parsed_uri.fragment
        ):
            raise ValueError(
                "base_url must not contain credentials, a query, or a fragment."
            )

        self._host = parsed_uri.hostname
        self._port = parsed_uri.port
        self._use_ssl = parsed_uri.scheme == "https"

        self._api_base_segment = (
            f"/{base_path.strip('/')}" if base_path.strip("/") else ""
        )
        self._api_version = api_version
        self._api_versions: Optional[ApiVersionsResponse] = None
        self._last_api_version: Optional[str] = None
        self._last_deprecation_warning: Optional[Dict[str, str]] = None
        self._logged_deprecations: set[tuple[str, str, str]] = set()

        # _server_root_url is the base part of the server's address (e.g., http://localhost:8000)
        self._server_root_url = (
            f"{parsed_uri.scheme}://{parsed_uri.netloc}{parsed_uri.path.rstrip('/')}"
        )
        # _base_url includes the _api_base_segment (e.g., /api) and is used for most standard API calls.
        self._base_url = f"{self._server_root_url}{self._api_base_segment}"

        self._closed = False
        self._username = username
        self._password = password
        self._remember_me = remember_me
        self._otp = otp
        self._remember_device = remember_device
        self._trusted_device_token = trusted_device_token
        self._request_timeout = request_timeout
        self._verify_ssl = verify_ssl

        self._jwt_token: Optional[str] = jwt_token
        self._default_headers: Mapping[str, str] = {
            "Accept": "application/json",
            "X-BSM-Client": client_name or "BSM Python SDK",
        }
        self._session = session
        self._close_session = session is None
        self._http_client = http_client or httpx.AsyncClient(
            timeout=request_timeout,
            verify=verify_ssl,
            follow_redirects=False,
            trust_env=False,
        )
        self._close_http_client = http_client is None
        self._auth_lock = asyncio.Lock()
        self._auth_generation = 0
        self._generated_http_clients: list[Any] = []

        _LOGGER.debug("ClientBase initialized for base URL: %s", self._base_url)

    @property
    def api_version(self) -> str:
        """Return the active HTTP API version segment (for example, ``"v1"``)."""
        return self._api_version

    @property
    def api_versions(self) -> Optional[ApiVersionsResponse]:
        """Return the cached ``GET /api/versions`` payload, or ``None`` before discovery."""
        return self._api_versions

    @property
    def last_api_version(self) -> Optional[str]:
        """Return the most recent ``X-BSM-API-Version`` response header observed."""
        return self._last_api_version

    @property
    def last_deprecation_warning(self) -> Optional[Dict[str, str]]:
        """Return the most recent RFC 9745/8594 deprecation headers observed, if any."""
        return (
            dict(self._last_deprecation_warning)
            if self._last_deprecation_warning is not None
            else None
        )

    async def close(self) -> None:
        """Close all owned REST and WebSocket transports, including after a cleanup failure.

        Caller-provided transports remain open. Repeated calls are safe.

        .. rubric:: Example:
        .. code-block:: python

            await client.close()
        """
        self._closed = True
        clients, self._generated_http_clients = self._generated_http_clients, []
        cleanup = [client.aclose() for client in clients]
        if self._close_http_client:
            cleanup.append(self._http_client.aclose())
        if self._session and self._close_session and not self._session.closed:
            cleanup.append(self._session.close())
        results = await asyncio.gather(*cleanup, return_exceptions=True)
        for result in results:
            if isinstance(result, BaseException):
                raise result

    async def __aenter__(self) -> "ClientBase":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.close()

    async def _extract_error_details(  # noqa: C901
        self, response: httpx.Response
    ) -> Tuple[str, Dict[str, Any]]:
        """Extracts error details from an API response.

        Tries to parse a JSON response body to find a detailed error message.
        Falls back to using the response text or reason if JSON parsing fails.

        :param response: The `httpx.Response` object from the failed request.

        :returns: A tuple containing the error message string and the full error data dictionary.
        """
        response_text = ""
        error_data: Dict[str, Any] = {}

        try:
            await response.aread()
            response_text = response.text
            if "json" in response.headers.get("content-type", ""):
                parsed_json = response.json()
                if isinstance(parsed_json, dict):
                    error_data = parsed_json
                else:
                    error_data = {"raw_error": parsed_json}
            else:
                error_data = {"raw_error": response_text}

        except (aiohttp.ClientResponseError, ValueError, asyncio.TimeoutError) as e:
            _LOGGER.debug("Could not parse API error response (%s)", type(e).__name__)
            error_data = {
                "raw_error": response_text
                or response.reason_phrase
                or "Unknown error reading response."
            }

        envelope = error_data.get("error")
        if isinstance(envelope, dict) and isinstance(envelope.get("message"), str):
            return envelope["message"], error_data

        # Prioritize "detail" for FastAPI standard errors (often a string),
        # then "message" (custom in this app), then "error" (generic).
        message = error_data.get("detail", "")
        if (
            not isinstance(message, str) or not message
        ):  # FastAPI's detail can sometimes be a list/dict for validation
            if (
                isinstance(message, (list, dict)) and message
            ):  # If detail is complex, try to serialize it
                try:
                    message = str(message)
                except Exception:  # Fallback if str conversion fails
                    message = ""
            else:
                message = ""

        if not message:  # If detail was not a usable string
            message = error_data.get("message", "")
        if not message:
            message = error_data.get("error", "")

        # Fallback if none of the common keys yield a non-empty string message
        if not message:
            # If 'errors' field exists (like in some custom validation responses), try to summarize it
            if (
                "errors" in error_data
                and isinstance(error_data["errors"], dict)
                and error_data["errors"]
            ):
                try:
                    message = "; ".join(
                        [f"{k}: {v}" for k, v in error_data["errors"].items()]
                    )
                except Exception:  # In case items are not simple k:v strings
                    message = str(
                        error_data["errors"]
                    )  # fallback to string representation
            elif (
                "raw_error" in error_data
            ):  # If we stored raw text due to parsing failure
                message = error_data["raw_error"]
            else:  # Absolute fallback
                message = response.reason_phrase or "Unknown API error"

        return str(message), error_data

    async def _handle_api_error(  # noqa: C901
        self, response: httpx.Response, request_path_for_log: str
    ):
        """Processes an error response and raises the appropriate custom exception.

        This method maps HTTP status codes and specific error messages from the
        API response to the appropriate exception classes defined in the
        `exceptions` module.

        :param response: The `httpx.Response` object from the failed request.
        :param request_path_for_log: The path of the request for logging purposes.

        :raises InvalidInputError: For 400 or 422 status codes.
        :raises AuthError: For 401 or 403 status codes.
        :raises ServerNotFoundError: For 404 status codes on server-specific endpoints.
        :raises NotFoundError: For other 404 status codes.
        :raises OperationFailedError: For 501 status codes.
        :raises ServerNotRunningError: If the error message indicates the server is not running.
        :raises APIServerSideError: For 5xx status codes.
        :raises APIError: For any other 4xx status codes.
        """
        message, error_data = await self._extract_error_details(response)
        status = response.status_code

        if status == 400:  # Bad Request
            raise InvalidInputError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )
        if status == 401:  # Unauthorized
            # Check if it's a login attempt specifically, to give a more specific error.
            # Note: /auth/token is the new login path.
            if (
                request_path_for_log.endswith("/login")
                or request_path_for_log.endswith("/auth/token")
            ) and (
                "bad username or password" in message.lower()
                or "incorrect username or password" in message.lower()
            ):
                raise AuthError(
                    "Bad username or password",  # Keep generic message for this case
                    status_code=status,
                    response_data=error_data,
                    response_headers=dict(response.headers),
                )
            raise AuthError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )
        if status == 403:  # Forbidden
            raise AuthError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )  # AuthError is suitable for 403 too
        if status == 404:  # Not Found
            envelope = error_data.get("error")
            details = envelope.get("details") if isinstance(envelope, dict) else None
            if (
                isinstance(details, dict)
                and details.get("reason") == "unsupported_api_version"
            ):
                raise UnsupportedApiVersionError(
                    message,
                    status_code=status,
                    response_data=error_data,
                    response_headers=dict(response.headers),
                )
            if (
                request_path_for_log.startswith("/server/")
                or "/server/" in request_path_for_log
            ):  # More general check
                raise ServerNotFoundError(  # Specific error for server-related 404s
                    message,
                    status_code=status,
                    response_data=error_data,
                    response_headers=dict(response.headers),
                )
            raise NotFoundError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )  # Generic 404
        if status == 422:  # Unprocessable Entity (Common for FastAPI validation errors)
            # HTTPValidationError from FastAPI will often have details in error_data["detail"]
            # (which _extract_error_details attempts to capture in 'message').
            # 'error_data' contains the full validation error structure from FastAPI.
            # Prefixing message for clarity that it's a validation issue.
            raise InvalidInputError(
                f"Validation Error: {message}",
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )
        if status == 501:  # Not Implemented
            raise OperationFailedError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )

        # Check message content for ServerNotRunningError, as this can come with various status codes
        # (e.g., 409 Conflict, or even 200 OK with error in body from older API versions)
        # For new FastAPI, 409 is more standard for "server not running" if it's a prerequisite.
        msg_lower = str(message).lower()  # Ensure message is string for lower()
        if (
            "is not running" in msg_lower
            or ("screen session" in msg_lower and "not found" in msg_lower)
            or "pipe does not exist" in msg_lower
            or "server likely not running" in msg_lower
        ):
            if status >= 400:
                raise ServerNotRunningError(
                    message,
                    status_code=status,
                    response_data=error_data,
                    response_headers=dict(response.headers),
                )

        if status >= 500:
            raise APIServerSideError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )

        if status >= 400:
            raise APIError(
                message,
                status_code=status,
                response_data=error_data,
                response_headers=dict(response.headers),
            )

        _LOGGER.error(
            f"Unhandled API error condition: Status {status}, Message: {message}"
        )
        raise APIError(
            message,
            status_code=status,
            response_data=error_data,
            response_headers=dict(response.headers),
        )

    async def authenticate(self, *, otp: Optional[str] = None) -> TokenResponse:
        """Authenticate against BSM's OpenAPI-described OAuth2 token endpoint."""
        if not self._username or not self._password:
            raise AuthError("Username and password are required to authenticate.")
        proof = self._otp if otp is None else otp
        self._otp = ""
        response_data = await self.async_call_generated(
            "login",
            body={
                "grant_type": "password",
                "username": self._username,
                "password": self._password,
                "remember_me": self._remember_me,
                **({"otp": proof} if proof else {}),
                **({"remember_device": True} if self._remember_device else {}),
                **(
                    {"trusted_device_token": self._trusted_device_token}
                    if self._trusted_device_token
                    else {}
                ),
            },
            authenticated=False,
        )
        try:
            token = TokenResponse.model_validate(response_data)
        except Exception as exc:
            self._jwt_token = None
            raise AuthError("Authentication response was invalid.") from exc
        self._otp = ""
        self._jwt_token = token.access_token
        if token.trusted_device_token:
            self._trusted_device_token = token.trusted_device_token
        self._auth_generation += 1
        return cast(TokenResponse, token)

    async def async_logout(self) -> Dict[str, Any]:
        """Log out through the shared REST transport and clear the local token."""
        if (self._jwt_token or "").startswith("bsm_it_"):
            self._jwt_token = None
            self._password = ""
            self._otp = ""
            return {
                "status": "success",
                "message": "Integration credential cleared locally.",
            }
        try:
            response = await self.async_call_generated(
                "logout", authenticated=bool(self._jwt_token)
            )
            return cast(Dict[str, Any], response or {})
        finally:
            self._jwt_token = None
            self._password = ""
            self._otp = ""

    async def async_get_api_versions(self) -> ApiVersionsResponse:
        """Query the unversioned ``GET /api/versions`` discovery endpoint.

        :returns: `ApiVersionsResponse` describing supported HTTP and Plugin API versions.
        """
        response = await self.async_call_generated(
            "get_api_versions", authenticated=False, typed=True
        )
        parsed = cast(
            ApiVersionsResponse, parse_response(ApiVersionsResponse, response)
        )
        self._api_versions = parsed
        return parsed

    async def async_negotiate_api_version(
        self, preferred: Optional[str] = None
    ) -> ApiVersionInfo:
        """Discover supported API versions and select a compatible version.

        :param preferred: Optional explicit version (e.g. ``"v1"``). Defaults to
            this client's configured ``api_version``.
        :returns: `ApiVersionInfo` for the negotiated API version.
        :raises UnsupportedApiVersionError: If the requested version is not
            supported by the backend.
        """
        target = preferred if preferred is not None else self._api_version
        if not isinstance(target, str) or _API_VERSION_RE.match(target) is None:
            raise ValueError(
                f"Invalid api_version '{target}'; expected 'v1', 'v2', etc."
            )
        versions = await self.async_get_api_versions()
        info = versions.versions.get(target)
        if info is None:
            supported_text = ", ".join(versions.supported)
            raise UnsupportedApiVersionError(
                f"API version '{target}' is not supported by the backend. "
                f"Supported versions: {supported_text}.",
                status_code=404,
                requested_version=target,
                supported_versions=versions.supported,
            )
        self._api_version = target
        if info.status == "deprecated":
            _LOGGER.warning(
                "Negotiated API version '%s' is deprecated (sunset=%s): %s",
                target,
                info.sunset or "unspecified",
                info.deprecation_message or "Upgrade to a newer API version.",
            )
        return info

    async def websocket_connect(self) -> WebSocketClient:
        """Connects to the versioned WebSocket endpoint.

        :returns: A WebSocketClient instance.

        .. rubric:: Example:
        .. code-block:: python

            response = await client.websocket_connect()"""
        # Ensure we have a token or try to authenticate
        async with self._auth_lock:
            if not self._jwt_token:
                await self.authenticate()

        ws_scheme = "wss" if self._use_ssl else "ws"
        parsed_root = urlparse(self._server_root_url)
        mount_path = parsed_root.path.rstrip("/")
        ws_path = f"{self._api_base_segment}/{self._api_version}/ws"
        if self._api_versions is not None:
            version_info = self._api_versions.versions.get(self._api_version)
            if version_info is not None and version_info.websocket:
                ws_path = version_info.websocket
                if ws_path.startswith("/api/") and self._api_base_segment != "/api":
                    ws_path = self._api_base_segment + ws_path[4:]
        ws_url = f"{ws_scheme}://{parsed_root.netloc}{mount_path}{ws_path}"

        if self._session is None:
            connector = aiohttp.TCPConnector(ssl=self._verify_ssl)
            self._session = aiohttp.ClientSession(connector=connector)
        return WebSocketClient(self._session, ws_url, self._jwt_token)
