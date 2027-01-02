# Generated from bundled OpenAPI by scripts/generate_models.py.
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import ConfigDict, Field, JsonValue, SecretStr

from bsm_api_client.contract_base import ContractModel


class AccessPolicyInfo(ContractModel):
    """Validate and serialize the AccessPolicyInfo contract."""

    model_config = ConfigDict(extra="forbid")
    permissions: dict[str, str] = Field(..., title="Permissions")
    revision: str = Field(..., title="Revision")
    role_permissions: dict[str, list[str]] = Field(..., title="Role Permissions")
    server_permissions: list[str] = Field(..., title="Server Permissions")
    token_permissions: list[str] = Field(..., title="Token Permissions")


class AccessPreview(ContractModel):
    """Validate and serialize the AccessPreview contract."""

    model_config = ConfigDict(extra="forbid")
    effective_permissions: list[str] = Field(..., title="Effective Permissions")
    policy_revision: str = Field(..., title="Policy Revision")
    requested_permissions: list[str] = Field(..., title="Requested Permissions")
    server_permissions: dict[str, list[str]] = Field(..., title="Server Permissions")
    unavailable_permissions: list[str] = Field(..., title="Unavailable Permissions")


class AccessServerInfo(ContractModel):
    """Validate and serialize the AccessServerInfo contract."""

    model_config = ConfigDict(extra="forbid")
    id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Id")
    name: str = Field(..., title="Name")
    permissions: list[str] = Field(..., title="Permissions")


class AccountPermissionsInfo(ContractModel):
    """Validate and serialize the AccountPermissionsInfo contract."""

    model_config = ConfigDict(extra="forbid")
    effective_permissions: list[str] = Field(..., title="Effective Permissions")
    mode: Literal["role", "custom"] = Field(..., title="Mode")
    permissions: list[str] = Field(..., title="Permissions")
    policy_revision: str = Field(..., title="Policy Revision")
    role: Literal["admin", "moderator", "user"] = Field(..., title="Role")
    user_id: int = Field(..., title="User Id")


class ActionResponse(ContractModel):
    """Validate and serialize the ActionResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


ServerName = Annotated[
    str,
    Field(
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    ),
]


class AddPlayerWarningPayload(ContractModel):
    """Request payload for issuing an administrative warning to a player."""

    model_config = ConfigDict(extra="forbid")
    reason: str = Field(..., max_length=500, min_length=1, title="Reason")
    server_name: ServerName | None = Field(None, title="Server Name")


class AddonActionItem(ContractModel):
    """Identifies one installed addon pack for a batch action."""

    model_config = ConfigDict(extra="forbid")
    pack_type: Literal["behavior", "resource"] = Field(
        ...,
        description="The type of the pack: 'behavior' or 'resource'.",
        title="Pack Type",
    )
    pack_uuid: str = Field(
        ...,
        description="The UUID of the pack.",
        min_length=1,
        pattern=".*\\S.*",
        title="Pack Uuid",
    )


class AddonBatchActionPayload(ContractModel):
    """Request model for batch addon mutations (enable, disable, uninstall)."""

    model_config = ConfigDict(extra="forbid")
    addons: list[AddonActionItem] = Field(
        ...,
        description="One or more addons to modify in a single batch.",
        min_length=1,
        title="Addons",
    )
    restart_only_on_success: bool | None = Field(
        True,
        description="Only restart the server after stopping if the operation succeeds.",
        title="Restart Only On Success",
    )
    stop_start_server: bool | None = Field(
        False,
        description="Stop the server before applying addon changes and restart it afterward.",
        title="Stop Start Server",
    )


File = Annotated[str, Field(min_length=1, pattern=".*\\S.*")]


class AddonInstallPayload(ContractModel):
    """Request model for batch installing addon archive files."""

    model_config = ConfigDict(extra="forbid")
    files: list[File] = Field(
        ...,
        description="One or more .mcaddon or .mcpack filenames from the content addons directory.",
        min_length=1,
        title="Files",
    )
    restart_only_on_success: bool | None = Field(
        True,
        description="Only restart the server after stopping if installation succeeds.",
        title="Restart Only On Success",
    )
    stop_start_server: bool | None = Field(
        False,
        description="Stop the server before installing addons and restart it afterward.",
        title="Stop Start Server",
    )


Uuid = Annotated[str, Field(min_length=1, pattern=".*\\S.*")]


class AddonReorderPayload(ContractModel):
    """Request model for reordering active addons."""

    model_config = ConfigDict(extra="forbid")
    pack_type: Literal["behavior", "resource"] = Field(
        ...,
        description="The type of the pack: 'behavior' or 'resource'.",
        title="Pack Type",
    )
    restart_only_on_success: bool | None = Field(
        True,
        description="Only restart the server after stopping if the reorder succeeds.",
        title="Restart Only On Success",
    )
    stop_start_server: bool | None = Field(
        False,
        description="Stop the server before reordering addons and restart it afterward.",
        title="Stop Start Server",
    )
    uuids: list[Uuid] = Field(
        ...,
        description="The exact list of currently active UUIDs in the new desired order.",
        title="Uuids",
    )


class AddonSubpackPayload(ContractModel):
    """Request model for changing the active subpack of an addon."""

    model_config = ConfigDict(extra="forbid")
    pack_type: Literal["behavior", "resource"] = Field(
        ...,
        description="The type of the pack: 'behavior' or 'resource'.",
        title="Pack Type",
    )
    pack_uuid: str = Field(
        ...,
        description="The UUID of the pack.",
        min_length=1,
        pattern=".*\\S.*",
        title="Pack Uuid",
    )
    restart_only_on_success: bool | None = Field(
        True,
        description="Only restart the server after stopping if the update succeeds.",
        title="Restart Only On Success",
    )
    stop_start_server: bool | None = Field(
        False,
        description="Stop the server before updating the subpack and restart it afterward.",
        title="Stop Start Server",
    )
    subpack_name: str = Field(
        ...,
        description="The folder name of the subpack to activate.",
        min_length=1,
        pattern=".*\\S.*",
        title="Subpack Name",
    )


class AllowlistPlayer(ContractModel):
    """Validate and serialize the AllowlistPlayer contract."""

    model_config = ConfigDict(extra="forbid")
    alias: str | None = Field(None, title="Alias")
    ignoresPlayerLimit: bool | None = Field(False, title="Ignoresplayerlimit")
    name: str = Field(..., min_length=1, pattern=".*\\S.*", title="Name")
    xuid: str | None = Field(None, title="Xuid")


Alias = Annotated[str, Field(max_length=80, title="Alias")]
Xuid = Annotated[
    str,
    Field(
        examples=["2535412345678901"],
        max_length=20,
        min_length=1,
        pattern="^\\d{1,20}$",
        title="Xuid",
    ),
]


class AllowlistPlayerPayload(ContractModel):
    """Single player entry for allowlist batch addition."""

    model_config = ConfigDict(extra="forbid")
    alias: Alias | None = Field(None, title="Alias")
    ignoresPlayerLimit: bool | None = Field(False, title="Ignoresplayerlimit")
    name: str = Field(..., min_length=1, pattern=".*\\S.*", title="Name")
    xuid: Xuid | None = Field(None, title="Xuid")


Player = Annotated[str, Field(min_length=1, pattern=".*\\S.*")]


class AllowlistRemovePayload(ContractModel):
    """Request model for removing players from the allowlist."""

    model_config = ConfigDict(extra="forbid")
    players: list[Player] = Field(
        ...,
        description="List of player gamertags to remove.",
        min_length=1,
        title="Players",
    )


class ApiVersionInfo(ContractModel):
    """Public metadata for one HTTP API version."""

    model_config = ConfigDict(extra="forbid")
    deprecation_message: str | None = Field(None, title="Deprecation Message")
    openapi: str = Field(..., title="Openapi")
    plugin_ext_prefix: str = Field(..., title="Plugin Ext Prefix")
    prefix: str = Field(..., title="Prefix")
    status: Literal["current", "supported", "deprecated"] = Field(..., title="Status")
    sunset: str | None = Field(None, title="Sunset")
    websocket: str = Field(..., title="Websocket")


class ApiVersionsResponse(ContractModel):
    """Unversioned discovery payload describing supported HTTP and Plugin API versions."""

    model_config = ConfigDict(extra="forbid")
    app_version: str = Field(..., title="App Version")
    latest: str = Field(..., title="Latest")
    plugin_api_version: str | None = Field("1.0", title="Plugin Api Version")
    status: Literal["success"] = Field("success", title="Status")
    supported: list[str] = Field(..., title="Supported")
    versions: dict[str, ApiVersionInfo] = Field(..., title="Versions")


DurationSeconds = Annotated[int, Field(ge=60, le=315360000, title="Duration Seconds")]
Reason = Annotated[str, Field(max_length=255, title="Reason")]
Server = Annotated[
    str, Field(examples=["example"], min_length=1, pattern="^[a-zA-Z0-9_-]+$")
]


class ApplyPlayerGroupPayload(ContractModel):
    """Request payload for bulk-applying a player group to one or more servers."""

    model_config = ConfigDict(extra="forbid")
    action: Literal[
        "allowlist_add",
        "allowlist_remove",
        "permissions_set",
        "permissions_remove",
        "ban_add",
        "ban_remove",
    ] = Field(..., title="Action")
    duration_seconds: DurationSeconds | None = Field(None, title="Duration Seconds")
    expires_at: str | None = Field(None, title="Expires At")
    ignores_player_limit: bool | None = Field(False, title="Ignores Player Limit")
    permission: Literal["visitor", "member", "operator"] | None = Field(
        None, title="Permission"
    )
    reason: Reason | None = Field(None, title="Reason")
    servers: list[Server] = Field(..., min_length=1, title="Servers")


class BackupCopy(ContractModel):
    """Validate and serialize the BackupCopy contract."""

    model_config = ConfigDict(extra="forbid")
    attempts: int | None = Field(0, title="Attempts")
    completed_at: str | None = Field(None, title="Completed At")
    error: str | None = Field(None, title="Error")
    next_retry_at: str | None = Field(None, title="Next Retry At")
    status: Literal["pending", "completed", "failed", "pruned"] = Field(
        ..., title="Status"
    )


class BackupCredentialKeyEntry(ContractModel):
    """Non-secret metadata for one backup key in the host keyring."""

    created_at: str = Field(..., title="Created At")
    key_id: str = Field(..., title="Key Id")


class BackupCredentialStatus(ContractModel):
    """Non-secret status metadata for the host backup encryption keyring."""

    active_key_id: str | None = Field(None, title="Active Key Id")
    configured: bool = Field(..., title="Configured")
    error: str | None = Field(None, title="Error")
    key_count: int | None = Field(0, title="Key Count")
    keys: list[BackupCredentialKeyEntry] | None = Field(None, title="Keys")
    updated_at: datetime | None = Field(None, title="Updated At")


class BackupFile(ContractModel):
    """Validate and serialize the BackupFile contract."""

    model_config = ConfigDict(extra="forbid")
    component: Literal[
        "server_directory",
        "world",
        "server.properties",
        "allowlist.json",
        "permissions.json",
        "script_config",
        "bsm_settings",
        "behavior_packs",
        "resource_packs",
        "development_behavior_packs",
        "development_resource_packs",
    ] = Field(..., title="Component")
    executable: bool | None = Field(False, title="Executable")
    path: str = Field(..., title="Path")
    sha256: str = Field(..., pattern="^[a-f0-9]{64}$", title="Sha256")
    size: int = Field(..., ge=0, title="Size")


class BackupManifest(ContractModel):
    """Validate and serialize the BackupManifest contract."""

    model_config = ConfigDict(extra="forbid")
    backup_id: UUID = Field(..., title="Backup Id")
    bedrock_version: str = Field(..., title="Bedrock Version")
    bsm_version: str = Field(..., title="Bsm Version")
    capture_finished_at: datetime = Field(..., title="Capture Finished At")
    capture_method: Literal["offline", "live"] = Field(..., title="Capture Method")
    capture_started_at: datetime = Field(..., title="Capture Started At")
    components: dict[
        Literal[
            "server_directory",
            "world",
            "server.properties",
            "allowlist.json",
            "permissions.json",
            "script_config",
            "bsm_settings",
            "behavior_packs",
            "resource_packs",
            "development_behavior_packs",
            "development_resource_packs",
        ],
        Literal["included", "absent"],
    ] = Field(..., title="Components")
    created_at: datetime = Field(..., title="Created At")
    directories: list[str] | None = Field(None, title="Directories")
    files: list[BackupFile] = Field(..., title="Files")
    format: Literal["bsmbackup"] = Field("bsmbackup", title="Format")
    format_version: Literal[1] = Field(1, title="Format Version")
    mode: Literal["world", "selected", "full"] | None = Field(None, title="Mode")
    reason: (
        Literal["manual", "pre_start", "pre_update", "pre_restore", "scheduled"] | None
    ) = Field("manual", title="Reason")
    selected_components: (
        list[
            Literal[
                "server_directory",
                "world",
                "server.properties",
                "allowlist.json",
                "permissions.json",
                "script_config",
                "bsm_settings",
                "behavior_packs",
                "resource_packs",
                "development_behavior_packs",
                "development_resource_packs",
            ]
        ]
        | None
    ) = Field(None, title="Selected Components")
    source_architecture: str | None = Field(None, title="Source Architecture")
    source_platform: str | None = Field(None, title="Source Platform")
    source_server: str = Field(..., title="Source Server")
    source_world: str = Field(..., title="Source World")
    warnings: list[str] | None = Field(None, title="Warnings")


class BackupVerification(ContractModel):
    """Validate and serialize the BackupVerification contract."""

    model_config = ConfigDict(extra="forbid")
    error: str | None = Field(None, title="Error")
    status: Literal["unverified", "verified", "failed"] | None = Field(
        "unverified", title="Status"
    )
    verified_at: str | None = Field(None, title="Verified At")


class BackupsDiagnostics(ContractModel):
    """Validate and serialize the BackupsDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    archives: int = Field(..., title="Archives")
    destination_failures: int = Field(..., title="Destination Failures")
    failed: int = Field(..., title="Failed")
    kind: Literal["backups"] = Field("backups", title="Kind")
    missing_keys: int = Field(..., title="Missing Keys")
    servers: int = Field(..., title="Servers")
    total_bytes: int = Field(..., title="Total Bytes")
    without_backup: int = Field(..., title="Without Backup")


class BanEnforcementStatus(ContractModel):
    """Validate and serialize the BanEnforcementStatus contract."""

    model_config = ConfigDict(extra="forbid")
    available: bool = Field(..., title="Available")
    error: str | None = Field(None, title="Error")


class BanInfo(ContractModel):
    """Validate and serialize the BanInfo contract."""

    model_config = ConfigDict(extra="forbid")
    alias: str | None = Field(None, title="Alias")
    banned_at: str | None = Field(None, title="Banned At")
    banned_by: str | None = Field(None, title="Banned By")
    expires_at: str | None = Field(None, title="Expires At")
    id: int | None = Field(None, title="Id")
    is_global: bool | None = Field(False, title="Is Global")
    player_name: str = Field(..., title="Player Name")
    reason: str | None = Field(None, title="Reason")
    server_name: str | None = Field(None, title="Server Name")
    unban_schedule_id: str | None = Field(None, title="Unban Schedule Id")
    xuid: str = Field(..., title="Xuid")


class BanPlayerPayload(ContractModel):
    """Single player entry for server or global ban batch addition."""

    model_config = ConfigDict(extra="forbid")
    duration_seconds: DurationSeconds | None = Field(None, title="Duration Seconds")
    expires_at: str | None = Field(None, title="Expires At")
    name: str = Field(..., min_length=1, pattern=".*\\S.*", title="Name")
    reason: str | None = Field(None, title="Reason")
    xuid: str = Field(
        ...,
        examples=["2535412345678901"],
        max_length=20,
        min_length=1,
        pattern="^\\d{1,20}$",
        title="Xuid",
    )


Reason1 = Annotated[str, Field(max_length=500, title="Reason")]


class BanRemoveRequest(ContractModel):
    """Request model for removing server or global bans by XUID."""

    model_config = ConfigDict(extra="forbid")
    players: list[Player] = Field(
        ..., description="List of player XUIDs to unban.", min_length=1, title="Players"
    )
    reason: Reason1 | None = Field(None, title="Reason")


class BaseApiResponse(ContractModel):
    """Validate and serialize the BaseApiResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    status: Literal["success", "skipped", "partial"] = Field(..., title="Status")


class BodyImportServerSnapshot(ContractModel):
    file: bytes = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="File",
    )
    recovery_key: str | None = Field(None, title="Recovery Key")


GrantType = Annotated[str, Field(pattern="^password$", title="Grant Type")]


class BodyLogin(ContractModel):
    client_id: str | None = Field(None, title="Client Id")
    client_secret: SecretStr | None = Field(None, title="Client Secret")
    grant_type: GrantType | None = Field(None, title="Grant Type")
    otp: str | None = Field("", max_length=128, title="Otp")
    password: SecretStr = Field(..., title="Password")
    remember_device: bool | None = Field(False, title="Remember Device")
    remember_me: bool | None = Field(False, title="Remember Me")
    scope: str | None = Field("", title="Scope")
    trusted_device_token: SecretStr | None = Field(None, title="Trusted Device Token")
    username: str = Field(..., title="Username")


class BodyUploadContentFile(ContractModel):
    file: bytes = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="File",
    )


class BodyUploadCustomZip(ContractModel):
    file: bytes = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="File",
    )


class BodyUploadPlugin(ContractModel):
    file: bytes = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="File",
    )


class BodyUploadTheme(ContractModel):
    file: bytes = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="File",
    )


class BucketPacketLimitParams(ContractModel):
    """Parameters for Bedrock's ``BucketPacketLimitAlgorithm``."""

    drainRatePerSec: float = Field(
        ...,
        description="Bucket drain rate per second in [0.0, 10000.0].",
        ge=0.0,
        le=10000.0,
        title="Drainratepersec",
    )
    maxBucketSize: int = Field(
        ...,
        description="Maximum bucket size in [1, 10000].",
        ge=1,
        le=10000,
        title="Maxbucketsize",
    )


class ChangePasswordPayload(ContractModel):
    """Request payload for changing the user's password.

    :ivar current_password: The current password for verification.

    :ivar new_password: The new password."""

    model_config = ConfigDict(extra="forbid")
    current_password: SecretStr = Field(..., min_length=1, title="Current Password")
    new_password: SecretStr = Field(
        ..., max_length=1024, min_length=8, title="New Password"
    )


class CollectionDiagnostics(ContractModel):
    """Validate and serialize the CollectionDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    active: bool | None = Field(False, title="Active")
    cache_age_seconds: float | None = Field(None, title="Cache Age Seconds")
    cache_hits: int | None = Field(0, title="Cache Hits")
    collections: int | None = Field(0, title="Collections")
    failures: int | None = Field(0, title="Failures")
    last_duration_ms: float | None = Field(None, title="Last Duration Ms")
    last_error_type: str | None = Field(None, title="Last Error Type")
    last_periodic_error_type: str | None = Field(None, title="Last Periodic Error Type")
    last_periodic_success_at: float | None = Field(
        None, title="Last Periodic Success At"
    )
    last_success_at: float | None = Field(None, title="Last Success At")
    periodic_cycles: int | None = Field(0, title="Periodic Cycles")
    periodic_enabled: bool | None = Field(False, title="Periodic Enabled")
    periodic_failures: int | None = Field(0, title="Periodic Failures")
    periodic_status: (
        Literal["disabled", "not_started", "running", "stopped", "failed"] | None
    ) = Field("disabled", title="Periodic Status")
    requests: int | None = Field(0, title="Requests")
    status: Literal["ok", "degraded", "unavailable"] | None = Field(
        "ok", title="Status"
    )


class CommandPayload(ContractModel):
    """Request model for sending a command to a server."""

    model_config = ConfigDict(extra="forbid")
    command: str = Field(
        ...,
        description="The command to send to the server.",
        min_length=1,
        pattern=".*\\S.*",
        title="Command",
    )


Name = Annotated[str, Field(max_length=100, min_length=1, title="Name")]


class CompletePasskeyRegistration(ContractModel):
    """Validate and serialize the CompletePasskeyRegistration contract."""

    model_config = ConfigDict(extra="forbid")
    challenge_id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Challenge Id")
    credential: dict[str, Any] = Field(..., title="Credential")
    name: Name | None = Field(None, title="Name")


class ContentFileInfo(ContractModel):
    """Metadata for a content library archive file."""

    model_config = ConfigDict(extra="forbid")
    filename: str = Field(..., title="Filename")
    modified_at: datetime | None = Field(None, title="Modified At")
    size_bytes: int = Field(..., ge=0, title="Size Bytes")


class ContentUploadResponse(ContractModel):
    """Response model for uploading a world or addon archive to the content library."""

    model_config = ConfigDict(extra="forbid")
    category: Literal["worlds", "addons"] = Field(..., title="Category")
    destination: str = Field(..., title="Destination")
    filename: str = Field(..., title="Filename")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class ControlExecutionGroupPayload(ContractModel):
    """Validate and serialize the ControlExecutionGroupPayload contract."""

    model_config = ConfigDict(extra="forbid")
    action: Literal["pause", "resume", "cancel"] = Field(..., title="Action")


class ControlSchedulePayload(ContractModel):
    """Validate and serialize the ControlSchedulePayload contract."""

    model_config = ConfigDict(extra="forbid")
    action: Literal["run_now", "pause", "resume", "retry"] = Field(..., title="Action")
    revision: str | None = Field(None, title="Revision")


ExpiresInDays = Annotated[int, Field(ge=1, le=365, title="Expires In Days")]
ServerId = Annotated[str, Field(pattern="^[a-f0-9]{32}$")]
ServerIds = Annotated[list[ServerId], Field(max_length=1000, title="Server Ids")]


class CreateIntegrationToken(ContractModel):
    """Validate and serialize the CreateIntegrationToken contract."""

    model_config = ConfigDict(extra="forbid")
    expires_in_days: ExpiresInDays | None = Field(
        30, title="Expires In Days", validate_default=True
    )
    name: str = Field(
        ..., max_length=100, min_length=1, pattern=".*\\S.*", title="Name"
    )
    permissions: list[str] = Field(
        ..., max_length=256, min_length=1, title="Permissions"
    )
    server_ids: ServerIds | None = Field(None, title="Server Ids")


Color = Annotated[str, Field(pattern="^#[0-9a-fA-F]{6}$", title="Color")]
Description = Annotated[str, Field(max_length=500, title="Description")]
PlayerId = Annotated[int, Field(ge=1)]


class CreatePlayerGroupPayload(ContractModel):
    """Request payload for creating a managed player group."""

    model_config = ConfigDict(extra="forbid")
    color: Color | None = Field(None, title="Color")
    description: Description | None = Field(None, title="Description")
    is_public: bool | None = Field(False, title="Is Public")
    name: str = Field(..., max_length=80, min_length=1, title="Name")
    player_ids: list[PlayerId] | None = Field(None, title="Player Ids")


class CurrentAccountResponse(ContractModel):
    """Current account with sorted role-derived HTTP capabilities."""

    model_config = ConfigDict(extra="forbid")
    credential_expires_at: int | None = Field(None, title="Credential Expires At")
    credential_id: str | None = Field(None, title="Credential Id")
    credential_name: str | None = Field(None, title="Credential Name")
    id: int = Field(..., title="Id")
    identity_type: str | None = Field(None, title="Identity Type")
    is_active: bool = Field(..., title="Is Active")
    mfa_enrollment_required: bool | None = Field(False, title="Mfa Enrollment Required")
    permission_mode: Literal["role", "custom"] | None = Field(
        "role", title="Permission Mode"
    )
    permissions: list[str] | None = Field(None, title="Permissions")
    policy_revision: str | None = Field(None, title="Policy Revision")
    role: Literal["admin", "moderator", "user"] = Field(..., title="Role")
    server_access: Literal["all", "assigned"] | None = Field(
        "all", title="Server Access"
    )
    server_permissions: dict[str, list[str]] | None = Field(
        None, title="Server Permissions"
    )
    session_id: str | None = Field(None, title="Session Id")
    theme: str | None = Field("default", title="Theme")
    username: str = Field(..., title="Username")


class CustomZipInfo(ContractModel):
    """Metadata describing a custom Bedrock server installer ZIP."""

    model_config = ConfigDict(extra="forbid")
    detected_version: str = Field(
        ..., min_length=1, pattern=".*\\S.*", title="Detected Version"
    )
    filename: str = Field(..., min_length=1, pattern=".*\\S.*", title="Filename")
    modified_at: datetime = Field(..., title="Modified At")
    size_bytes: int = Field(..., ge=0, title="Size Bytes")


class CustomZipUploadResponse(ContractModel):
    """Response model for uploading a custom Bedrock server install ZIP."""

    model_config = ConfigDict(extra="forbid")
    detected_version: str = Field(..., title="Detected Version")
    filename: str = Field(..., title="Filename")
    message: str | None = Field(None, title="Message")
    size_bytes: int = Field(..., ge=0, title="Size Bytes")
    status: Literal["success"] = Field("success", title="Status")


class CustomZipsResponse(ContractModel):
    """Response model for custom zips list."""

    model_config = ConfigDict(extra="forbid")
    custom_zips: list[str] = Field(..., title="Custom Zips")
    items: list[CustomZipInfo] | None = Field(None, title="Items")
    message: str | None = Field(None, title="Message")
    status: Literal["success", "skipped", "partial"] = Field(..., title="Status")


class DatabaseMaintenancePayload(ContractModel):
    """Options for previewing or executing database history purging and SQLite compaction."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool | None = Field(True, title="Dry Run")
    older_than_days: int | None = Field(30, ge=0, le=3650, title="Older Than Days")
    purge_audit_logs: bool | None = Field(False, title="Purge Audit Logs")
    purge_auth_events: bool | None = Field(False, title="Purge Auth Events")
    purge_diagnostic_history: bool | None = Field(
        False, title="Purge Diagnostic History"
    )
    purge_expired_sessions: bool | None = Field(False, title="Purge Expired Sessions")
    purge_player_moderation_events: bool | None = Field(
        False, title="Purge Player Moderation Events"
    )
    purge_player_moderation_voided_only: bool | None = Field(
        False, title="Purge Player Moderation Voided Only"
    )
    purge_player_name_history: bool | None = Field(
        False, title="Purge Player Name History"
    )
    purge_player_sessions: bool | None = Field(False, title="Purge Player Sessions")
    purge_scheduler_history: bool | None = Field(False, title="Purge Scheduler History")
    vacuum: bool | None = Field(False, title="Vacuum")


