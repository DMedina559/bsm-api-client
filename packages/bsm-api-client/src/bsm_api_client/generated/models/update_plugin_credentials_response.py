from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.update_plugin_credentials_response_readiness import UpdatePluginCredentialsResponseReadiness
from ..models.update_plugin_credentials_response_status import UpdatePluginCredentialsResponseStatus
from ..types import UNSET, Unset
from typing import cast
import datetime

if TYPE_CHECKING:
  from ..models.update_plugin_credentials_response_fields import UpdatePluginCredentialsResponseFields





T = TypeVar("T", bound="UpdatePluginCredentialsResponse")



@_attrs_define
class UpdatePluginCredentialsResponse:
    """Write-only response model returned after updating plugin credentials.
    
    :ivar configured: Value supplied to the operation.
    :ivar message: Value supplied to the operation.
    :ivar readiness: Value supplied to the operation.
    :ivar fields: Value supplied to the operation.
    :ivar status: Default: UpdatePluginCredentialsResponseStatus.SUCCESS.
    :ivar updated_at: Value supplied to the operation."""

    configured: bool
    message: str
    readiness: UpdatePluginCredentialsResponseReadiness
    fields: UpdatePluginCredentialsResponseFields | Unset = UNSET
    status: UpdatePluginCredentialsResponseStatus | Unset = UpdatePluginCredentialsResponseStatus.SUCCESS
    updated_at: datetime.datetime | None | Unset = UNSET





    def to_dict(self) -> dict[str, Any]:
        from ..models.update_plugin_credentials_response_fields import UpdatePluginCredentialsResponseFields # noqa: PLC0415
        configured = self.configured

        message = self.message

        readiness = self.readiness.value

        fields: dict[str, Any] | Unset = UNSET
        if not isinstance(self.fields, Unset):
            fields = self.fields.to_dict()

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
            "message": message,
            "readiness": readiness,
        })
        if fields is not UNSET:
            field_dict["fields"] = fields
        if status is not UNSET:
            field_dict["status"] = status
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.update_plugin_credentials_response_fields import UpdatePluginCredentialsResponseFields # noqa: PLC0415
        d = dict(src_dict)
        configured = d.pop("configured")

        message = d.pop("message")

        readiness = UpdatePluginCredentialsResponseReadiness(d.pop("readiness"))




        _fields = d.pop("fields", UNSET)
        fields: UpdatePluginCredentialsResponseFields | Unset
        if isinstance(_fields,  Unset):
            fields = UNSET
        else:
            fields = UpdatePluginCredentialsResponseFields.from_dict(_fields)




        _status = d.pop("status", UNSET)
        status: UpdatePluginCredentialsResponseStatus | Unset
        if isinstance(_status,  Unset):
            status = UNSET
        else:
            status = UpdatePluginCredentialsResponseStatus(_status)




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


        update_plugin_credentials_response = cls(
            configured=configured,
            message=message,
            readiness=readiness,
            fields=fields,
            status=status,
            updated_at=updated_at,
        )

        return update_plugin_credentials_response

