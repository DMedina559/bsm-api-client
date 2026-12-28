"""Tests for 4.2 HTTP API versioning, discovery, headers, and plugin API metadata."""

from __future__ import annotations

import logging

import httpx
import pytest

from bsm_api_client import (
    BedrockServerManagerApi,
    NotFoundError,
    UnsupportedApiVersionError,
)
from bsm_api_client.models import (
    GetPluginStatusesResponse,
    MarketplaceCatalogResponse,
)
from bsm_api_client.openapi import index_operations


def _versions_payload(*, v1_status: str = "current", sunset: str | None = None) -> dict:
    return {
        "status": "success",
        "latest": "v1",
        "supported": ["v1"],
        "versions": {
            "v1": {
                "status": v1_status,
                "prefix": "/api/v1",
                "openapi": "/api/v1/openapi.json",
                "websocket": "/api/v1/ws",
                "plugin_ext_prefix": "/api/v1/ext",
                "sunset": sunset,
                "deprecation_message": (
                    "Migrate to v2." if v1_status == "deprecated" else None
                ),
            }
        },
        "plugin_api_version": "1.0",
        "app_version": "4.2.0",
    }


@pytest.mark.asyncio
async def test_api_versions_discovery_and_negotiation(caplog):
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.url.path == "/api/versions":
            assert "Authorization" not in request.headers
            return httpx.Response(200, json=_versions_payload())
        return httpx.Response(404, json={"message": "Not found"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://localhost:11325", jwt_token="tok", http_client=transport
        ) as client:
            versions = await client.application.async_get_api_versions()
            assert versions.latest == "v1"
            assert versions.supported == ["v1"]
            assert versions.plugin_api_version == "1.0"
            assert versions.app_version == "4.2.0"
            assert versions.versions["v1"].websocket == "/api/v1/ws"
            assert client.api_versions == versions
            assert client.discovery.versions == versions

            info = await client.discovery.negotiate_version("v1")
            assert info.prefix == "/api/v1"
            assert client.api_version == "v1"

            with pytest.raises(UnsupportedApiVersionError) as exc_info:
                await client.async_negotiate_api_version("v2")
            assert isinstance(exc_info.value, NotFoundError)
            assert exc_info.value.requested_version == "v2"
            assert exc_info.value.supported_versions == ["v1"]

            with pytest.raises(ValueError):
                await client.async_negotiate_api_version("invalid")

    assert all(req.url.path == "/api/versions" for req in seen)


@pytest.mark.asyncio
async def test_negotiate_deprecated_version_logs_warning(caplog):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=_versions_payload(
                v1_status="deprecated", sunset="Wed, 01 Jan 2027 00:00:00 GMT"
            ),
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://localhost:11325", jwt_token="tok", http_client=transport
        ) as client:
            with caplog.at_level(logging.WARNING):
                info = await client.async_negotiate_api_version("v1")
            assert info.status == "deprecated"
            assert any("deprecated" in rec.message.lower() for rec in caplog.records)


def test_invalid_api_version_rejected_at_init():
    with pytest.raises(ValueError, match="Invalid api_version"):
        BedrockServerManagerApi(
            "http://localhost:11325", jwt_token="tok", api_version="v0"
        )


@pytest.mark.asyncio
async def test_response_version_and_rfc9745_deprecation_headers(caplog):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"status": "success"},
            headers={
                "X-BSM-API-Version": "v1",
                "Deprecation": "@1767225600",
                "Sunset": "Wed, 01 Jan 2027 00:00:00 GMT",
                "Link": '</api/v2/openapi.json>; rel="successor-version"',
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://localhost:11325", jwt_token="tok", http_client=transport
        ) as client:
            with caplog.at_level(logging.WARNING):
                await client.async_call_path("GET", "/api/v1/info")
                await client.async_call_path("GET", "/api/v1/info")
            assert client.last_api_version == "v1"
            assert client.last_deprecation_warning == {
                "api_version": "v1",
                "deprecation": "@1767225600",
                "sunset": "Wed, 01 Jan 2027 00:00:00 GMT",
                "link": '</api/v2/openapi.json>; rel="successor-version"',
            }
            # Logged only once for identical (version, deprecation, sunset).
            deprecation_logs = [
                r for r in caplog.records if "API deprecation" in r.message
            ]
            assert len(deprecation_logs) == 1


