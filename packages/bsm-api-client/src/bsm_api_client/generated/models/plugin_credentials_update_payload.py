from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast

if TYPE_CHECKING:
  from ..models.plugin_credentials_update_payload_credentials import PluginCredentialsUpdatePayloadCredentials





T = TypeVar("T", bound="PluginCredentialsUpdatePayload")



@_attrs_define
class PluginCredentialsUpdatePayload:
    """HTTP payload for writing or replacing a plugin's managed credentials.
    
    :ivar credentials: Credential field values to write; secret values are never returned.
    :ivar replace: When true, replace all stored credentials instead of merging with existing fields.
    :ivar Default: False."""

    credentials: PluginCredentialsUpdatePayloadCredentials
    replace: bool | Unset = False





    def to_dict(self) -> dict[str, Any]:
        from ..models.plugin_credentials_update_payload_credentials import PluginCredentialsUpdatePayloadCredentials # noqa: PLC0415
        credentials = self.credentials.to_dict()

        replace = self.replace


        field_dict: dict[str, Any] = {}

        field_dict.update({
            "credentials": credentials,
        })
        if replace is not UNSET:
            field_dict["replace"] = replace

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.plugin_credentials_update_payload_credentials import PluginCredentialsUpdatePayloadCredentials # noqa: PLC0415
        d = dict(src_dict)
        credentials = PluginCredentialsUpdatePayloadCredentials.from_dict(d.pop("credentials"))




        replace = d.pop("replace", UNSET)

        plugin_credentials_update_payload = cls(
            credentials=credentials,
            replace=replace,
        )

        return plugin_credentials_update_payload

