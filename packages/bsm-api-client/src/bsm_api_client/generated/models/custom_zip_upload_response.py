from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast
from typing import Literal, cast






T = TypeVar("T", bound="CustomZipUploadResponse")



@_attrs_define
class CustomZipUploadResponse:
    """Response model for uploading a custom Bedrock server install ZIP.
    
    :ivar detected_version: Value supplied to the operation.
    :ivar filename: Value supplied to the operation.
    :ivar size_bytes: Value supplied to the operation.
    :ivar message: Value supplied to the operation.
    :ivar status: Default: 'success'."""

    detected_version: str
    filename: str
    size_bytes: int
    message: None | str | Unset = UNSET
    status: Literal['success'] | Unset = 'success'





    def to_dict(self) -> dict[str, Any]:
        detected_version = self.detected_version

        filename = self.filename

        size_bytes = self.size_bytes

        message: None | str | Unset
        if isinstance(self.message, Unset):
            message = UNSET
        else:
            message = self.message

        status = self.status


        field_dict: dict[str, Any] = {}

        field_dict.update({
            "detected_version": detected_version,
            "filename": filename,
            "size_bytes": size_bytes,
        })
        if message is not UNSET:
            field_dict["message"] = message
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        detected_version = d.pop("detected_version")

        filename = d.pop("filename")

        size_bytes = d.pop("size_bytes")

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

        custom_zip_upload_response = cls(
            detected_version=detected_version,
            filename=filename,
            size_bytes=size_bytes,
            message=message,
            status=status,
        )

        return custom_zip_upload_response

