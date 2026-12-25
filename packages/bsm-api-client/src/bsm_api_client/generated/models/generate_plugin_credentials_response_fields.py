from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from typing import cast

if TYPE_CHECKING:
  from ..models.plugin_credential_field_status import PluginCredentialFieldStatus





T = TypeVar("T", bound="GeneratePluginCredentialsResponseFields")



@_attrs_define
class GeneratePluginCredentialsResponseFields:
    

    additional_properties: dict[str, PluginCredentialFieldStatus] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.plugin_credential_field_status import PluginCredentialFieldStatus # noqa: PLC0415
        
        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            field_dict[prop_name] = prop.to_dict()


        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.plugin_credential_field_status import PluginCredentialFieldStatus # noqa: PLC0415
        d = dict(src_dict)
        generate_plugin_credentials_response_fields = cls(
        )


        additional_properties = {}
        for prop_name, prop_dict in d.items():
            additional_property = PluginCredentialFieldStatus.from_dict(prop_dict)



            additional_properties[prop_name] = additional_property

        generate_plugin_credentials_response_fields.additional_properties = additional_properties
        return generate_plugin_credentials_response_fields

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> PluginCredentialFieldStatus:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: PluginCredentialFieldStatus) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
