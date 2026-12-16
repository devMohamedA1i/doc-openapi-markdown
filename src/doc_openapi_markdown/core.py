"""OpenAPI 3.x to Markdown reference rendering (single-page or per-tag)."""

from __future__ import annotations

import re
from pathlib import Path


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def _schema_summary(schema):
    if not isinstance(schema, dict):
        return "any"
    if "$ref" in schema:
        return schema["$ref"].rsplit("/", 1)[-1]
    kind = schema.get("type", "object")
    if kind == "array":
        return f"array of {_schema_summary(schema.get('items', {}))}"
    if kind == "object":
        props = schema.get("properties") or {}
        if props:
            inner = ", ".join(f"{k}: {_schema_summary(v)}" for k, v in sorted(props.items()))
            return "{" + inner + "}"
        return "object"
    return kind


def _operation_md(method, path, operation):
    lines = [f"## {method.upper()} {path}", ""]
    summary = operation.get("summary") or operation.get("operationId") or ""
    if summary:
        lines += [summary, ""]
    params = operation.get("parameters") or []
    if params:
        lines += ["### Parameters", "", "| Name | In | Required | Type |", "|---|---|---|---|"]
        for param in params:
            lines.append(
                f"| {param.get('name', '')} | {param.get('in', '')} | "
                f"{'yes' if param.get('required') else 'no'} | "
                f"{_schema_summary(param.get('schema', {}))} |"
            )
        lines.append("")
    body = operation.get("requestBody") or {}
    content = body.get("content") or {}
    if content:
        lines += ["### Request Body", ""]
        for media, media_obj in content.items():
            lines.append(f"- `{media}`: {_schema_summary((media_obj or {}).get('schema', {}))}")
        lines.append("")
    responses = operation.get("responses") or {}
    if responses:
        lines += ["### Responses", "", "| Code | Description | Schema |", "|---|---|---|"]
        for code in sorted(responses):
            response = responses[code] or {}
            resp_content = response.get("content") or {}
            schema_text = ""
            for media_obj in resp_content.values():
                schema_text = _schema_summary((media_obj or {}).get("schema", {}))
                break
            lines.append(f"| {code} | {response.get('description', '')} | {schema_text} |")
        lines.append("")
    return "\n".join(lines)


def render_openapi(spec):
    spec = spec or {}
    info = spec.get("info") or {}
    lines = [f"# {info.get('title', 'API')} v{info.get('version', '')}", ""]
    if info.get("description"):
        lines += [info["description"], ""]
    grouped = {}
    for path in sorted(spec.get("paths") or {}):
        item = spec["paths"][path] or {}
        for method in ("get", "post", "put", "patch", "delete", "head", "options"):
            operation = item.get(method)
            if not operation:
                continue
            tags = operation.get("tags") or ["default"]
            for tag in tags:
                grouped.setdefault(str(tag), []).append((method, path, operation))
    lines += ["## Contents", ""]
    for tag in sorted(grouped):
        lines.append(f"- [{tag}](#{_slug(tag)})")
    lines.append("")
    for tag in sorted(grouped):
        lines += [f"## {tag}", ""]
        for method, path, operation in grouped[tag]:
            lines.append(_operation_md(method, path, operation))
    schemas = (spec.get("components") or {}).get("schemas") or {}
    if schemas:
        lines += ["## Schemas", "", "| Name | Summary |", "|---|---|"]
        for name in sorted(schemas):
            lines.append(f"| {name} | {_schema_summary(schemas[name])} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_split(spec, output_dir):
    spec = spec or {}
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    info = spec.get("info") or {}
    grouped = {}
    for path in sorted(spec.get("paths") or {}):
        item = spec["paths"][path] or {}
        for method in ("get", "post", "put", "patch", "delete", "head", "options"):
            operation = item.get(method)
            if not operation:
                continue
            for tag in operation.get("tags") or ["default"]:
                grouped.setdefault(str(tag), []).append((method, path, operation))
    index_lines = [f"# {info.get('title', 'API')} API Reference", ""]
    for tag in sorted(grouped):
        file_name = f"{_slug(tag)}.md"
        body = "\n".join(_operation_md(m, p, op) for m, p, op in grouped[tag])
        (out / file_name).write_text(f"# {tag}\n\n{body}", encoding="utf-8")
        index_lines.append(f"- [{tag}]({file_name})")
    (out / "index.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    return {"tags": sorted(grouped), "files": len(grouped) + 1}
