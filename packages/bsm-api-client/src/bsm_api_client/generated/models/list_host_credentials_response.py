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
  from ..models.backup_credential_status import BackupCredentialStatus
  from ..models.jwt_credential_status import JwtCredentialStatus
  from ..models.mfa_credential_status import MfaCredentialStatus





T = TypeVar("T", bound="ListHostCredentialsResponse")



@_attrs_define
class ListHostCredentialsResponse:
    """Response model containing non-secret host credential status metadata.
    
    :ivar backup: Non-secret status metadata for the host backup encryption keyring.
    :ivar jwt: Non-secret status metadata for the host JWT signing key.
    :ivar mfa: Non-secret status metadata for the host MFA encryption key.
    :ivar message: Value supplied to the operation.
    :ivar status: Default: 'success'."""

    backup: BackupCredentialStatus
    jwt: JwtCredentialStatus
    mfa: MfaCredentialStatus
    message: None | str | Unset = UNSET
    status: Literal['success'] | Unset = 'success'





    def to_dict(self) -> dict[str, Any]:
        from ..models.backup_credential_status import BackupCredentialStatus # noqa: PLC0415
        from ..models.jwt_credential_status import JwtCredentialStatus # noqa: PLC0415
        from ..models.mfa_credential_status import MfaCredentialStatus # noqa: PLC0415
        backup = self.backup.to_dict()

        jwt = self.jwt.to_dict()

        mfa = self.mfa.to_dict()

        message: None | str | Unset
        if isinstance(self.message, Unset):
            message = UNSET
        else:
            message = self.message

        status = self.status


        field_dict: dict[str, Any] = {}

        field_dict.update({
            "backup": backup,
            "jwt": jwt,
            "mfa": mfa,
        })
        if message is not UNSET:
            field_dict["message"] = message
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.backup_credential_status import BackupCredentialStatus # noqa: PLC0415
        from ..models.jwt_credential_status import JwtCredentialStatus # noqa: PLC0415
        from ..models.mfa_credential_status import MfaCredentialStatus # noqa: PLC0415
        d = dict(src_dict)
        backup = BackupCredentialStatus.from_dict(d.pop("backup"))




        jwt = JwtCredentialStatus.from_dict(d.pop("jwt"))




        mfa = MfaCredentialStatus.from_dict(d.pop("mfa"))




        def _parse_message(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        message = _parse_message(d.pop("message", UNSET))


        status = cast(Literal['success'] | Unset , d.pop("status", UNSET))
        if status != 'success'and not isinstance(status, Unset):
            raise ValueError(f"status must match const 'success', got '{status}'")

        list_host_credentials_response = cls(
            backup=backup,
            jwt=jwt,
            mfa=mfa,
            message=message,
            status=status,
        )

        return list_host_credentials_response

