from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast






T = TypeVar("T", bound="PluginCredentialFieldStatus")



@_attrs_define
class PluginCredentialFieldStatus:
    """Per-field metadata for one declared plugin credential field.
    
    :ivar configured: Value supplied to the operation.
    :ivar required: Value supplied to the operation.
    :ivar auto_init: Default: False.
    :ivar generatable: Default: False.
    :ivar generator_kind: Value supplied to the operation.
    :ivar reveal_once: Default: False."""

    configured: bool
    required: bool
    auto_init: bool | Unset = False
    generatable: bool | Unset = False
    generator_kind: None | str | Unset = UNSET
    reveal_once: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        configured = self.configured

        required = self.required

        auto_init = self.auto_init

        generatable = self.generatable

        generator_kind: None | str | Unset
        if isinstance(self.generator_kind, Unset):
            generator_kind = UNSET
        else:
            generator_kind = self.generator_kind

        reveal_once = self.reveal_once


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "configured": configured,
            "required": required,
        })
        if auto_init is not UNSET:
            field_dict["auto_init"] = auto_init
        if generatable is not UNSET:
            field_dict["generatable"] = generatable
        if generator_kind is not UNSET:
            field_dict["generator_kind"] = generator_kind
        if reveal_once is not UNSET:
            field_dict["reveal_once"] = reveal_once

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        configured = d.pop("configured")

        required = d.pop("required")

        auto_init = d.pop("auto_init", UNSET)

        generatable = d.pop("generatable", UNSET)

        def _parse_generator_kind(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        generator_kind = _parse_generator_kind(d.pop("generator_kind", UNSET))


        reveal_once = d.pop("reveal_once", UNSET)

        plugin_credential_field_status = cls(
            configured=configured,
            required=required,
            auto_init=auto_init,
            generatable=generatable,
            generator_kind=generator_kind,
            reveal_once=reveal_once,
        )


        plugin_credential_field_status.additional_properties = d
        return plugin_credential_field_status

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
