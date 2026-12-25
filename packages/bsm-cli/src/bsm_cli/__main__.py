try:
    import click

except ImportError:
    print(
        "Please install the required dependencies with `pip install bsm-api-client[cli]`"
    )
    exit(1)


from contextlib import asynccontextmanager

from bsm_api_client import BedrockServerManagerApi
from bsm_cli.addon import addon
from bsm_cli.allowlist import allowlist
from bsm_cli.api import api, register_plugin_commands
from bsm_cli.appearance import appearance
from bsm_cli.auth import auth
from bsm_cli.backup import backup
from bsm_cli.bans import bans
from bsm_cli.config import Config
from bsm_cli.content import content
from bsm_cli.credentials import sessions, tokens
from bsm_cli.decorators import AsyncGroup
from bsm_cli.diagnostics import diagnostics
from bsm_cli.main_menus import main_menu
from bsm_cli.manager import manager
from bsm_cli.permissions import permissions
from bsm_cli.player import player
from bsm_cli.plugins import plugin
from bsm_cli.properties import properties
from bsm_cli.scheduler import scheduler
from bsm_cli.server import server
from bsm_cli.system import system
from bsm_cli.theme import theme
from bsm_cli.world import world


@click.group(cls=AsyncGroup, invoke_without_command=True)
@click.option(
    "--json", "json_output", is_flag=True, help="Print deterministic JSON responses."
)
@click.pass_context
def cli(ctx, json_output):
    """A CLI for managing Bedrock servers."""
    ctx.obj["cli"] = cli
    ctx.obj["json_output"] = json_output
    if ctx.invoked_subcommand is None:
        if json_output:
            raise click.UsageError("Choose a command with --json.")
        return main_menu(ctx)


@cli.context
@asynccontextmanager
async def cli_context(ctx):
    ctx.obj["json_output"] = ctx.params.get("json_output", False)
    try:
        config = Config()
    except OSError as error:
        raise click.ClickException(
            "Cannot read or protect CLI credentials; check the configuration file permissions."
        ) from error
    ctx.obj["config"] = config

    try:
        client = BedrockServerManagerApi(
            base_url=config.base_url,
            jwt_token=config.jwt_token,
            client_name="BSM CLI",
            **(
                {"trusted_device_token": config.trusted_device()}
                if config.trusted_device()
                else {}
            ),
            username=config.username,
            password=config.password,
            verify_ssl=config.verify_ssl,
        )
    except ValueError as e:
        # Ignore AuthError when logging out or auth group is called
        if not config.jwt_token and not (config.username and config.password):
            client = None
        else:
            raise e
    ctx.obj["client"] = client

    try:
        yield
    finally:
        if ctx.obj.get("client"):
            await ctx.obj["client"].close()


cli.add_command(appearance)
cli.add_command(theme)
cli.add_command(diagnostics)
cli.add_command(api)
register_plugin_commands(plugin)
auth.add_command(tokens)
auth.add_command(sessions)
cli.add_command(auth)
cli.add_command(server)
cli.add_command(addon)
cli.add_command(backup)
cli.add_command(scheduler)
cli.add_command(player)
cli.add_command(plugin)
cli.add_command(allowlist)
cli.add_command(bans)
cli.add_command(permissions)
cli.add_command(properties)
cli.add_command(world)
cli.add_command(content)

# Register each workflow at its canonical command path.
for name in (
    "overview",
    "monitor",
    "settings",
    "health",
    "audit",
    "logs",
    "shutdown",
):
    cli.add_command(manager.commands[name], name=name)
cli.add_command(manager.commands["tasks"], name="operations")
server.add_command(system.commands["monitor"], name="monitor")
server.add_command(system.commands["settings"], name="settings")


cli.epilog = "Use api explore to browse all HTTP operations, or api call OPERATION_ID for uncommon administration. Passkey ceremonies run in the web UI."

if __name__ == "__main__":
    cli()
