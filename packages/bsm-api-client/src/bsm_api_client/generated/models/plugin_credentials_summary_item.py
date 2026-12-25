from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.plugin_credentials_summary_item_readiness import PluginCredentialsSummaryItemReadiness
from ..types import UNSET, Unset
from typing import cast
import datetime

if TYPE_CHECKING:
  from ..models.plugin_credentials_summary_item_fields import PluginCredentialsSummaryItemFields





T = TypeVar("T", bound="PluginCredentialsSummaryItem")



@_attrs_define
class PluginCredentialsSummaryItem:
    """Summary metadata for one plugin declaring ``credentials_model``.
    
    :ivar configured: Value supplied to the operation.
    :ivar plugin_id: Value supplied to the operation.
    :ivar readiness: Value supplied to the operation.
    :ivar error: Value supplied to the operation.
    :ivar fields: Value supplied to the operation.
    :ivar updated_at: Value supplied to the operation."""

    configured: bool
    plugin_id: str
    readiness: PluginCredentialsSummaryItemReadiness
    error: None | str | Unset = UNSET
    fields: PluginCredentialsSummaryItemFields | Unset = UNSET
    updated_at: datetime.datetime | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.plugin_credentials_summary_item_fields import PluginCredentialsSummaryItemFields # noqa: PLC0415
        configured = self.configured

        plugin_id = self.plugin_id

        readiness = self.readiness.value

        error: None | str | Unset
        if isinstance(self.error, Unset):
            error = UNSET
        else:
            error = self.error

        fields: dict[str, Any] | Unset = UNSET
        if not isinstance(self.fields, Unset):
            fields = self.fields.to_dict()

        updated_at: None | str | Unset
        if isinstance(self.updated_at, Unset):
            updated_at = UNSET
        elif isinstance(self.updated_at, datetime.datetime):
            updated_at = self.updated_at.isoformat()
        else:
            updated_at = self.updated_at


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "configured": configured,
            "plugin_id": plugin_id,
            "readiness": readiness,
        })
        if error is not UNSET:
            field_dict["error"] = error
        if fields is not UNSET:
            field_dict["fields"] = fields
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.plugin_credentials_summary_item_fields import PluginCredentialsSummaryItemFields # noqa: PLC0415
        d = dict(src_dict)
        configured = d.pop("configured")

        plugin_id = d.pop("plugin_id")

        readiness = PluginCredentialsSummaryItemReadiness(d.pop("readiness"))




        def _parse_error(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        error = _parse_error(d.pop("error", UNSET))


        _fields = d.pop("fields", UNSET)
        fields: PluginCredentialsSummaryItemFields | Unset
        if isinstance(_fields,  Unset):
            fields = UNSET
        else:
            fields = PluginCredentialsSummaryItemFields.from_dict(_fields)




        def _parse_updated_at(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                updated_at_type_0 = datetime.datetime.fromisoformat(data)



                return updated_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        updated_at = _parse_updated_at(d.pop("updated_at", UNSET))


        plugin_credentials_summary_item = cls(
            configured=configured,
            plugin_id=plugin_id,
            readiness=readiness,
            error=error,
            fields=fields,
            updated_at=updated_at,
        )


        plugin_credentials_summary_item.additional_properties = d
        return plugin_credentials_summary_item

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
