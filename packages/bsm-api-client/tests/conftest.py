import asyncio
import os
import subprocess
import sys
import tempfile

import aiohttp
import pytest
import pytest_asyncio

from bsm_api_client.api_client import BedrockServerManagerApi
from bsm_api_client.models import InstallServerPayload, ServerSettingItemPayload


@pytest.fixture(scope="session")
def server_data_dir(tmp_path_factory):
    return tmp_path_factory.mktemp("bsm-data")


@pytest.fixture(scope="session")
def server_config_dir(tmp_path_factory):
    return tmp_path_factory.mktemp("bsm-config")


@pytest.fixture(scope="session")
def server(server_data_dir, server_config_dir):  # noqa: C901
    """
    A pytest fixture that starts the bedrock-server-manager web server
    and sets it up for testing in an isolated temporary directory.
    """
    host = "0.0.0.0"
    port = 11325
    # When binding to 0.0.0.0, we connect to 127.0.0.1
    connect_host = "127.0.0.1"
    base_url = f"http://{connect_host}:{port}"

    # Use a temporary directory for complete isolation
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:
        import socket

        config_dir = server_config_dir
        data_dir = server_data_dir
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        base_url = f"http://{connect_host}:{port}"
        env = os.environ.copy()

        process = None
        server_log = None
        try:
            print(f"\n[Test Server] Starting isolated instance in: {temp_dir}")
            server_log = open("bedrock_server_manager_test.log", "w")
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "bedrock_server_manager",
                    "--config-dir",
                    str(config_dir),
                    "--data-dir",
                    str(data_dir),
                    "--db-url",
                    f"sqlite+aiosqlite:///{data_dir / 'bsm.db'}",
                    "web",
                    "start",
                    "--host",
                    host,
                    "--port",
                    str(port),
                ],
                env=env,
                stdout=server_log,
                stderr=server_log,
            )

            async def wait_and_setup():
                needs_setup = False
                # Wait for the server to start
                for _ in range(60):  # 60 * 0.5s = 30s timeout
                    try:
                        async with aiohttp.ClientSession() as session:
                            async with session.get(
                                f"{base_url}/api/setup/status"
                            ) as response:
                                if response.status == 200:
                                    data = await response.json()
                                    needs_setup = data.get("needs_setup", False)
                                    print(
                                        f"[Test Server] Reached API. needs_setup = {needs_setup}"
                                    )
                                    break
                    except aiohttp.ClientConnectorError:
                        await asyncio.sleep(0.5)
                else:
                    pytest.fail("Server did not start within 30 seconds.")

                # Perform initial setup
                if needs_setup:
                    print(
                        "[Test Server] Creating the isolated integration-test account"
                    )
                    async with aiohttp.ClientSession() as session:
                        payload = {
                            "username": "admin",
                            "password": "integration secure passphrase",
                        }
                        async with session.post(
                            f"{base_url}/api/setup/create-first-user", json=payload
                        ) as response:
                            if response.status == 400:
                                text = await response.text()
                                if "Setup already completed" in text:
                                    print("[Test Server] Setup was already completed.")
                                else:
                                    pytest.fail(f"Failed to setup server (400): {text}")
                            elif response.status != 200:
                                pytest.fail(
                                    f"Failed to setup server ({response.status}): {await response.text()}"
                                )
                            else:
                                print("[Test Server] First user created successfully.")
                else:
                    print(
                        "[Test Server] WARNING: Server skipped setup on a fresh database!"
                    )

            asyncio.run(wait_and_setup())
            yield base_url
        finally:
            if process is not None:
                process.terminate()
                try:
                    process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=10)
                if process.returncode not in (0, 15, -15):
                    print(
                        f"Server exited with an error (code {process.returncode}). Check bedrock_server_manager_test.log for details."
                    )
            if server_log is not None:
                server_log.close()


