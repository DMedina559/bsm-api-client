"""Tests for custom install ZIP upload, listing, and deletion in ApplicationService."""

from unittest.mock import AsyncMock

import httpx
import pytest

from bsm_api_client import BedrockServerManagerApi


@pytest.mark.asyncio
async def test_upload_and_delete_custom_zip(tmp_path):
    zip_path = tmp_path / "bedrock-server-1.21.99.01.zip"
    zip_path.write_bytes(b"PK\x05\x06" + b"\x00" * 18)

    seen = []

    def handler(request):
        seen.append(request)
        if (
            request.method == "DELETE"
            and request.url.path
            == "/api/v1/downloads/custom/bedrock-server-1.21.99.01.zip"
        ):
            return httpx.Response(
                200,
                json={
                    "status": "success",
                    "message": "Deleted custom install ZIP 'bedrock-server-1.21.99.01.zip'.",
                },
            )
        return httpx.Response(404, json={"message": "Not found"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as transport:
        async with BedrockServerManagerApi(
            "http://test", jwt_token="test", http_client=transport
        ) as client:
            client._discovered_operations = {"upload_custom_zip": object()}
            client.async_discover_api = AsyncMock(return_value={})
            client.async_call_operation = AsyncMock(
                return_value={
                    "status": "success",
                    "message": "Uploaded custom install ZIP.",
                    "filename": zip_path.name,
                    "size_bytes": zip_path.stat().st_size,
                    "detected_version": "1.21.99.01",
                }
            )

            uploaded = await client.application.async_upload_custom_zip(
                zip_path, overwrite=True
            )
            assert uploaded.filename == zip_path.name
            assert uploaded.detected_version == "1.21.99.01"
            assert uploaded.size_bytes == zip_path.stat().st_size
            call_args = client.async_call_operation.await_args
            assert call_args.args == ("upload_custom_zip",)
            assert call_args.kwargs["query"] == {"overwrite": True}
            assert "file" in call_args.kwargs["files"]

            deleted = await client.application.async_delete_custom_zip(zip_path.name)
            assert deleted.status == "success"
            assert seen[0].method == "DELETE"
            assert (
                seen[0].url.path
                == "/api/v1/downloads/custom/bedrock-server-1.21.99.01.zip"
            )
