import json

from doc_openapi_markdown import render_openapi, render_split
from doc_openapi_markdown.cli import main

SPEC = {
    "openapi": "3.1.0",
    "info": {"title": "Pet API", "version": "1.0"},
    "paths": {
        "/pets": {
            "get": {
                "summary": "List pets",
                "tags": ["pets"],
                "parameters": [{"name": "limit", "in": "query", "schema": {"type": "integer"}}],
                "responses": {
                    "200": {
                        "description": "ok",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "array",
                                    "items": {"$ref": "#/components/schemas/Pet"},
                                }
                            }
                        },
                    }
                },
            },
            "post": {
                "summary": "Create pet",
                "tags": ["pets"],
                "requestBody": {
                    "content": {
                        "application/json": {"schema": {"$ref": "#/components/schemas/Pet"}}
                    }
                },
                "responses": {"201": {"description": "created"}},
            },
        }
    },
    "components": {
        "schemas": {"Pet": {"type": "object", "properties": {"name": {"type": "string"}}}}
    },
}


def test_render_single_and_split(tmp_path):
    md = render_openapi(SPEC)
    assert "# Pet API v1.0" in md
    assert "## GET /pets" in md
    assert "| limit | query |" in md
    assert "array of Pet" in md
    result = render_split(SPEC, tmp_path / "docs")
    assert result["tags"] == ["pets"]
    assert (tmp_path / "docs" / "index.md").exists()


def test_cli(tmp_path, capsys):
    spec = tmp_path / "openapi.json"
    spec.write_text(json.dumps(SPEC))
    assert main([str(spec)]) == 0
    assert "List pets" in capsys.readouterr().out