class DatabaseMaintenanceResponse(ContractModel):
    """Result of a database maintenance dry-run preview or execution."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool = Field(..., title="Dry Run")
    message: str | None = Field(None, title="Message")
    reclaimed_bytes: int | None = Field(0, ge=0, title="Reclaimed Bytes")
    rows_affected: dict[str, int] | None = Field(None, title="Rows Affected")
    size_after_bytes: int | None = Field(0, ge=0, title="Size After Bytes")
    size_before_bytes: int | None = Field(0, ge=0, title="Size Before Bytes")
    status: Literal["success"] = Field("success", title="Status")
    total_rows_affected: int | None = Field(0, ge=0, title="Total Rows Affected")
    vacuumed: bool | None = Field(False, title="Vacuumed")


class DatabaseTableStats(ContractModel):
    """Row count for a single database table."""

    model_config = ConfigDict(extra="forbid")
    row_count: int = Field(..., ge=0, title="Row Count")
    table_name: str = Field(..., title="Table Name")


class DeletePlayerGroupResponse(ContractModel):
    """Validate and serialize the DeletePlayerGroupResponse contract."""

    model_config = ConfigDict(extra="forbid")
    group_id: int = Field(..., title="Group Id")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class DeletePluginResponse(ContractModel):
    """Response model for deleting a user-installed plugin or override."""

    model_config = ConfigDict(extra="forbid")
    credentials_purged: bool | None = Field(False, title="Credentials Purged")
    message: str = Field(..., title="Message")
    plugin_name: str = Field(..., title="Plugin Name")
    reverted_to_builtin: bool | None = Field(False, title="Reverted To Builtin")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class DestinationCleanupPayload(ContractModel):
    """Validate and serialize the DestinationCleanupPayload contract."""

    model_config = ConfigDict(extra="forbid")
    token: str | None = Field(None, title="Token")


class DiagnosticChange(ContractModel):
    """Validate and serialize the DiagnosticChange contract."""

    model_config = ConfigDict(extra="forbid")
    after: float | int | bool | str | None = Field(..., title="After")
    before: float | int | bool | str | None = Field(..., title="Before")
    counter_reset: bool | None = Field(False, title="Counter Reset")
    delta: float | None = Field(None, title="Delta")
    field: str = Field(..., title="Field")
    subsystem: str = Field(..., title="Subsystem")


class DiagnosticEnvironment(ContractModel):
    """Validate and serialize the DiagnosticEnvironment contract."""

    model_config = ConfigDict(extra="forbid")
    backend_version: str = Field(..., title="Backend Version")
    database_dialect: str | None = Field(None, title="Database Dialect")
    database_schema_revision: str | None = Field(None, title="Database Schema Revision")
    frontend_version: str | None = Field(None, title="Frontend Version")
    operating_system: str = Field(..., title="Operating System")
    python_version: str = Field(..., title="Python Version")


class DiagnosticHealthSample(ContractModel):
    """Validate and serialize the DiagnosticHealthSample contract."""

    model_config = ConfigDict(extra="forbid")
    ready: bool | None = Field(..., title="Ready")
    sections: dict[str, Literal["ok", "degraded", "unavailable", "unknown"]] = Field(
        ..., max_length=1000, title="Sections"
    )
    status: Literal["ok", "degraded", "unavailable", "unknown"] = Field(
        ..., title="Status"
    )


class DiagnosticIssue(ContractModel):
    """Validate and serialize the DiagnosticIssue contract."""

    model_config = ConfigDict(extra="forbid")
    action: (
        Literal[
            "inspect_logs",
            "inspect_events",
            "inspect_storage",
            "inspect_plugins",
            "wait_for_drain",
            "check_configuration",
        ]
        | None
    ) = Field(None, title="Action")
    code: str = Field(..., title="Code")
    message: str = Field(..., title="Message")
    severity: Literal["warning", "error"] | None = Field("warning", title="Severity")


CorrelationId = Annotated[str, Field(max_length=160, title="Correlation Id")]
DurationMs = Annotated[float, Field(ge=0.0, title="Duration Ms")]
ErrorType = Annotated[str, Field(max_length=80, title="Error Type")]
OperationId = Annotated[str, Field(max_length=160, title="Operation Id")]
Owner = Annotated[str, Field(max_length=160, title="Owner")]


class DiagnosticRecord(ContractModel):
    """Validate and serialize the DiagnosticRecord contract."""

    model_config = ConfigDict(extra="forbid")
    backend_version: str | None = Field(None, title="Backend Version")
    code: str = Field(..., max_length=80, title="Code")
    correlation_id: CorrelationId | None = Field(None, title="Correlation Id")
    duration_ms: DurationMs | None = Field(None, title="Duration Ms")
    error_type: ErrorType | None = Field(None, title="Error Type")
    health: DiagnosticHealthSample | None = None
    id: str = Field(..., title="Id")
    instance_id: str = Field(..., title="Instance Id")
    operation: str = Field(..., max_length=160, title="Operation")
    operation_id: OperationId | None = Field(None, title="Operation Id")
    outcome: Literal["completed", "failed", "cancelled"] = Field(..., title="Outcome")
    owner: Owner | None = Field(None, title="Owner")
    phase: str | None = Field(None, title="Phase")
    subsystem: str = Field(..., max_length=80, pattern="^[\\w.:-]+$", title="Subsystem")
    timestamp: float = Field(..., title="Timestamp")


class DiagnosticRun(ContractModel):
    """Validate and serialize the DiagnosticRun contract."""

    model_config = ConfigDict(extra="forbid")
    backend_version: str | None = Field(None, title="Backend Version")
    cancelled_records: int = Field(..., title="Cancelled Records")
    current_instance: bool = Field(..., title="Current Instance")
    failed_records: int = Field(..., title="Failed Records")
    first_record_at: float = Field(..., title="First Record At")
    instance_id: str = Field(..., title="Instance Id")
    last_observed_phase: str | None = Field(None, title="Last Observed Phase")
    last_record_at: float = Field(..., title="Last Record At")
    recording_closed: bool | None = Field(None, title="Recording Closed")
    retained_records: int = Field(..., title="Retained Records")


class DiagnosticRuns(ContractModel):
    """Validate and serialize the DiagnosticRuns contract."""

    model_config = ConfigDict(extra="forbid")
    available: bool = Field(..., title="Available")
    runs: list[DiagnosticRun] = Field(..., title="Runs")
    truncated: bool = Field(..., title="Truncated")


class DiskUsageInfo(ContractModel):
    """Host filesystem free and total capacity for a storage volume."""

    model_config = ConfigDict(extra="forbid")
    free_bytes: int = Field(..., ge=0, title="Free Bytes")
    label: str = Field(..., title="Label")
    total_bytes: int = Field(..., ge=0, title="Total Bytes")
    used_bytes: int = Field(..., ge=0, title="Used Bytes")
    used_percent: float = Field(..., ge=0.0, le=100.0, title="Used Percent")


class EventDelivery(ContractModel):
    """Validate and serialize the EventDelivery contract."""

    model_config = ConfigDict(extra="forbid")
    failed: int | None = Field(0, ge=0, title="Failed")
    owner: str = Field(..., title="Owner")
    sent: int | None = Field(0, ge=0, title="Sent")
    targeted: int | None = Field(0, ge=0, title="Targeted")
    unavailable: int | None = Field(0, ge=0, title="Unavailable")


class EventFilter(ContractModel):
    """Validate and serialize the EventFilter contract."""

    model_config = ConfigDict(extra="forbid")
    correlation_id: str | None = Field(None, title="Correlation Id")
    operation_name: str | None = Field(None, title="Operation Name")
    plugin_name: str | None = Field(None, title="Plugin Name")
    sequence_id: str | None = Field(None, title="Sequence Id")
    server_name: str | None = Field(None, title="Server Name")
    source: str | None = Field(None, title="Source")


MaxWorkers = Annotated[int, Field(ge=1, le=10000, title="Max Workers")]
MaxWorkersPerOwner = Annotated[
    int, Field(ge=1, le=10000, title="Max Workers Per Owner")
]


class EventOptions(ContractModel):
    """Validate and serialize the EventOptions contract."""

    model_config = ConfigDict(extra="forbid")
    history_limit: int | None = Field(200, ge=0, le=10000, title="History Limit")
    hook_timeout_seconds: float | None = Field(
        120, gt=0.0, le=3600.0, title="Hook Timeout Seconds"
    )
    listener_timeout_seconds: float | None = Field(
        30, gt=0.0, le=3600.0, title="Listener Timeout Seconds"
    )
    max_active: int | None = Field(256, ge=1, le=10000, title="Max Active")
    max_depth: int | None = Field(32, ge=1, le=128, title="Max Depth")
    max_workers: MaxWorkers | None = Field(None, title="Max Workers")
    max_workers_per_owner: MaxWorkersPerOwner | None = Field(
        None, title="Max Workers Per Owner"
    )


class EventSubscriptionInfo(ContractModel):
    """Validate and serialize the EventSubscriptionInfo contract."""

    model_config = ConfigDict(extra="forbid")
    active: bool = Field(..., title="Active")
    after: list[str] | None = Field([], title="After")
    before: list[str] | None = Field([], title="Before")
    calls: int | None = Field(0, title="Calls")
    failures: int | None = Field(0, title="Failures")
    filters: EventFilter | None = None
    kind: Literal["kwargs", "hook", "observer"] = Field(..., title="Kind")
    last_duration_ms: float | None = Field(0, title="Last Duration Ms")
    last_status: str | None = Field(None, title="Last Status")
    listener_id: str = Field(..., title="Listener Id")
    name: str = Field(..., title="Name")
    once: bool = Field(..., title="Once")
    owner: str = Field(..., title="Owner")
    priority: int = Field(..., title="Priority")
    subscription_id: str = Field(..., title="Subscription Id")
    timeouts: int | None = Field(0, title="Timeouts")
    unresolved_after: list[str] | None = Field([], title="Unresolved After")
    unresolved_before: list[str] | None = Field([], title="Unresolved Before")


class EventSubscriptions(ContractModel):
    """Validate and serialize the EventSubscriptions contract."""

    model_config = ConfigDict(extra="forbid")
    items: list[EventSubscriptionInfo] | None = Field(None, title="Items")
    total: int | None = Field(0, title="Total")
    truncated: bool | None = Field(False, title="Truncated")


MaxConcurrency = Annotated[int, Field(ge=1, le=32, title="Max Concurrency")]


class ExecutionPolicy(ContractModel):
    """Per-schedule multi-target execution strategy and concurrency policy."""

    model_config = ConfigDict(extra="forbid")
    continue_on_failure: bool | None = Field(True, title="Continue On Failure")
    delay_seconds: int | None = Field(0, ge=0, le=86400, title="Delay Seconds")
    max_concurrency: MaxConcurrency | None = Field(None, title="Max Concurrency")
    mode: Literal["parallel", "sequential", "staggered"] | None = Field(
        "parallel", title="Mode"
    )
    overlap_policy: Literal["skip", "queue", "allow"] | None = Field(
        "skip", title="Overlap Policy"
    )


class FactorCode(ContractModel):
    """Validate and serialize the FactorCode contract."""

    model_config = ConfigDict(extra="forbid")
    code: str = Field(..., max_length=128, min_length=6, title="Code")


class FactorEnrollment(ContractModel):
    """Validate and serialize the FactorEnrollment contract."""

    model_config = ConfigDict(extra="forbid")
    provisioning_uri: str = Field(..., title="Provisioning Uri")
    qr_svg: str = Field(..., title="Qr Svg")
    secret: str = Field(..., title="Secret")


class FileNamePayload(ContractModel):
    """Payload for file-based operations.

    :ivar filename: The name of the file to operate on."""

    model_config = ConfigDict(extra="forbid")
    filename: str = Field(..., min_length=1, pattern=".*\\S.*", title="Filename")


class GenerateTokenPayload(ContractModel):
    """Request payload for generating a registration token.

    :ivar role: The role to assign to the user registering with this token.
    :ivar permission_mode: Whether the invited account inherits role grants or uses custom permissions.
    :ivar permissions: Explicit permissions granted when ``permission_mode`` is ``"custom"``.
    """

    model_config = ConfigDict(extra="forbid")
    permission_mode: Literal["role", "custom"] | None = Field(
        "role", title="Permission Mode"
    )
    permissions: list[str] | None = Field(None, max_length=256, title="Permissions")
    role: Literal["admin", "moderator", "user"] = Field(..., title="Role")


Revision = Annotated[int, Field(ge=1, le=9007199254740991, title="Revision")]


class GetAllowlistResponse(ContractModel):
    """Validate and serialize the GetAllowlistResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    players: list[AllowlistPlayer] = Field(..., title="Players")
    status: Literal["success"] = Field("success", title="Status")


class GetDiagnosticHistoryResponse(ContractModel):
    """Validate and serialize the GetDiagnosticHistoryResponse contract."""

    model_config = ConfigDict(extra="forbid")
    available: bool = Field(..., title="Available")
    next_cursor: str | None = Field(None, title="Next Cursor")
    records: list[DiagnosticRecord] = Field(..., title="Records")
    truncated: bool = Field(..., title="Truncated")


class GetDiagnosticRunsResponse(ContractModel):
    """Validate and serialize the GetDiagnosticRunsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    available: bool = Field(..., title="Available")
    runs: list[DiagnosticRun] = Field(..., title="Runs")
    truncated: bool = Field(..., title="Truncated")


class GetGlobalBansResponse(ContractModel):
    """Validate and serialize the GetGlobalBansResponse contract."""

    model_config = ConfigDict(extra="forbid")
    bans: list[BanInfo] = Field(..., title="Bans")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class GetPropertiesResponse(ContractModel):
    """Validate and serialize the GetPropertiesResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    properties: dict[str, str] = Field(..., title="Properties")
    raw_content: str = Field(..., title="Raw Content")
    status: Literal["success"] = Field("success", title="Status")


class GetRawPropertiesResponse(ContractModel):
    """Validate and serialize the GetRawPropertiesResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    raw_content: str = Field(..., title="Raw Content")
    status: Literal["success"] = Field("success", title="Status")


class GetServerBansResponse(ContractModel):
    """Validate and serialize the GetServerBansResponse contract."""

    model_config = ConfigDict(extra="forbid")
    bans: list[BanInfo] = Field(..., title="Bans")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class GetServerRunningStatusResponse(ContractModel):
    """Validate and serialize the GetServerRunningStatusResponse contract."""

    model_config = ConfigDict(extra="forbid")
    epoch: str | None = Field(None, title="Epoch")
    is_running: bool = Field(..., title="Is Running")
    message: str | None = Field(None, title="Message")
    revision: Revision | None = Field(None, title="Revision")
    status: Literal["success"] = Field("success", title="Status")


class GetSystemAndAppInfoResponse(ContractModel):
    """Validate and serialize the GetSystemAndAppInfoResponse contract."""

    model_config = ConfigDict(extra="forbid")
    app_version: str = Field(..., title="App Version")
    message: str | None = Field(None, title="Message")
    os_type: str = Field(..., title="Os Type")
    splash_text: str = Field(..., title="Splash Text")
    status: Literal["success"] = Field("success", title="Status")
    timezone: str | None = Field("UTC", title="Timezone")


class HealthCheck(ContractModel):
    """Validate and serialize the HealthCheck contract."""

    model_config = ConfigDict(extra="forbid")
    healthy: bool = Field(..., title="Healthy")
    message: str = Field(..., title="Message")
    status: Literal["success"] = Field("success", title="Status")


class InactivePlayerInfo(ContractModel):
    """Summary of an inactive player candidate."""

    model_config = ConfigDict(extra="forbid")
    alias: str | None = Field(None, title="Alias")
    days_inactive: int = Field(..., ge=0, title="Days Inactive")
    last_seen_at: str | None = Field(None, title="Last Seen At")
    last_server: str | None = Field(None, title="Last Server")
    name: str = Field(..., title="Name")
    player_id: int = Field(..., title="Player Id")
    xuid: str | None = Field(None, title="Xuid")


class InstallConfirmationResponse(ContractModel):
    """Validate and serialize the InstallConfirmationResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    server_name: str = Field(..., title="Server Name")
    status: Literal["confirm_needed"] = Field("confirm_needed", title="Status")


