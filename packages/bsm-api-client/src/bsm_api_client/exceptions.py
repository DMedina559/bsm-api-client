# src/bsm_api_client/exceptions.py
"""Custom Exceptions for the bsm_api_client library."""

from typing import Any, Dict, Optional


class APIError(Exception):
    """
    Generic base exception for errors originating from or related to the Bedrock Server Manager API.
    """

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response_data: Optional[Dict[str, Any]] = None,
        response_headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        allowed = {
            "x-bsm-mfa",
            "x-bsm-recent-auth",
            "x-bsm-mfa-enrollment",
            "x-bsm-session-invalid",
            "x-bsm-api-version",
            "deprecation",
            "sunset",
            "link",
            "retry-after",
        }
        self.response_headers = {
            k.lower(): v
            for k, v in (response_headers or {}).items()
            if k.lower() in allowed
        }
        self.mfa_required = self.response_headers.get("x-bsm-mfa") == "required"
        self.passkey_required = self.response_headers.get("x-bsm-mfa") == "passkey"
        self.recent_auth_required = (
            self.response_headers.get("x-bsm-recent-auth") == "required"
        )
        self.enrollment_required = (
            self.response_headers.get("x-bsm-mfa-enrollment") == "required"
        )
        self.session_invalid = self.response_headers.get("x-bsm-session-invalid") == "1"
        self.api_version = self.response_headers.get("x-bsm-api-version")
        self.deprecation = self.response_headers.get("deprecation")
        self.sunset = self.response_headers.get("sunset")
        self.successor_link = self.response_headers.get("link")
        self.retry_after = self.response_headers.get("retry-after")
        self.response_data = response_data if response_data is not None else {}
        # Extract common fields from API response if available for convenience
        self.api_message: str = self.response_data.get("message", "")
        self.api_errors: Dict[str, Any] = self.response_data.get("errors", {})
        envelope = self.response_data.get("error", {})
        if isinstance(envelope, dict):
            self.api_code: Optional[str] = envelope.get("code")
            self.api_message = envelope.get("message", self.api_message)
            self.api_details: Dict[str, Any] = envelope.get("details") or {}
        else:
            self.api_code = None
            self.api_details = {}
        self.operation_result = self.api_details.get("result")
        self.committed = (
            isinstance(self.operation_result, dict)
            and self.operation_result.get("committed") is True
        )

    def __str__(self):
        base_str = super().__str__()
        if self.status_code:
            base_str = f"[Status {self.status_code}] {base_str}"

        # Append API message if it's different from the main exception message and not empty
        if self.api_message and self.api_message.lower() not in base_str.lower():
            base_str += f" (API Message: {self.api_message})"

        if self.api_errors:
            base_str += f" (API Errors: {self.api_errors})"
        if self.committed:
            base_str += (
                " The change was saved, but follow-up work failed. "
                "Refresh before trying again."
            )
        return base_str


class CannotConnectError(
    APIError
):  # Changed from Exception to APIError for consistency, but could be Exception
    """
    Raised when the client cannot connect to the Bedrock Server Manager API host.
    This typically wraps a lower-level connection error from the HTTP client (for example, httpx.ConnectError or aiohttp.ClientError).
    """

    def __init__(self, message: str, original_exception: Optional[Exception] = None):
        # Pass status_code=None and response_data=None as this isn't an API response error
        super().__init__(message, status_code=None, response_data=None)
        self.original_exception = original_exception

    def __str__(self):
        # Call the parent's __str__ to get its formatting (without status_code part)
        base_str = Exception.__str__(self)  # Get the original message part directly
        if self.original_exception:
            base_str += f" (Original error: {type(self.original_exception).__name__})"
        return base_str


class AuthError(APIError):
    """Authentication Error (e.g., 401 Unauthorized, 403 Forbidden, Bad Credentials)."""

    pass


# Consider a more general NotFoundError if 404s can be for things other than servers
class NotFoundError(APIError):
    """Resource Not Found Error (e.g., 404 Not Found)."""

    pass


class UnsupportedApiVersionError(NotFoundError):
    """Requested HTTP API version is not supported by the backend."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = 404,
        response_data: Optional[Dict[str, Any]] = None,
        response_headers: Optional[Dict[str, str]] = None,
        *,
        requested_version: Optional[str] = None,
        supported_versions: Optional[list[str]] = None,
    ):
        super().__init__(
            message,
            status_code=status_code,
            response_data=response_data,
            response_headers=response_headers,
        )
        self.requested_version: Optional[str] = (
            requested_version
            if requested_version is not None
            else self.api_details.get("requested_version")
        )
        raw_supported = (
            supported_versions
            if supported_versions is not None
            else self.api_details.get("supported_versions")
        )
        self.supported_versions: list[str] = (
            list(raw_supported) if isinstance(raw_supported, (list, tuple)) else []
        )


class ServerNotFoundError(NotFoundError):  # Make ServerNotFoundError more specific
    """Server name not found (e.g., 404 on server-specific endpoint or validation)."""

    pass


class ServerNotRunningError(APIError):
    """Operation requires server to be running, but it is not."""

    # This might not always have a direct HTTP status, but could be inferred
    # or be a specific API error message.
    pass


class InvalidInputError(APIError, ValueError):
    """Input validation failed locally or remotely (HTTP 400 or 422)."""

    pass


class OperationFailedError(APIError):
    """A general error when an API operation fails for reasons not covered by other exceptions (e.g. 501 Not Implemented, or other specific failures)."""

    pass


class APIServerSideError(APIError):
    """Indicates a server-side error on the API (e.g., 500 Internal Server Error)."""

    pass
