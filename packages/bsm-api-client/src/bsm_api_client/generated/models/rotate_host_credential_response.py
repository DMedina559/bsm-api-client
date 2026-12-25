from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.rotate_host_credential_response_kind import RotateHostCredentialResponseKind
from ..models.rotate_host_credential_response_status import RotateHostCredentialResponseStatus
from ..types import UNSET, Unset
from typing import cast
import datetime






T = TypeVar("T", bound="RotateHostCredentialResponse")



@_attrs_define
class RotateHostCredentialResponse:
    """Response model returned after safely rotating a host credential.
    
    :ivar configured: Value supplied to the operation.
    :ivar kind: Value supplied to the operation.
    :ivar message: Value supplied to the operation.
    :ivar active_key_id: Value supplied to the operation.
    :ivar fingerprint: Value supplied to the operation.
    :ivar key_count: Value supplied to the operation.
    :ivar reencrypted_accounts: Value supplied to the operation.
    :ivar sessions_revoked: Value supplied to the operation.
    :ivar status: Default: RotateHostCredentialResponseStatus.SUCCESS.
    :ivar updated_at: Value supplied to the operation."""

    configured: bool
    kind: RotateHostCredentialResponseKind
    message: str
    active_key_id: None | str | Unset = UNSET
    fingerprint: None | str | Unset = UNSET
    key_count: int | None | Unset = UNSET
    reencrypted_accounts: int | None | Unset = UNSET
    sessions_revoked: int | None | Unset = UNSET
    status: RotateHostCredentialResponseStatus | Unset = RotateHostCredentialResponseStatus.SUCCESS
    updated_at: datetime.datetime | None | Unset = UNSET





    def to_dict(self) -> dict[str, Any]:
        configured = self.configured

        kind = self.kind.value

        message = self.message

        active_key_id: None | str | Unset
        if isinstance(self.active_key_id, Unset):
            active_key_id = UNSET
        else:
            active_key_id = self.active_key_id

        fingerprint: None | str | Unset
        if isinstance(self.fingerprint, Unset):
            fingerprint = UNSET
        else:
            fingerprint = self.fingerprint

        key_count: int | None | Unset
        if isinstance(self.key_count, Unset):
            key_count = UNSET
        else:
            key_count = self.key_count

        reencrypted_accounts: int | None | Unset
        if isinstance(self.reencrypted_accounts, Unset):
            reencrypted_accounts = UNSET
        else:
            reencrypted_accounts = self.reencrypted_accounts

        sessions_revoked: int | None | Unset
        if isinstance(self.sessions_revoked, Unset):
            sessions_revoked = UNSET
        else:
            sessions_revoked = self.sessions_revoked

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value


        updated_at: None | str | Unset
        if isinstance(self.updated_at, Unset):
            updated_at = UNSET
        elif isinstance(self.updated_at, datetime.datetime):
            updated_at = self.updated_at.isoformat()
        else:
            updated_at = self.updated_at


        field_dict: dict[str, Any] = {}

        field_dict.update({
            "configured": configured,
            "kind": kind,
            "message": message,
        })
        if active_key_id is not UNSET:
            field_dict["active_key_id"] = active_key_id
        if fingerprint is not UNSET:
            field_dict["fingerprint"] = fingerprint
        if key_count is not UNSET:
            field_dict["key_count"] = key_count
        if reencrypted_accounts is not UNSET:
            field_dict["reencrypted_accounts"] = reencrypted_accounts
        if sessions_revoked is not UNSET:
            field_dict["sessions_revoked"] = sessions_revoked
        if status is not UNSET:
            field_dict["status"] = status
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        configured = d.pop("configured")

        kind = RotateHostCredentialResponseKind(d.pop("kind"))




        message = d.pop("message")

        def _parse_active_key_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        active_key_id = _parse_active_key_id(d.pop("active_key_id", UNSET))


        def _parse_fingerprint(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        fingerprint = _parse_fingerprint(d.pop("fingerprint", UNSET))


        def _parse_key_count(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        key_count = _parse_key_count(d.pop("key_count", UNSET))


        def _parse_reencrypted_accounts(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        reencrypted_accounts = _parse_reencrypted_accounts(d.pop("reencrypted_accounts", UNSET))


        def _parse_sessions_revoked(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        sessions_revoked = _parse_sessions_revoked(d.pop("sessions_revoked", UNSET))


        _status = d.pop("status", UNSET)
        status: RotateHostCredentialResponseStatus | Unset
        if isinstance(_status,  Unset):
            status = UNSET
        else:
            status = RotateHostCredentialResponseStatus(_status)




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


        rotate_host_credential_response = cls(
            configured=configured,
            kind=kind,
            message=message,
            active_key_id=active_key_id,
            fingerprint=fingerprint,
            key_count=key_count,
            reencrypted_accounts=reencrypted_accounts,
            sessions_revoked=sessions_revoked,
            status=status,
            updated_at=updated_at,
        )

        return rotate_host_credential_response