class InstallServerPayload(ContractModel):
    """Request model for installing a new server."""

    model_config = ConfigDict(extra="forbid")
    overwrite: bool | None = Field(
        False,
        description="If True, confirm overwriting an existing installation.",
        title="Overwrite",
    )
    server_name: str = Field(
        ...,
        description="Name for the new server.",
        examples=["example"],
        max_length=50,
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    server_version: str | None = Field(
        "LATEST",
        description="Version to install (e.g., 'LATEST', '1.20.10.01', 'CUSTOM').",
        title="Server Version",
    )
    server_zip_path: str | None = Field(
        None,
        description="Filename of a custom ZIP in the custom downloads directory, if 'CUSTOM' version is selected.",
        title="Server Zip Path",
    )


class InstallationAcceptedResponse(ContractModel):
    """Validate and serialize the InstallationAcceptedResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    server_name: str = Field(..., title="Server Name")
    status: Literal["accepted"] = Field("accepted", title="Status")
    task_id: str = Field(..., title="Task Id")


SizeBytes = Annotated[int, Field(ge=0, title="Size Bytes")]


class IntegrationTokenInfo(ContractModel):
    """Validate and serialize the IntegrationTokenInfo contract."""

    model_config = ConfigDict(extra="forbid")
    created_at: int = Field(..., title="Created At")
    expires_at: int | None = Field(..., title="Expires At")
    id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Id")
    last_used_at: int | None = Field(None, title="Last Used At")
    name: str = Field(..., title="Name")
    permissions: list[str] = Field(..., title="Permissions")
    revoked_at: int | None = Field(None, title="Revoked At")
    server_ids: list[ServerId] | None = Field(None, title="Server Ids")


class JwtCredentialStatus(ContractModel):
    """Non-secret status metadata for the host JWT signing key."""

    active_sessions_count: int | None = Field(0, title="Active Sessions Count")
    configured: bool = Field(..., title="Configured")
    error: str | None = Field(None, title="Error")
    fingerprint: str | None = Field(None, title="Fingerprint")
    updated_at: datetime | None = Field(None, title="Updated At")


Reason2 = Annotated[str, Field(max_length=255, title="Reason")]


class KickPlayersPayload(ContractModel):
    """Request payload for kicking one or more online players from a server."""

    model_config = ConfigDict(extra="forbid")
    players: list[Player] = Field(
        ...,
        description="List of online player gamertags to kick.",
        min_length=1,
        title="Players",
    )
    reason: Reason2 | None = Field(None, title="Reason")


UserId = Annotated[int, Field(ge=1, title="User Id")]


class LinkPlayerUserPayload(ContractModel):
    """Request model for linking or unlinking a BSM user account on a player."""

    model_config = ConfigDict(extra="forbid")
    user_id: UserId | None = Field(None, title="User Id")


class ListAvailableAddonsResponse(ContractModel):
    """Validate and serialize the ListAvailableAddonsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    files: list[str] = Field(..., title="Files")
    items: list[ContentFileInfo] | None = Field(None, title="Items")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class ListAvailableWorldsResponse(ContractModel):
    """Validate and serialize the ListAvailableWorldsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    files: list[str] = Field(..., title="Files")
    items: list[ContentFileInfo] | None = Field(None, title="Items")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class ListenerFailure(ContractModel):
    """Validate and serialize the ListenerFailure contract."""

    model_config = ConfigDict(extra="forbid")
    code: Literal[
        "event_listener_failed",
        "event_listener_timeout",
        "event_depth_limit",
        "event_capacity",
    ] = Field(..., title="Code")
    error_type: str = Field(..., title="Error Type")
    owner: str = Field(..., title="Owner")


class ListenerRecord(ContractModel):
    """Validate and serialize the ListenerRecord contract."""

    model_config = ConfigDict(extra="forbid")
    duration_ms: float | None = Field(0, ge=0.0, title="Duration Ms")
    failure: ListenerFailure | None = None
    listener_name: str = Field(..., title="Listener Name")
    observer: bool = Field(..., title="Observer")
    owner: str = Field(..., title="Owner")
    status: (
        Literal["running", "completed", "failed", "timed_out", "cancelled"] | None
    ) = Field("running", title="Status")
    subscription_id: str = Field(..., title="Subscription Id")


class LogEntry(ContractModel):
    """One structured application log record with optional multiline traceback."""

    level: str = Field(..., title="Level")
    line_number: int = Field(..., title="Line Number")
    logger: str = Field(..., title="Logger")
    message: str = Field(..., title="Message")
    server_name: str | None = Field(None, title="Server Name")
    timestamp: str | None = Field(None, title="Timestamp")
    traceback: str | None = Field(None, title="Traceback")


class LogFileInfo(ContractModel):
    """Metadata for a single discoverable application or server log file."""

    filename: str = Field(..., title="Filename")
    is_active: bool | None = Field(False, title="Is Active")
    is_rotated: bool | None = Field(False, title="Is Rotated")
    modified_at: str = Field(..., title="Modified At")
    scope: Literal["app", "server"] = Field(..., title="Scope")
    server_name: str | None = Field(None, title="Server Name")
    size_bytes: int = Field(..., title="Size Bytes")


class LogHistoryPage(ContractModel):
    """Validate and serialize the LogHistoryPage contract."""

    data: str = Field(..., title="Data")
    end: int = Field(..., title="End")
    file_id: str = Field(..., title="File Id")
    has_more: bool = Field(..., title="Has More")
    start: int = Field(..., title="Start")


class LogRawSearchMatch(ContractModel):
    """One matching line from a raw log text search."""

    line: str = Field(..., title="Line")
    line_number: int = Field(..., title="Line Number")


class LogRawSearchResponse(ContractModel):
    """Bounded text search matches for a raw or server log file."""

    file_id: str = Field(..., title="File Id")
    filename: str = Field(..., title="Filename")
    matches: list[LogRawSearchMatch] = Field(..., title="Matches")
    total_matched: int = Field(..., title="Total Matched")
    truncated: bool | None = Field(False, title="Truncated")


class LoggingConfigResponse(ContractModel):
    """Effective DB-free bootstrap logging configuration."""

    console_logging_level: Literal[
        "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "NOTSET"
    ] = Field(..., title="Console Logging Level")
    log_backup_count: int = Field(..., title="Log Backup Count")
    log_keep: int = Field(..., title="Log Keep")
    log_max_bytes: int = Field(..., title="Log Max Bytes")
    logging_level: Literal[
        "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "NOTSET"
    ] = Field(..., title="Logging Level")


class LoginSessionInfo(ContractModel):
    """Validate and serialize the LoginSessionInfo contract."""

    model_config = ConfigDict(extra="forbid")
    active: bool = Field(..., title="Active")
    connected: bool = Field(..., title="Connected")
    created_at: int = Field(..., title="Created At")
    current: bool = Field(..., title="Current")
    expired_reason: Literal["absolute", "idle"] | None = Field(
        None, title="Expired Reason"
    )
    expires_at: int = Field(..., title="Expires At")
    id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Id")
    ip_address: str = Field(..., title="Ip Address")
    last_seen_at: int = Field(..., title="Last Seen At")
    name: str = Field(..., title="Name")
    revoked_at: int | None = Field(None, title="Revoked At")
    user_agent: str = Field(..., title="User Agent")


class ManageSnapshotResponse(ContractModel):
    """Validate and serialize the ManageSnapshotResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success"] = Field("success", title="Status")


class MarketplaceInstallPayload(ContractModel):
    """Request payload for installing an item from a BSM Marketplace source."""

    model_config = ConfigDict(extra="forbid")
    enable: bool | None = Field(
        False,
        description="Immediately enable and load the plugin after installation.",
        title="Enable",
    )
    force: bool | None = Field(
        False,
        description="Bypass min_bsm_version compatibility warning.",
        title="Force",
    )
    kind: Literal["plugin", "theme"] | None = Field(
        None,
        description="Optional item kind ('plugin' or 'theme') to disambiguate matching IDs.",
        title="Kind",
    )
    overwrite: bool | None = Field(
        False,
        description="Overwrite an existing user item with the same name.",
        title="Overwrite",
    )
    plugin_id: str = Field(..., min_length=1, pattern=".*\\S.*", title="Plugin Id")
    source_id: str = Field(..., min_length=1, pattern=".*\\S.*", title="Source Id")


class MarketplaceInstallResponse(ContractModel):
    """Response model for installing or upgrading a BSM Marketplace item."""

    model_config = ConfigDict(extra="forbid")
    api_compatibility: Literal["compatible", "legacy_deprecated"] | None = Field(
        "compatible", title="Api Compatibility"
    )
    api_compatibility_message: str | None = Field(
        None, title="Api Compatibility Message"
    )
    author: str | None = Field("", title="Author")
    description: str | None = Field("", title="Description")
    enabled: bool | None = Field(False, title="Enabled")
    kind: Literal["plugin", "theme"] | None = Field("plugin", title="Kind")
    message: str | None = Field(None, title="Message")
    overrides_builtin: bool | None = Field(False, title="Overrides Builtin")
    permissions: list[str] | None = Field(None, title="Permissions")
    plugin_api_version: str | None = Field(None, title="Plugin Api Version")
    plugin_name: str = Field(..., title="Plugin Name")
    plugin_type: Literal["standalone", "package", "theme"] = Field(
        ..., title="Plugin Type"
    )
    sha256: str = Field(..., title="Sha256")
    source: Literal["user", "override"] = Field(..., title="Source")
    source_id: str = Field(..., title="Source Id")
    source_name: str = Field(..., title="Source Name")
    source_plugin_id: str = Field(..., title="Source Plugin Id")
    status: Literal["success"] = Field("success", title="Status")
    version: str = Field(..., title="Version")


class MarketplaceItemInfo(ContractModel):
    """BSM Marketplace item from a configured source enriched with local install state."""

    model_config = ConfigDict(extra="forbid")
    api_compatibility: (
        Literal["compatible", "legacy_deprecated", "incompatible", "unknown"] | None
    ) = Field("unknown", title="Api Compatibility")
    api_compatibility_message: str | None = Field(
        None, title="Api Compatibility Message"
    )
    artifact_type: Literal["py", "zip", "directory", "css"] | None = Field(
        "py", title="Artifact Type"
    )
    author: str | None = Field("", title="Author")
    categories: list[str] | None = Field(None, title="Categories")
    compatible: bool | None = Field(True, title="Compatible")
    description: str | None = Field("", title="Description")
    has_credentials: bool | None = Field(False, title="Has Credentials")
    has_settings: bool | None = Field(False, title="Has Settings")
    homepage: str | None = Field(None, title="Homepage")
    installed: bool | None = Field(False, title="Installed")
    installed_enabled: bool | None = Field(False, title="Installed Enabled")
    installed_from_this_source: bool | None = Field(
        False, title="Installed From This Source"
    )
    installed_version: str | None = Field(None, title="Installed Version")
    kind: Literal["plugin", "theme"] | None = Field("plugin", title="Kind")
    license: str | None = Field(None, title="License")
    license_url: str | None = Field(None, title="License Url")
    min_bsm_version: str | None = Field(None, title="Min Bsm Version")
    name: str = Field(..., title="Name")
    permissions: list[str] | None = Field(None, title="Permissions")
    plugin_api_version: str | None = Field(None, title="Plugin Api Version")
    plugin_id: str = Field(..., title="Plugin Id")
    preview_colors: dict[str, list[str]] | None = Field(None, title="Preview Colors")
    ref: str | None = Field(None, title="Ref")
    release_notes: str | None = Field(None, title="Release Notes")
    repository: str | None = Field(None, title="Repository")
    sha256: str | None = Field(None, title="Sha256")
    source_id: str = Field(..., title="Source Id")
    source_name: str = Field(..., title="Source Name")
    source_type: Literal["local", "github", "http_catalog"] = Field(
        ..., title="Source Type"
    )
    tags: list[str] | None = Field(None, title="Tags")
    update_available: bool | None = Field(False, title="Update Available")
    version: str = Field(..., title="Version")


Ref = Annotated[
    str,
    Field(
        description="Optional GitHub branch or tag pin (omit to prefer GitHub Releases).",
        max_length=255,
        title="Ref",
    ),
]
Token = Annotated[
    str,
    Field(
        description="Optional authentication token (e.g. GitHub PAT or Bearer token).",
        max_length=4096,
        title="Token",
    ),
]


class MarketplaceSourceCreatePayload(ContractModel):
    """Request payload for creating a new BSM Marketplace source."""

    model_config = ConfigDict(extra="forbid")
    allow_insecure: bool | None = Field(
        False,
        description="Allow HTTP and private/LAN network URLs for self-hosted http_catalog sources.",
        title="Allow Insecure",
    )
    enabled: bool | None = Field(
        True, description="Whether this source is active.", title="Enabled"
    )
    location: str = Field(
        ...,
        description="Local directory path, GitHub repository ('owner/repo' or URL), or catalog URL.",
        max_length=1024,
        min_length=1,
        pattern=".*\\S.*",
        title="Location",
    )
    mode: Literal["catalog", "repo"] | None = Field(
        "catalog",
        description="'catalog' for multi-item indexes/directories or 'repo' for single-item repos.",
        title="Mode",
    )
    name: str = Field(
        ...,
        description="Unique display name for the source.",
        max_length=120,
        min_length=1,
        pattern=".*\\S.*",
        title="Name",
    )
    ref: Ref | None = Field(
        None,
        description="Optional GitHub branch or tag pin (omit to prefer GitHub Releases).",
        title="Ref",
    )
    source_type: Literal["local", "github", "http_catalog"] = Field(
        ...,
        description="Provider type ('local' directory, 'github' repository, or 'http_catalog' URL).",
        title="Source Type",
    )
    sync_immediately: bool | None = Field(
        True,
        description="Whether to immediately fetch the source catalog after creation.",
        title="Sync Immediately",
    )
    token: Token | None = Field(
        None,
        description="Optional authentication token (e.g. GitHub PAT or Bearer token).",
        title="Token",
    )


class MarketplaceSourceInfo(ContractModel):
    """Non-secret metadata and sync status for a configured BSM Marketplace source."""

    model_config = ConfigDict(extra="forbid")
    allow_insecure: bool | None = Field(False, title="Allow Insecure")
    enabled: bool | None = Field(True, title="Enabled")
    has_credentials: bool | None = Field(False, title="Has Credentials")
    id: str = Field(..., title="Id")
    is_default: bool | None = Field(False, title="Is Default")
    last_error: str | None = Field(None, title="Last Error")
    last_synced_at: str | None = Field(None, title="Last Synced At")
    location: str = Field(..., title="Location")
    mode: Literal["catalog", "repo"] = Field(..., title="Mode")
    name: str = Field(..., title="Name")
    plugin_count: int | None = Field(0, title="Plugin Count")
    ref: str | None = Field(None, title="Ref")
    source_type: Literal["local", "github", "http_catalog"] = Field(
        ..., title="Source Type"
    )


class MarketplaceSourceResponse(ContractModel):
    """Response model returning a single BSM Marketplace source."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    source: MarketplaceSourceInfo
    status: Literal["success"] = Field("success", title="Status")


Location = Annotated[
    str, Field(max_length=1024, min_length=1, pattern=".*\\S.*", title="Location")
]
Name1 = Annotated[
    str, Field(max_length=120, min_length=1, pattern=".*\\S.*", title="Name")
]
Ref1 = Annotated[str, Field(max_length=255, title="Ref")]
Token1 = Annotated[str, Field(max_length=4096, title="Token")]


class MarketplaceSourceUpdatePayload(ContractModel):
    """Request payload for updating an existing BSM Marketplace source."""

    model_config = ConfigDict(extra="forbid")
    allow_insecure: bool | None = Field(None, title="Allow Insecure")
    clear_ref: bool | None = Field(False, title="Clear Ref")
    clear_token: bool | None = Field(False, title="Clear Token")
    enabled: bool | None = Field(None, title="Enabled")
    location: Location | None = Field(None, title="Location")
    mode: Literal["catalog", "repo"] | None = Field(None, title="Mode")
    name: Name1 | None = Field(None, title="Name")
    ref: Ref1 | None = Field(None, title="Ref")
    token: Token1 | None = Field(None, title="Token")


class MarketplaceSourcesListResponse(ContractModel):
    """Response model listing all configured BSM Marketplace sources."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    sources: list[MarketplaceSourceInfo] | None = Field(None, title="Sources")
    status: Literal["success"] = Field("success", title="Status")


class MarketplaceUpgradePayload(ContractModel):
    """Request payload for upgrading a tracked BSM Marketplace item from its source."""

    model_config = ConfigDict(extra="forbid")
    force: bool | None = Field(
        False,
        description="Bypass min_bsm_version compatibility warning.",
        title="Force",
    )
    kind: Literal["plugin", "theme"] | None = Field(
        None,
        description="Optional item kind ('plugin' or 'theme') to upgrade.",
        title="Kind",
    )


class MergePlayerPayload(ContractModel):
    """Request payload for merging a source player record into a target player record."""

    model_config = ConfigDict(extra="forbid")
    target_player_id: int = Field(..., ge=1, title="Target Player Id")


class MessagePlayersPayload(ContractModel):
    """Request payload for sending a private message/title to online players."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., max_length=500, min_length=1, title="Message")
    mode: Literal["tell", "title", "actionbar"] | None = Field("tell", title="Mode")
    players: list[Player] = Field(
        ...,
        description="List of online player gamertags to message.",
        min_length=1,
        title="Players",
    )


class MetricsDiagnostics(ContractModel):
    """Validate and serialize the MetricsDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    attempts: int | None = Field(0, title="Attempts")
    event_loop_lag_breaches: int | None = Field(0, title="Event Loop Lag Breaches")
    event_loop_lag_ms: float | None = Field(0, title="Event Loop Lag Ms")
    event_loop_lag_threshold_ms: float | None = Field(
        100, title="Event Loop Lag Threshold Ms"
    )
    failures: int | None = Field(0, title="Failures")
    interval_seconds: float | None = Field(None, title="Interval Seconds")
    kind: Literal["metrics"] = Field("metrics", title="Kind")
    last_duration_ms: float | None = Field(None, title="Last Duration Ms")
    last_error_type: str | None = Field(None, title="Last Error Type")
    last_sample_at: float | None = Field(None, title="Last Sample At")
    missed_intervals: int | None = Field(0, title="Missed Intervals")
    recent_max_event_loop_lag_ms: float | None = Field(
        0, title="Recent Max Event Loop Lag Ms"
    )
    sample_age_seconds: float | None = Field(None, title="Sample Age Seconds")
    successes: int | None = Field(0, title="Successes")
    unavailable_measurements: list[str] | None = Field(
        None, title="Unavailable Measurements"
    )
    warming_up: bool | None = Field(True, title="Warming Up")


AppCpuPercent = Annotated[float, Field(ge=0.0, title="App Cpu Percent")]
AppRamMb = Annotated[float, Field(ge=0.0, title="App Ram Mb")]
DiskFreeBytes = Annotated[int, Field(ge=0, title="Disk Free Bytes")]
DiskReadKibS = Annotated[float, Field(ge=0.0, title="Disk Read Kib S")]
DiskTotalBytes = Annotated[int, Field(ge=0, title="Disk Total Bytes")]
DiskUsedPercent = Annotated[float, Field(ge=0.0, le=100.0, title="Disk Used Percent")]
DiskWriteKibS = Annotated[float, Field(ge=0.0, title="Disk Write Kib S")]
NetRxKibS = Annotated[float, Field(ge=0.0, title="Net Rx Kib S")]
NetTxKibS = Annotated[float, Field(ge=0.0, title="Net Tx Kib S")]
SysCpuPercent = Annotated[float, Field(ge=0.0, title="Sys Cpu Percent")]
SysRamMb = Annotated[float, Field(ge=0.0, title="Sys Ram Mb")]
SysRamPercent = Annotated[float, Field(ge=0.0, title="Sys Ram Percent")]
SysRamTotalMb = Annotated[float, Field(ge=0.0, title="Sys Ram Total Mb")]
ThreadCount = Annotated[int, Field(ge=0, title="Thread Count")]
UptimeSeconds = Annotated[float, Field(ge=0.0, title="Uptime Seconds")]


class MfaCredentialStatus(ContractModel):
    """Non-secret status metadata for the host MFA encryption key."""

    configured: bool = Field(..., title="Configured")
    enrolled_accounts_count: int | None = Field(0, title="Enrolled Accounts Count")
    error: str | None = Field(None, title="Error")
    fingerprint: str | None = Field(None, title="Fingerprint")
    updated_at: datetime | None = Field(None, title="Updated At")


class MyPlayerBanInfo(ContractModel):
    """Player-facing ban summary excluding staff identifiers and internal schedule IDs."""

    model_config = ConfigDict(extra="forbid")
    banned_at: str | None = Field(None, title="Banned At")
    expires_at: str | None = Field(None, title="Expires At")
    is_global: bool | None = Field(False, title="Is Global")
    reason: str | None = Field(None, title="Reason")
    server_name: str | None = Field(None, title="Server Name")


class MyPlayerModerationEventInfo(ContractModel):
    """Player-facing moderation event excluding staff usernames and internal resolution notes."""

    model_config = ConfigDict(extra="forbid")
    action: Literal["ban", "unban", "kick", "warn", "dispute", "void", "restore"] = (
        Field(..., title="Action")
    )
    created_at: str = Field(..., title="Created At")
    expires_at: str | None = Field(None, title="Expires At")
    id: int = Field(..., title="Id")
    reason: str | None = Field(None, title="Reason")
    resolved_at: str | None = Field(None, title="Resolved At")
    server_name: str | None = Field(None, title="Server Name")
    status: Literal["active", "disputed", "voided"] | None = Field(
        "active", title="Status"
    )


class MyPlayerServerAccessInfo(ContractModel):
    """Player-facing per-server access summary excluding internal schedule IDs."""

    model_config = ConfigDict(extra="forbid")
    allowlisted: bool | None = Field(False, title="Allowlisted")
    ban_expires_at: str | None = Field(None, title="Ban Expires At")
    ban_reason: str | None = Field(None, title="Ban Reason")
    banned: bool | None = Field(False, title="Banned")
    ignores_player_limit: bool | None = Field(False, title="Ignores Player Limit")
    permission_level: str | None = Field(None, title="Permission Level")
    server_name: str = Field(..., title="Server Name")


class OperationSnapshot(ContractModel):
    """Immutable coordination metadata; response bodies and secrets are excluded."""

    model_config = ConfigDict(extra="forbid")
    correlation_id: str = Field(..., title="Correlation Id")
    finished_at: float | None = Field(None, title="Finished At")
    name: str = Field(..., title="Name")
    operation_id: str = Field(..., title="Operation Id")
    outcome: str | None = Field(None, title="Outcome")
    owner: str | None = Field("application", title="Owner")
    parent_operation_id: str | None = Field(None, title="Parent Operation Id")
    purpose: str | None = Field(None, title="Purpose")
    root_operation_id: str = Field(..., title="Root Operation Id")
    scope: list[str] | None = Field([], title="Scope")
    sequence_id: str = Field(..., title="Sequence Id")
    server_name: str | None = Field(None, title="Server Name")
    source: str | None = Field("application", title="Source")
    stage: str | None = Field(None, title="Stage")
    started_at: float = Field(..., title="Started At")
    status: Literal["running", "finished", "failed", "cancelled"] | None = Field(
        "running", title="Status"
    )


class PacketLimitAlgorithm(ContractModel):
    """Algorithm entry in ``packetlimitconfig.json``."""

    name: Literal["BucketPacketLimitAlgorithm"] = Field(
        "BucketPacketLimitAlgorithm", title="Name"
    )
    params: BucketPacketLimitParams


class PacketLimitGroup(ContractModel):
    """Rate limit group targeting one or more Minecraft packet IDs."""

    algorithm: PacketLimitAlgorithm
    minecraftPacketIds: list[int] = Field(
        ...,
        description="List of non-negative Minecraft packet IDs.",
        min_length=1,
        title="Minecraftpacketids",
    )


class PasskeyInfo(ContractModel):
    """Validate and serialize the PasskeyInfo contract."""

    model_config = ConfigDict(extra="forbid")
    aaguid: str | None = Field(None, title="Aaguid")
    active: bool = Field(..., title="Active")
    backup_eligible: bool | None = Field(False, title="Backup Eligible")
    backup_state: bool | None = Field(False, title="Backup State")
    created_at: int = Field(..., title="Created At")
    id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Id")
    last_used_at: int | None = Field(None, title="Last Used At")
    name: str = Field(..., title="Name")
    revoked_at: int | None = Field(None, title="Revoked At")
    transports: list[str] | None = Field(None, title="Transports")
    user_verified: bool | None = Field(False, title="User Verified")


Username = Annotated[str, Field(max_length=80, title="Username")]


class PasskeyLoginOptionsRequest(ContractModel):
    """Optional username hint when requesting WebAuthn authentication options."""

    model_config = ConfigDict(extra="forbid")
    username: Username | None = Field(None, title="Username")


class PasskeyLoginVerifyRequest(ContractModel):
    """WebAuthn assertion payload for passwordless passkey login."""

    model_config = ConfigDict(extra="forbid")
    challenge_id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Challenge Id")
    credential: dict[str, Any] = Field(..., title="Credential")
    remember_me: bool | None = Field(False, title="Remember Me")


class PasskeyOptionsResponse(ContractModel):
    """Validate and serialize the PasskeyOptionsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    challenge_id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Challenge Id")
    public_key: dict[str, Any] = Field(..., title="Public Key")


class PermissionsRemovePayload(ContractModel):
    """Request model for removing multiple player permissions by XUID."""

    model_config = ConfigDict(extra="forbid")
    players: list[Player] = Field(
        ...,
        description="List of player XUIDs to remove from permissions.",
        min_length=1,
        title="Players",
    )


class PersistenceDiagnostics(ContractModel):
    """Validate and serialize the PersistenceDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    accepting: bool = Field(..., title="Accepting")
    dropped: int = Field(..., title="Dropped")
    history_limit: int = Field(..., title="History Limit")
    last_error_type: str | None = Field(None, title="Last Error Type")
    last_read_error_type: str | None = Field(None, title="Last Read Error Type")
    last_read_success_at: float | None = Field(None, title="Last Read Success At")
    last_success_at: float | None = Field(None, title="Last Success At")
    queue_limit: int = Field(..., title="Queue Limit")
    queued: int = Field(..., title="Queued")
    read_failures: int | None = Field(0, title="Read Failures")
    retention_days: int = Field(..., title="Retention Days")
    write_failures: int = Field(..., title="Write Failures")
    writer_status: Literal["not_started", "running", "failed", "closed"] | None = Field(
        "not_started", title="Writer Status"
    )


class PlayerCustomValuePayload(ContractModel):
    """Request payload for writing a custom dot-path key on a player."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(..., min_length=1, pattern=".*\\S.*", title="Key")
    value: JsonValue


class PlayerGroupApplyServerResult(ContractModel):
    """Per-server outcome of applying a player group."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    error: str | None = Field(None, title="Error")
    server_name: str = Field(..., title="Server Name")
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "error"] = Field(
        ..., title="Status"
    )


class PlayerGroupBadge(ContractModel):
    """Compact player group badge attached to player records."""

    model_config = ConfigDict(extra="forbid")
    color: str | None = Field(None, title="Color")
    id: int = Field(..., title="Id")
    is_public: bool | None = Field(False, title="Is Public")
    name: str = Field(..., title="Name")


class PlayerGroupInfo(ContractModel):
    """Managed player group record with member IDs."""

    model_config = ConfigDict(extra="forbid")
    color: str | None = Field(None, title="Color")
    created_at: str = Field(..., title="Created At")
    description: str | None = Field(None, title="Description")
    id: int = Field(..., title="Id")
    is_public: bool | None = Field(False, title="Is Public")
    member_count: int = Field(..., ge=0, title="Member Count")
    member_ids: list[int] | None = Field(None, title="Member Ids")
    name: str = Field(..., title="Name")


class PlayerInfo(ContractModel):
    """Validate and serialize the PlayerInfo contract."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(..., title="Name")
    xuid: str = Field(..., title="Xuid")


class PlayerLeaderboardEntry(ContractModel):
    """Ranked player entry for playtime or session count leaderboards."""

    model_config = ConfigDict(extra="forbid")
    alias: str | None = Field(None, title="Alias")
    last_seen_at: str | None = Field(None, title="Last Seen At")
    name: str = Field(..., title="Name")
    player_id: int = Field(..., title="Player Id")
    rank: int = Field(..., ge=1, title="Rank")
    total_playtime_seconds: int = Field(..., ge=0, title="Total Playtime Seconds")
    total_sessions: int = Field(..., ge=0, title="Total Sessions")
    xuid: str | None = Field(None, title="Xuid")


class PlayerModerationEventInfo(ContractModel):
    """Recorded moderation event for a player."""

    model_config = ConfigDict(extra="forbid")
    action: Literal["ban", "unban", "kick", "warn", "dispute", "void", "restore"] = (
        Field(..., title="Action")
    )
    actor_user_id: int | None = Field(None, title="Actor User Id")
    actor_username: str | None = Field(None, title="Actor Username")
    created_at: str = Field(..., title="Created At")
    expires_at: str | None = Field(None, title="Expires At")
    id: int = Field(..., title="Id")
    player_id: int | None = Field(None, title="Player Id")
    player_name: str = Field(..., title="Player Name")
    reason: str | None = Field(None, title="Reason")
    resolution_note: str | None = Field(None, title="Resolution Note")
    resolved_at: str | None = Field(None, title="Resolved At")
    resolved_by: str | None = Field(None, title="Resolved By")
    server_name: str | None = Field(None, title="Server Name")
    status: Literal["active", "disputed", "voided"] | None = Field(
        "active", title="Status"
    )
    xuid: str | None = Field(None, title="Xuid")


class PlayerNameHistoryEntry(ContractModel):
    """Previously observed gamertag for a player XUID."""

    model_config = ConfigDict(extra="forbid")
    changed_at: str = Field(..., title="Changed At")
    name: str = Field(..., title="Name")
    replaced_by: str = Field(..., title="Replaced By")


Notes = Annotated[str, Field(max_length=2000, title="Notes")]


class PlayerPayload(ContractModel):
    """Single player entry for adding or updating the global player database."""

    model_config = ConfigDict(extra="forbid")
    alias: Alias | None = Field(None, title="Alias")
    name: str = Field(..., min_length=1, pattern=".*\\S.*", title="Name")
    notes: Notes | None = Field(None, title="Notes")
    xuid: Xuid | None = Field(None, title="Xuid")


class PlayerPermission(ContractModel):
    """Validate and serialize the PlayerPermission contract."""

    model_config = ConfigDict(extra="forbid")
    alias: str | None = Field(None, title="Alias")
    name: str = Field(..., title="Name")
    permission_level: str = Field(..., title="Permission Level")
    xuid: str = Field(..., title="Xuid")


Name2 = Annotated[str, Field(min_length=1, pattern=".*\\S.*", title="Name")]


class PlayerPermissionPayload(ContractModel):
    """Represent a single player's permission entry sent from the client."""

    model_config = ConfigDict(extra="forbid")
    name: Name2 | None = Field(None, title="Name")
    permission: Literal["visitor", "member", "operator"] = Field(
        ..., title="Permission"
    )
    xuid: str = Field(
        ...,
        examples=["2535412345678901"],
        max_length=20,
        min_length=1,
        pattern="^\\d{1,20}$",
        title="Xuid",
    )


