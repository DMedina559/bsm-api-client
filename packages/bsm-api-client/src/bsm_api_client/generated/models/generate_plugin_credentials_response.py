from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.generate_plugin_credentials_response_readiness import GeneratePluginCredentialsResponseReadiness
from ..models.generate_plugin_credentials_response_status import GeneratePluginCredentialsResponseStatus
from ..types import UNSET, Unset
from typing import cast
import datetime

if TYPE_CHECKING:
  from ..models.generate_plugin_credentials_response_fields import GeneratePluginCredentialsResponseFields
  from ..models.generate_plugin_credentials_response_revealed import GeneratePluginCredentialsResponseRevealed





T = TypeVar("T", bound="GeneratePluginCredentialsResponse")



@_attrs_define
class GeneratePluginCredentialsResponse:
    """Response model returned after generating declarative plugin credentials.
    
    ``revealed`` only contains plaintext values for fields explicitly marked
    ``reveal_once=True`` and is returned once at generation time.
    
    :ivar configured: Value supplied to the operation.
    :ivar message: Value supplied to the operation.
    :ivar readiness: Value supplied to the operation.
    :ivar fields: Value supplied to the operation.
    :ivar generated_fields: Value supplied to the operation.
    :ivar revealed: Value supplied to the operation.
    :ivar status: Default: GeneratePluginCredentialsResponseStatus.SUCCESS.
    :ivar updated_at: Value supplied to the operation."""

    configured: bool
    message: str
    readiness: GeneratePluginCredentialsResponseReadiness
    fields: GeneratePluginCredentialsResponseFields | Unset = UNSET
    generated_fields: list[str] | Unset = UNSET
    revealed: GeneratePluginCredentialsResponseRevealed | Unset = UNSET
    status: GeneratePluginCredentialsResponseStatus | Unset = GeneratePluginCredentialsResponseStatus.SUCCESS
    updated_at: datetime.datetime | None | Unset = UNSET





    def to_dict(self) -> dict[str, Any]:
        from ..models.generate_plugin_credentials_response_fields import GeneratePluginCredentialsResponseFields # noqa: PLC0415
        from ..models.generate_plugin_credentials_response_revealed import GeneratePluginCredentialsResponseRevealed # noqa: PLC0415
        configured = self.configured

        message = self.message

        readiness = self.readiness.value

        fields: dict[str, Any] | Unset = UNSET
        if not isinstance(self.fields, Unset):
            fields = self.fields.to_dict()

        generated_fields: list[str] | Unset = UNSET
        if not isinstance(self.generated_fields, Unset):
            generated_fields = self.generated_fields



        revealed: dict[str, Any] | Unset = UNSET
        if not isinstance(self.revealed, Unset):
            revealed = self.revealed.to_dict()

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
        if generated_fields is not UNSET:
            field_dict["generated_fields"] = generated_fields
        if revealed is not UNSET:
            field_dict["revealed"] = revealed
        if status is not UNSET:
            field_dict["status"] = status
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.generate_plugin_credentials_response_fields import GeneratePluginCredentialsResponseFields # noqa: PLC0415
        from ..models.generate_plugin_credentials_response_revealed import GeneratePluginCredentialsResponseRevealed # noqa: PLC0415
        d = dict(src_dict)
        configured = d.pop("configured")

        message = d.pop("message")

        readiness = GeneratePluginCredentialsResponseReadiness(d.pop("readiness"))




        _fields = d.pop("fields", UNSET)
        fields: GeneratePluginCredentialsResponseFields | Unset
        if isinstance(_fields,  Unset):
            fields = UNSET
        else:
            fields = GeneratePluginCredentialsResponseFields.from_dict(_fields)




        generated_fields = cast(list[str], d.pop("generated_fields", UNSET))


        _revealed = d.pop("revealed", UNSET)
        revealed: GeneratePluginCredentialsResponseRevealed | Unset
        if isinstance(_revealed,  Unset):
            revealed = UNSET
        else:
            revealed = GeneratePluginCredentialsResponseRevealed.from_dict(_revealed)




        _status = d.pop("status", UNSET)
        status: GeneratePluginCredentialsResponseStatus | Unset
        if isinstance(_status,  Unset):
            status = UNSET
        else:
            status = GeneratePluginCredentialsResponseStatus(_status)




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


        generate_plugin_credentials_response = cls(
            configured=configured,
            message=message,
            readiness=readiness,
            fields=fields,
            generated_fields=generated_fields,
            revealed=revealed,
            status=status,
            updated_at=updated_at,
        )

        return generate_plugin_credentials_response

