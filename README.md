# doc-openapi-markdown

Renders OpenAPI 3.x specs into clean single-page or per-tag multi-file Markdown API reference docs. Built with Python for document parsing, diffing, and publishing, it is designed to run locally and be exercised entirely offline in tests.

## Problem

API references should be readable without a renderer daemon. This generator turns spec JSON into stable Markdown with parameter/response tables and schema summaries.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Render a single-page reference:

```bash
doc-openapi-markdown openapi.json --output API.md
```

3. Split per tag into a directory:

```bash
doc-openapi-markdown openapi.json --split --output docs/
```

## Architecture

Operations group by tag with contents links; parameters, request bodies, and responses render as tables. Schema summaries inline `$ref` names, arrays, and object properties. Components schemas get a closing table.

## Usage

```python
from doc_openapi_markdown import render_openapi

md = render_openapi(spec)
print(md[:200])
```

CLI flags: positional `spec`, `--output/-o`, and `--split` (per-tag files into the output directory).

## License

Apache-2.0. See [LICENSE](LICENSE).
