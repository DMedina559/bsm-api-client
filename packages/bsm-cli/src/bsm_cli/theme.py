"""CLI commands for listing, uploading, and deleting custom Web UI themes."""

import click

from bsm_cli.output import emit, fail, get_client


@click.group()
def theme():
    """Manage server-installed custom Web UI themes."""


@theme.command("list")
@click.pass_context
async def list_themes(ctx):
    """List available built-in and custom themes."""
    client = get_client(ctx)
    try:
        response = await client.application.async_get_themes()
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        themes = response.themes or []
        if not themes:
            click.secho("No themes available.", fg="yellow")
            return
        for name in themes:
            click.echo(name)
    except Exception as e:
        fail(e)


@theme.command("upload")
@click.argument("file_path", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--overwrite",
    is_flag=True,
    default=False,
    help="Overwrite an existing custom theme with the same name.",
)
@click.pass_context
async def upload_theme(ctx, file_path: str, overwrite: bool):
    """Upload a custom .css theme to the global themes directory."""
    client = get_client(ctx)
    try:
        response = await client.application.async_upload_theme(
            file_path, overwrite=overwrite
        )
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            f"Uploaded custom theme '{response.theme_name}' ({response.size_bytes} bytes) -> {response.url}",
            fg="green",
        )
    except Exception as e:
        fail(e)


@theme.command("delete")
@click.argument("theme_name")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation prompt.")
@click.pass_context
async def delete_theme(ctx, theme_name: str, yes: bool):
    """Delete a custom CSS theme from the global themes directory."""
    if not yes and not ctx.obj.get("json_output"):
        if not click.confirm(f"Delete custom theme '{theme_name}'?"):
            click.echo("Cancelled.")
            return
    client = get_client(ctx)
    try:
        response = await client.application.async_delete_theme(theme_name)
        if ctx.obj.get("json_output"):
            return emit(ctx, response)
        click.secho(
            response.message or f"Deleted custom theme '{theme_name}'.", fg="green"
        )
    except Exception as e:
        fail(e)