@pytest_asyncio.fixture
async def bedrock_server(server, server_data_dir):
    """
    Create an isolated dummy Bedrock instance for each integration test.
    The server is deleted at the end of the test session.
    """
    server_name = "test-server"
    client = BedrockServerManagerApi(server, "admin", "integration secure passphrase")
    installed = False
    try:
        from bsm_test_utils import create_server_zip

        # Exercise real extraction and lifecycle without downloading Minecraft.
        version = "1.26.45.1"
        archive = create_server_zip(
            server_data_dir / ".downloads" / "custom", version=version
        )
        import zipfile

        with zipfile.ZipFile(archive, "a") as package:
            existing = set(package.namelist())
            if "worlds/Bedrock level/db/" not in existing:
                package.writestr("worlds/Bedrock level/db/", "")
            if "worlds/Bedrock level/level.dat" not in existing:
                package.writestr("worlds/Bedrock level/level.dat", b"test world")
        payload = InstallServerPayload(
            server_name=server_name,
            server_version="CUSTOM",
            server_zip_path=archive.name,
            overwrite=True,
        )
        install_result = await client.servers.async_install_new_server(payload)

        if install_result.task_id:
            for _ in range(90):  # 90s timeout for installation task
                await asyncio.sleep(2)  # Poll every 2 seconds
                status_response = await client.tasks.async_get_task_status(
                    install_result.task_id
                )
                if status_response["status"] in {"success", "completed"}:
                    result = status_response.get("result") or {}
                    if isinstance(result, dict) and result.get("status") == "error":
                        pytest.fail(
                            f"Installation task failed: {result.get('message')}"
                        )
                    break
                elif status_response["status"] in {"error", "failed", "cancelled"}:
                    pytest.fail(
                        f"Installation task failed: {status_response['message']}"
                    )
            else:
                pytest.fail("Installation task timed out after 180 seconds.")
        elif install_result.status != "success":
            pytest.fail(f"Failed to install server: {install_result.message}")

        assert await client.servers.async_get_server_validate(server_name)
        installed = True
        await client.servers.async_set_server_setting(
            server_name,
            ServerSettingItemPayload(key="settings.target_version", value=version),
        )
        yield server_name

    finally:
        try:
            if installed:
                # Ensure the server is stopped before trying to delete it
                status_res = await client.servers.async_get_server_running_status(
                    server_name
                )
                if status_res.is_running:
                    await client.servers.async_stop_server(server_name)
                    # Give it a moment to stop
                    for _ in range(30):
                        await asyncio.sleep(1)
                        status_res = (
                            await client.servers.async_get_server_running_status(
                                server_name
                            )
                        )
                        if not status_res.is_running:
                            break
                    else:
                        pytest.fail(
                            f"Server {server_name} did not stop within 30 seconds before deletion."
                        )

                delete_result = await client.servers.async_delete_server(server_name)
                assert delete_result.status in ["pending", "success", "accepted"]

                for _ in range(10):
                    await asyncio.sleep(1)
                    servers = await client.servers.async_get_server_names()
                    if server_name not in servers:
                        break
                else:
                    pytest.fail(
                        f"Server {server_name} was not deleted within 10 seconds."
                    )
        finally:
            await client.close()


@pytest_asyncio.fixture(scope="session")
async def wait_for_server_status(server_config_dir):
    """Provides a helper function to wait for server status."""

    def read_server_output(server_name):
        log_dir = server_config_dir / "logs" / "servers" / server_name
        logs = list(log_dir.glob("*.log"))
        if not logs:
            return "No output"
        return max(logs, key=lambda path: path.stat().st_mtime_ns).read_text(
            errors="replace"
        )

    async def _wait_for_server_status(client, server_name, is_running, timeout=60):
        """Helper to wait for the server to reach a desired running state."""
        for _ in range(timeout):
            status_res = await client.servers.async_get_server_running_status(
                server_name
            )
            if status_res.is_running == is_running:
                if not is_running:
                    return
                # A spawned process is running before Bedrock accepts commands.
                if "Server started" in read_server_output(server_name):
                    return
            await asyncio.sleep(1)
        status_str = "running" if is_running else "stopped"
        output = read_server_output(server_name)[-2000:]
        pytest.fail(
            f"Server did not enter '{status_str}' state within {timeout} seconds.\n{output}"
        )

    return _wait_for_server_status