class PlayerProfilePluginSection(ContractModel):
    """Player-facing profile section contributed by an enabled plugin via ``@player_profile_provider``."""

    model_config = ConfigDict(extra="forbid")
    data: dict[str, JsonValue] | None = Field(None, title="Data")
    description: str | None = Field(None, title="Description")
    plugin_name: str = Field(..., title="Plugin Name")
    provider_name: str = Field(..., title="Provider Name")
    title: str = Field(..., title="Title")


class PlayerServerAccessInfo(ContractModel):
    """Allowlist, permission, and ban summary for one player on one server."""

    model_config = ConfigDict(extra="forbid")
    allowlisted: bool | None = Field(False, title="Allowlisted")
    ban_expires_at: str | None = Field(None, title="Ban Expires At")
    ban_reason: str | None = Field(None, title="Ban Reason")
    ban_unban_schedule_id: str | None = Field(None, title="Ban Unban Schedule Id")
    banned: bool | None = Field(False, title="Banned")
    ignores_player_limit: bool | None = Field(False, title="Ignores Player Limit")
    permission_level: str | None = Field(None, title="Permission Level")
    server_name: str = Field(..., title="Server Name")


BanDurationSeconds = Annotated[
    int, Field(ge=60, le=315360000, title="Ban Duration Seconds")
]
BanReason = Annotated[str, Field(max_length=255, title="Ban Reason")]


class PlayerServerAccessUpdate(ContractModel):
    """Per-server access mutation for a single player."""

    model_config = ConfigDict(extra="forbid")
    allowlisted: bool | None = Field(None, title="Allowlisted")
    ban_duration_seconds: BanDurationSeconds | None = Field(
        None, title="Ban Duration Seconds"
    )
    ban_expires_at: str | None = Field(None, title="Ban Expires At")
    ban_reason: BanReason | None = Field(None, title="Ban Reason")
    banned: bool | None = Field(None, title="Banned")
    ignores_player_limit: bool | None = Field(None, title="Ignores Player Limit")
    permission_level: (
        Literal["visitor", "member", "operator"] | Literal["none"] | None
    ) = Field(None, title="Permission Level")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )


class PlayerServerPlaytime(ContractModel):
    """Per-server playtime and session summary for a player."""

    model_config = ConfigDict(extra="forbid")
    last_seen_at: str | None = Field(None, title="Last Seen At")
    server_name: str = Field(..., title="Server Name")
    session_count: int = Field(..., ge=0, title="Session Count")
    total_playtime_seconds: int = Field(..., ge=0, title="Total Playtime Seconds")


class PlayerSessionInfo(ContractModel):
    """Recorded player session entry on a Bedrock server."""

    model_config = ConfigDict(extra="forbid")
    connected_at: str = Field(..., title="Connected At")
    disconnect_reason: str | None = Field(None, title="Disconnect Reason")
    disconnected_at: str | None = Field(None, title="Disconnected At")
    duration_seconds: int = Field(..., ge=0, title="Duration Seconds")
    id: int = Field(..., title="Id")
    is_active: bool | None = Field(False, title="Is Active")
    server_name: str = Field(..., title="Server Name")


class PluginCredentialFieldStatus(ContractModel):
    """Per-field metadata for one declared plugin credential field."""

    auto_init: bool | None = Field(False, title="Auto Init")
    configured: bool = Field(..., title="Configured")
    generatable: bool | None = Field(False, title="Generatable")
    generator_kind: str | None = Field(None, title="Generator Kind")
    required: bool = Field(..., title="Required")
    reveal_once: bool | None = Field(False, title="Reveal Once")


FieldModel = Annotated[str, Field(min_length=1, pattern=".*\\S.*")]


class PluginCredentialsGeneratePayload(ContractModel):
    """HTTP payload for generating or regenerating declarative plugin credentials."""

    model_config = ConfigDict(extra="forbid")
    fields: list[FieldModel] | None = Field(None, title="Fields")
    force: bool | None = Field(False, title="Force")


class PluginCredentialsSummaryItem(ContractModel):
    """Summary metadata for one plugin declaring ``credentials_model``."""

    configured: bool = Field(..., title="Configured")
    error: str | None = Field(None, title="Error")
    fields: dict[str, PluginCredentialFieldStatus] | None = Field(None, title="Fields")
    plugin_id: str = Field(..., title="Plugin Id")
    readiness: Literal[
        "unconfigured", "incomplete", "invalid", "configured", "corrupt"
    ] = Field(..., title="Readiness")
    updated_at: datetime | None = Field(None, title="Updated At")


class PluginCredentialsUpdatePayload(ContractModel):
    """HTTP payload for writing or replacing a plugin's managed credentials."""

    model_config = ConfigDict(extra="forbid")
    credentials: dict[str, JsonValue] = Field(
        ...,
        description="Credential field values to write; secret values are never returned.",
        title="Credentials",
    )
    replace: bool | None = Field(
        False,
        description="When true, replace all stored credentials instead of merging with existing fields.",
        title="Replace",
    )


class PluginDiagnostic(ContractModel):
    """Validate and serialize the PluginDiagnostic contract."""

    model_config = ConfigDict(extra="forbid")
    active_tasks: int = Field(..., title="Active Tasks")
    diagnostic_providers: int | None = Field(0, title="Diagnostic Providers")
    drain_failures: int | None = Field(0, title="Drain Failures")
    draining: bool = Field(..., title="Draining")
    generation: int = Field(..., title="Generation")
    last_drain_duration_ms: float | None = Field(None, title="Last Drain Duration Ms")
    last_transition_at: float | None = Field(None, title="Last Transition At")
    listeners: int | None = Field(0, title="Listeners")
    load_failures: int | None = Field(0, title="Load Failures")
    managed_tasks: int | None = Field(0, title="Managed Tasks")
    name: str = Field(..., title="Name")
    status: str = Field(..., title="Status")
    version: str | None = Field(None, title="Version")
    workers: int | None = Field(0, title="Workers")


CodeSizeBytes = Annotated[int, Field(ge=0, title="Code Size Bytes")]
DataSizeBytes = Annotated[int, Field(ge=0, title="Data Size Bytes")]


class PluginInfo(ContractModel):
    """Validate and serialize the PluginInfo contract."""

    model_config = ConfigDict(extra="forbid")
    api_compatibility: (
        Literal["compatible", "legacy_deprecated", "incompatible", "unknown"] | None
    ) = Field("unknown", title="Api Compatibility")
    api_compatibility_message: str | None = Field(
        None, title="Api Compatibility Message"
    )
    author: str | None = Field("", title="Author")
    code_size_bytes: CodeSizeBytes | None = Field(None, title="Code Size Bytes")
    data_size_bytes: DataSizeBytes | None = Field(None, title="Data Size Bytes")
    description: str | None = Field("", title="Description")
    enabled: bool = Field(..., title="Enabled")
    error_message: str | None = Field(None, title="Error Message")
    has_credentials: bool | None = Field(False, title="Has Credentials")
    has_global_settings: bool | None = Field(False, title="Has Global Settings")
    has_server_settings: bool | None = Field(False, title="Has Server Settings")
    has_settings: bool | None = Field(False, title="Has Settings")
    installed_ref: str | None = Field(None, title="Installed Ref")
    installed_sha256: str | None = Field(None, title="Installed Sha256")
    installed_source_id: str | None = Field(None, title="Installed Source Id")
    installed_source_name: str | None = Field(None, title="Installed Source Name")
    overrides_builtin: bool | None = Field(False, title="Overrides Builtin")
    permissions: list[str] | None = Field(None, title="Permissions")
    plugin_api_version: str | None = Field(None, title="Plugin Api Version")
    plugin_type: Literal["standalone", "package"] | None = Field(
        "standalone", title="Plugin Type"
    )
    source: Literal["builtin", "user"] | None = Field("user", title="Source")
    status: str | None = Field("UNKNOWN", title="Status")
    version: str | None = Field("N/A", title="Version")


class PluginPagesResponse(ContractModel):
    """Response model for plugin native UI pages."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    pages: list[dict[str, JsonValue]] | None = Field(None, title="Pages")
    status: Literal["success", "skipped", "partial"] = Field(..., title="Status")


class PluginSettingsPayload(ContractModel):
    """Validate and serialize the PluginSettingsPayload contract."""

    model_config = ConfigDict(extra="forbid")
    scope: Literal["plugin", "global", "server"] | None = Field("plugin", title="Scope")
    server_name: ServerName | None = Field(None, title="Server Name")
    settings: dict[str, JsonValue] = Field(..., title="Settings")


class PluginStatusSetPayload(ContractModel):
    """Request model for setting a plugin's enabled status."""

    model_config = ConfigDict(extra="forbid")
    enabled: bool = Field(
        ...,
        description="Set to true to enable the plugin, false to disable.",
        title="Enabled",
    )


class PluginStorageInfo(ContractModel):
    """Per-plugin code and data storage breakdown (including orphaned data directories)."""

    model_config = ConfigDict(extra="forbid")
    code_bytes: int | None = Field(0, ge=0, title="Code Bytes")
    data_bytes: int | None = Field(0, ge=0, title="Data Bytes")
    installed: bool | None = Field(True, title="Installed")
    is_orphaned: bool | None = Field(False, title="Is Orphaned")
    plugin_name: str = Field(..., title="Plugin Name")
    source: Literal["builtin", "user", "orphaned"] | None = Field(
        "user", title="Source"
    )
    total_bytes: int | None = Field(0, ge=0, title="Total Bytes")


class PluginUploadResponse(ContractModel):
    """Response model for uploading a standalone or package plugin."""

    model_config = ConfigDict(extra="forbid")
    api_compatibility: Literal["compatible", "legacy_deprecated"] | None = Field(
        "compatible", title="Api Compatibility"
    )
    api_compatibility_message: str | None = Field(
        None, title="Api Compatibility Message"
    )
    author: str | None = Field("", title="Author")
    description: str | None = Field("", title="Description")
    enabled: bool | None = Field(False, title="Enabled")
    message: str | None = Field(None, title="Message")
    overrides_builtin: bool | None = Field(False, title="Overrides Builtin")
    permissions: list[str] | None = Field(None, title="Permissions")
    plugin_api_version: str | None = Field(None, title="Plugin Api Version")
    plugin_name: str = Field(..., title="Plugin Name")
    plugin_type: Literal["standalone", "package"] = Field(..., title="Plugin Type")
    source: Literal["user", "override"] = Field(..., title="Source")
    status: Literal["success"] = Field("success", title="Status")
    version: str = Field(..., title="Version")


class PluginValues(ContractModel):
    """Explicit observations; string dumps and secrets are excluded."""

    model_config = ConfigDict(extra="forbid")
    health: Literal["ok", "degraded", "unknown"] | None = Field(
        "unknown", title="Health"
    )
    kind: Literal["plugin_values"] = Field("plugin_values", title="Kind")
    units: (
        dict[str, Literal["count", "seconds", "milliseconds", "bytes", "percent"]]
        | None
    ) = Field(None, max_length=50, title="Units")
    values: dict[str, float | bool | None] = Field(..., max_length=50, title="Values")


class PluginsDiagnostics(ContractModel):
    """Validate and serialize the PluginsDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    kind: Literal["plugins"] = Field("plugins", title="Kind")
    plugins: list[PluginDiagnostic] | None = Field(None, title="Plugins")
    total: int | None = Field(0, title="Total")
    truncated: bool | None = Field(False, title="Truncated")


class ProcessDiagnostic(ContractModel):
    """Validate and serialize the ProcessDiagnostic contract."""

    model_config = ConfigDict(extra="forbid")
    ban_enforcement_available: bool | None = Field(
        False, title="Ban Enforcement Available"
    )
    ban_error: str | None = Field(None, title="Ban Error")
    command_available: bool | None = Field(False, title="Command Available")
    cpu_percent: float | None = Field(None, title="Cpu Percent")
    exit_code: int | None = Field(None, title="Exit Code")
    exit_reason: str | None = Field(None, title="Exit Reason")
    expected_status: str = Field(..., title="Expected Status")
    generation: str | None = Field(None, title="Generation")
    healthy: bool | None = Field(None, title="Healthy")
    in_restart_backoff: bool | None = Field(False, title="In Restart Backoff")
    last_error_type: str | None = Field(None, title="Last Error Type")
    memory_mb: float | None = Field(None, title="Memory Mb")
    observed_at: float | None = Field(None, title="Observed At")
    observed_running: bool | None = Field(None, title="Observed Running")
    output_available: bool | None = Field(False, title="Output Available")
    output_dropped_bytes: int | None = Field(0, title="Output Dropped Bytes")
    output_error: str | None = Field(None, title="Output Error")
    output_queued_bytes: int | None = Field(0, title="Output Queued Bytes")
    output_source: Literal["file", "pipe", "unknown"] | None = Field(
        "unknown", title="Output Source"
    )
    phase: str | None = Field(None, title="Phase")
    pid: int | None = Field(None, title="Pid")
    process_owned: bool | None = Field(False, title="Process Owned")
    ready: bool | None = Field(False, title="Ready")
    recovered_untracked: bool | None = Field(False, title="Recovered Untracked")
    recovery_exhausted: bool | None = Field(False, title="Recovery Exhausted")
    restart_attempts: int | None = Field(0, title="Restart Attempts")
    server_name: str = Field(..., title="Server Name")


class ProcessExitStatus(ContractModel):
    """Validate and serialize the ProcessExitStatus contract."""

    model_config = ConfigDict(extra="forbid")
    code: int | None = Field(None, title="Code")
    reason: str | None = Field(None, title="Reason")


class ProcessInfo(ContractModel):
    """Validate and serialize the ProcessInfo contract."""

    model_config = ConfigDict(extra="forbid")
    cpu_percent: float = Field(..., title="Cpu Percent")
    memory_mb: float = Field(..., title="Memory Mb")
    pid: int = Field(..., title="Pid")
    uptime: str = Field(..., title="Uptime")


class ProcessOutputStatus(ContractModel):
    """Validate and serialize the ProcessOutputStatus contract."""

    model_config = ConfigDict(extra="forbid")
    available: bool = Field(..., title="Available")
    dropped_bytes: int = Field(..., ge=0, title="Dropped Bytes")
    error: str | None = Field(None, title="Error")
    queued_bytes: int = Field(..., ge=0, title="Queued Bytes")
    source: Literal["file", "pipe", "unknown"] = Field(..., title="Source")


class ProcessesDiagnostics(ContractModel):
    """Validate and serialize the ProcessesDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    command_unavailable_count: int | None = Field(0, title="Command Unavailable Count")
    identity_error: str | None = Field(None, title="Identity Error")
    kind: Literal["processes"] = Field("processes", title="Kind")
    last_monitor_at: float | None = Field(None, title="Last Monitor At")
    monitor_failures: int | None = Field(None, title="Monitor Failures")
    observation_available: bool = Field(..., title="Observation Available")
    observed_running: int = Field(..., title="Observed Running")
    pending_identities: int | None = Field(0, title="Pending Identities")
    processes: list[ProcessDiagnostic] | None = Field(None, title="Processes")
    registered: int = Field(..., title="Registered")
    total_cpu_percent: float | None = Field(0.0, title="Total Cpu Percent")
    total_memory_mb: float | None = Field(0.0, title="Total Memory Mb")
    truncated: bool | None = Field(False, title="Truncated")
    unhealthy_count: int | None = Field(0, title="Unhealthy Count")
    untracked_recoveries_count: int | None = Field(
        0, title="Untracked Recoveries Count"
    )


class ProfileUpdatePayload(ContractModel):
    """Request payload for updating user profile details.

    :ivar full_name: The user's full name.

    :ivar email: The user's email address."""

    model_config = ConfigDict(extra="forbid")
    email: str = Field(..., title="Email")
    full_name: str = Field(..., title="Full Name")


class PropertiesPayload(ContractModel):
    """Request model for updating server.properties."""

    model_config = ConfigDict(extra="forbid")
    properties: dict[str, str] = Field(
        ..., description="Dictionary of properties to set.", title="Properties"
    )


Keep = Annotated[
    int,
    Field(
        description="Number of most recent files to keep. Defaults to config if omitted.",
        ge=0,
        title="Keep",
    ),
]


class PruneDownloadsPayload(ContractModel):
    """Request model for pruning the download cache."""

    model_config = ConfigDict(extra="forbid")
    directory: str = Field(
        ...,
        description="The subdirectory within the main download cache to prune (e.g., 'stable' or 'preview').",
        min_length=1,
        pattern=".*\\S.*",
        title="Directory",
    )
    keep: Keep | None = Field(
        None,
        description="Number of most recent files to keep. Defaults to config if omitted.",
        title="Keep",
    )


class PruneLogsPayload(ContractModel):
    """Options for previewing or pruning old rotated application and server logs."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool | None = Field(True, title="Dry Run")
    include_app_logs: bool | None = Field(True, title="Include App Logs")
    include_server_logs: bool | None = Field(True, title="Include Server Logs")
    older_than_days: int | None = Field(30, ge=0, le=3650, title="Older Than Days")


class PruneLogsResponse(ContractModel):
    """Result of a log pruning dry-run preview or execution."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool = Field(..., title="Dry Run")
    files_deleted: int | None = Field(0, ge=0, title="Files Deleted")
    files_matched: int | None = Field(0, ge=0, title="Files Matched")
    message: str | None = Field(None, title="Message")
    reclaimed_bytes: int | None = Field(0, ge=0, title="Reclaimed Bytes")
    sample_files: list[str] | None = Field(None, title="Sample Files")
    status: Literal["success"] = Field("success", title="Status")


class PrunePlayerModerationPayload(ContractModel):
    """Request payload for pruning old or voided player moderation events."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool | None = Field(False, title="Dry Run")
    older_than_days: int | None = Field(0, ge=0, le=3650, title="Older Than Days")
    voided_only: bool | None = Field(False, title="Voided Only")


class PrunePlayerModerationResponse(ContractModel):
    """Response model for pruning player moderation events."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool | None = Field(False, title="Dry Run")
    message: str | None = Field(None, title="Message")
    pruned_count: int | None = Field(0, ge=0, title="Pruned Count")
    status: Literal["success"] = Field("success", title="Status")


class PurgePluginDataResponse(ContractModel):
    """Result of previewing or purging a plugin's data directory."""

    model_config = ConfigDict(extra="forbid")
    dry_run: bool = Field(..., title="Dry Run")
    files_count: int | None = Field(0, ge=0, title="Files Count")
    is_orphaned: bool = Field(..., title="Is Orphaned")
    message: str | None = Field(None, title="Message")
    name: str = Field(..., title="Name")
    reclaimed_bytes: int | None = Field(0, ge=0, title="Reclaimed Bytes")
    status: Literal["success"] = Field("success", title="Status")


class RecentDiagnosticCounts(ContractModel):
    """Validate and serialize the RecentDiagnosticCounts contract."""

    model_config = ConfigDict(extra="forbid")
    cancelled: int | None = Field(0, title="Cancelled")
    failed: int | None = Field(0, title="Failed")
    timeouts: int | None = Field(0, title="Timeouts")


class RecentDiagnosticWindow(ContractModel):
    """Validate and serialize the RecentDiagnosticWindow contract."""

    model_config = ConfigDict(extra="forbid")
    bucket_seconds: Literal[10] = Field(10, title="Bucket Seconds")
    by_subsystem: dict[str, RecentDiagnosticCounts] | None = Field(
        None, title="By Subsystem"
    )
    cancelled: int | None = Field(0, title="Cancelled")
    failures: int | None = Field(0, title="Failures")
    observed_since: float = Field(..., title="Observed Since")
    timeouts: int | None = Field(0, title="Timeouts")
    window_seconds: Literal[300] = Field(300, title="Window Seconds")


class RecoveryCodes(ContractModel):
    """Validate and serialize the RecoveryCodes contract."""

    model_config = ConfigDict(extra="forbid")
    recovery_codes: list[str] = Field(..., title="Recovery Codes")


class RecoveryReportArchive(ContractModel):
    """Validate and serialize the RecoveryReportArchive contract."""

    model_config = ConfigDict(extra="forbid")
    archive_reference: str = Field(..., title="Archive Reference")
    copies_completed: int = Field(..., title="Copies Completed")
    copies_failed: int = Field(..., title="Copies Failed")
    encrypted: bool = Field(..., title="Encrypted")
    key_available: bool = Field(..., title="Key Available")
    verification_status: Literal["unverified", "verified", "failed"] = Field(
        ..., title="Verification Status"
    )
    verified_at: str | None = Field(None, title="Verified At")


class RecoveryReportDrill(ContractModel):
    """Validate and serialize the RecoveryReportDrill contract."""

    model_config = ConfigDict(extra="forbid")
    archive_reference: str = Field(..., title="Archive Reference")
    checked_at: str | None = Field(None, title="Checked At")
    checked_files: int | None = Field(0, title="Checked Files")
    status: Literal["passed", "failed", "running"] = Field(..., title="Status")


class RecoveryReportOutcome(ContractModel):
    """Validate and serialize the RecoveryReportOutcome contract."""

    model_config = ConfigDict(extra="forbid")
    archive_reference: str = Field(..., title="Archive Reference")
    cleanup_needed: bool | None = Field(False, title="Cleanup Needed")
    committed: bool | None = Field(None, title="Committed")
    components: list[
        Literal[
            "server_directory",
            "world",
            "server.properties",
            "allowlist.json",
            "permissions.json",
            "script_config",
            "bsm_settings",
            "behavior_packs",
            "resource_packs",
            "development_behavior_packs",
            "development_resource_packs",
        ]
    ] = Field(..., title="Components")
    recorded_at: str = Field(..., title="Recorded At")
    restart_failed: bool | None = Field(False, title="Restart Failed")
    restarted: bool | None = Field(False, title="Restarted")
    status: Literal["completed", "failed", "cancelled"] = Field(..., title="Status")


class RegistrationResponse(ContractModel):
    """Validate and serialize the RegistrationResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    registration_url: str = Field(..., title="Registration Url")
    status: Literal["success"] = Field("success", title="Status")


class RegistryDiagnostics(ContractModel):
    """Validate and serialize the RegistryDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    failures: int | None = Field(0, title="Failures")
    max_providers: int = Field(..., title="Max Providers")
    max_providers_per_owner: int = Field(..., title="Max Providers Per Owner")
    owner_limits_scope: Literal["plugins"] = Field(
        "plugins", title="Owner Limits Scope"
    )
    pending: int = Field(..., title="Pending")
    pending_by_owner: dict[str, int] | None = Field(None, title="Pending By Owner")
    registered: int = Field(..., title="Registered")
    registered_by_owner: dict[str, int] | None = Field(
        None, title="Registered By Owner"
    )
    rejected: int | None = Field(0, title="Rejected")
    timeouts: int | None = Field(0, title="Timeouts")


class ReloadGlobalSettingsResponse(ContractModel):
    """Validate and serialize the ReloadGlobalSettingsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class ReloadPacketLimitConfigResponse(ContractModel):
    """Response model returned after triggering ``reloadpacketlimitconfig``."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    reloaded: bool | None = Field(False, title="Reloaded")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class ReloadPluginsResponse(ContractModel):
    """Validate and serialize the ReloadPluginsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class ReloadSinglePluginResponse(ContractModel):
    """Validate and serialize the ReloadSinglePluginResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class RemovePlayersPayload(ContractModel):
    """Request model for removing players from the global player database by ID."""

    model_config = ConfigDict(extra="forbid")
    player_ids: list[PlayerId] = Field(
        ...,
        description="List of player IDs to remove from the global player database.",
        min_length=1,
        title="Player Ids",
    )


