"""OpenAPI inspection and invocation without generated top-level commands."""

from __future__ import annotations

import json
import mimetypes
import os
import re
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path
from typing import Any

import click

from bsm_api_client.exceptions import InvalidInputError, NotFoundError
from bsm_api_client.openapi import resolve
from bsm_api_client.validation import validate_input
from bsm_cli.completion import (
    cached_schema,
    complete_operation,
    complete_parameter,
    complete_plugin,
)
from bsm_cli.decorators import pass_async_context
from bsm_cli.output import emit, get_client

SECRET_KEY_PATTERN = re.compile(
    r"password|secret|token|authorization|cookie|api.?key|credential", re.I
)


def redact(value, document, spec=None):
    """Conceal secret and write-only fields in request previews."""
    from bsm_cli.api_presentation import fields

    spec = resolve(document, spec or {})
    if spec.get("writeOnly") or spec.get("format") == "password":
        return "[redacted]"
    if isinstance(value, dict):
        props = fields(document, spec).get("properties", {})
        return {
            key: (
                "[redacted]"
                if SECRET_KEY_PATTERN.search(key)
                else redact(item, document, props.get(key, {}))
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item, document, spec.get("items", {})) for item in value]
    return value


def validate_request(document, operation, locations, body):
    """Validate typed parameters and JSON request body against the OpenAPI schema."""
    for parameter in operation.parameters:
        location, name = parameter["in"], parameter["name"]
        if name in locations.get(location, {}):
            validate_input(
                document, parameter.get("schema", {}), locations[location][name], name
            )
    if body is not None:
        media = operation.request_body.get("content", {})
        contract = next(
            (
                item.get("schema", {})
                for kind, item in media.items()
                if kind == "application/json" or kind.endswith("+json")
            ),
            None,
        )
        if contract is None:
            raise InvalidInputError(
                "This operation does not advertise a JSON request body."
            )
        validate_input(document, contract, body, "request body")


def preview_request(document, operation, locations, body, form=(), files=()):
    """Build a redacted dry-run preview of an HTTP operation call."""
    media = operation.request_body.get("content", {})
    contract = next(
        (
            item.get("schema", {})
            for kind, item in media.items()
            if kind == "application/json" or kind.endswith("+json")
        ),
        {},
    )
    safe_locations = redact(locations, document)
    for parameter in operation.parameters:
        location, name = parameter["in"], parameter["name"]
        if (
            name in locations.get(location, {})
            and safe_locations[location][name] != "[redacted]"
        ):
            safe_locations[location][name] = redact(
                locations[location][name], document, parameter.get("schema", {})
            )
    return {
        "operation_id": operation.operation_id,
        "method": operation.method,
        "path": operation.path,
        "parameters": safe_locations,
        "body": redact(body, document, contract),
        "form": redact(dict(item.split("=", 1) for item in form), document),
        "files": [item.partition("=")[0] for item in files],
    }


