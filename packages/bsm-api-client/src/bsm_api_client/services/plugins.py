import logging
from pathlib import Path
from typing import Literal, cast

from ..generated.models.get_plugin_settings_scope import GetPluginSettingsScope
from ..models import (
    DeletePluginResponse,
    GetPluginSettingsResponse,
    GetPluginStatusesResponse,
    PluginSettingsPayload,
    PluginStatusSetPayload,
    PluginUploadResponse,
    ReloadPluginsResponse,
    SetPluginSettingResponse,
    SetPluginStatusResponse,
    TriggerEventPayload,
    TriggerExternalAppEventResponse,
)
from ..validation import parse_response
from .base import Service

_LOGGER = logging.getLogger(__name__.split(".")[0] + ".client.plugins")


class PluginsService(Service):
    """Service containing methods for interacting with Plugin Management API endpoints."""

    async def async_get_plugin_statuses(self) -> GetPluginStatusesResponse:
        """Retrieves the status of all discovered plugins.

        :returns: `GetPluginStatusesResponse`.

        .. code-block:: python

            response = await client.plugins.async_get_plugin_statuses()
        """
        _LOGGER.info("Requesting status of all plugins.")
        response = await self.async_call_generated(
            "list_plugins", authenticated=True, typed=True
        )
        return cast(
            GetPluginStatusesResponse,
            parse_response(GetPluginStatusesResponse, response),
        )

    async def async_set_plugin_status(
        self, plugin_name: str, payload: PluginStatusSetPayload
    ) -> SetPluginStatusResponse:
        """Enables or disables a specific plugin.

        :param plugin_name: The name of the plugin to modify.

        :param payload: A `PluginStatusSetPayload` object with the new status.

        :returns: `SetPluginStatusResponse`.
        :raises ValueError: If plugin_name is empty.

        .. code-block:: python

            response = await client.plugins.async_set_plugin_status("my_plugin", payload)
        """
        if not plugin_name:
            _LOGGER.error("Plugin name cannot be empty for set_plugin_enabled.")
            raise ValueError("Plugin name cannot be empty.")
        _LOGGER.info(
            "Setting plugin '%s' to enabled state: %s.", plugin_name, payload.enabled
        )
        response = await self.async_call_generated(
            "set_plugin_status",
            parameters={"plugin_name": plugin_name},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            SetPluginStatusResponse, parse_response(SetPluginStatusResponse, response)
        )

    async def async_reload_plugins(self) -> ReloadPluginsResponse:
        """Triggers a full reload of all plugins.

        :returns: `ReloadPluginsResponse`.

        .. code-block:: python

            response = await client.plugins.async_reload_plugins()
        """
        _LOGGER.info("Requesting reload of all plugins.")
        response = await self.async_call_generated(
            "reload_plugins", authenticated=True, typed=True
        )
        return cast(
            ReloadPluginsResponse, parse_response(ReloadPluginsResponse, response)
        )

    async def async_upload_plugin(
        self, file_path: str | Path, *, overwrite: bool = False
    ) -> PluginUploadResponse:
        """Upload a standalone ``.py`` or package ``.zip`` plugin.

        :param file_path: Local path to the ``.py`` or ``.zip`` plugin file.
        :param overwrite: Whether to replace an existing user plugin with the same name.
        :returns: `PluginUploadResponse`.
        """
        from ..exceptions import NotFoundError

        dynamic = self._owner
        await dynamic.async_discover_api()
        if "upload_plugin" not in dynamic.operations:
            raise NotFoundError(
                "This server does not advertise an upload_plugin operation in OpenAPI."
            )
        path = Path(file_path)
        content_type = (
            "application/zip" if path.suffix.lower() == ".zip" else "text/x-python"
        )
        _LOGGER.info("Uploading plugin '%s' (overwrite=%s).", path.name, overwrite)
        with path.open("rb") as handle:
            response = await dynamic.async_call_operation(
                "upload_plugin",
                query={"overwrite": overwrite},
                files={"file": (path.name, handle, content_type)},
            )
        return cast(
            PluginUploadResponse,
            parse_response(PluginUploadResponse, response),
        )

    async def async_delete_plugin(self, plugin_name: str) -> DeletePluginResponse:
        """Delete a user-installed plugin or revert a built-in plugin override.

        :param plugin_name: The name of the plugin to delete.
        :returns: `DeletePluginResponse`.
        :raises ValueError: If plugin_name is empty.
        """
        if not plugin_name:
            raise ValueError("Plugin name cannot be empty.")
        _LOGGER.info("Deleting user plugin '%s'.", plugin_name)
        response = await self.async_call_generated(
            "delete_plugin",
            parameters={"plugin_name": plugin_name},
            authenticated=True,
            typed=True,
        )
        return cast(
            DeletePluginResponse, parse_response(DeletePluginResponse, response)
        )

    async def async_trigger_plugin_event(
        self, payload: TriggerEventPayload
    ) -> TriggerExternalAppEventResponse:
        """Triggers a custom plugin event.

        :param payload: A `TriggerEventPayload` object with the event details.

        :returns: `TriggerExternalAppEventResponse`.

        .. code-block:: python

            response = await client.plugins.async_trigger_plugin_event(payload)
        """
        _LOGGER.debug("Triggering custom plugin event '%s'", payload.event_name)
        response = await self.async_call_generated(
            "trigger_plugin_event",
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        return cast(
            TriggerExternalAppEventResponse,
            parse_response(TriggerExternalAppEventResponse, response),
        )

    async def async_get_plugin_settings(
        self,
        plugin_name: str,
        *,
        scope: Literal["plugin", "global", "server"] = "plugin",
        server_name: str | None = None,
    ) -> GetPluginSettingsResponse:
        """Read settings and the plugin's current validation schema.

        :param plugin_name: The plugin identifier.

        :param scope: Plugin-local, global, or per-server settings.
        :param server_name: Required for server scope.
        :returns: `GetPluginSettingsResponse`.
        """
        if (scope == "server") != (server_name is not None):
            raise ValueError(
                "Server scope requires server_name; other scopes must omit it"
            )
        query: dict[str, str] = {}
        if scope != "plugin":
            query["scope"] = GetPluginSettingsScope(scope)
        if server_name is not None:
            query["server_name"] = server_name
        response = await self.async_call_generated(
            "get_plugin_settings",
            parameters={"plugin_name": plugin_name, **query},
            authenticated=True,
            typed=True,
        )
        return parse_response(GetPluginSettingsResponse, response)

    async def async_update_plugin_settings(
        self, plugin_name: str, payload: PluginSettingsPayload
    ) -> SetPluginSettingResponse:
        """Validate and persist a plugin's settings.

        :param plugin_name: The plugin identifier.

        :param payload: The PluginSettingsPayload request model.

        :returns: `SetPluginSettingResponse`.
        """
        response = await self.async_call_generated(
            "update_plugin_settings",
            parameters={"plugin_name": plugin_name},
            body=payload.model_dump(mode="json", exclude_unset=True),
            authenticated=True,
            typed=True,
        )
        return parse_response(SetPluginSettingResponse, response)