class RenamePasskey(ContractModel):
    """Validate and serialize the RenamePasskey contract."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(
        ..., max_length=100, min_length=1, pattern=".*\\S.*", title="Name"
    )


class RenameSession(ContractModel):
    """Validate and serialize the RenameSession contract."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(
        ..., max_length=100, min_length=1, pattern=".*\\S.*", title="Name"
    )


class RestartRequest(ContractModel):
    """Validate and serialize the RestartRequest contract."""

    model_config = ConfigDict(extra="forbid")


class RestartResponse(ContractModel):
    """Validate and serialize the RestartResponse contract."""

    model_config = ConfigDict(extra="forbid")
    debug: bool | None = Field(False, title="Debug")
    hosting_mode: (
        Literal["direct", "detached", "windows_service", "external_asgi"] | None
    ) = Field("direct", title="Hosting Mode")
    instance_id: str = Field(..., title="Instance Id")
    phase: Literal["starting", "ready", "stopping", "stopped", "failed"] = Field(
        ...,
        description="Lifecycle phase for an application or managed subsystem.",
        title="LifecyclePhase",
    )
    pid: int = Field(..., title="Pid")
    reload_enabled: bool | None = Field(False, title="Reload Enabled")
    restart_reason: (
        Literal["administrator", "local_cli", "service", "signal"] | None
    ) = Field(None, title="Restart Reason")
    restart_requested: bool | None = Field(False, title="Restart Requested")
    restart_supported: bool | None = Field(False, title="Restart Supported")
    shutdown_reason: (
        Literal["administrator", "local_cli", "service", "signal"] | None
    ) = Field(None, title="Shutdown Reason")
    shutdown_requested: bool = Field(..., title="Shutdown Requested")
    status: Literal["accepted"] = Field("accepted", title="Status")


class RestartServerResponse(ContractModel):
    """Validate and serialize the RestartServerResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    outcome: Literal["restarted", "started"] = Field(..., title="Outcome")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success"] = Field("success", title="Status")


class RestoreRecoveryState(ContractModel):
    """Validate and serialize the RestoreRecoveryState contract."""

    model_config = ConfigDict(extra="forbid")
    active: bool = Field(..., title="Active")
    committed: bool | None = Field(None, title="Committed")
    error: str | None = Field(None, title="Error")


class RestoreVolume(ContractModel):
    """Validate and serialize the RestoreVolume contract."""

    model_config = ConfigDict(extra="forbid")
    available_bytes: int = Field(..., title="Available Bytes")
    required_bytes: int = Field(..., title="Required Bytes")
    roles: list[str] = Field(..., title="Roles")
    sufficient: bool = Field(..., title="Sufficient")


class RevokeSessions(ContractModel):
    """Validate and serialize the RevokeSessions contract."""

    model_config = ConfigDict(extra="forbid")
    mode: Literal["others", "all"] = Field(..., title="Mode")


class RevokeTrustedDevices(ContractModel):
    """Validate and serialize the RevokeTrustedDevices contract."""

    model_config = ConfigDict(extra="forbid")
    mode: Literal["others", "all"] = Field(..., title="Mode")


class RotateHostCredentialResponse(ContractModel):
    """Response model returned after safely rotating a host credential."""

    model_config = ConfigDict(extra="forbid")
    active_key_id: str | None = Field(None, title="Active Key Id")
    configured: bool = Field(..., title="Configured")
    fingerprint: str | None = Field(None, title="Fingerprint")
    key_count: int | None = Field(None, title="Key Count")
    kind: Literal["jwt", "mfa", "backup"] = Field(..., title="Kind")
    message: str = Field(..., title="Message")
    reencrypted_accounts: int | None = Field(None, title="Reencrypted Accounts")
    sessions_revoked: int | None = Field(None, title="Sessions Revoked")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )
    updated_at: datetime | None = Field(None, title="Updated At")


class RuntimeDiagnostics(ContractModel):
    """Validate and serialize the RuntimeDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    debug: bool | None = Field(None, title="Debug")
    draining_workers: int | None = Field(0, title="Draining Workers")
    hosting_mode: str | None = Field(None, title="Hosting Mode")
    kind: Literal["runtime"] = Field("runtime", title="Kind")
    oldest_draining_worker_seconds: float | None = Field(
        None, title="Oldest Draining Worker Seconds"
    )
    pending_lifecycle_stages: list[str] | None = Field(
        None, title="Pending Lifecycle Stages"
    )
    phase: str = Field(..., title="Phase")
    pid: int = Field(..., title="Pid")
    python_version: str = Field(..., title="Python Version")
    queued_workers: int | None = Field(0, title="Queued Workers")
    ready: bool | None = Field(False, title="Ready")
    reload_enabled: bool | None = Field(None, title="Reload Enabled")
    restart_reason: str | None = Field(None, title="Restart Reason")
    restart_requested: bool | None = Field(None, title="Restart Requested")
    restart_supported: bool | None = Field(None, title="Restart Supported")
    running_workers: int | None = Field(0, title="Running Workers")
    shutdown_reason: str | None = Field(None, title="Shutdown Reason")
    shutdown_requested: bool | None = Field(None, title="Shutdown Requested")
    stage: str | None = Field(None, title="Stage")
    stage_elapsed_seconds: float | None = Field(None, title="Stage Elapsed Seconds")
    stage_started_at: float | None = Field(None, title="Stage Started At")
    stage_timeout_seconds: float | None = Field(None, title="Stage Timeout Seconds")
    uptime_seconds: float = Field(..., title="Uptime Seconds")
    version: str = Field(..., title="Version")


class RuntimeStatus(ContractModel):
    """Validate and serialize the RuntimeStatus contract."""

    model_config = ConfigDict(extra="forbid")
    debug: bool | None = Field(False, title="Debug")
    hosting_mode: (
        Literal["direct", "detached", "windows_service", "external_asgi"] | None
    ) = Field("direct", title="Hosting Mode")
    instance_id: str = Field(..., title="Instance Id")
    phase: Literal["starting", "ready", "stopping", "stopped", "failed"] = Field(
        ...,
        description="Lifecycle phase for an application or managed subsystem.",
        title="LifecyclePhase",
    )
    pid: int = Field(..., title="Pid")
    reload_enabled: bool | None = Field(False, title="Reload Enabled")
    restart_reason: (
        Literal["administrator", "local_cli", "service", "signal"] | None
    ) = Field(None, title="Restart Reason")
    restart_requested: bool | None = Field(False, title="Restart Requested")
    restart_supported: bool | None = Field(False, title="Restart Supported")
    shutdown_reason: (
        Literal["administrator", "local_cli", "service", "signal"] | None
    ) = Field(None, title="Shutdown Reason")
    shutdown_requested: bool = Field(..., title="Shutdown Requested")


class ScheduleConfigurationView(ContractModel):
    """Read saved definitions even if this host has lost their timezone data."""

    model_config = ConfigDict(extra="forbid")
    catch_up: bool | None = Field(True, title="Catch Up")
    enabled: bool | None = Field(True, title="Enabled")
    execution: ExecutionPolicy | None = None
    options: dict[str, JsonValue] | None = Field(None, title="Options")
    run_at: str | None = Field(None, title="Run At")
    schedule_kind: Literal["recurring", "once"] | None = Field(
        "recurring", title="Schedule Kind"
    )
    targets: dict[str, JsonValue] | None = Field(None, title="Targets")
    task: str = Field(
        ..., max_length=160, pattern="^[a-zA-Z0-9_.-]+:[a-zA-Z0-9_.-]+$", title="Task"
    )
    time: str | None = Field(
        "03:00", pattern="^(?:[01][0-9]|2[0-3]):[0-5][0-9]$", title="Time"
    )
    timezone: str | None = Field("UTC", title="Timezone")
    weekdays: list[int] | None = Field(
        None, max_length=7, min_length=1, title="Weekdays"
    )


class ScheduledTask(ContractModel):
    """Validate and serialize the ScheduledTask contract."""

    model_config = ConfigDict(extra="forbid")
    catch_up: bool | None = Field(True, title="Catch Up")
    enabled: bool | None = Field(True, title="Enabled")
    execution: ExecutionPolicy | None = None
    options: dict[str, JsonValue] | None = Field(None, title="Options")
    run_at: str | None = Field(None, title="Run At")
    schedule_kind: Literal["recurring", "once"] | None = Field(
        "recurring", title="Schedule Kind"
    )
    targets: dict[str, JsonValue] | None = Field(None, title="Targets")
    task: str = Field(
        ..., max_length=160, pattern="^[a-zA-Z0-9_.-]+:[a-zA-Z0-9_.-]+$", title="Task"
    )
    time: str | None = Field(
        "03:00", pattern="^(?:[01][0-9]|2[0-3]):[0-5][0-9]$", title="Time"
    )
    timezone: str | None = Field("UTC", title="Timezone")
    weekdays: list[int] | None = Field(
        None, max_length=7, min_length=1, title="Weekdays"
    )


class SecurityEventInfo(ContractModel):
    """Validate and serialize the SecurityEventInfo contract."""

    model_config = ConfigDict(extra="forbid")
    action: str = Field(..., title="Action")
    details: dict[str, Any] = Field(..., title="Details")
    id: str = Field(..., title="Id")
    timestamp: int = Field(..., title="Timestamp")


class SecurityStatus(ContractModel):
    """Validate and serialize the SecurityStatus contract."""

    model_config = ConfigDict(extra="forbid")
    enabled: bool = Field(..., title="Enabled")
    idle_timeout_seconds: int = Field(..., title="Idle Timeout Seconds")
    max_session_days: int = Field(..., title="Max Session Days")
    passkey_count: int | None = Field(0, title="Passkey Count")
    passkeys_enabled: bool | None = Field(False, title="Passkeys Enabled")
    recent_until: int = Field(..., title="Recent Until")
    recovery_codes_remaining: int = Field(..., title="Recovery Codes Remaining")
    required: bool | None = Field(False, title="Required")
    session_id: str | None = Field(None, title="Session Id")
    trusted_device: bool | None = Field(False, title="Trusted Device")
    trusted_device_expires_at: int | None = Field(
        None, title="Trusted Device Expires At"
    )


class SendCommandResponse(ContractModel):
    """Validate and serialize the SendCommandResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class ServerGrant(ContractModel):
    """Validate and serialize the ServerGrant contract."""

    model_config = ConfigDict(extra="forbid")
    permissions: list[str] = Field(
        ..., max_length=256, min_length=1, title="Permissions"
    )
    server_id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Server Id")


class ServerIdentityCredentialStatus(ContractModel):
    """Non-secret status metadata for one Bedrock server's ``server_identity_key.pem``."""

    configured: bool = Field(..., title="Configured")
    curve: str | None = Field(None, title="Curve")
    error: str | None = Field(None, title="Error")
    fingerprint: str | None = Field(None, title="Fingerprint")
    readiness: Literal[
        "unconfigured", "incomplete", "invalid", "configured", "corrupt"
    ] = Field(..., title="Readiness")
    server_name: str = Field(..., title="Server Name")
    server_running: bool = Field(..., title="Server Running")
    updated_at: datetime | None = Field(None, title="Updated At")


class ServerIdentityGeneratePayload(ContractModel):
    """HTTP payload for generating or rotating a server's P-384 identity PEM key."""

    model_config = ConfigDict(extra="forbid")
    overwrite: bool | None = Field(
        False,
        description="When true, replace an existing saved identity key.",
        title="Overwrite",
    )


class ServerIdentityImportPayload(ContractModel):
    """HTTP payload for importing an unencrypted P-384 PEM identity key."""

    model_config = ConfigDict(extra="forbid")
    pem: str = Field(
        ...,
        description="Unencrypted P-384 (secp384r1) private-key PEM content.",
        min_length=1,
        pattern=".*\\S.*",
        title="Pem",
    )


CpuPercent = Annotated[float, Field(ge=0.0, title="Cpu Percent")]
MemoryMb = Annotated[float, Field(ge=0.0, title="Memory Mb")]
Pid = Annotated[int, Field(gt=0, title="Pid")]


class ServerMetrics(ContractModel):
    """Validate and serialize the ServerMetrics contract."""

    model_config = ConfigDict(extra="forbid")
    cpu_percent: CpuPercent | None = Field(None, title="Cpu Percent")
    memory_mb: MemoryMb | None = Field(None, title="Memory Mb")
    pid: Pid | None = Field(None, title="Pid")
    server_name: str = Field(..., title="Server Name")


class ServerProcessStatus(ContractModel):
    """Validate and serialize the ServerProcessStatus contract."""

    model_config = ConfigDict(extra="forbid")
    bans: BanEnforcementStatus
    command_available: bool = Field(..., title="Command Available")
    exit: ProcessExitStatus
    generation: str | None = Field(None, title="Generation")
    observed_at: float | None = Field(None, title="Observed At")
    output: ProcessOutputStatus
    owned: bool = Field(..., title="Owned")
    phase: str | None = Field(None, title="Phase")
    pid: int | None = Field(None, title="Pid")
    ready: bool = Field(..., title="Ready")
    recovered: bool = Field(..., title="Recovered")
    running: bool = Field(..., title="Running")


class ServerSettingItemPayload(ContractModel):
    """Request model for a single server setting key-value pair."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(
        ...,
        description="The dot-notation key of the setting (e.g., 'settings.autoupdate').",
        min_length=1,
        pattern=".*\\S.*",
        title="Key",
    )
    value: JsonValue = Field(..., description="The new value for the setting.")


class ServerStorageSummary(ContractModel):
    """Summary of disk usage for one managed server."""

    model_config = ConfigDict(extra="forbid")
    active_world_bytes: int = Field(..., ge=0, title="Active World Bytes")
    active_world_name: str | None = Field(None, title="Active World Name")
    addons_bytes: int = Field(..., ge=0, title="Addons Bytes")
    backups_bytes: int = Field(..., ge=0, title="Backups Bytes")
    backups_count: int | None = Field(0, ge=0, title="Backups Count")
    server_name: str = Field(..., title="Server Name")
    total_bytes: int = Field(..., ge=0, title="Total Bytes")
    worlds_total_bytes: int = Field(..., ge=0, title="Worlds Total Bytes")


class ServerSummary(ContractModel):
    """Validate and serialize the ServerSummary contract."""

    model_config = ConfigDict(extra="forbid")
    command_available: bool | None = Field(False, title="Command Available")
    epoch: str | None = Field(None, title="Epoch")
    last_player_activity_at: str | None = Field(None, title="Last Player Activity At")
    name: str = Field(..., title="Name")
    player_count: int | None = Field(0, ge=0, title="Player Count")
    players: list[PlayerInfo] | None = Field(None, title="Players")
    players_available: bool | None = Field(True, title="Players Available")
    process_owned: bool | None = Field(False, title="Process Owned")
    revision: Revision | None = Field(None, title="Revision")
    status: str = Field(..., title="Status")
    unmanaged: bool | None = Field(False, title="Unmanaged")
    version: str = Field(..., title="Version")


class SetAccountPermissions(ContractModel):
    """Validate and serialize the SetAccountPermissions contract."""

    model_config = ConfigDict(extra="forbid")
    mode: Literal["role", "custom"] = Field(..., title="Mode")
    permissions: list[str] | None = Field(None, max_length=256, title="Permissions")


class SetGlobalSettingResponse(ContractModel):
    """Validate and serialize the SetGlobalSettingResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class SetPlayerCustomValueResponse(ContractModel):
    """Response model for writing a player custom key."""

    model_config = ConfigDict(extra="forbid")
    custom: dict[str, JsonValue] | None = Field(None, title="Custom")
    key: str = Field(..., title="Key")
    message: str | None = Field(None, title="Message")
    player_id: int = Field(..., title="Player Id")
    status: Literal["success"] = Field("success", title="Status")


AddPlayerId = Annotated[int, Field(ge=1)]
RemovePlayerId = Annotated[int, Field(ge=1)]


class SetPlayerGroupMembersPayload(ContractModel):
    """Request payload for replacing, adding, or removing members on a player group."""

    model_config = ConfigDict(extra="forbid")
    add_player_ids: list[AddPlayerId] | None = Field(None, title="Add Player Ids")
    player_ids: list[PlayerId] | None = Field(None, title="Player Ids")
    remove_player_ids: list[RemovePlayerId] | None = Field(
        None, title="Remove Player Ids"
    )


class SetPlayerGroupMembersResponse(ContractModel):
    """Validate and serialize the SetPlayerGroupMembersResponse contract."""

    model_config = ConfigDict(extra="forbid")
    group: PlayerGroupInfo
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class SetPluginSettingResponse(ContractModel):
    """Validate and serialize the SetPluginSettingResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class SetPluginStatusResponse(ContractModel):
    """Validate and serialize the SetPluginStatusResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class SetPropertiesResponse(ContractModel):
    """Validate and serialize the SetPropertiesResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class SetServerAccess(ContractModel):
    """Validate and serialize the SetServerAccess contract."""

    model_config = ConfigDict(extra="forbid")
    grants: list[ServerGrant] | None = Field(None, max_length=1000, title="Grants")
    mode: Literal["all", "assigned"] = Field(..., title="Mode")


class SetServerSettingResponse(ContractModel):
    """Validate and serialize the SetServerSettingResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class SettingItemPayload(ContractModel):
    """Request model for a single setting key-value pair."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(
        ...,
        description="The dot-notation key of the setting (e.g., 'web.port').",
        min_length=1,
        pattern=".*\\S.*",
        title="Key",
    )
    value: JsonValue = Field(..., description="The new value for the setting.")


class SetupStatusResponse(ContractModel):
    """Response model for setup status."""

    model_config = ConfigDict(extra="forbid")
    needs_setup: bool = Field(..., title="Needs Setup")


class ShutdownRequest(ContractModel):
    """Validate and serialize the ShutdownRequest contract."""

    model_config = ConfigDict(extra="forbid")


class ShutdownResponse(ContractModel):
    """Validate and serialize the ShutdownResponse contract."""

    model_config = ConfigDict(extra="forbid")
    debug: bool | None = Field(False, title="Debug")
    hosting_mode: (
        Literal["direct", "detached", "windows_service", "external_asgi"] | None
    ) = Field("direct", title="Hosting Mode")
    instance_id: str = Field(..., title="Instance Id")
    phase: Literal["starting", "ready", "stopping", "stopped", "failed"] = Field(
        ...,
        description="Lifecycle phase for an application or managed subsystem.",
        title="LifecyclePhase",
    )
    pid: int = Field(..., title="Pid")
    reload_enabled: bool | None = Field(False, title="Reload Enabled")
    restart_reason: (
        Literal["administrator", "local_cli", "service", "signal"] | None
    ) = Field(None, title="Restart Reason")
    restart_requested: bool | None = Field(False, title="Restart Requested")
    restart_supported: bool | None = Field(False, title="Restart Supported")
    shutdown_reason: (
        Literal["administrator", "local_cli", "service", "signal"] | None
    ) = Field(None, title="Shutdown Reason")
    shutdown_requested: bool = Field(..., title="Shutdown Requested")
    status: Literal["accepted"] = Field("accepted", title="Status")


class SnapshotCopyPayload(ContractModel):
    """Validate and serialize the SnapshotCopyPayload contract."""

    model_config = ConfigDict(extra="forbid")
    recovery_key: SecretStr | None = Field(None, title="Recovery Key")
    server_port: int = Field(..., ge=1, le=65535, title="Server Port")
    server_portv6: int = Field(..., ge=1, le=65535, title="Server Portv6")
    target_server: str = Field(..., title="Target Server")
    target_version: str | None = Field("LATEST", title="Target Version")


Components = Annotated[
    list[
        Literal[
            "world",
            "server.properties",
            "allowlist.json",
            "permissions.json",
            "script_config",
            "bsm_settings",
            "behavior_packs",
            "resource_packs",
            "development_behavior_packs",
            "development_resource_packs",
        ]
    ],
    Field(min_length=1, title="Components"),
]


class SnapshotCreatePayload(ContractModel):
    """Validate and serialize the SnapshotCreatePayload contract."""

    model_config = ConfigDict(extra="forbid")
    components: Components | None = Field(None, title="Components")
    encrypted: bool | None = Field(None, title="Encrypted")
    mode: Literal["world", "selected", "full"] | None = Field(None, title="Mode")
    stop_start_server: bool | None = Field(False, title="Stop Start Server")


class SnapshotInspectPayload(ContractModel):
    """Validate and serialize the SnapshotInspectPayload contract."""

    model_config = ConfigDict(extra="forbid")
    recovery_key: SecretStr | None = Field(None, title="Recovery Key")


Label = Annotated[str, Field(max_length=120, title="Label")]


class SnapshotManagePayload(ContractModel):
    """Validate and serialize the SnapshotManagePayload contract."""

    model_config = ConfigDict(extra="forbid")
    action: Literal[
        "verify", "pin", "unpin", "copy", "test_key", "annotate", "drill"
    ] = Field(..., title="Action")
    destination: str | None = Field(None, title="Destination")
    label: Label | None = Field(None, title="Label")
    notes: Notes | None = Field(None, title="Notes")
    recovery_key: SecretStr | None = Field(None, title="Recovery Key")


class SnapshotPlanPayload(ContractModel):
    """Validate and serialize the SnapshotPlanPayload contract."""

    model_config = ConfigDict(extra="forbid")
    components: list[
        Literal[
            "server_directory",
            "world",
            "server.properties",
            "allowlist.json",
            "permissions.json",
            "script_config",
            "bsm_settings",
            "behavior_packs",
            "resource_packs",
            "development_behavior_packs",
            "development_resource_packs",
        ]
    ] = Field(..., title="Components")
    recovery_key: SecretStr | None = Field(None, title="Recovery Key")


class SnapshotRestorePayload(ContractModel):
    """Validate and serialize the SnapshotRestorePayload contract."""

    model_config = ConfigDict(extra="forbid")
    components: list[
        Literal[
            "server_directory",
            "world",
            "server.properties",
            "allowlist.json",
            "permissions.json",
            "script_config",
            "bsm_settings",
            "behavior_packs",
            "resource_packs",
            "development_behavior_packs",
            "development_resource_packs",
        ]
    ] = Field(..., title="Components")
    recovery_key: SecretStr | None = Field(None, title="Recovery Key")
    restart: bool | None = Field(True, title="Restart")
    stop_running: bool | None = Field(True, title="Stop Running")
    token: str = Field(..., title="Token")


class StartServerResponse(ContractModel):
    """Validate and serialize the StartServerResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    outcome: Literal["started", "already_running"] = Field(..., title="Outcome")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success"] = Field("success", title="Status")


class StateDiagnostics(ContractModel):
    """Validate and serialize the StateDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    counts: dict[str, int] = Field(..., title="Counts")
    epoch: str = Field(..., title="Epoch")
    kind: Literal["state"] = Field("state", title="Kind")
    observation_revision: int = Field(..., title="Observation Revision")
    oldest_pending_age_seconds: float | None = Field(
        None, title="Oldest Pending Age Seconds"
    )
    pending_changes: dict[str, int] = Field(..., title="Pending Changes")


class StopServerResponse(ContractModel):
    """Validate and serialize the StopServerResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    outcome: Literal["stopped", "already_stopped"] = Field(..., title="Outcome")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success"] = Field("success", title="Status")


class StorageDiagnostics(ContractModel):
    """Owned storage write and reload telemetry without querying the database."""

    model_config = ConfigDict(extra="forbid")
    active: int | None = Field(0, title="Active")
    attempts: int | None = Field(0, title="Attempts")
    failures: int | None = Field(0, title="Failures")
    kind: Literal["storage"] = Field("storage", title="Kind")
    last_duration_ms: float | None = Field(None, title="Last Duration Ms")
    last_error_type: str | None = Field(None, title="Last Error Type")
    last_reload_at: float | None = Field(None, title="Last Reload At")
    last_reload_duration_ms: float | None = Field(None, title="Last Reload Duration Ms")
    last_reload_error_type: str | None = Field(None, title="Last Reload Error Type")
    last_success_at: float | None = Field(None, title="Last Success At")
    lock_wait_ms: float | None = Field(None, title="Lock Wait Ms")
    lock_waiters: int | None = Field(0, title="Lock Waiters")
    max_lock_wait_ms: float | None = Field(0, title="Max Lock Wait Ms")
    reload_active: bool | None = Field(False, title="Reload Active")
    reload_attempts: int | None = Field(0, title="Reload Attempts")
    reload_failures: int | None = Field(0, title="Reload Failures")
    reload_successes: int | None = Field(0, title="Reload Successes")
    successes: int | None = Field(0, title="Successes")
    total_lock_wait_ms: float | None = Field(0, title="Total Lock Wait Ms")


