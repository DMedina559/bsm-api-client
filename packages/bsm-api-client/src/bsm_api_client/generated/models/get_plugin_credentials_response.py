from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.get_plugin_credentials_response_readiness import GetPluginCredentialsResponseReadiness
from ..types import UNSET, Unset
from typing import cast
from typing import Literal, cast
import datetime

if TYPE_CHECKING:
  from ..models.get_plugin_credentials_response_credentials_schema import GetPluginCredentialsResponseCredentialsSchema
  from ..models.get_plugin_credentials_response_fields import GetPluginCredentialsResponseFields





T = TypeVar("T", bound="GetPluginCredentialsResponse")



@_attrs_define
class GetPluginCredentialsResponse:
    """Response model containing a plugin's readiness status and sanitized schema.
    
    :ivar configured: Value supplied to the operation.
    :ivar readiness: Value supplied to the operation.
    :ivar credentials_schema: Value supplied to the operation.
    :ivar fields: Value supplied to the operation.
    :ivar message: Value supplied to the operation.
    :ivar status: Default: 'success'.
    :ivar updated_at: Value supplied to the operation."""

    configured: bool
    readiness: GetPluginCredentialsResponseReadiness
    credentials_schema: GetPluginCredentialsResponseCredentialsSchema | Unset = UNSET
    fields: GetPluginCredentialsResponseFields | Unset = UNSET
    message: None | str | Unset = UNSET
    status: Literal['success'] | Unset = 'success'
    updated_at: datetime.datetime | None | Unset = UNSET





    def to_dict(self) -> dict[str, Any]:
        from ..models.get_plugin_credentials_response_credentials_schema import GetPluginCredentialsResponseCredentialsSchema # noqa: PLC0415
        from ..models.get_plugin_credentials_response_fields import GetPluginCredentialsResponseFields # noqa: PLC0415
        configured = self.configured

        readiness = self.readiness.value

        credentials_schema: dict[str, Any] | Unset = UNSET
        if not isinstance(self.credentials_schema, Unset):
            credentials_schema = self.credentials_schema.to_dict()

        fields: dict[str, Any] | Unset = UNSET
        if not isinstance(self.fields, Unset):
            fields = self.fields.to_dict()

        message: None | str | Unset
        if isinstance(self.message, Unset):
            message = UNSET
        else:
            message = self.message

        status = self.status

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
            "readiness": readiness,
        })
        if credentials_schema is not UNSET:
            field_dict["credentials_schema"] = credentials_schema
        if fields is not UNSET:
            field_dict["fields"] = fields
        if message is not UNSET:
            field_dict["message"] = message
        if status is not UNSET:
            field_dict["status"] = status
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.get_plugin_credentials_response_credentials_schema import GetPluginCredentialsResponseCredentialsSchema # noqa: PLC0415
        from ..models.get_plugin_credentials_response_fields import GetPluginCredentialsResponseFields # noqa: PLC0415
        d = dict(src_dict)
        configured = d.pop("configured")

        readiness = GetPluginCredentialsResponseReadiness(d.pop("readiness"))




        _credentials_schema = d.pop("credentials_schema", UNSET)
        credentials_schema: GetPluginCredentialsResponseCredentialsSchema | Unset
        if isinstance(_credentials_schema,  Unset):
            credentials_schema = UNSET
        else:
            credentials_schema = GetPluginCredentialsResponseCredentialsSchema.from_dict(_credentials_schema)




        _fields = d.pop("fields", UNSET)
        fields: GetPluginCredentialsResponseFields | Unset
        if isinstance(_fields,  Unset):
            fields = UNSET
        else:
            fields = GetPluginCredentialsResponseFields.from_dict(_fields)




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


        get_plugin_credentials_response = cls(
            configured=configured,
            readiness=readiness,
            credentials_schema=credentials_schema,
            fields=fields,
            message=message,
            status=status,
            updated_at=updated_at,
        )

        return get_plugin_credentials_response

