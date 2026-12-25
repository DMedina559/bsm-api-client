from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast
import datetime

if TYPE_CHECKING:
  from ..models.backup_credential_key_entry import BackupCredentialKeyEntry





T = TypeVar("T", bound="BackupCredentialStatus")



@_attrs_define
class BackupCredentialStatus:
    """Non-secret status metadata for the host backup encryption keyring.
    
    :ivar configured: Value supplied to the operation.
    :ivar active_key_id: Value supplied to the operation.
    :ivar error: Value supplied to the operation.
    :ivar key_count: Default: 0.
    :ivar keys: Value supplied to the operation.
    :ivar updated_at: Value supplied to the operation."""

    configured: bool
    active_key_id: None | str | Unset = UNSET
    error: None | str | Unset = UNSET
    key_count: int | Unset = 0
    keys: list[BackupCredentialKeyEntry] | Unset = UNSET
    updated_at: datetime.datetime | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.backup_credential_key_entry import BackupCredentialKeyEntry # noqa: PLC0415
        configured = self.configured

        active_key_id: None | str | Unset
        if isinstance(self.active_key_id, Unset):
            active_key_id = UNSET
        else:
            active_key_id = self.active_key_id

        error: None | str | Unset
        if isinstance(self.error, Unset):
            error = UNSET
        else:
            error = self.error

        key_count = self.key_count

        keys: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.keys, Unset):
            keys = []
            for keys_item_data in self.keys:
                keys_item = keys_item_data.to_dict()
                keys.append(keys_item)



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
        })
        if active_key_id is not UNSET:
            field_dict["active_key_id"] = active_key_id
        if error is not UNSET:
            field_dict["error"] = error
        if key_count is not UNSET:
            field_dict["key_count"] = key_count
        if keys is not UNSET:
            field_dict["keys"] = keys
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.backup_credential_key_entry import BackupCredentialKeyEntry # noqa: PLC0415
        d = dict(src_dict)
        configured = d.pop("configured")

        def _parse_active_key_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        active_key_id = _parse_active_key_id(d.pop("active_key_id", UNSET))


        def _parse_error(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        error = _parse_error(d.pop("error", UNSET))


        key_count = d.pop("key_count", UNSET)

        _keys = d.pop("keys", UNSET)
        keys: list[BackupCredentialKeyEntry] | Unset = UNSET
        if _keys is not UNSET:
            keys = []
            for keys_item_data in _keys:
                keys_item = BackupCredentialKeyEntry.from_dict(keys_item_data)



                keys.append(keys_item)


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


        backup_credential_status = cls(
            configured=configured,
            active_key_id=active_key_id,
            error=error,
            key_count=key_count,
            keys=keys,
            updated_at=updated_at,
        )


        backup_credential_status.additional_properties = d
        return backup_credential_status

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