class Subpack(ContractModel):
    """Validate and serialize the Subpack contract."""

    model_config = ConfigDict(extra="forbid")
    folder_name: str = Field(..., title="Folder Name")
    memory_tier: int | None = Field(None, title="Memory Tier")
    name: str | None = Field(None, title="Name")


class SuccessResponse(ContractModel):
    """Validate and serialize the SuccessResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class TargetExecutionEntry(ContractModel):
    """Per-target execution state inside an :class:`ExecutionGroupDetail`."""

    model_config = ConfigDict(extra="forbid")
    attempts: int | None = Field(0, title="Attempts")
    config_revision: str | None = Field(None, title="Config Revision")
    correlation_id: str | None = Field(None, title="Correlation Id")
    error: str | None = Field(None, title="Error")
    execution_id: str = Field(..., title="Execution Id")
    finished_at: str | None = Field(None, title="Finished At")
    group_id: str = Field(..., title="Group Id")
    idempotency_key: str = Field(..., title="Idempotency Key")
    next_retry_at: str | None = Field(None, title="Next Retry At")
    not_before: str | None = Field(None, title="Not Before")
    options_snapshot: dict[str, JsonValue] | None = Field(
        None, title="Options Snapshot"
    )
    retry_count: int | None = Field(0, title="Retry Count")
    schedule_id: str = Field(..., title="Schedule Id")
    sequence_index: int | None = Field(0, title="Sequence Index")
    started_at: str | None = Field(None, title="Started At")
    status: str = Field(..., title="Status")
    target_key: str = Field(..., title="Target Key")
    target_payload: dict[str, JsonValue] | None = Field(None, title="Target Payload")
    task_name: str | None = Field(None, title="Task Name")


class TargetOption(ContractModel):
    """Selectable resource item returned by a target adapter enumerator."""

    model_config = ConfigDict(extra="forbid")
    description: str | None = Field(None, title="Description")
    id: str = Field(..., max_length=200, min_length=1, title="Id")
    label: str = Field(..., max_length=200, min_length=1, title="Label")
    metadata: dict[str, JsonValue] | None = Field(None, title="Metadata")


class TaskAcceptedResponse(ContractModel):
    """Validate and serialize the TaskAcceptedResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    status: Literal["accepted"] = Field("accepted", title="Status")
    task_id: str = Field(..., title="Task Id")


ProgressPercent = Annotated[float, Field(ge=0.0, le=100.0, title="Progress Percent")]


class TaskDiagnostic(ContractModel):
    """Validate and serialize the TaskDiagnostic contract."""

    model_config = ConfigDict(extra="forbid")
    cancellation_requested: bool | None = Field(False, title="Cancellation Requested")
    correlation_id: str | None = Field(None, title="Correlation Id")
    elapsed_seconds: float | None = Field(None, title="Elapsed Seconds")
    error_code: str | None = Field(None, title="Error Code")
    id: str = Field(..., title="Id")
    name: str | None = Field("background_task", title="Name")
    owner: str | None = Field(None, title="Owner")
    progress_percent: ProgressPercent | None = Field(None, title="Progress Percent")
    status: str = Field(..., title="Status")


class TasksDiagnostics(ContractModel):
    """Validate and serialize the TasksDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    accepting: bool = Field(..., title="Accepting")
    active: int = Field(..., title="Active")
    capacity: int | None = Field(100, title="Capacity")
    concurrency_limit: int | None = Field(None, title="Concurrency Limit")
    counts_by_status: dict[str, int] = Field(..., title="Counts By Status")
    kind: Literal["tasks"] = Field("tasks", title="Kind")
    oldest_active_seconds: float | None = Field(None, title="Oldest Active Seconds")
    tasks: list[TaskDiagnostic] | None = Field(None, title="Tasks")


class ThemeListResponse(ContractModel):
    """Response model for theme lists."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    status: Literal["success", "skipped", "partial"] = Field(..., title="Status")
    themes: list[str] | None = Field(None, title="Themes")


class ThemeUpdatePayload(ContractModel):
    """Request payload for updating the user's theme.

    :ivar theme: The new theme name."""

    model_config = ConfigDict(extra="forbid")
    theme: str = Field(..., title="Theme")


class ThemeUploadResponse(ContractModel):
    """Response model for uploading a custom CSS theme."""

    model_config = ConfigDict(extra="forbid")
    filename: str = Field(..., title="Filename")
    message: str | None = Field(None, title="Message")
    size_bytes: int = Field(..., title="Size Bytes")
    status: Literal["success", "skipped", "partial"] = Field(..., title="Status")
    theme_name: str = Field(..., title="Theme Name")
    url: str = Field(..., title="Url")


class TokenResponse(ContractModel):
    """Response model for successful authentication, providing an access token."""

    model_config = ConfigDict(extra="forbid")
    access_token: str = Field(
        ...,
        description="Bearer JWT; empty in explicitly negotiated cookie mode, where the credential is HttpOnly",
        title="Access Token",
    )
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")
    token_type: Literal["bearer"] = Field("bearer", title="Token Type")
    trusted_device_expires_at: int | None = Field(
        None, title="Trusted Device Expires At"
    )
    trusted_device_token: str | None = Field(
        None,
        description="One-time remembered-device credential; omitted in cookie mode. Store only when explicitly requested.",
        title="Trusted Device Token",
    )


Host = Annotated[str, Field(min_length=1, pattern=".*\\S.*", title="Host")]
Port = Annotated[int, Field(ge=1, le=65535, title="Port")]
TargetServer = Annotated[
    str,
    Field(
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Target Server",
    ),
]


class TransferPlayersPayload(ContractModel):
    """Request payload for transferring online players to another server or host."""

    model_config = ConfigDict(extra="forbid")
    host: Host | None = Field(None, title="Host")
    players: list[Player] = Field(
        ...,
        description="List of online player gamertags to transfer.",
        min_length=1,
        title="Players",
    )
    port: Port | None = Field(None, title="Port")
    target_server: TargetServer | None = Field(None, title="Target Server")


class TransportDiagnostics(ContractModel):
    """Validate and serialize the TransportDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    accepting: bool | None = Field(True, title="Accepting")
    active_sends: int | None = Field(0, title="Active Sends")
    connected_clients: int = Field(..., title="Connected Clients")
    delivery_mode: Literal["direct"] = Field("direct", title="Delivery Mode")
    disconnects_by_reason: dict[str, int] | None = Field(
        None, title="Disconnects By Reason"
    )
    dropped_messages: int | None = Field(0, title="Dropped Messages")
    failed_sends: int | None = Field(0, title="Failed Sends")
    high_water_mark: int | None = Field(0, title="High Water Mark")
    kind: Literal["transport"] = Field("transport", title="Kind")
    last_send_at: float | None = Field(None, title="Last Send At")
    last_send_duration_ms: float | None = Field(None, title="Last Send Duration Ms")
    max_pending_per_client: int | None = Field(0, title="Max Pending Per Client")
    pending_sends: int | None = Field(0, title="Pending Sends")
    queue_limit_per_client: int | None = Field(64, title="Queue Limit Per Client")
    send_timeouts: int | None = Field(0, title="Send Timeouts")
    subscriptions: int = Field(..., title="Subscriptions")
    successful_sends: int | None = Field(0, title="Successful Sends")
    topics: int = Field(..., title="Topics")


class TriggerEventPayload(ContractModel):
    """Request model for triggering a custom plugin event."""

    model_config = ConfigDict(extra="forbid")
    event_name: str = Field(
        ...,
        description="The namespaced name of the event to trigger (e.g., 'myplugin:myevent').",
        min_length=1,
        pattern=".*\\S.*",
        title="Event Name",
    )
    payload: dict[str, JsonValue] | None = Field(
        None, description="Optional dictionary payload for the event.", title="Payload"
    )


class TrustedDeviceInfo(ContractModel):
    """Validate and serialize the TrustedDeviceInfo contract."""

    model_config = ConfigDict(extra="forbid")
    created_at: int = Field(..., title="Created At")
    current: bool = Field(..., title="Current")
    expires_at: int = Field(..., title="Expires At")
    id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Id")
    ip_address: str = Field(..., title="Ip Address")
    last_used_at: int = Field(..., title="Last Used At")
    name: str = Field(..., title="Name")
    status: Literal["active", "revoked", "expired", "invalidated"] = Field(
        ..., title="Status"
    )
    user_agent: str = Field(..., title="User Agent")


LogBackupCount = Annotated[int, Field(ge=0, le=50, title="Log Backup Count")]
LogKeep = Annotated[int, Field(ge=1, le=100, title="Log Keep")]
LogMaxBytes = Annotated[int, Field(ge=65536, le=104857600, title="Log Max Bytes")]


class UpdateLoggingConfigRequest(ContractModel):
    """Partial update payload for DB-free bootstrap logging settings."""

    model_config = ConfigDict(extra="forbid")
    console_logging_level: (
        Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "NOTSET"] | None
    ) = Field(None, title="Console Logging Level")
    log_backup_count: LogBackupCount | None = Field(None, title="Log Backup Count")
    log_keep: LogKeep | None = Field(None, title="Log Keep")
    log_max_bytes: LogMaxBytes | None = Field(None, title="Log Max Bytes")
    logging_level: (
        Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "NOTSET"] | None
    ) = Field(None, title="Logging Level")


class UpdatePlayerAccessPayload(ContractModel):
    """Request payload for updating one player's access across multiple servers."""

    model_config = ConfigDict(extra="forbid")
    servers: list[PlayerServerAccessUpdate] = Field(..., min_length=1, title="Servers")


class UpdatePlayerAccessResponse(ContractModel):
    """Response model for updating one player's cross-server access matrix."""

    model_config = ConfigDict(extra="forbid")
    errors: dict[str, str] | None = Field(None, title="Errors")
    message: str | None = Field(None, title="Message")
    player_id: int = Field(..., title="Player Id")
    servers: list[PlayerServerAccessInfo] | None = Field(None, title="Servers")
    status: Literal["success"] = Field("success", title="Status")
    updated_servers: list[str] | None = Field(None, title="Updated Servers")


Name3 = Annotated[str, Field(max_length=80, min_length=1, title="Name")]


class UpdatePlayerGroupPayload(ContractModel):
    """Request payload for updating a managed player group."""

    model_config = ConfigDict(extra="forbid")
    color: Color | None = Field(None, title="Color")
    description: Description | None = Field(None, title="Description")
    is_public: bool | None = Field(None, title="Is Public")
    name: Name3 | None = Field(None, title="Name")


class UpdatePlayerGroupResponse(ContractModel):
    """Validate and serialize the UpdatePlayerGroupResponse contract."""

    model_config = ConfigDict(extra="forbid")
    group: PlayerGroupInfo
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


ResolutionNote = Annotated[str, Field(max_length=500, title="Resolution Note")]


class UpdatePlayerModerationPayload(ContractModel):
    """Request payload for updating a moderation event's resolution status."""

    model_config = ConfigDict(extra="forbid")
    resolution_note: ResolutionNote | None = Field(None, title="Resolution Note")
    status: Literal["active", "disputed", "voided"] = Field(..., title="Status")


class UpdatePlayerModerationResponse(ContractModel):
    """Response model for updating a moderation event's resolution status."""

    model_config = ConfigDict(extra="forbid")
    event: PlayerModerationEventInfo
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class UpdatePlayerPayload(ContractModel):
    """Request model for updating an existing player's gamertag, XUID, alias, or notes."""

    model_config = ConfigDict(extra="forbid")
    alias: Alias | None = Field(None, title="Alias")
    name: str = Field(..., min_length=1, pattern=".*\\S.*", title="Name")
    notes: Notes | None = Field(None, title="Notes")
    xuid: Xuid | None = Field(None, title="Xuid")


class UpdatePluginCredentialsResponse(ContractModel):
    """Write-only response model returned after updating plugin credentials."""

    model_config = ConfigDict(extra="forbid")
    configured: bool = Field(..., title="Configured")
    fields: dict[str, PluginCredentialFieldStatus] | None = Field(None, title="Fields")
    message: str = Field(..., title="Message")
    readiness: Literal[
        "unconfigured", "incomplete", "invalid", "configured", "corrupt"
    ] = Field(..., title="Readiness")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )
    updated_at: datetime | None = Field(None, title="Updated At")


class UpdateUserRolePayload(ContractModel):
    """Request payload for updating a user's role.

    :ivar role: The new role."""

    model_config = ConfigDict(extra="forbid")
    role: Literal["admin", "moderator", "user"] = Field(..., title="Role")


class UserLoginPayload(ContractModel):
    """Request model for user login credentials."""

    model_config = ConfigDict(extra="forbid")
    password: SecretStr = Field(..., max_length=1024, min_length=8, title="Password")
    remember_me: bool | None = Field(False, title="Remember Me")
    username: str = Field(..., max_length=80, min_length=1, title="Username")


class UserResponse(ContractModel):
    """Pydantic model representing a user."""

    model_config = ConfigDict(extra="forbid")
    id: int = Field(..., title="Id")
    identity_type: str | None = Field(None, title="Identity Type")
    is_active: bool = Field(..., title="Is Active")
    permission_mode: Literal["role", "custom"] | None = Field(
        "role", title="Permission Mode"
    )
    role: Literal["admin", "moderator", "user"] = Field(..., title="Role")
    theme: str | None = Field("default", title="Theme")
    username: str = Field(..., title="Username")


class VerifiedSecurity(ContractModel):
    """Validate and serialize the VerifiedSecurity contract."""

    model_config = ConfigDict(extra="forbid")
    trusted_device_expires_at: int | None = Field(
        None, title="Trusted Device Expires At"
    )
    trusted_device_token: str | None = Field(None, title="Trusted Device Token")
    verified_until: int = Field(..., title="Verified Until")


class VerifyPasskeyAssertion(ContractModel):
    """Validate and serialize the VerifyPasskeyAssertion contract."""

    model_config = ConfigDict(extra="forbid")
    challenge_id: str = Field(..., pattern="^[a-f0-9]{32}$", title="Challenge Id")
    credential: dict[str, Any] = Field(..., title="Credential")


class VerifySecurity(ContractModel):
    """Validate and serialize the VerifySecurity contract."""

    model_config = ConfigDict(extra="forbid")
    otp: str | None = Field("", max_length=128, title="Otp")
    password: SecretStr = Field(..., max_length=1024, min_length=1, title="Password")
    remember_device: bool | None = Field(False, title="Remember Device")
    trusted_device_token: SecretStr | None = Field(None, title="Trusted Device Token")


class WorldStorageInfo(ContractModel):
    """Disk usage breakdown for a single world folder inside a server."""

    model_config = ConfigDict(extra="forbid")
    behavior_packs_bytes: int = Field(..., ge=0, title="Behavior Packs Bytes")
    db_size_bytes: int = Field(..., ge=0, title="Db Size Bytes")
    is_active: bool | None = Field(False, title="Is Active")
    name: str = Field(..., title="Name")
    resource_packs_bytes: int = Field(..., ge=0, title="Resource Packs Bytes")
    size_bytes: int = Field(..., ge=0, title="Size Bytes")


class APIErrorResponse(ContractModel):
    """Safe serialized failure; Python callers receive exceptions."""

    model_config = ConfigDict(extra="forbid")
    code: Literal[
        "validation_error",
        "not_found",
        "conflict",
        "forbidden",
        "unauthorized",
        "http_error",
        "operation_canceled",
        "invalid_server_name",
        "server_start_failed",
        "server_stop_failed",
        "server_error",
        "application_error",
        "internal_error",
        "unavailable",
        "operation_incomplete",
        "file_error",
        "storage_error",
        "configuration_error",
        "network_error",
        "system_error",
    ] = Field(..., title="Code")
    details: dict[str, JsonValue] | None = Field(None, title="Details")
    message: str = Field(..., title="Message")


class AccountServerAccessInfo(ContractModel):
    """Validate and serialize the AccountServerAccessInfo contract."""

    model_config = ConfigDict(extra="forbid")
    grants: list[ServerGrant] = Field(..., title="Grants")
    mode: Literal["all", "assigned"] = Field(..., title="Mode")
    policy_revision: str = Field(..., title="Policy Revision")
    user_id: int = Field(..., title="User Id")


class AddPlayerWarningResponse(ContractModel):
    """Response model for issuing an administrative warning."""

    model_config = ConfigDict(extra="forbid")
    event: PlayerModerationEventInfo
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class AddPlayersPayload(ContractModel):
    """Request model for manually adding or updating players in the database."""

    model_config = ConfigDict(extra="forbid")
    players: list[PlayerPayload] = Field(
        ...,
        description="List of players to add or update in the global player database.",
        min_length=1,
        title="Players",
    )


class AllowlistAddPayload(ContractModel):
    """Request model for adding players to the allowlist."""

    model_config = ConfigDict(extra="forbid")
    players: list[AllowlistPlayerPayload] = Field(
        ...,
        description="List of players to add to the allowlist.",
        min_length=1,
        title="Players",
    )


class ApplyPlayerGroupResponse(ContractModel):
    """Aggregate response for bulk-applying a player group across servers."""

    model_config = ConfigDict(extra="forbid")
    action: Literal[
        "allowlist_add",
        "allowlist_remove",
        "permissions_set",
        "permissions_remove",
        "ban_add",
        "ban_remove",
    ] = Field(..., title="Action")
    group_id: int = Field(..., title="Group Id")
    message: str | None = Field(None, title="Message")
    results: list[PlayerGroupApplyServerResult] | None = Field(None, title="Results")
    status: Literal["success"] = Field("success", title="Status")


class AuditLogResponse(ContractModel):
    """Validate and serialize the AuditLogResponse contract."""

    model_config = ConfigDict(extra="forbid")
    action: str = Field(..., title="Action")
    details: dict[str, JsonValue] | None = Field(None, title="Details")
    id: int = Field(..., title="Id")
    timestamp: datetime = Field(..., title="Timestamp")
    user_id: int = Field(..., title="User Id")


class BackupHealth(ContractModel):
    """Validate and serialize the BackupHealth contract."""

    model_config = ConfigDict(extra="forbid")
    alerts: list[dict[str, JsonValue]] | None = Field(None, title="Alerts")
    count: int = Field(..., title="Count")
    destination_failures: int | None = Field(0, title="Destination Failures")
    destinations: dict[str, JsonValue] | None = Field(None, title="Destinations")
    drill: dict[str, JsonValue] | None = Field(None, title="Drill")
    failed_count: int | None = Field(0, title="Failed Count")
    last_error: str | None = Field(None, title="Last Error")
    last_failure_at: str | None = Field(None, title="Last Failure At")
    last_success_at: str | None = Field(None, title="Last Success At")
    last_verified_at: str | None = Field(None, title="Last Verified At")
    missing_key_ids: list[str] | None = Field(None, title="Missing Key Ids")
    older_key_ids: list[str] | None = Field(None, title="Older Key Ids")
    readiness: Literal["ready", "attention", "unavailable"] | None = Field(
        "unavailable", title="Readiness"
    )
    readiness_reasons: list[str] | None = Field(None, title="Readiness Reasons")
    recovery_backup_id: str | None = Field(None, title="Recovery Backup Id")
    schedule: dict[str, JsonValue] | None = Field(None, title="Schedule")
    total_bytes: int = Field(..., title="Total Bytes")
    unverified_count: int | None = Field(0, title="Unverified Count")
    verification_interval_hours: int = Field(..., title="Verification Interval Hours")


class BackupHealthResponse(ContractModel):
    """Validate and serialize the BackupHealthResponse contract."""

    model_config = ConfigDict(extra="forbid")
    health: BackupHealth
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class BackupSummary(ContractModel):
    """Validate and serialize the BackupSummary contract."""

    model_config = ConfigDict(extra="forbid")
    backup_id: str = Field(..., title="Backup Id")
    copies: dict[str, BackupCopy] | None = Field(None, title="Copies")
    created_at: str | None = Field(None, title="Created At")
    drill: dict[str, JsonValue] | None = Field(None, title="Drill")
    encrypted: bool = Field(..., title="Encrypted")
    error: str | None = Field(None, title="Error")
    filename: str = Field(..., title="Filename")
    key_id: str | None = Field(None, title="Key Id")
    label: str | None = Field("", title="Label")
    manifest: BackupManifest | None = None
    notes: str | None = Field("", title="Notes")
    origin: Literal["captured", "imported"] | None = Field("captured", title="Origin")
    pinned: bool | None = Field(False, title="Pinned")
    protected_until: str | None = Field(None, title="Protected Until")
    purpose: str | None = Field(None, title="Purpose")
    size: int = Field(..., title="Size")
    stage_durations_ms: dict[str, float] | None = Field(
        None, title="Stage Durations Ms"
    )
    verification: BackupVerification | None = None


class BanAddRequest(ContractModel):
    """Request model for adding or updating server or global bans."""

    model_config = ConfigDict(extra="forbid")
    players: list[BanPlayerPayload] = Field(
        ..., description="List of players to ban.", min_length=1, title="Players"
    )


class CompareDiagnosticSnapshotsResponse(ContractModel):
    """Validate and serialize the CompareDiagnosticSnapshotsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    after_snapshot_id: str = Field(..., title="After Snapshot Id")
    before_snapshot_id: str = Field(..., title="Before Snapshot Id")
    changes: list[DiagnosticChange] | None = Field(
        None, max_length=200, title="Changes"
    )
    elapsed_seconds: float | None = Field(..., title="Elapsed Seconds")
    same_instance: bool = Field(..., title="Same Instance")
    truncated: bool | None = Field(False, title="Truncated")


class CreatePlayerGroupResponse(ContractModel):
    """Validate and serialize the CreatePlayerGroupResponse contract."""

    model_config = ConfigDict(extra="forbid")
    group: PlayerGroupInfo
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class CreatedIntegrationToken(ContractModel):
    """Validate and serialize the CreatedIntegrationToken contract."""

    model_config = ConfigDict(extra="forbid")
    credential: IntegrationTokenInfo
    token: str = Field(..., title="Token")


class DatabaseStorageInfo(ContractModel):
    """Database storage footprint and table row counts."""

    model_config = ConfigDict(extra="forbid")
    db_bytes: int | None = Field(0, ge=0, title="Db Bytes")
    dialect: str | None = Field("sqlite", title="Dialect")
    is_sqlite: bool | None = Field(True, title="Is Sqlite")
    shm_bytes: int | None = Field(0, ge=0, title="Shm Bytes")
    tables: list[DatabaseTableStats] | None = Field(None, title="Tables")
    total_bytes: int | None = Field(0, ge=0, title="Total Bytes")
    wal_bytes: int | None = Field(0, ge=0, title="Wal Bytes")


class DeletePlayerCustomValueResponse(ContractModel):
    """Response model for deleting a player custom key."""

    model_config = ConfigDict(extra="forbid")
    custom: dict[str, JsonValue] | None = Field(None, title="Custom")
    deleted: bool = Field(..., title="Deleted")
    key: str = Field(..., title="Key")
    message: str | None = Field(None, title="Message")
    player_id: int = Field(..., title="Player Id")
    status: Literal["success"] = Field("success", title="Status")


class DeletePluginCredentialsResponse(ContractModel):
    """Response model returned after deleting plugin credentials."""

    model_config = ConfigDict(extra="forbid")
    configured: bool = Field(..., title="Configured")
    deleted: bool | None = Field(False, title="Deleted")
    fields: dict[str, PluginCredentialFieldStatus] | None = Field(None, title="Fields")
    message: str = Field(..., title="Message")
    readiness: Literal[
        "unconfigured", "incomplete", "invalid", "configured", "corrupt"
    ] = Field(..., title="Readiness")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )
    updated_at: datetime | None = Field(None, title="Updated At")


class DeleteServerIdentityCredentialResponse(ContractModel):
    """Response model returned after deleting a server's saved identity key."""

    model_config = ConfigDict(extra="forbid")
    deleted: bool | None = Field(False, title="Deleted")
    identity: ServerIdentityCredentialStatus
    message: str = Field(..., title="Message")
    restart_required: bool | None = Field(False, title="Restart Required")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class DiagnosticFinding(ContractModel):
    """Validate and serialize the DiagnosticFinding contract."""

    model_config = ConfigDict(extra="forbid")
    issue: DiagnosticIssue
    owner: str = Field(..., title="Owner")
    subsystem: str = Field(..., title="Subsystem")


