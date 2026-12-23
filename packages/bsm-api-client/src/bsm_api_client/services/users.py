import logging
from typing import Any, List, Literal, cast

from ..models import (
    AccessPreview,
    AccountPermissionsInfo,
    BaseApiResponse,
    RegistrationResponse,
    SetAccountPermissions,
    UserResponse,
)
from ..validation import parse_response
from .base import Service

_LOGGER = logging.getLogger(__name__.split(".")[0] + ".client.users")


class UsersService(Service):
    """Service for users-related endpoints."""

    async def async_get_users(self) -> List[UserResponse]:
        """Gets a list of all users.

        :returns: `List[UserResponse]`.

        .. code-block:: python

            response = await client.users.async_get_users()
        """
        _LOGGER.debug("Fetching users from /users/list")
        response = await self.async_call_generated(
            "list_users", authenticated=True, typed=True
        )
        return [parse_response(UserResponse, user) for user in response]

    async def async_delete_user(self, user_id: int) -> BaseApiResponse:
        """Deletes a user.

        :param user_id: The ID of the user to delete.

        :returns: `BaseApiResponse`.

        .. code-block:: python

            response = await client.users.async_delete_user(1)
        """
        _LOGGER.info("Deleting user %s", user_id)
        response = await self.async_call_generated(
            "delete_user",
            parameters={"user_id": user_id},
            authenticated=True,
            typed=True,
        )
        return cast(BaseApiResponse, parse_response(BaseApiResponse, response))

    async def async_update_user_role(self, user_id: int, role: str) -> BaseApiResponse:
        """Updates a user's role.

        :param user_id: The ID of the user.

        :param role: The new role.

        :returns: `BaseApiResponse`.

        .. code-block:: python

            response = await client.users.async_update_user_role(1, "moderator")
        """
        _LOGGER.info("Updating role for user %s to %s", user_id, role)
        response = await self.async_call_generated(
            "update_user_role",
            parameters={"user_id": user_id},
            body={"role": role},
            authenticated=True,
            typed=True,
        )
        return cast(BaseApiResponse, parse_response(BaseApiResponse, response))

    async def async_disable_user(self, user_id: int) -> BaseApiResponse:
        """Disables a user.

        :param user_id: The ID of the user.

        :returns: `BaseApiResponse`.

        .. code-block:: python

            response = await client.users.async_disable_user(1)
        """
        _LOGGER.info("Disabling user %s", user_id)
        response = await self.async_call_generated(
            "disable_user",
            parameters={"user_id": user_id},
            authenticated=True,
            typed=True,
        )
        return cast(BaseApiResponse, parse_response(BaseApiResponse, response))

    async def async_enable_user(self, user_id: int) -> BaseApiResponse:
        """Enables a user.

        :param user_id: The ID of the user.

        :returns: `BaseApiResponse`.

        .. code-block:: python

            response = await client.users.async_enable_user(1)
        """
        _LOGGER.info("Enabling user %s", user_id)
        response = await self.async_call_generated(
            "enable_user",
            parameters={"user_id": user_id},
            authenticated=True,
            typed=True,
        )
        return cast(BaseApiResponse, parse_response(BaseApiResponse, response))

    async def async_generate_invite_token(
        self,
        role: str,
        *,
        permission_mode: Literal["role", "custom"] = "role",
        permissions: list[str] | None = None,
    ) -> RegistrationResponse:
        """Generates an invite token.

        :param role: The role for the new user.
        :param permission_mode: Whether the invited user inherits role grants
            (``"role"``) or uses explicit permissions (``"custom"``).
        :param permissions: Explicit permission names when
            ``permission_mode="custom"``.

        :returns: `RegistrationResponse`.

        .. code-block:: python

            response = await client.users.async_generate_invite_token("moderator")
        """
        _LOGGER.info("Generating invite token for role %s", role)
        body: dict[str, Any] = {"role": role}
        if permission_mode != "role" or permissions is not None:
            body["permission_mode"] = permission_mode
        if permissions is not None:
            body["permissions"] = list(permissions)
        response = await self.async_call_generated(
            "generate_registration_token",
            body=body,
            authenticated=True,
            typed=True,
        )
        return cast(
            RegistrationResponse, parse_response(RegistrationResponse, response)
        )

    async def async_get_user_permissions(self, user_id: int) -> AccountPermissionsInfo:
        """Gets the permission mode and effective permissions for a user.

        :param user_id: The ID of the user.

        :returns: `AccountPermissionsInfo`.

        .. code-block:: python

            response = await client.users.async_get_user_permissions(2)
        """
        _LOGGER.debug("Fetching account permissions for user %s", user_id)
        response = await self.async_call_generated(
            "get_account_permissions",
            parameters={"user_id": user_id},
            authenticated=True,
            typed=True,
        )
        return cast(
            AccountPermissionsInfo,
            parse_response(AccountPermissionsInfo, response),
        )

    async def async_set_user_permissions(
        self, user_id: int, payload: SetAccountPermissions
    ) -> AccountPermissionsInfo:
        """Updates the permission mode and custom permissions for a user.

        :param user_id: The ID of the user.
        :param payload: The desired permission mode and optional permission list.

        :returns: `AccountPermissionsInfo`.

        .. code-block:: python

            payload = SetAccountPermissions(
                mode="custom", permissions=["servers:read", "servers:lifecycle"]
            )
            response = await client.users.async_set_user_permissions(2, payload)
        """
        _LOGGER.info(
            "Updating account permissions for user %s (mode=%s)",
            user_id,
            payload.mode,
        )
        response = await self.async_call_generated(
            "set_account_permissions",
            parameters={"user_id": user_id},
            body=payload.model_dump(exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(
            AccountPermissionsInfo,
            parse_response(AccountPermissionsInfo, response),
        )

    async def async_preview_user_permissions(
        self, user_id: int, payload: SetAccountPermissions
    ) -> AccessPreview:
        """Previews effective permissions for a proposed account permission change.

        :param user_id: The ID of the user.
        :param payload: The proposed permission mode and optional permission list.

        :returns: `AccessPreview`.

        .. code-block:: python

            payload = SetAccountPermissions(
                mode="custom", permissions=["servers:read"]
            )
            preview = await client.users.async_preview_user_permissions(2, payload)
        """
        _LOGGER.debug("Previewing account permissions for user %s", user_id)
        response = await self.async_call_generated(
            "preview_account_permissions",
            parameters={"user_id": user_id},
            body=payload.model_dump(exclude_none=True),
            authenticated=True,
            typed=True,
        )
        return cast(AccessPreview, parse_response(AccessPreview, response))