async def discover(ctx, *, force=False):
    client = get_client(ctx)
    schema_file = ctx.obj.get("api_schema_file")
    if schema_file:
        try:
            document = json.loads(schema_file.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise click.BadParameter(
                "Cannot read a valid OpenAPI JSON document.", param_hint="--schema-file"
            ) from error
        await client.async_discover_api(force=force, schema=document)
    else:
        await client.async_discover_api(force=force)
    return client


def assignments(values):
    result = {}
    for value in values:
        name, separator, text = value.partition("=")
        if not separator or not name:
            raise click.BadParameter("Expected NAME=VALUE.")
        if name in result:
            raise click.BadParameter(f"Duplicate parameter: {name}")
        result[name] = text
    return result


def _non_null_schema(schema, spec):
    if "anyOf" in spec:
        choices = [resolve(schema, item) for item in spec["anyOf"]]
        return next((item for item in choices if item.get("type") != "null"), spec)
    return spec


def parameter_value(schema, parameter, value):
    spec = resolve(schema, parameter.get("schema", {}))
    spec = _non_null_schema(schema, spec)
    kind = spec.get("type", "string")
    parsed: Any
    try:
        if kind == "integer":
            parsed = int(value)
        elif kind == "number":
            parsed = float(value)
        elif kind == "boolean":
            if value.lower() not in ("true", "false"):
                raise ValueError("Expected true or false")
            parsed = value.lower() == "true"
        elif kind in ("array", "object"):
            parsed = json.loads(value)
            if not isinstance(parsed, list if kind == "array" else dict):
                raise ValueError(f"Expected JSON {kind}")
        else:
            parsed = value
    except (ValueError, TypeError) as exc:
        raise click.BadParameter(f"Invalid {parameter['name']}: {exc}") from exc
    if "enum" in spec and parsed not in spec["enum"]:
        raise click.BadParameter(f"{parameter['name']} must be one of {spec['enum']}")
    return parsed


def _write_output_file(output: Path, payload: Any) -> int:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        if isinstance(payload, bytes):
            raw = payload
        elif isinstance(payload, str):
            raw = payload.encode("utf-8")
        else:
            from bsm_cli.output import serializable

            raw = (
                json.dumps(payload, default=serializable, indent=2, ensure_ascii=False)
                + "\n"
            ).encode("utf-8")
        with tempfile.NamedTemporaryFile(
            dir=output.parent, prefix=".bsm-output-", delete=False
        ) as handle:
            temporary = Path(handle.name)
            handle.write(raw)
        os.replace(temporary, output)
        return len(raw)
    except OSError as exc:
        raise click.BadParameter(
            "Cannot write the output destination.", param_hint="--output"
        ) from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


async def _stream_operation_to_file(
    client, operation_id: str, locations: dict[str, dict[str, Any]], output: Path
) -> dict[str, Any]:
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    size = 0
    try:
        async with client.async_stream_operation(
            operation_id,
            path_params=locations["path"],
            query=locations["query"],
            headers=locations["header"],
        ) as response:
            with tempfile.NamedTemporaryFile(
                dir=output.parent, prefix=".bsm-download-", delete=False
            ) as handle:
                temporary = Path(handle.name)
                async for chunk in response.aiter_bytes(65536):
                    handle.write(chunk)
                    size += len(chunk)
            os.replace(temporary, output)
    except OSError as exc:
        raise click.BadParameter(
            "Cannot write the download destination.", param_hint="--output"
        ) from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return {"output": str(output), "bytes": size}


def _open_file_uploads(stack: ExitStack, file) -> dict[str, Any]:
    files = {}
    for name, path in assignments(file).items():
        try:
            stream = stack.enter_context(Path(path).open("rb"))
            files[name] = (
                Path(path).name,
                stream,
                mimetypes.guess_type(path)[0] or "application/octet-stream",
            )
        except OSError as exc:
            raise click.BadParameter(
                f"Cannot read file '{path}': {exc}", param_hint="--file"
            ) from exc
    return files


async def invoke(
    ctx,
    operation_id,
    param,
    json_body,
    form,
    plugin_name=None,
    file=(),
    output: Path | None = None,
    *,
    dry_run=False,
    raw=False,
    details=False,
    render=True,
):
    client = await discover(ctx)
    operation = client.operations.get(operation_id)
    if operation is None or (plugin_name and operation.plugin != plugin_name):
        raise NotFoundError(f"Unknown operation: {operation_id}")
    locations = operation_arguments(client.schema, operation, param)
    if file and json_body is not None:
        raise click.BadParameter("Choose --json or --file/--form.")
    body = request_body(operation, json_body, form or file, schema=client.schema)

    validate_request(client.schema, operation, locations, body)
    assignments(form)
    assignments(file)
    if dry_run:
        preview = preview_request(client.schema, operation, locations, body, form, file)
        if output is not None:
            preview = {**preview, "output": str(output)}
        if ctx.obj.get("json_output") or raw:
            return emit(ctx, preview)
        from bsm_cli.api_presentation import show_data

        show_data(preview, title="Request preview")
        return preview
    if (
        output is not None
        and operation.method == "GET"
        and body is None
        and not form
        and not file
        and not details
    ):
        saved_result = await _stream_operation_to_file(
            client, operation_id, locations, output
        )
        return emit(ctx, saved_result) if render else saved_result
    started = time.perf_counter()
    with ExitStack() as stack:
        files = _open_file_uploads(stack, file)
        result = await client.async_call_operation(
            operation_id,
            path_params=locations["path"],
            query=locations["query"],
            headers=locations["header"],
            json_data=body,
            form_data=assignments(form) if form else None,
            authenticated=operation.requires_authentication,
            **({"files": files} if files else {}),
            **({"detailed": True} if details else {}),
        )
    if details:
        result = {
            **result,
            "duration_ms": round((time.perf_counter() - started) * 1000),
        }
    if output is not None:
        payload = result.get("data") if details and isinstance(result, dict) else result
        size = _write_output_file(output, payload)
        result = (
            {**result, "output": str(output), "bytes": size}
            if details and isinstance(result, dict)
            else {"output": str(output), "bytes": size}
        )
    if not render:
        return result
    return _emit_result(ctx, result, raw=raw, details=details)


def _emit_result(ctx, result, *, raw, details):
    from bsm_cli.api_presentation import show_data

    if ctx.obj.get("json_output") or raw:
        return emit(ctx, result)
    if details:
        click.echo(f"HTTP {result['status_code']} · {result['duration_ms']} ms")
    payload = result.get("data") if details else result
    if isinstance(payload, bytes):
        show_data({"binary": True, "bytes": len(payload)})
    else:
        show_data(payload)
    return result


def operation_arguments(schema, operation, param):
    values = assignments(param)
    locations: dict[str, dict[str, Any]] = {"path": {}, "query": {}, "header": {}}
    for parameter in operation.parameters:
        name, location = parameter["name"], parameter["in"]
        if name not in values:
            if parameter.get("required"):
                raise click.BadParameter(f"Missing required parameter: {name}")
            continue
        if location not in locations:
            raise InvalidInputError(
                f"Cookie parameter {name} is not supported by this command."
            )
        locations[location][name] = parameter_value(schema, parameter, values.pop(name))
    if values:
        raise click.BadParameter("Unknown parameters: " + ", ".join(sorted(values)))
    return locations


def is_empty_object_schema(schema, contract) -> bool:
    """Return True when a JSON schema only accepts an empty object ``{}``."""
    if schema is None or not contract:
        return False
    resolved = resolve(schema, contract)
    return (
        resolved.get("type") == "object"
        and resolved.get("additionalProperties") is False
        and not resolved.get("properties")
        and not resolved.get("required")
        and not any(key in resolved for key in ("anyOf", "oneOf", "allOf"))
    )


def _default_empty_json_body(schema, operation) -> dict[str, Any] | None:
    if schema is None:
        return None
    media = operation.request_body.get("content", {})
    contract = next(
        (
            item.get("schema", {})
            for kind, item in media.items()
            if kind == "application/json" or kind.endswith("+json")
        ),
        None,
    )
    if contract is not None and is_empty_object_schema(schema, contract):
        return {}
    return None


def request_body(operation, json_body, form, schema=None):
    if json_body is not None and form:
        raise click.BadParameter("Choose --json or --form.")
    body = None
    if json_body is not None:
        try:
            body = json.loads(json_body)
        except ValueError as exc:
            raise click.BadParameter(f"Invalid JSON: {exc}") from exc
    if operation.request_body.get("required") and json_body is None and not form:
        default_body = _default_empty_json_body(schema, operation)
        if default_body is not None:
            return default_body
        raise click.BadParameter("This operation requires --json or --form.")
    return body


def call_options(fn):
    fn = click.option("--file", multiple=True, help="Multipart file FIELD=PATH.")(fn)
    fn = click.option("--form", multiple=True, help="Form field NAME=VALUE.")(fn)
    fn = click.option("--json", "json_body", help="JSON request body.")(fn)
    fn = click.option(
        "--param",
        multiple=True,
        shell_complete=complete_parameter,
        help="Path/query/header NAME=VALUE; arrays/objects use JSON.",
    )(fn)
    return click.argument("operation_id", shell_complete=complete_operation)(fn)


@click.group()
@click.option(
    "--schema-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Use a saved OpenAPI contract against the configured backend.",
)
@click.pass_context
def api(ctx, schema_file):
    """Inspect and call the server's OpenAPI contract."""
    ctx.ensure_object(dict)
    ctx.obj["api_schema_file"] = schema_file


@api.command("versions")
@pass_async_context
async def versions(ctx):
    """Show supported HTTP API versions and Plugin API version."""
    client = get_client(ctx)
    response = await client.application.async_get_api_versions()
    if ctx.obj.get("json_output"):
        return emit(ctx, response)
    from bsm_cli.presentation import table

    click.secho("Bedrock Server Manager API Versions", bold=True)
    click.echo(
        f"Latest: {response.latest} | Supported: {', '.join(response.supported)} | "
        f"Plugin API: {response.plugin_api_version or 'N/A'} | App: {response.app_version}"
    )
    table(
        "HTTP API versions",
        ("Version", "Status", "Prefix", "OpenAPI", "WebSocket", "Plugin Ext", "Sunset"),
        [
            (
                name,
                info.status,
                info.prefix,
                info.openapi,
                info.websocket,
                info.plugin_ext_prefix,
                info.sunset or "—",
            )
            for name, info in sorted(response.versions.items())
        ],
    )
    return response


@api.command("info")
@pass_async_context
async def info(ctx):
    """Show server version, fingerprint, and capabilities."""
    client = await discover(ctx)
    return emit(
        ctx,
        {
            "api_version": client.api_version,
            "info": client.schema.get("info", {}),
            "fingerprint": client.schema_fingerprint,
            "operations": len(client.operations),
            "plugins": sorted(client.plugin_operations),
            "runtime_only": list(client.capabilities.runtime_only),
        },
    )


@api.command("schema")
@pass_async_context
async def schema(ctx):
    """Print the live OpenAPI document."""
    return emit(ctx, (await discover(ctx)).schema)


@api.command("operations")
@click.option("--search", default="", help="Search IDs, paths, summaries and tags.")
@click.option("--tag", help="Filter by exact OpenAPI tag.")
@click.option(
    "--method",
    type=click.Choice(
        ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS", "TRACE"],
        case_sensitive=False,
    ),
)
@click.option("--plugin", "plugin_name", shell_complete=complete_plugin)
@click.option(
    "--accessible",
    is_flag=True,
    help="Show statically accessible operations; contextual or unknown policies are omitted.",
)
@pass_async_context
async def operations(
    ctx, tag, method=None, plugin_name=None, accessible=False, search=""
):
    """List HTTP operations advertised by the server."""
    client = await discover(ctx)
    permissions = []
    if accessible:
        account = await client.async_call_operation("get_account")
        if hasattr(account, "to_dict"):
            account = account.to_dict()
        elif hasattr(account, "model_dump"):
            account = account.model_dump()
        permissions = account.get("permissions") or []
    rows = [
        op.to_dict()
        for op in sorted(client.operations.values(), key=lambda op: op.operation_id)
        if (not tag or tag in op.tags)
        and (not method or op.method == method.upper())
        and (not plugin_name or op.plugin == plugin_name)
        and (not accessible or op.accessible_with(permissions) is True)
        and search.lower()
        in f"{op.operation_id} {op.path} {op.summary} {' '.join(op.tags)}".lower()
    ]
    if ctx.obj.get("json_output"):
        return emit(ctx, rows)
    from bsm_cli.presentation import table

    table(
        "API operations",
        ("METHOD", "OPERATION", "SUMMARY", "PATH", "ACCESS"),
        [
            (
                row["method"],
                row["operation_id"],
                row.get("summary") or "",
                row["path"],
                row["access"].get("classification", "unknown"),
            )
            for row in rows
        ],
    )
    return rows


@api.command("operation")
@click.option("--raw", is_flag=True, help="Print the complete operation JSON.")
@click.argument("operation_id", shell_complete=complete_operation)
@pass_async_context
async def operation(ctx, operation_id, raw=False):
    """Inspect one operation and its request/response contract."""
    client = await discover(ctx)
    if operation_id not in client.operations:
        raise NotFoundError(f"Unknown operation: {operation_id}")
    selected = client.operations[operation_id]
    if raw or ctx.obj.get("json_output"):
        return emit(ctx, selected.to_dict())
    from bsm_cli.api_presentation import show_operation

    show_operation(client.schema, selected)
    return selected.to_dict()


@api.command("call")
@click.option(
    "--dry-run", is_flag=True, help="Validate and preview without sending a request."
)
@click.option(
    "--raw", is_flag=True, help="Print complete response JSON instead of tables."
)
@click.option(
    "--details", is_flag=True, help="Include HTTP status, headers and timing."
)
@call_options
@pass_async_context
async def call(
    ctx,
    operation_id,
    param,
    json_body,
    form,
    file,
    output=None,
    dry_run=False,
    raw=False,
    details=False,
):
    """Invoke any advertised core or plugin HTTP operation."""
    return await invoke(
        ctx,
        operation_id,
        param,
        json_body,
        form,
        file=file,
        output=output,
        dry_run=dry_run,
        raw=raw,
        details=details,
    )


@api.command("models")
@click.option("--search", default="", help="Filter component model names.")
@pass_async_context
async def models(ctx, search):
    """Browse the live contract's named models."""
    client = await discover(ctx)
    rows = [
        {"name": name, "description": spec.get("description", "")}
        for name, spec in sorted(
            client.schema.get("components", {}).get("schemas", {}).items()
        )
        if search.lower() in name.lower()
    ]
    return emit(ctx, rows, columns=("name", "description"))


@api.command("model")
@click.argument("name")
@click.option("--raw", is_flag=True, help="Print the complete JSON Schema model.")
@pass_async_context
async def model(ctx, name, raw):
    """Inspect a model's fields, requirements, defaults and references."""
    client = await discover(ctx)
    schemas = client.schema.get("components", {}).get("schemas", {})
    if name not in schemas:
        raise NotFoundError(f"Unknown model: {name}")
    if raw or ctx.obj.get("json_output"):
        return emit(ctx, schemas[name])
    from bsm_cli.api_presentation import show_model

    show_model(client.schema, name, schemas[name])
    return schemas[name]


@api.command("diff")
@click.option(
    "--against",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Compare against a saved OpenAPI JSON file.",
)
@click.option(
    "--against-generated",
    is_flag=True,
    help="Compare against this client build (default).",
)
@click.option(
    "--details",
    is_flag=True,
    help="Include conservative compatibility classifications.",
)
@pass_async_context
async def diff(ctx, against, against_generated, details=False):
    """Compare the live API contract against a saved or generated schema."""
    if against and against_generated:
        raise click.BadParameter("Choose --against or --against-generated.")
    try:
        baseline = json.loads(against.read_text(encoding="utf-8")) if against else None
    except (OSError, ValueError) as exc:
        raise click.BadParameter(
            "Cannot read a valid JSON schema.", param_hint="--against"
        ) from exc
    client = await discover(ctx)
    result = client.api_diff(baseline)
    if details:
        from bsm_api_client.openapi import compatibility_report, generated_schema

        result = {
            **result,
            "compatibility": compatibility_report(
                baseline if baseline is not None else generated_schema(), client.schema
            ),
        }
    return emit(ctx, result)


@api.command("refresh")
@pass_async_context
async def refresh(ctx):
    """Refresh discovery and cache offline shell completion."""
    client = get_client(ctx)
    config = ctx.obj.get("config")
    previous = cached_schema(ctx) if config else {}
    await discover(ctx, force=True)
    if config:
        config.set(
            "openapi_cache",
            {
                "base_url": config.base_url,
                "schema": client.schema,
                "fingerprint": client.schema_fingerprint,
                "username": config.username,
            },
        )
        if client.capabilities.has("list_servers"):
            names = await client.servers.async_get_server_names()
            config.set(
                "server_cache", {"base_url": config.base_url, "names": sorted(names)}
            )
        else:
            config.set("server_cache", None)
    from bsm_api_client.openapi import diff_schemas

    return emit(
        ctx,
        {
            "fingerprint": client.schema_fingerprint,
            "diff": diff_schemas(
                previous,
                client.schema,
                generated_ids={
                    key for key, op in client.operations.items() if op.generated
                },
            ),
        },
    )


@api.command("export")
@click.argument("output", type=click.Path(dir_okay=False, path_type=Path))
@pass_async_context
async def export(ctx, output):
    """Save the live OpenAPI JSON document."""
    client = await discover(ctx)
    output.write_text(
        json.dumps(client.schema, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return emit(ctx, {"output": str(output), "fingerprint": client.schema_fingerprint})


@api.command("download")
@click.argument("operation_id", shell_complete=complete_operation)
@click.argument("output", type=click.Path(dir_okay=False, path_type=Path))
@click.option("--param", multiple=True, shell_complete=complete_parameter)
@pass_async_context
async def download(ctx, operation_id, output, param):
    """Stream a GET operation to a local file, publishing only complete downloads."""
    client = await discover(ctx)
    operation = client.operations.get(operation_id)
    if operation is None:
        raise NotFoundError(f"Unknown operation: {operation_id}")
    locations = operation_arguments(client.schema, operation, param)
    temporary = None
    size = 0
    try:
        async with client.async_stream_operation(
            operation_id,
            path_params=locations["path"],
            query=locations["query"],
            headers=locations["header"],
        ) as response:
            with tempfile.NamedTemporaryFile(
                dir=output.parent, prefix=".bsm-download-", delete=False
            ) as handle:
                temporary = Path(handle.name)
                async for chunk in response.aiter_bytes(65536):
                    handle.write(chunk)
                    size += len(chunk)
            os.replace(temporary, output)
    except OSError as exc:
        raise click.BadParameter(
            "Cannot write the download destination.", param_hint="output"
        ) from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return emit(ctx, {"output": str(output), "bytes": size})


def register_plugin_commands(plugin):
    @plugin.command("operations")
    @click.argument("plugin_name", shell_complete=complete_plugin)
    @pass_async_context
    async def plugin_operations(ctx, plugin_name):
        client = await discover(ctx)
        if plugin_name not in client.plugin_operations:
            raise NotFoundError(f"No discovered operations for plugin: {plugin_name}")
        return emit(
            ctx,
            [
                op.to_dict()
                for op in sorted(
                    client.plugin_operations[plugin_name],
                    key=lambda op: op.operation_id,
                )
            ],
            columns=("method", "operation_id", "path"),
        )

    @plugin.command("call")
    @click.argument("plugin_name", shell_complete=complete_plugin)
    @call_options
    @pass_async_context
    async def plugin_call(
        ctx, plugin_name, operation_id, param, json_body, form, file, output=None
    ):
        return await invoke(
            ctx,
            operation_id,
            param,
            json_body,
            form,
            plugin_name=plugin_name,
            file=file,
            output=output,
        )