class DiagnosticHistory(ContractModel):
    """Validate and serialize the DiagnosticHistory contract."""

    model_config = ConfigDict(extra="forbid")
    available: bool = Field(..., title="Available")
    next_cursor: str | None = Field(None, title="Next Cursor")
    records: list[DiagnosticRecord] = Field(..., title="Records")
    truncated: bool = Field(..., title="Truncated")


class DiagnosticSummary(ContractModel):
    """Validate and serialize the DiagnosticSummary contract."""

    model_config = ConfigDict(extra="forbid")
    counts_by_status: dict[str, int] = Field(..., title="Counts By Status")
    findings: list[DiagnosticFinding] | None = Field(
        None, max_length=100, title="Findings"
    )
    ready: bool | None = Field(..., title="Ready")
    status: Literal["ok", "degraded", "unavailable", "unknown"] = Field(
        ..., title="Status"
    )
    truncated: bool | None = Field(False, title="Truncated")


class ErrorEnvelope(ContractModel):
    """Validate and serialize the ErrorEnvelope contract."""

    model_config = ConfigDict(extra="forbid")
    error: APIErrorResponse


class EventDefinition(ContractModel):
    """Validate and serialize the EventDefinition contract."""

    model_config = ConfigDict(extra="forbid")
    description: str | None = Field("", title="Description")
    identity_keys: list[str] | None = Field([], title="Identity Keys")
    name: str = Field(
        ...,
        max_length=160,
        min_length=1,
        pattern="^[a-zA-Z0-9_][a-zA-Z0-9_.:-]*$",
        title="Name",
    )
    owner: str | None = Field("application", title="Owner")
    payload_schema: dict[str, JsonValue] | None = Field(None, title="Payload Schema")
    phase: Literal["before", "after", "custom", "lifecycle"] | None = Field(
        "custom", title="Phase"
    )
    public: bool | None = Field(True, title="Public")


class EventDispatchSummary(ContractModel):
    """Validate and serialize the EventDispatchSummary contract."""

    model_config = ConfigDict(extra="forbid")
    event_id: str = Field(..., title="Event Id")
    failures: list[ListenerFailure] = Field(..., title="Failures")
    listeners_called: int = Field(..., title="Listeners Called")


class EventRecord(ContractModel):
    """Validate and serialize the EventRecord contract."""

    model_config = ConfigDict(extra="forbid")
    cancellation_reason: str | None = Field(None, title="Cancellation Reason")
    correlation_id: str = Field(..., title="Correlation Id")
    deliveries: list[EventDelivery] | None = Field(None, title="Deliveries")
    duration_ms: float | None = Field(0, title="Duration Ms")
    event_id: str = Field(..., title="Event Id")
    failures: list[ListenerFailure] | None = Field(None, title="Failures")
    listeners: list[ListenerRecord] | None = Field(None, title="Listeners")
    listeners_called: int | None = Field(0, title="Listeners Called")
    name: str = Field(..., title="Name")
    operation_id: str | None = Field(None, title="Operation Id")
    operation_name: str | None = Field(None, title="Operation Name")
    parent_event_id: str | None = Field(None, title="Parent Event Id")
    phase: Literal["before", "after", "custom", "lifecycle"] | None = Field(
        "custom", title="Phase"
    )
    rejection_reason: (
        Literal["recursion", "depth_limit", "capacity", "shutdown"] | None
    ) = Field(None, title="Rejection Reason")
    sequence_id: str | None = Field(None, title="Sequence Id")
    server_name: str | None = Field(None, title="Server Name")
    source: str = Field(..., title="Source")
    status: Literal[
        "dispatching", "completed", "partial", "cancelled", "suppressed"
    ] = Field(..., title="Status")
    timestamp: float = Field(..., title="Timestamp")


class ExecutionGroupDetail(ContractModel):
    """Detailed execution group including all child per-target executions."""

    model_config = ConfigDict(extra="forbid")
    completed_targets: int | None = Field(0, title="Completed Targets")
    config_revision: str | None = Field(None, title="Config Revision")
    continue_on_failure: bool | None = Field(True, title="Continue On Failure")
    correlation_id: str | None = Field(None, title="Correlation Id")
    created_at: str = Field(..., title="Created At")
    delay_seconds: int | None = Field(0, title="Delay Seconds")
    error: str | None = Field(None, title="Error")
    execution_mode: str | None = Field("parallel", title="Execution Mode")
    failed_targets: int | None = Field(0, title="Failed Targets")
    finished_at: str | None = Field(None, title="Finished At")
    group_id: str = Field(..., title="Group Id")
    max_concurrency: int | None = Field(None, title="Max Concurrency")
    options_snapshot: dict[str, JsonValue] | None = Field(
        None, title="Options Snapshot"
    )
    schedule_id: str = Field(..., title="Schedule Id")
    skipped_targets: int | None = Field(0, title="Skipped Targets")
    slot: str = Field(..., title="Slot")
    started_at: str | None = Field(None, title="Started At")
    status: str = Field(..., title="Status")
    targets: list[TargetExecutionEntry] | None = Field(None, title="Targets")
    task_name: str | None = Field(None, title="Task Name")
    total_targets: int | None = Field(0, title="Total Targets")
    trigger_type: str | None = Field("scheduled", title="Trigger Type")


class ExecutionGroupSummary(ContractModel):
    """Aggregate summary of a single multi-target schedule occurrence."""

    model_config = ConfigDict(extra="forbid")
    completed_targets: int | None = Field(0, title="Completed Targets")
    config_revision: str | None = Field(None, title="Config Revision")
    continue_on_failure: bool | None = Field(True, title="Continue On Failure")
    correlation_id: str | None = Field(None, title="Correlation Id")
    created_at: str = Field(..., title="Created At")
    delay_seconds: int | None = Field(0, title="Delay Seconds")
    error: str | None = Field(None, title="Error")
    execution_mode: str | None = Field("parallel", title="Execution Mode")
    failed_targets: int | None = Field(0, title="Failed Targets")
    finished_at: str | None = Field(None, title="Finished At")
    group_id: str = Field(..., title="Group Id")
    max_concurrency: int | None = Field(None, title="Max Concurrency")
    options_snapshot: dict[str, JsonValue] | None = Field(
        None, title="Options Snapshot"
    )
    schedule_id: str = Field(..., title="Schedule Id")
    skipped_targets: int | None = Field(0, title="Skipped Targets")
    slot: str = Field(..., title="Slot")
    started_at: str | None = Field(None, title="Started At")
    status: str = Field(..., title="Status")
    task_name: str | None = Field(None, title="Task Name")
    total_targets: int | None = Field(0, title="Total Targets")
    trigger_type: str | None = Field("scheduled", title="Trigger Type")


class FailureInfo(ContractModel):
    """Validate and serialize the FailureInfo contract."""

    model_config = ConfigDict(extra="forbid")
    code: Literal[
        "validation_error",
        "not_found",
        "conflict",
        "forbidden",
        "unauthorized",
        "http_error",
        "operation_canceled",
        "invalid_server_name",
        "server_start_failed",
        "server_stop_failed",
        "server_error",
        "application_error",
        "internal_error",
        "unavailable",
        "operation_incomplete",
        "file_error",
        "storage_error",
        "configuration_error",
        "network_error",
        "system_error",
    ] = Field(..., title="Code")
    details: dict[str, JsonValue] | None = Field(None, title="Details")
    message: str = Field(..., title="Message")


class GeneratePluginCredentialsResponse(ContractModel):
    """Response model returned after generating declarative plugin credentials.

    ``revealed`` only contains plaintext values for fields explicitly marked
    ``reveal_once=True`` and is returned once at generation time."""

    model_config = ConfigDict(extra="forbid")
    configured: bool = Field(..., title="Configured")
    fields: dict[str, PluginCredentialFieldStatus] | None = Field(None, title="Fields")
    generated_fields: list[str] | None = Field(None, title="Generated Fields")
    message: str = Field(..., title="Message")
    readiness: Literal[
        "unconfigured", "incomplete", "invalid", "configured", "corrupt"
    ] = Field(..., title="Readiness")
    revealed: dict[str, str] | None = Field(None, title="Revealed")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )
    updated_at: datetime | None = Field(None, title="Updated At")


class GenerateServerIdentityCredentialResponse(ContractModel):
    """Response model returned after generating or rotating a server identity key."""

    model_config = ConfigDict(extra="forbid")
    identity: ServerIdentityCredentialStatus
    message: str = Field(..., title="Message")
    restart_required: bool | None = Field(False, title="Restart Required")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class GetAllGlobalSettingsResponse(ContractModel):
    """Validate and serialize the GetAllGlobalSettingsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    settings: dict[str, JsonValue] = Field(..., title="Settings")
    status: Literal["success"] = Field("success", title="Status")


class GetAllServerSettingsResponse(ContractModel):
    """Validate and serialize the GetAllServerSettingsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    settings: dict[str, JsonValue] = Field(..., title="Settings")
    status: Literal["success"] = Field("success", title="Status")


class GetApplicationHealthResponse(ContractModel):
    """Validate and serialize the GetApplicationHealthResponse contract."""

    model_config = ConfigDict(extra="forbid")
    checked_at: float = Field(..., gt=0.0, title="Checked At")
    checks: dict[str, HealthCheck] = Field(..., title="Checks")
    health: Literal["healthy", "degraded", "unhealthy"] = Field(..., title="Health")
    instance_id: str | None = Field(None, title="Instance Id")
    lifecycle: Literal["starting", "ready", "stopping", "stopped", "failed"] = Field(
        ...,
        description="Lifecycle phase for an application or managed subsystem.",
        title="LifecyclePhase",
    )
    message: str | None = Field(None, title="Message")
    pid: int = Field(..., gt=0, title="Pid")
    ready: bool = Field(..., title="Ready")
    status: Literal["success"] = Field("success", title="Status")
    version: str = Field(..., title="Version")


class GetApplicationStorageResponse(ContractModel):
    """Response containing BSM storage totals, per-server/plugin/DB breakdowns, and host disk space."""

    model_config = ConfigDict(extra="forbid")
    app_logs_bytes: int | None = Field(0, ge=0, title="App Logs Bytes")
    backups_total_bytes: int = Field(..., ge=0, title="Backups Total Bytes")
    bsm_total_bytes: int = Field(..., ge=0, title="Bsm Total Bytes")
    cached: bool | None = Field(False, title="Cached")
    computed_at: datetime = Field(..., title="Computed At")
    content_addons_bytes: int = Field(..., ge=0, title="Content Addons Bytes")
    content_worlds_bytes: int = Field(..., ge=0, title="Content Worlds Bytes")
    database: DatabaseStorageInfo | None = None
    disks: list[DiskUsageInfo] | None = Field(None, title="Disks")
    downloads_bytes: int = Field(..., ge=0, title="Downloads Bytes")
    downloads_cache_bytes: int | None = Field(0, ge=0, title="Downloads Cache Bytes")
    downloads_custom_bytes: int = Field(..., ge=0, title="Downloads Custom Bytes")
    downloads_files_count: int | None = Field(0, ge=0, title="Downloads Files Count")
    message: str | None = Field(None, title="Message")
    plugin_data_bytes: int | None = Field(0, ge=0, title="Plugin Data Bytes")
    plugins: list[PluginStorageInfo] | None = Field(None, title="Plugins")
    plugins_bytes: int | None = Field(0, ge=0, title="Plugins Bytes")
    servers: list[ServerStorageSummary] | None = Field(None, title="Servers")
    servers_total_bytes: int = Field(..., ge=0, title="Servers Total Bytes")
    status: Literal["success"] = Field("success", title="Status")
    themes_bytes: int | None = Field(0, ge=0, title="Themes Bytes")


class GetBedrockProcessInfoResponse(ContractModel):
    """Validate and serialize the GetBedrockProcessInfoResponse contract."""

    model_config = ConfigDict(extra="forbid")
    epoch: str | None = Field(None, title="Epoch")
    message: str | None = Field(None, title="Message")
    process_info: ProcessInfo | None
    revision: Revision | None = Field(None, title="Revision")
    status: Literal["success"] = Field("success", title="Status")


class GetPermissionsResponse(ContractModel):
    """Validate and serialize the GetPermissionsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    permissions: list[PlayerPermission] = Field(..., title="Permissions")
    status: Literal["success"] = Field("success", title="Status")


class GetPlayerAccessResponse(ContractModel):
    """Cross-server access matrix for a single player."""

    model_config = ConfigDict(extra="forbid")
    global_ban: BanInfo | None = None
    message: str | None = Field(None, title="Message")
    name: str = Field(..., title="Name")
    player_id: int = Field(..., title="Player Id")
    servers: list[PlayerServerAccessInfo] | None = Field(None, title="Servers")
    status: Literal["success"] = Field("success", title="Status")
    xuid: str | None = Field(None, title="Xuid")


class GetPlayerActivityResponse(ContractModel):
    """Response model for player activity analytics, peak concurrency, and inactive players."""

    model_config = ConfigDict(extra="forbid")
    active_30d: int = Field(..., ge=0, title="Active 30D")
    active_7d: int = Field(..., ge=0, title="Active 7D")
    inactive_days: int = Field(..., ge=1, title="Inactive Days")
    inactive_players: list[InactivePlayerInfo] | None = Field(
        None, title="Inactive Players"
    )
    message: str | None = Field(None, title="Message")
    peak_concurrent_30d: int = Field(..., ge=0, title="Peak Concurrent 30D")
    peak_concurrent_at: str | None = Field(None, title="Peak Concurrent At")
    server_name: str | None = Field(None, title="Server Name")
    status: Literal["success"] = Field("success", title="Status")
    total_known_players: int = Field(..., ge=0, title="Total Known Players")
    total_playtime_seconds: int = Field(..., ge=0, title="Total Playtime Seconds")
    total_sessions: int = Field(..., ge=0, title="Total Sessions")


class GetPlayerCustomValueResponse(ContractModel):
    """Response model for reading a player custom key."""

    model_config = ConfigDict(extra="forbid")
    found: bool = Field(..., title="Found")
    key: str = Field(..., title="Key")
    message: str | None = Field(None, title="Message")
    player_id: int = Field(..., title="Player Id")
    status: Literal["success"] = Field("success", title="Status")
    value: JsonValue | None = None


class GetPlayerHistoryResponse(ContractModel):
    """Response model for a player's session history, playtime totals, and past gamertags."""

    model_config = ConfigDict(extra="forbid")
    filtered_total: int | None = Field(0, ge=0, title="Filtered Total")
    message: str | None = Field(None, title="Message")
    name_history: list[PlayerNameHistoryEntry] | None = Field(
        None, title="Name History"
    )
    per_server: list[PlayerServerPlaytime] | None = Field(None, title="Per Server")
    player_id: int = Field(..., title="Player Id")
    sessions: list[PlayerSessionInfo] | None = Field(None, title="Sessions")
    status: Literal["success"] = Field("success", title="Status")
    total_playtime_seconds: int = Field(..., ge=0, title="Total Playtime Seconds")
    total_sessions: int = Field(..., ge=0, title="Total Sessions")


class GetPlayerLeaderboardResponse(ContractModel):
    """Response model for player playtime/sessions leaderboard."""

    model_config = ConfigDict(extra="forbid")
    entries: list[PlayerLeaderboardEntry] | None = Field(None, title="Entries")
    message: str | None = Field(None, title="Message")
    metric: Literal["playtime", "sessions"] = Field(..., title="Metric")
    server_name: str | None = Field(None, title="Server Name")
    status: Literal["success"] = Field("success", title="Status")
    window_days: int | None = Field(None, title="Window Days")


class GetPlayerModerationResponse(ContractModel):
    """Response model for a player's moderation history."""

    model_config = ConfigDict(extra="forbid")
    events: list[PlayerModerationEventInfo] | None = Field(None, title="Events")
    message: str | None = Field(None, title="Message")
    player_id: int = Field(..., title="Player Id")
    status: Literal["success"] = Field("success", title="Status")
    total: int = Field(..., ge=0, title="Total")


class GetPluginCredentialsResponse(ContractModel):
    """Response model containing a plugin's readiness status and sanitized schema."""

    model_config = ConfigDict(extra="forbid")
    configured: bool = Field(..., title="Configured")
    credentials_schema: dict[str, JsonValue] | None = Field(
        None, title="Credentials Schema"
    )
    fields: dict[str, PluginCredentialFieldStatus] | None = Field(None, title="Fields")
    message: str | None = Field(None, title="Message")
    readiness: Literal[
        "unconfigured", "incomplete", "invalid", "configured", "corrupt"
    ] = Field(..., title="Readiness")
    status: Literal["success"] = Field("success", title="Status")
    updated_at: datetime | None = Field(None, title="Updated At")


class GetPluginSettingsResponse(ContractModel):
    """Validate and serialize the GetPluginSettingsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    settings: dict[str, JsonValue] = Field(..., title="Settings")
    settings_schema: dict[str, JsonValue] | None = Field(None, title="Settings Schema")
    status: Literal["success"] = Field("success", title="Status")


class GetPluginStatusesResponse(ContractModel):
    """Validate and serialize the GetPluginStatusesResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    plugins: dict[str, PluginInfo] = Field(..., title="Plugins")
    status: Literal["success"] = Field("success", title="Status")


class GetServerIdentityCredentialResponse(ContractModel):
    """Response model containing one server's identity key status."""

    model_config = ConfigDict(extra="forbid")
    identity: ServerIdentityCredentialStatus
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class GetServerProcessResponse(ContractModel):
    """Validate and serialize the GetServerProcessResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    process: ServerProcessStatus
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success"] = Field("success", title="Status")


class ImportServerIdentityCredentialResponse(ContractModel):
    """Response model returned after importing a server identity PEM key."""

    model_config = ConfigDict(extra="forbid")
    identity: ServerIdentityCredentialStatus
    message: str = Field(..., title="Message")
    restart_required: bool | None = Field(False, title="Restart Required")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class InstalledAddon(ContractModel):
    """Validate and serialize the InstalledAddon contract."""

    model_config = ConfigDict(extra="forbid")
    active_subpack: str | None = Field(None, title="Active Subpack")
    icon: str | None = Field(None, title="Icon")
    name: str = Field(..., title="Name")
    path: str | None = Field(None, title="Path")
    size_bytes: SizeBytes | None = Field(None, title="Size Bytes")
    status: Literal["ACTIVE", "INACTIVE", "ORPHANED"] = Field(..., title="Status")
    subpacks: list[Subpack] | None = Field(None, title="Subpacks")
    uuid: str = Field(..., title="Uuid")
    version: list[int] = Field(..., title="Version")


class InstalledAddons(ContractModel):
    """Validate and serialize the InstalledAddons contract."""

    model_config = ConfigDict(extra="forbid")
    behavior_packs: list[InstalledAddon] | None = Field(None, title="Behavior Packs")
    resource_packs: list[InstalledAddon] | None = Field(None, title="Resource Packs")


class KickPlayersResponse(ContractModel):
    """Batch response for kicking online players."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class KnownPlayerInfo(ContractModel):
    """Full known or pending player directory record."""

    model_config = ConfigDict(extra="forbid")
    active_warnings: int | None = Field(0, ge=0, title="Active Warnings")
    alias: str | None = Field(None, title="Alias")
    custom: dict[str, JsonValue] | None = Field(None, title="Custom")
    first_seen_at: str | None = Field(None, title="First Seen At")
    groups: list[PlayerGroupBadge] | None = Field(None, title="Groups")
    id: int = Field(..., title="Id")
    is_online: bool | None = Field(False, title="Is Online")
    last_seen_at: str | None = Field(None, title="Last Seen At")
    last_server: str | None = Field(None, title="Last Server")
    linked_username: str | None = Field(None, title="Linked Username")
    name: str = Field(..., title="Name")
    notes: str | None = Field(None, title="Notes")
    online_servers: list[str] | None = Field(None, title="Online Servers")
    user_id: int | None = Field(None, title="User Id")
    xuid: str | None = Field(None, title="Xuid")


class LinkPlayerUserResponse(ContractModel):
    """Response model for linking or unlinking a BSM user account on a player."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    player: KnownPlayerInfo
    status: Literal["success"] = Field("success", title="Status")


class ListExecutionGroupsResponse(ContractModel):
    """Validate and serialize the ListExecutionGroupsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    groups: list[ExecutionGroupSummary] | None = Field(None, title="Groups")
    schedule_id: str = Field(..., title="Schedule Id")


class ListHostCredentialsResponse(ContractModel):
    """Response model containing non-secret host credential status metadata."""

    model_config = ConfigDict(extra="forbid")
    backup: BackupCredentialStatus
    jwt: JwtCredentialStatus
    message: str | None = Field(None, title="Message")
    mfa: MfaCredentialStatus
    status: Literal["success"] = Field("success", title="Status")


class ListInstalledAddonsResponse(ContractModel):
    """Validate and serialize the ListInstalledAddonsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    addons: InstalledAddons
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class ListLogFilesResponse(ContractModel):
    """Inventory of available log files for an application or server scope."""

    active_filename: str | None = Field(None, title="Active Filename")
    files: list[LogFileInfo] = Field(..., title="Files")


class ListPlayerGroupsResponse(ContractModel):
    """Validate and serialize the ListPlayerGroupsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    groups: list[PlayerGroupInfo] | None = Field(None, title="Groups")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class ListPluginCredentialsResponse(ContractModel):
    """Response model listing all plugins declaring ``credentials_model``."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    plugins: list[PluginCredentialsSummaryItem] | None = Field(None, title="Plugins")
    status: Literal["success"] = Field("success", title="Status")


class ListServerIdentityCredentialsResponse(ContractModel):
    """Response model listing non-secret server identity key metadata."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    servers: list[ServerIdentityCredentialStatus] | None = Field(None, title="Servers")
    status: Literal["success"] = Field("success", title="Status")


class ListSnapshotsResponse(ContractModel):
    """Validate and serialize the ListSnapshotsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    backups: list[BackupSummary] = Field(..., title="Backups")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")


class ListTargetOptionsResponse(ContractModel):
    """Validate and serialize the ListTargetOptionsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    description: str | None = Field("", title="Description")
    label: str = Field(..., title="Label")
    options: list[TargetOption] | None = Field(None, title="Options")
    resource_type: str = Field(..., title="Resource Type")


class LogEntriesPageResponse(ContractModel):
    """Filtered, paginated structured application log entries with facet counts."""

    entries: list[LogEntry] = Field(..., title="Entries")
    file_id: str = Field(..., title="File Id")
    filename: str = Field(..., title="Filename")
    has_more: bool = Field(..., title="Has More")
    level_counts: dict[str, int] = Field(..., title="Level Counts")
    limit: int = Field(..., title="Limit")
    loggers: list[str] = Field(..., title="Loggers")
    offset: int = Field(..., title="Offset")
    servers: list[str] = Field(..., title="Servers")
    total_entries: int = Field(..., title="Total Entries")
    total_matched: int = Field(..., title="Total Matched")
    truncated: bool | None = Field(False, title="Truncated")


class MarketplaceCatalogResponse(ContractModel):
    """Aggregated BSM Marketplace catalog across enabled sources."""

    model_config = ConfigDict(extra="forbid")
    bsm_version: str = Field(..., title="Bsm Version")
    message: str | None = Field(None, title="Message")
    plugins: list[MarketplaceItemInfo] | None = Field(None, title="Plugins")
    sources: list[MarketplaceSourceInfo] | None = Field(None, title="Sources")
    status: Literal["success"] = Field("success", title="Status")


class MergePlayerResponse(ContractModel):
    """Response model for merging two duplicate player records."""

    model_config = ConfigDict(extra="forbid")
    merged_from_id: int = Field(..., title="Merged From Id")
    message: str | None = Field(None, title="Message")
    player: KnownPlayerInfo
    status: Literal["success"] = Field("success", title="Status")


