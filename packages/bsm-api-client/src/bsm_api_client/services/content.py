import logging
from pathlib import Path
from typing import Any, Dict, Literal, cast

from ..exceptions import OperationFailedError
from ..models import (
    AddonBatchActionPayload,
    AddonInstallPayload,
    AddonReorderPayload,
    AddonSubpackPayload,
    BaseApiResponse,
    FileNamePayload,
    ListAvailableAddonsResponse,
    ListAvailableWorldsResponse,
    ListInstalledAddonsResponse,
    SnapshotCreatePayload,
    TaskAcceptedResponse,
)
from ..validation import parse_response
from .base import Service

_LOGGER = logging.getLogger(__name__.split(".")[0] + ".client.content")
ALLOWED_CONTENT_CATEGORIES = ("worlds", "addons")


class ContentService(Service):
    """Service for content management endpoints (backups, worlds, addons)."""

    async def async_get_server_addons(
        self, server_name: str
    ) -> ListInstalledAddonsResponse:
        """Retrieves a list of addons installed on a server's active world.

        :param server_name: The server name.

        :returns: `ListInstalledAddonsResponse`.

        .. code-block:: python

            response = await client.content.async_get_server_addons("MyServer")
        """
        _LOGGER.debug("Fetching addons for server '%s'", server_name)
        response = await self.async_call_generated(
            "list_server_addons",
            parameters={"server_name": server_name},
            authenticated=True,
            typed=True,
        )
        return cast(
            ListInstalledAddonsResponse,
            parse_response(ListInstalledAddonsResponse, response),
        )

    async def async_enable_server_addon(
        self, server_name: str, payload: AddonBatchActionPayload
    ) -> TaskAcceptedResponse:
        """Enables one or more addons on a server in a single batch.

        :param server_name: The server name.

        :param payload: The AddonBatchActionPayload request model.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_enable_server_addon("MyServer", payload)
        """
        _LOGGER.info(
            "Enabling %d addon(s) for server '%s'", len(payload.addons), server_name
        )
        response = await self.async_call_generated(
            "enable_addon",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_disable_server_addon(
        self, server_name: str, payload: AddonBatchActionPayload
    ) -> TaskAcceptedResponse:
        """Disables one or more addons on a server in a single batch.

        :param server_name: The server name.

        :param payload: The AddonBatchActionPayload request model.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_disable_server_addon("MyServer", payload)
        """
        _LOGGER.info(
            "Disabling %d addon(s) for server '%s'", len(payload.addons), server_name
        )
        response = await self.async_call_generated(
            "disable_addon",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_update_server_addon_subpack(
        self, server_name: str, payload: AddonSubpackPayload
    ) -> TaskAcceptedResponse:
        """Updates an addon's active subpack.

        :param server_name: The server name.

        :param payload: The AddonSubpackPayload request model.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_update_server_addon_subpack("MyServer", payload)
        """
        _LOGGER.info(
            "Updating subpack for addon '%s' on server '%s'",
            payload.pack_uuid,
            server_name,
        )
        response = await self.async_call_generated(
            "update_addon_subpack",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_uninstall_server_addon(
        self, server_name: str, payload: AddonBatchActionPayload
    ) -> TaskAcceptedResponse:
        """Uninstalls one or more addons on a server in a single batch.

        :param server_name: The server name.

        :param payload: The AddonBatchActionPayload request model.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_uninstall_server_addon("MyServer", payload)
        """
        _LOGGER.info(
            "Uninstalling %d addon(s) for server '%s'", len(payload.addons), server_name
        )
        response = await self.async_call_generated(
            "uninstall_addon",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_reorder_server_addon(
        self, server_name: str, payload: AddonReorderPayload
    ) -> TaskAcceptedResponse:
        """Reorders active addons on a server.

        :param server_name: The server name.

        :param payload: The AddonReorderPayload request model.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_reorder_server_addon("MyServer", payload)
        """
        _LOGGER.info(
            "Reordering %s packs for server '%s'", payload.pack_type, server_name
        )
        response = await self.async_call_generated(
            "reorder_addons",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_get_content_worlds(self) -> ListAvailableWorldsResponse:
        """Lists available world template files (.mcworld).

        :returns: `ListAvailableWorldsResponse`.

        .. code-block:: python

            response = await client.content.async_get_content_worlds()
        """
        _LOGGER.debug("Fetching available world files from /content/worlds")
        response = await self.async_call_generated(
            "list_available_worlds", authenticated=True, typed=True
        )
        return cast(
            ListAvailableWorldsResponse,
            parse_response(ListAvailableWorldsResponse, response),
        )

    async def async_get_content_addons(self) -> ListAvailableAddonsResponse:
        """Lists available addon files (.mcpack, .mcaddon).

        :returns: `ListAvailableAddonsResponse`.

        .. code-block:: python

            response = await client.content.async_get_content_addons()
        """
        _LOGGER.debug("Fetching available addon files from /content/addons")
        response = await self.async_call_generated(
            "list_available_addons", authenticated=True, typed=True
        )
        return cast(
            ListAvailableAddonsResponse,
            parse_response(ListAvailableAddonsResponse, response),
        )

    async def async_trigger_server_backup(
        self, server_name: str, payload: SnapshotCreatePayload
    ) -> TaskAcceptedResponse:
        """Triggers a backup operation for a specific server.

        :param server_name: The name of the server to back up.

        :param payload: A `SnapshotCreatePayload` object specifying the backup details.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_trigger_server_backup("MyServer", payload)
        """
        _LOGGER.info(
            "Creating snapshot for server '%s', mode: %s",
            server_name,
            payload.mode or "default",
        )
        response = await self.async_call_generated(
            "create_server_snapshot",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_export_server_world(self, server_name: str) -> TaskAcceptedResponse:
        """Exports the current world of a server to a .mcworld file.

        :param server_name: The name of the server whose world to export.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_export_server_world("MyServer")
        """
        _LOGGER.info("Triggering world export for server '%s'", server_name)
        response = await self.async_call_generated(
            "export_world",
            parameters={"server_name": server_name},
            body=None,
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_upload_content(self, file_path: str) -> Dict[str, Any]:
        """Stream a local content file to the content upload endpoint.

        The file is read in bounded chunks and closed on success or failure.
        Uploads are not automatically replayed after authentication failures.

        :param file_path: The local path to the file to upload.

        :returns: `Dict[str, Any]`.

        :raises NotFoundError: If the upload operation is unavailable.
        :raises OSError: If the local file cannot be opened or read.

        .. code-block:: python

            response = await client.content.async_upload_content("world.mcworld")
        """
        from ..exceptions import NotFoundError

        dynamic = self._owner
        await dynamic.async_discover_api()
        operation_id = (
            "upload_content_file"
            if "upload_content_file" in dynamic.operations
            else "upload_content" if "upload_content" in dynamic.operations else None
        )
        if operation_id is None:
            raise NotFoundError(
                "This server does not advertise an upload_content_file operation in OpenAPI."
            )
        path = Path(file_path)
        with path.open("rb") as handle:
            response = await dynamic.async_call_operation(
                operation_id,
                files={"file": (path.name, handle, "application/octet-stream")},
            )
        return cast(Dict[str, Any], response)

    async def async_download_content(
        self, category: Literal["worlds", "addons"], filename: str
    ) -> bytes:
        """Download a world or addon file from the content library.

        :param category: Content category ('worlds' or 'addons').
        :param filename: File name inside the category.
        :returns: File bytes.
        """
        if category not in ALLOWED_CONTENT_CATEGORIES:
            raise ValueError(
                f"Invalid content category '{category}'. Allowed: {', '.join(ALLOWED_CONTENT_CATEGORIES)}"
            )
        data = await self.async_call_generated(
            "download_content_file",
            parameters={"category": category, "filename": filename},
            authenticated=True,
        )
        if not isinstance(data, bytes):
            raise OperationFailedError("Content download returned invalid content.")
        return data

    async def async_download_content_to(
        self,
        category: Literal["worlds", "addons"],
        filename: str,
        destination: str | Path,
    ) -> Path:
        """Stream a content file to a new local file with bounded memory use.

        :param category: Content category ('worlds' or 'addons').
        :param filename: File name inside the category.
        :param destination: New local destination path.
        :returns: The completed destination path.
        """
        import os
        import tempfile

        if category not in ALLOWED_CONTENT_CATEGORIES:
            raise ValueError(
                f"Invalid content category '{category}'. Allowed: {', '.join(ALLOWED_CONTENT_CATEGORIES)}"
            )
        target = Path(destination)
        if target.exists():
            raise ValueError("Download destination already exists.")
        target.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(
            prefix=".bsm-download-", dir=target.parent
        )
        try:
            with os.fdopen(descriptor, "wb") as output:
                async with self._owner.async_stream_operation(
                    "download_content_file",
                    path_params={"category": category, "filename": filename},
                ) as response:
                    async for chunk in response.aiter_bytes(65536):
                        output.write(chunk)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, target)
        finally:
            Path(temporary).unlink(missing_ok=True)
        return target

    async def async_delete_content(
        self, category: Literal["worlds", "addons"], filename: str
    ) -> BaseApiResponse:
        """Delete a world or addon file from the content library.

        :param category: Content category ('worlds' or 'addons').
        :param filename: File name inside the category.
        :returns: `BaseApiResponse`.
        """
        if category not in ALLOWED_CONTENT_CATEGORIES:
            raise ValueError(
                f"Invalid content category '{category}'. Allowed: {', '.join(ALLOWED_CONTENT_CATEGORIES)}"
            )
        response = await self.async_call_generated(
            "delete_content_file",
            parameters={"category": category, "filename": filename},
            authenticated=True,
            typed=True,
        )
        return cast(BaseApiResponse, parse_response(BaseApiResponse, response))

    async def async_reset_server_world(self, server_name: str) -> TaskAcceptedResponse:
        """Resets the current world of a server.

        :param server_name: The name of the server whose world to reset.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_reset_server_world("MyServer")
        """
        _LOGGER.warning("Triggering world reset for server '%s'", server_name)
        response = await self.async_call_generated(
            "reset_world",
            parameters={"server_name": server_name},
            body=None,
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_prune_server_backups(
        self, server_name: str
    ) -> TaskAcceptedResponse:
        """Prunes old backups for a server based on its retention policies.

        :param server_name: The name of the server whose backups to prune.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_prune_server_backups("MyServer")
        """
        _LOGGER.info(
            "Triggering backup pruning for server '%s' (using server-defined retention)",
            server_name,
        )
        response = await self.async_call_generated(
            "prune_backups",
            parameters={"server_name": server_name},
            body=None,
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_install_server_world(
        self, server_name: str, payload: FileNamePayload
    ) -> TaskAcceptedResponse:
        """Installs a world to a server from a .mcworld file.

        :param server_name: The name of the server.

        :param payload: A `FileNamePayload` object with the name of the .mcworld file.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_install_server_world("MyServer", payload)
        """
        _LOGGER.info(
            "Requesting world install for server '%s' from file '%s'",
            server_name,
            payload.filename,
        )
        response = await self.async_call_generated(
            "install_world",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )

    async def async_install_server_addon(
        self, server_name: str, payload: AddonInstallPayload
    ) -> TaskAcceptedResponse:
        """Installs one or more addons to a server from .mcaddon or .mcpack files.

        :param server_name: The name of the server.

        :param payload: An `AddonInstallPayload` object with the addon filenames.

        :returns: `TaskAcceptedResponse`.

        .. code-block:: python

            response = await client.content.async_install_server_addon("MyServer", payload)
        """
        _LOGGER.info(
            "Requesting addon install for server '%s' from %d file(s)",
            server_name,
            len(payload.files),
        )
        response = await self.async_call_generated(
            "install_addon",
            parameters={"server_name": server_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TaskAcceptedResponse, parse_response(TaskAcceptedResponse, response)
        )