@pytest.mark.asyncio
async def test_structured_404_unsupported_api_version_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            404,
            json={
                "error": {
                    "code": "not_found",
                    "message": "API version 'v2' is not supported. Supported versions: v1. See /api/versions.",
                    "details": {
                        "reason": "unsupported_api_version",
                        "requested_version": "v2",
                        "supported_versions": ["v1"],
                    },
                }
            },
            headers={"X-BSM-API-Version": "v1"},
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://localhost:11325", jwt_token="tok", http_client=transport
        ) as client:
            # Even on a /server/ path, unsupported_api_version takes precedence over ServerNotFoundError.
            with pytest.raises(UnsupportedApiVersionError) as exc_info:
                await client.async_call_path("GET", "/api/v2/server/alpha/status")
            err = exc_info.value
            assert err.status_code == 404
            assert err.requested_version == "v2"
            assert err.supported_versions == ["v1"]
            assert err.api_version == "v1"


@pytest.mark.asyncio
async def test_websocket_url_uses_v1_and_preserves_proxy_mount():
    async with BedrockServerManagerApi(
        "https://manager.example:8443/bsm", jwt_token="tok"
    ) as client:
        ws = await client.websocket_connect()
        assert ws._url == "wss://manager.example:8443/bsm/api/v1/ws"

    async with BedrockServerManagerApi(
        "http://localhost:11325", jwt_token="tok"
    ) as client:
        ws = await client.websocket_connect()
        assert ws._url == "ws://localhost:11325/api/v1/ws"


@pytest.mark.asyncio
async def test_unversioned_health_probe():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            json={
                "status": "success",
                "health": "healthy",
                "lifecycle": "ready",
                "ready": True,
                "pid": 42,
                "version": "4.2.0",
                "checked_at": 1700000000.0,
                "checks": {},
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://localhost:11325", jwt_token="tok", http_client=transport
        ) as client:
            health = await client.application.async_get_health_probe()
            assert health.health == "healthy"
            assert seen[0].url.path == "/api/health"


@pytest.mark.asyncio
async def test_trusted_device_header_on_v1_account_security():
    observed: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        observed.append(request)
        return httpx.Response(200, json={"status": "success"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "https://manager.example",
            jwt_token="jwt",
            trusted_device_token="remembered-proof",
            http_client=transport,
        ) as client:
            await client._dynamic_request("GET", "/api/v1/account/security")
            assert (
                observed[-1].headers.get("X-BSM-Trusted-Device-Token")
                == "remembered-proof"
            )
            await client._dynamic_request("GET", "/api/v1/account/security/devices")
            assert (
                observed[-1].headers.get("X-BSM-Trusted-Device-Token")
                == "remembered-proof"
            )
            await client._dynamic_request("GET", "/api/v1/servers")
            assert "X-BSM-Trusted-Device-Token" not in observed[-1].headers


def test_plugin_owner_recognizes_v1_ext_namespace():
    schema = {
        "openapi": "3.1.0",
        "paths": {
            "/api/v1/ext/my_plugin/status": {
                "get": {"operationId": "my_plugin_status", "responses": {"200": {}}}
            },
            "/api/v1/plugins": {
                "get": {
                    "operationId": "list_plugins",
                    "tags": ["Plugin Management"],
                    "responses": {"200": {}},
                }
            },
        },
    }
    ops = index_operations(schema)
    assert ops["my_plugin_status"].plugin == "my_plugin"
    assert ops["list_plugins"].plugin is None


def test_plugin_api_1_0_and_marketplace_compatibility_models():
    plugins_resp = GetPluginStatusesResponse.model_validate(
        {
            "status": "success",
            "plugins": {
                "modern": {
                    "enabled": True,
                    "status": "ACTIVE",
                    "plugin_api_version": "1.0",
                    "api_compatibility": "compatible",
                },
                "broken": {
                    "enabled": True,
                    "status": "ERROR",
                    "api_compatibility": "unknown",
                    "error_message": "ImportError: missing dep",
                },
            },
        }
    )
    assert plugins_resp.plugins["modern"].plugin_api_version == "1.0"
    assert plugins_resp.plugins["modern"].api_compatibility == "compatible"
    assert plugins_resp.plugins["broken"].api_compatibility == "unknown"
    assert plugins_resp.plugins["broken"].error_message == "ImportError: missing dep"

    catalog = MarketplaceCatalogResponse.model_validate(
        {
            "status": "success",
            "bsm_version": "4.2.0",
            "sources": [],
            "plugins": [
                {
                    "source_id": "official",
                    "source_name": "Official",
                    "source_type": "github",
                    "plugin_id": "demo",
                    "name": "Demo",
                    "version": "1.0.0",
                    "plugin_api_version": "1.0",
                    "api_compatibility": "compatible",
                    "compatible": True,
                }
            ],
        }
    )
    assert catalog.plugins[0].plugin_api_version == "1.0"
    assert catalog.plugins[0].api_compatibility == "compatible"