class MessagePlayersResponse(ContractModel):
    """Batch response for messaging online players."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class MetricsSample(ContractModel):
    """Validate and serialize the MetricsSample contract."""

    model_config = ConfigDict(extra="forbid")
    app_cpu_percent: AppCpuPercent | None = Field(None, title="App Cpu Percent")
    app_ram_mb: AppRamMb | None = Field(None, title="App Ram Mb")
    asyncio_task_count: int = Field(..., ge=0, title="Asyncio Task Count")
    background_task_count: int = Field(..., ge=0, title="Background Task Count")
    disk_free_bytes: DiskFreeBytes | None = Field(None, title="Disk Free Bytes")
    disk_read_kib_s: DiskReadKibS | None = Field(None, title="Disk Read Kib S")
    disk_total_bytes: DiskTotalBytes | None = Field(None, title="Disk Total Bytes")
    disk_used_percent: DiskUsedPercent | None = Field(None, title="Disk Used Percent")
    disk_write_kib_s: DiskWriteKibS | None = Field(None, title="Disk Write Kib S")
    epoch: str | None = Field(None, title="Epoch")
    loop_lag_ms: float = Field(..., ge=0.0, title="Loop Lag Ms")
    net_rx_kib_s: NetRxKibS | None = Field(None, title="Net Rx Kib S")
    net_tx_kib_s: NetTxKibS | None = Field(None, title="Net Tx Kib S")
    revision: Revision | None = Field(None, title="Revision")
    servers: list[ServerMetrics] | None = Field(None, title="Servers")
    sys_cpu_percent: SysCpuPercent | None = Field(None, title="Sys Cpu Percent")
    sys_ram_mb: SysRamMb | None = Field(None, title="Sys Ram Mb")
    sys_ram_percent: SysRamPercent | None = Field(None, title="Sys Ram Percent")
    sys_ram_total_mb: SysRamTotalMb | None = Field(None, title="Sys Ram Total Mb")
    thread_count: ThreadCount | None = Field(None, title="Thread Count")
    timestamp: float = Field(..., gt=0.0, title="Timestamp")
    uptime_seconds: UptimeSeconds | None = Field(None, title="Uptime Seconds")


class MyPlayerInfo(ContractModel):
    """Player-facing profile summary excluding administrative alias, notes, and plugin custom metadata."""

    model_config = ConfigDict(extra="forbid")
    active_warnings: int | None = Field(0, ge=0, title="Active Warnings")
    first_seen_at: str | None = Field(None, title="First Seen At")
    groups: list[PlayerGroupBadge] | None = Field(None, title="Groups")
    id: int = Field(..., title="Id")
    is_online: bool | None = Field(False, title="Is Online")
    last_seen_at: str | None = Field(None, title="Last Seen At")
    last_server: str | None = Field(None, title="Last Server")
    linked_username: str | None = Field(None, title="Linked Username")
    name: str = Field(..., title="Name")
    online_servers: list[str] | None = Field(None, title="Online Servers")
    user_id: int | None = Field(None, title="User Id")
    xuid: str | None = Field(None, title="Xuid")


class MyPlayerProfile(ContractModel):
    """Self-service player profile view for an authenticated user's linked player."""

    model_config = ConfigDict(extra="forbid")
    global_ban: MyPlayerBanInfo | None = None
    moderation_events: list[MyPlayerModerationEventInfo] | None = Field(
        None, title="Moderation Events"
    )
    name_history: list[PlayerNameHistoryEntry] | None = Field(
        None, title="Name History"
    )
    per_server: list[PlayerServerPlaytime] | None = Field(None, title="Per Server")
    player: MyPlayerInfo
    plugin_sections: list[PlayerProfilePluginSection] | None = Field(
        None, title="Plugin Sections"
    )
    recent_sessions: list[PlayerSessionInfo] | None = Field(
        None, title="Recent Sessions"
    )
    server_access: list[MyPlayerServerAccessInfo] | None = Field(
        None, title="Server Access"
    )
    total_playtime_seconds: int | None = Field(0, ge=0, title="Total Playtime Seconds")
    total_sessions: int | None = Field(0, ge=0, title="Total Sessions")


class OperationActivity(ContractModel):
    """Bounded, metadata-only global activity; recent results are not durable."""

    model_config = ConfigDict(extra="forbid")
    active: list[OperationSnapshot] | None = Field(None, title="Active")
    active_operations: int | None = Field(0, title="Active Operations")
    active_sequences: int | None = Field(0, title="Active Sequences")
    active_truncated: bool | None = Field(False, title="Active Truncated")
    completed: int | None = Field(0, title="Completed")
    history_limit: int | None = Field(0, title="History Limit")
    recent: list[OperationSnapshot] | None = Field(None, title="Recent")
    recent_truncated: bool | None = Field(False, title="Recent Truncated")


class PacketLimitConfig(ContractModel):
    """Structured representation of Bedrock's ``packetlimitconfig.json``."""

    defaultAlgorithm: PacketLimitAlgorithm | None = None
    limitGroups: list[PacketLimitGroup] | None = Field(None, title="Limitgroups")


class PacketLimitConfigPayload(ContractModel):
    """HTTP payload for updating ``packetlimitconfig.json``."""

    model_config = ConfigDict(extra="forbid")
    config: PacketLimitConfig


class PermissionsSetPayload(ContractModel):
    """Request model for setting multiple player permissions."""

    model_config = ConfigDict(extra="forbid")
    players: list[PlayerPermissionPayload] = Field(
        ...,
        description="List of player permission entries.",
        min_length=1,
        title="Players",
    )


class PlayerScanError(ContractModel):
    """Validate and serialize the PlayerScanError contract."""

    model_config = ConfigDict(extra="forbid")
    error: FailureInfo
    server: str = Field(..., title="Server")


class RecoveryReportReview(ContractModel):
    """Validate and serialize the RecoveryReportReview contract."""

    model_config = ConfigDict(extra="forbid")
    archive_reference: str = Field(..., title="Archive Reference")
    change_counts: dict[str, int] = Field(..., title="Change Counts")
    checked_files: int = Field(..., title="Checked Files")
    components: list[
        Literal[
            "server_directory",
            "world",
            "server.properties",
            "allowlist.json",
            "permissions.json",
            "script_config",
            "bsm_settings",
            "behavior_packs",
            "resource_packs",
            "development_behavior_packs",
            "development_resource_packs",
        ]
    ] = Field(..., title="Components")
    dry_run: bool = Field(..., title="Dry Run")
    recorded_at: str = Field(..., title="Recorded At")
    sufficient_space: bool = Field(..., title="Sufficient Space")
    volumes: list[RestoreVolume] = Field(..., title="Volumes")


class RemoveFromAllowlistResponse(ContractModel):
    """Validate and serialize the RemoveFromAllowlistResponse contract."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class RemoveGlobalBanResponse(ContractModel):
    """Batch response for removing global bans."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class RemovePermissionsResponse(ContractModel):
    """Validate and serialize the RemovePermissionsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class RemovePlayersResponse(ContractModel):
    """Batch response for removing global players."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class RemoveServerBanResponse(ContractModel):
    """Validate and serialize the RemoveServerBanResponse contract."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class ResourceFailure(ContractModel):
    """Validate and serialize the ResourceFailure contract."""

    model_config = ConfigDict(extra="forbid")
    error: FailureInfo
    resource: str = Field(..., title="Resource")


class RestoreRecoveryResponse(ContractModel):
    """Validate and serialize the RestoreRecoveryResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    recovery: RestoreRecoveryState
    status: Literal["success"] = Field("success", title="Status")


class SaveServerIdentityCredentialResponse(ContractModel):
    """Response model returned after saving a running server's identity key."""

    model_config = ConfigDict(extra="forbid")
    identity: ServerIdentityCredentialStatus
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class ScheduleEntry(ContractModel):
    """Validate and serialize the ScheduleEntry contract."""

    model_config = ConfigDict(extra="forbid")
    attempts: int | None = Field(0, title="Attempts")
    available: bool = Field(..., title="Available")
    blocked_reason: str | None = Field(None, title="Blocked Reason")
    configuration: ScheduleConfigurationView
    last_error: str | None = Field(None, title="Last Error")
    last_evaluated_at: str | None = Field(None, title="Last Evaluated At")
    last_status: str | None = Field(None, title="Last Status")
    last_success_at: str | None = Field(None, title="Last Success At")
    missing_targets: list[str] | None = Field(None, title="Missing Targets")
    next_attempt_at: str | None = Field(None, title="Next Attempt At")
    next_run_at: str | None = Field(None, title="Next Run At")
    recent_groups: list[ExecutionGroupSummary] | None = Field(
        None, title="Recent Groups"
    )
    retry_exhausted: bool | None = Field(False, title="Retry Exhausted")
    revision: str | None = Field(None, title="Revision")
    schedule_id: str = Field(..., title="Schedule Id")


class ServerStorageBreakdown(ContractModel):
    """Detailed disk usage breakdown for one managed server."""

    model_config = ConfigDict(extra="forbid")
    active_world_bytes: int = Field(..., ge=0, title="Active World Bytes")
    active_world_name: str | None = Field(None, title="Active World Name")
    addons_bytes: int = Field(..., ge=0, title="Addons Bytes")
    backups_bytes: int = Field(..., ge=0, title="Backups Bytes")
    backups_count: int | None = Field(0, ge=0, title="Backups Count")
    cached: bool | None = Field(False, title="Cached")
    computed_at: datetime = Field(..., title="Computed At")
    logs_bytes: int | None = Field(0, ge=0, title="Logs Bytes")
    other_bytes: int | None = Field(0, ge=0, title="Other Bytes")
    server_name: str = Field(..., title="Server Name")
    total_bytes: int = Field(..., ge=0, title="Total Bytes")
    worlds: list[WorldStorageInfo] | None = Field(None, title="Worlds")
    worlds_total_bytes: int = Field(..., ge=0, title="Worlds Total Bytes")


class SetPacketLimitConfigResponse(ContractModel):
    """Response model returned after updating ``packetlimitconfig.json``."""

    model_config = ConfigDict(extra="forbid")
    config: PacketLimitConfig
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class SetPermissionsResponse(ContractModel):
    """Validate and serialize the SetPermissionsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class TaskSnapshot(ContractModel):
    """Validate and serialize the TaskSnapshot contract."""

    model_config = ConfigDict(extra="forbid")
    epoch: str | None = Field(None, title="Epoch")
    error: APIErrorResponse | None = None
    id: str = Field(..., title="Id")
    message: str = Field(..., title="Message")
    result: JsonValue | None = None
    revision: Revision | None = Field(None, title="Revision")
    status: Literal[
        "queued", "running", "completed", "failed", "cancelling", "cancelled"
    ] = Field(..., title="Status")


class TransferPlayersResponse(ContractModel):
    """Batch response for transferring online players."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class TriggerExternalAppEventResponse(ContractModel):
    """Validate and serialize the TriggerExternalAppEventResponse contract."""

    model_config = ConfigDict(extra="forbid")
    details: EventDispatchSummary
    message: str = Field(..., title="Message")
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class UpdatePlayerResponse(ContractModel):
    """Response model for updating an existing player."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    player: KnownPlayerInfo
    status: Literal["success"] = Field("success", title="Status")


class AddGlobalBanResponse(ContractModel):
    """Batch response for adding or updating global bans."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class AddPlayersManuallyResponse(ContractModel):
    """Batch response for adding or updating global players."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class AddServerBanResponse(ContractModel):
    """Validate and serialize the AddServerBanResponse contract."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class AddToAllowlistResponse(ContractModel):
    """Validate and serialize the AddToAllowlistResponse contract."""

    model_config = ConfigDict(extra="forbid")
    applied: list[str] | None = Field(None, title="Applied")
    failed: dict[str, FailureInfo] | None = Field(None, title="Failed")
    message: str = Field(..., title="Message")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    skipped: list[str] | None = Field(None, title="Skipped")
    status: Literal["success", "partial", "skipped", "failed"] | None = Field(
        "success", title="Status"
    )


class CleanupResult(ContractModel):
    """Validate and serialize the CleanupResult contract."""

    model_config = ConfigDict(extra="forbid")
    deleted: list[str] | None = Field(None, title="Deleted")
    failures: dict[str, FailureInfo] | None = Field(None, title="Failures")
    outcome: Literal["completed", "partial", "failed", "noop"] | None = Field(
        "noop", title="Outcome"
    )
    retained: list[str] | None = Field(None, title="Retained")


class EventCatalog(ContractModel):
    """Validate and serialize the EventCatalog contract."""

    model_config = ConfigDict(extra="forbid")
    events: list[EventDefinition] = Field(..., title="Events")


class EventDiagnostics(ContractModel):
    """Validate and serialize the EventDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    accepting: bool = Field(..., title="Accepting")
    active: list[EventRecord] = Field(..., title="Active")
    active_dispatches: int | None = Field(0, title="Active Dispatches")
    active_listeners_by_owner: dict[str, int] | None = Field(
        None, title="Active Listeners By Owner"
    )
    active_truncated: bool | None = Field(False, title="Active Truncated")
    emitted: int = Field(..., title="Emitted")
    failed_listeners: int = Field(..., title="Failed Listeners")
    notification_delivery: Literal["inline"] = Field(
        "inline", title="Notification Delivery"
    )
    pending_waits: int | None = Field(0, title="Pending Waits")
    pending_workers: int | None = Field(0, title="Pending Workers")
    recent: list[EventRecord] = Field(..., title="Recent")
    recent_truncated: bool | None = Field(False, title="Recent Truncated")
    rejections_by_reason: dict[str, int] | None = Field(
        None, title="Rejections By Reason"
    )
    subscriptions: int = Field(..., title="Subscriptions")
    subscriptions_by_owner: dict[str, int] | None = Field(
        None, title="Subscriptions By Owner"
    )
    suppressed: int = Field(..., title="Suppressed")
    timeouts_by_owner: dict[str, int] | None = Field(None, title="Timeouts By Owner")
    workers_by_owner: dict[str, int] | None = Field(None, title="Workers By Owner")


class EventsDiagnostics(ContractModel):
    """Validate and serialize the EventsDiagnostics contract."""

    model_config = ConfigDict(extra="forbid")
    activity: EventDiagnostics
    capacity: EventOptions
    kind: Literal["events"] = Field("events", title="Kind")
    operations: OperationActivity | None = None
    subscriptions: EventSubscriptions | None = None
    truncated: bool | None = Field(False, title="Truncated")


class GetAllKnownPlayersResponse(ContractModel):
    """Validate and serialize the GetAllKnownPlayersResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    players: list[KnownPlayerInfo] = Field(..., title="Players")
    status: Literal["success"] = Field("success", title="Status")
    total: int | None = Field(0, ge=0, title="Total")


class GetAllServersDataResponse(ContractModel):
    """Validate and serialize the GetAllServersDataResponse contract."""

    model_config = ConfigDict(extra="forbid")
    epoch: str | None = Field(None, title="Epoch")
    errors: list[ResourceFailure] | None = Field(None, title="Errors")
    message: str | None = Field(None, title="Message")
    revision: Revision | None = Field(None, title="Revision")
    servers: list[ServerSummary] = Field(..., title="Servers")
    status: Literal["success", "partial"] | None = Field("success", title="Status")


class GetApplicationMetricsResponse(ContractModel):
    """Validate and serialize the GetApplicationMetricsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    epoch: str | None = Field(None, title="Epoch")
    history: list[MetricsSample] = Field(..., title="History")
    history_limit: int = Field(..., gt=0, le=180, title="History Limit")
    interval_seconds: float = Field(..., gt=0.0, title="Interval Seconds")
    latest: MetricsSample
    message: str | None = Field(None, title="Message")
    revision: Revision | None = Field(None, title="Revision")
    status: Literal["success"] = Field("success", title="Status")


class GetDiagnosticActivityResponse(ContractModel):
    """Validate and serialize the GetDiagnosticActivityResponse contract."""

    model_config = ConfigDict(extra="forbid")
    events: EventDiagnostics | None = None
    issues: list[DiagnosticIssue] | None = Field(None, max_length=3, title="Issues")
    operations: OperationActivity | None = None
    scope: Literal["application"] = Field("application", title="Scope")
    subscriptions: EventSubscriptions | None = None
    truncated: bool | None = Field(False, title="Truncated")


class GetDiagnosticTraceResponse(ContractModel):
    """Validate and serialize the GetDiagnosticTraceResponse contract."""

    model_config = ConfigDict(extra="forbid")
    correlation_id: str = Field(..., title="Correlation Id")
    events: EventDiagnostics | None
    events_available: bool | None = Field(False, title="Events Available")
    history: DiagnosticHistory
    issues: list[DiagnosticIssue] | None = Field(None, max_length=4, title="Issues")
    operations: OperationActivity | None = None
    operations_available: bool | None = Field(False, title="Operations Available")
    tasks: list[TaskDiagnostic] = Field(..., title="Tasks")
    tasks_available: bool = Field(..., title="Tasks Available")
    truncated: bool | None = Field(False, title="Truncated")


class GetMyPlayerProfileResponse(ContractModel):
    """Response model for the authenticated user's linked player profile(s)."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    players: list[MyPlayerProfile] | None = Field(None, title="Players")
    status: Literal["success"] = Field("success", title="Status")


class GetPacketLimitConfigResponse(ContractModel):
    """Response model containing parsed and raw ``packetlimitconfig.json``."""

    model_config = ConfigDict(extra="forbid")
    config: PacketLimitConfig
    exists: bool = Field(..., title="Exists")
    message: str | None = Field(None, title="Message")
    raw_content: str | None = Field("", title="Raw Content")
    server_name: str = Field(
        ...,
        examples=["example"],
        min_length=1,
        pattern="^[a-zA-Z0-9_-]+$",
        title="Server Name",
    )
    status: Literal["success"] = Field("success", title="Status")


class GetPlayerResponse(ContractModel):
    """Validate and serialize the GetPlayerResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    player: KnownPlayerInfo
    status: Literal["success"] = Field("success", title="Status")


class GetServerStorageResponse(ContractModel):
    """Response containing a server's detailed storage breakdown."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    status: Literal["success"] = Field("success", title="Status")
    storage: ServerStorageBreakdown


class ListSchedulesResponse(ContractModel):
    """Validate and serialize the ListSchedulesResponse contract."""

    model_config = ConfigDict(extra="forbid")
    host_timezone: str | None = Field(None, title="Host Timezone")
    schedules: list[ScheduleEntry] | None = Field(None, title="Schedules")
    server_time: str | None = Field(None, title="Server Time")
    target_adapters: dict[str, dict[str, JsonValue]] | None = Field(
        None, title="Target Adapters"
    )
    task_definitions: dict[str, dict[str, JsonValue]] | None = Field(
        None, title="Task Definitions"
    )
    task_types: list[str] | None = Field(None, title="Task Types")
    timezone_database_available: bool | None = Field(
        True, title="Timezone Database Available"
    )
    timezones: list[str] | None = Field(None, title="Timezones")


class PlayerScanDetails(ContractModel):
    """Validate and serialize the PlayerScanDetails contract."""

    model_config = ConfigDict(extra="forbid")
    actually_saved_or_updated_in_db: int = Field(
        ..., ge=0, title="Actually Saved Or Updated In Db"
    )
    scan_errors: list[PlayerScanError] | None = Field(None, title="Scan Errors")
    total_entries_in_logs: int = Field(..., ge=0, title="Total Entries In Logs")
    unique_players_submitted_for_saving: int = Field(
        ..., ge=0, title="Unique Players Submitted For Saving"
    )


class PruneDownloadCacheResponse(ContractModel):
    """Validate and serialize the PruneDownloadCacheResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str = Field(..., title="Message")
    result: CleanupResult | None = None
    status: Literal["success", "skipped", "partial"] | None = Field(
        "success", title="Status"
    )


class RecoveryReport(ContractModel):
    """Validate and serialize the RecoveryReport contract."""

    model_config = ConfigDict(extra="forbid")
    archive_count: int = Field(..., title="Archive Count")
    archives: list[RecoveryReportArchive] = Field(..., title="Archives")
    archives_omitted: int = Field(..., title="Archives Omitted")
    destination_failures: int = Field(..., title="Destination Failures")
    generated_at: str = Field(..., title="Generated At")
    last_drill: RecoveryReportDrill | None = None
    last_restore: RecoveryReportOutcome | None = None
    last_review: RecoveryReportReview | None = None
    missing_key_count: int = Field(..., title="Missing Key Count")
    readiness: Literal["ready", "attention", "unavailable"] = Field(
        ..., title="Readiness"
    )
    recovery_pending: bool = Field(..., title="Recovery Pending")
    report_version: Literal[1] = Field(1, title="Report Version")


class RecoveryReportResponse(ContractModel):
    """Validate and serialize the RecoveryReportResponse contract."""

    model_config = ConfigDict(extra="forbid")
    message: str | None = Field(None, title="Message")
    report: RecoveryReport
    status: Literal["success"] = Field("success", title="Status")


class ScanAndUpdatePlayerDbResponse(ContractModel):
    """Validate and serialize the ScanAndUpdatePlayerDbResponse contract."""

    model_config = ConfigDict(extra="forbid")
    details: PlayerScanDetails
    message: str | None = Field(None, title="Message")
    status: Literal["success", "partial"] | None = Field("success", title="Status")


class DiagnosticSection(ContractModel):
    """Validate and serialize the DiagnosticSection contract."""

    model_config = ConfigDict(extra="forbid")
    age_seconds: float | None = Field(None, title="Age Seconds")
    collected_at: float = Field(..., title="Collected At")
    data: (
        RuntimeDiagnostics
        | StateDiagnostics
        | StorageDiagnostics
        | EventsDiagnostics
        | TransportDiagnostics
        | PluginsDiagnostics
        | TasksDiagnostics
        | ProcessesDiagnostics
        | MetricsDiagnostics
        | PluginValues
        | BackupsDiagnostics
        | None
    ) = Field(None, title="Data")
    duration_ms: float | None = Field(0, title="Duration Ms")
    issues: list[DiagnosticIssue] | None = Field(None, max_length=20, title="Issues")
    last_success_at: float | None = Field(None, title="Last Success At")
    name: str = Field(..., title="Name")
    observed_at: float | None = Field(None, title="Observed At")
    owner: str | None = Field("application", title="Owner")
    stale: bool | None = Field(False, title="Stale")
    status: Literal["ok", "degraded", "unavailable", "unknown"] | None = Field(
        "unknown", title="Status"
    )


class DiagnosticSnapshot(ContractModel):
    """Validate and serialize the DiagnosticSnapshot contract."""

    model_config = ConfigDict(extra="forbid")
    collected_at: float = Field(..., title="Collected At")
    collection: CollectionDiagnostics | None = None
    counter_scope: Literal["current_instance"] = Field(
        "current_instance", title="Counter Scope"
    )
    environment: DiagnosticEnvironment
    instance_id: str = Field(..., title="Instance Id")
    persistence: PersistenceDiagnostics
    recent: RecentDiagnosticWindow | None = None
    registry: RegistryDiagnostics
    schema_version: Literal[1] = Field(1, title="Schema Version")
    sections: list[DiagnosticSection] = Field(..., max_length=1000, title="Sections")
    snapshot_id: str | None = Field(None, title="Snapshot Id")
    summary: DiagnosticSummary


class GetApplicationDiagnosticsResponse(ContractModel):
    """Validate and serialize the GetApplicationDiagnosticsResponse contract."""

    model_config = ConfigDict(extra="forbid")
    collected_at: float = Field(..., title="Collected At")
    collection: CollectionDiagnostics | None = None
    counter_scope: Literal["current_instance"] = Field(
        "current_instance", title="Counter Scope"
    )
    environment: DiagnosticEnvironment
    instance_id: str = Field(..., title="Instance Id")
    persistence: PersistenceDiagnostics
    recent: RecentDiagnosticWindow | None = None
    registry: RegistryDiagnostics
    schema_version: Literal[1] = Field(1, title="Schema Version")
    sections: list[DiagnosticSection] = Field(..., max_length=1000, title="Sections")
    snapshot_id: str | None = Field(None, title="Snapshot Id")
    summary: DiagnosticSummary


class GetDiagnosticReportResponse(ContractModel):
    """Validate and serialize the GetDiagnosticReportResponse contract."""

    model_config = ConfigDict(extra="forbid")
    generated_at: float | None = Field(None, title="Generated At")
    history: DiagnosticHistory
    report_id: str | None = Field(None, title="Report Id")
    runs: DiagnosticRuns | None = None
    snapshot: DiagnosticSnapshot


class CompareDiagnosticSnapshotsRequest(ContractModel):
    """Validate and serialize the CompareDiagnosticSnapshotsRequest contract."""

    model_config = ConfigDict(extra="forbid")
    after: DiagnosticSnapshot
    before: DiagnosticSnapshot
