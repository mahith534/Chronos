import asyncio
import json

from mcp import Client

from mcp_server.server import DOCUMENTS, server

V1 = {"source_id": "library_x", "version": "v1"}


def call(tool, arguments):
    async def run():
        async with Client(server) as client:  # in-process: no subprocess needed
            return await client.call_tool(tool, arguments)

    return asyncio.run(run())


def test_lists_documents_but_not_labels():
    documents = call("list_documents", {}).structured_content["result"]
    assert V1 in documents
    assert not any("labels" in document["version"] for document in documents)


def test_reads_a_document():
    text = call("read_document", V1).structured_content["text"]
    assert text == (DOCUMENTS / "library_x" / "v1.txt").read_text(encoding="utf-8")


def test_checks_claims_one_by_one():
    good = json.loads((DOCUMENTS / "library_x" / "v1.labels.json").read_text(encoding="utf-8"))[0]
    invented = {**good, "quote": "Library X 1.0 supports Python 3.12."}
    malformed = {"subject": "Library X"}

    result = call("check_claims", {**V1, "proposals": [good, invented, malformed]})

    assert not result.is_error
    assert [claim["object"] for claim in result.structured_content["claims"]] == ["3.9"]
    assert len(result.structured_content["rejections"]) == 2


def test_cannot_read_files_outside_the_document_list():
    for source_id, version in [("library_x", "v1.labels"), ("../..", "README"), ("library_x", "../../../PRD")]:
        assert call("read_document", {"source_id": source_id, "version": version}).is_error
