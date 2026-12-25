from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast
from typing import Literal, cast

if TYPE_CHECKING:
  from ..models.plugin_credentials_summary_item import PluginCredentialsSummaryItem





T = TypeVar("T", bound="ListPluginCredentialsResponse")



@_attrs_define
class ListPluginCredentialsResponse:
    """Response model listing all plugins declaring ``credentials_model``.
    
    :ivar message: Value supplied to the operation.
    :ivar plugins: Value supplied to the operation.
    :ivar status: Default: 'success'."""

    message: None | str | Unset = UNSET
    plugins: list[PluginCredentialsSummaryItem] | Unset = UNSET
    status: Literal['success'] | Unset = 'success'





    def to_dict(self) -> dict[str, Any]:
        from ..models.plugin_credentials_summary_item import PluginCredentialsSummaryItem # noqa: PLC0415
        message: None | str | Unset
        if isinstance(self.message, Unset):
            message = UNSET
        else:
            message = self.message

        plugins: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.plugins, Unset):
            plugins = []
            for plugins_item_data in self.plugins:
                plugins_item = plugins_item_data.to_dict()
                plugins.append(plugins_item)



        status = self.status


        field_dict: dict[str, Any] = {}

        field_dict.update({
        })
        if message is not UNSET:
            field_dict["message"] = message
        if plugins is not UNSET:
            field_dict["plugins"] = plugins
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.plugin_credentials_summary_item import PluginCredentialsSummaryItem # noqa: PLC0415
        d = dict(src_dict)
        def _parse_message(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        message = _parse_message(d.pop("message", UNSET))


        _plugins = d.pop("plugins", UNSET)
        plugins: list[PluginCredentialsSummaryItem] | Unset = UNSET
        if _plugins is not UNSET:
            plugins = []
            for plugins_item_data in _plugins:
                plugins_item = PluginCredentialsSummaryItem.from_dict(plugins_item_data)



                plugins.append(plugins_item)


        status = cast(Literal['success'] | Unset , d.pop("status", UNSET))
        if status != 'success'and not isinstance(status, Unset):
            raise ValueError(f"status must match const 'success', got '{status}'")

        list_plugin_credentials_response = cls(
            message=message,
            plugins=plugins,
            status=status,
        )

        return list_plugin_credentials_response

