"""Common integration-token, login-session, and server-identity credential workflows."""

import os
import sys
from pathlib import Path

import click

from bsm_cli.completion import complete_server
from bsm_cli.decorators import pass_async_context
from bsm_cli.output import emit, get_client


@click.group()
def tokens():
    """Manage your integration credentials without changing your login token."""


@tokens.command("list")
@click.option("--limit", type=click.IntRange(1, 500), default=100, show_default=True)
@click.option("--offset", type=click.IntRange(min=0), default=0, show_default=True)
@click.option(
    "--status", type=click.Choice(["all", "active", "inactive"]), default="all"
)
@pass_async_context
async def list_tokens(ctx, limit, offset, status):
    """List metadata; credential secrets are never returned again."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "list_integration_tokens",
            query={"limit": limit, "offset": offset, "status": status},
        ),
        columns=("id", "name", "expires_at", "revoked_at"),
    )


@tokens.command("create")
@click.option("--name", required=True)
@click.option(
    "--permission",
    multiple=True,
    default=("account:read", "health:read", "servers:read", "tasks:read"),
)
@click.option(
    "--server-id",
    multiple=True,
    help="Limit to immutable server IDs; omission uses the owner's permitted servers.",
)
@click.option(
    "--expires-days", type=click.IntRange(1, 365), default=30, show_default=True
)
@click.option("--never-expire", is_flag=True, help="Remain valid until revoked.")
@pass_async_context
async def create_token(ctx, name, permission, server_id, expires_days, never_expire):
    """Create a credential and print its secret once. Store the output securely."""
    result = await get_client(ctx).async_call_operation(
        "create_integration_token",
        json_data={
            "name": name,
            "permissions": list(permission),
            "server_ids": list(server_id) if server_id else None,
            "expires_in_days": None if never_expire else expires_days,
        },
    )
    return emit(ctx, result)


@tokens.command("revoke")
@click.argument("token_id")
@pass_async_context
async def revoke_token(ctx, token_id):
    """Revoke one integration credential, independently of the owner account."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "revoke_integration_token", path_params={"token_id": token_id}
        ),
    )


@click.group()
def sessions():
    """Inspect or revoke interactive login sessions."""


@sessions.command("list")
@pass_async_context
async def list_sessions(ctx):
    return emit(
        ctx,
        await get_client(ctx).async_call_operation("list_login_sessions"),
        columns=("id", "name", "current", "active", "last_seen_at", "expires_at"),
    )


@sessions.command("revoke")
@click.argument("session_id")
@pass_async_context
async def revoke_session(ctx, session_id):
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "revoke_login_session", path_params={"session_id": session_id}
        ),
    )


@sessions.command("revoke-all")
@click.option(
    "--include-current",
    is_flag=True,
    help="Also revoke the login running this command.",
)
@pass_async_context
async def revoke_sessions(ctx, include_current):
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "revoke_login_sessions",
            json_data={"mode": "all" if include_current else "others"},
        ),
    )


@tokens.command("rotate")
@click.argument("token_id")
@pass_async_context
async def rotate_token(ctx, token_id):
    """Immediately replace a credential; print its new secret once."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "rotate_integration_token", path_params={"token_id": token_id}
        ),
    )


@click.group("identity")
def server_identity():
    """Manage Bedrock server identity keys (keys/server_identity_key.pem)."""


@server_identity.command("list")
@pass_async_context
async def list_server_identities(ctx):
    """List server identity key status across all Bedrock servers."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation("list_server_identity_credentials"),
        columns=(
            "server_name",
            "readiness",
            "configured",
            "server_running",
            "curve",
            "fingerprint",
            "updated_at",
        ),
    )


@server_identity.command("status")
@click.argument("server_name", shell_complete=complete_server)
@pass_async_context
async def get_server_identity_status(ctx, server_name):
    """Show server identity key status for one server."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "get_server_identity_credential",
            path_params={"server_name": server_name},
        ),
    )


@server_identity.command("generate")
@click.argument("server_name", shell_complete=complete_server)
@click.option(
    "--overwrite",
    is_flag=True,
    help="Replace an existing saved identity key (rotates server identity).",
)
@pass_async_context
async def generate_server_identity(ctx, server_name, overwrite):
    """Generate or rotate an unencrypted P-384 identity PEM key for a server."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "generate_server_identity_credential",
            path_params={"server_name": server_name},
            json_data={"overwrite": overwrite},
        ),
    )


@server_identity.command("save")
@click.argument("server_name", shell_complete=complete_server)
@pass_async_context
async def save_server_identity(ctx, server_name):
    """Save a running server's generated identity key via BDS 'serveridentity save'."""
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "save_server_identity_credential",
            path_params={"server_name": server_name},
        ),
    )


@server_identity.command("import")
@click.argument("server_name", shell_complete=complete_server)
@click.option(
    "-f",
    "--file",
    "pem_path",
    type=str,
    required=True,
    help="Path to an unencrypted P-384 PEM private key file (or '-' for stdin).",
)
@pass_async_context
async def import_server_identity(ctx, server_name, pem_path):
    """Validate and install an unencrypted P-384 identity PEM key for a server."""
    if pem_path == "-":
        pem_text = sys.stdin.read()
    else:
        path = Path(pem_path)
        if not path.is_file():
            raise click.ClickException(f"PEM file not found: '{pem_path}'.")
        try:
            pem_text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise click.ClickException(f"Failed to read '{pem_path}': {exc}") from exc
    if not pem_text.strip():
        raise click.ClickException("PEM file is empty.")
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "import_server_identity_credential",
            path_params={"server_name": server_name},
            json_data={"pem": pem_text},
        ),
    )


@server_identity.command("export")
@click.argument("server_name", shell_complete=complete_server)
@click.option(
    "-o",
    "--output",
    "output_path",
    type=click.Path(dir_okay=False, writable=True, path_type=Path),
    default=None,
    help="Write exported PEM to this file (0600 on POSIX) instead of stdout.",
)
@pass_async_context
async def export_server_identity(ctx, server_name, output_path):
    """Export a server's saved server_identity_key.pem."""
    pem_data = await get_client(ctx).async_call_operation(
        "export_server_identity_credential",
        path_params={"server_name": server_name},
    )
    pem_text = (
        pem_data.decode("utf-8")
        if isinstance(pem_data, (bytes, bytearray))
        else str(pem_data)
    )
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
        mode = 0o600 if os.name != "nt" else 0o666
        fd = os.open(output_path, flags, mode)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(pem_text)
        if os.name != "nt":
            try:
                os.chmod(output_path, 0o600)
            except OSError:
                pass
        return emit(
            ctx,
            {
                "status": "success",
                "message": f"Exported server identity PEM to '{output_path}'.",
                "path": str(output_path),
            },
        )
    if ctx.obj.get("json_output"):
        return emit(
            ctx, {"status": "success", "server_name": server_name, "pem": pem_text}
        )
    click.echo(pem_text, nl=not pem_text.endswith("\n"))
    return pem_text


@server_identity.command("delete")
@click.argument("server_name", shell_complete=complete_server)
@click.option("-y", "--yes", is_flag=True, help="Skip confirmation prompt.")
@pass_async_context
async def delete_server_identity(ctx, server_name, yes):
    """Delete a server's saved keys/server_identity_key.pem file."""
    if not yes:
        click.confirm(
            f"Delete saved identity key for server '{server_name}'?",
            abort=True,
        )
    return emit(
        ctx,
        await get_client(ctx).async_call_operation(
            "delete_server_identity_credential",
            path_params={"server_name": server_name},
        ),
    )
