from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field

mcp = FastMCP("LabDocs", log_level="ERROR")

docs: dict[str, str] = {
    "report.pdf": (
        "The report details the state of a 20m "
        "condenser tower. It was inspected on "
        "March 14 and shows minor corrosion on "
        "the outer shell. The tower currently "
        "operates at 85% capacity with no "
        "structural issues found. Recommended "
        "actions: clean the cooling fins, check "
        "the pressure gauges, and re-inspect the "
        "shell in 30 days."
    ),
    "plan.md": (
        "The plan outlines the steps for the "
        "project's implementation. Phase one "
        "covers site survey and equipment "
        "inventory. Phase two covers installation "
        "of the condenser towers and piping. "
        "Phase three covers testing, calibration, "
        "and staff training. Phase four covers "
        "handover and a 60-day review period. "
        "Each phase ends with a checkpoint "
        "meeting and a signed sign-off."
    ),
    "spec.txt": (
        "These specifications define the technical "
        "requirements for the equipment. The "
        "condenser tower must be 20m tall with a "
        "maximum working pressure of 12 bar. All "
        "welds must pass a non-destructive test. "
        "Pumps must deliver at least 40 litres "
        "per second at full load. Electrical "
        "panels must meet IP54 protection. "
        "Delivery must finish within 90 days of "
        "order confirmation."
    ),
}


@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string.",
)
def read_doc_contents(
    doc_id: str = Field(
        description="The ID of the document to read."
    ),
) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document {doc_id} not found.")
    return docs[doc_id]


@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in the document's content with a new string.",
)
def edit_document(
    doc_id: str = Field(
        description="Id of the document that will be edited"
    ),
    old_str: str = Field(
        description="The text to replace. Must match exactly, including whitespace"
    ),
    new_str: str = Field(
        description="The new text to insert in place of the old text"
    ),
) -> None:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    docs[doc_id] = docs[doc_id].replace(
        old_str, new_str
    )


@mcp.resource(
    "docs://documents",
    mime_type="application/json",
)
def list_docs() -> list[str]:
    return list(docs.keys())


@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain",
)
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]


@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format.",
)
def format_document(
    doc_id: str = Field(
        description="Id of the document to format"
    ),
) -> list[base.Message]:
    prompt = (
        "Your goal is to reformat a document to be "
        "written with markdown syntax.\n\n"
        "The id of the document you need to "
        "reformat is:\n"
        f"<document_id>\n{doc_id}\n</document_id>\n\n"
        "Add in headers, bullet points, tables, etc "
        "as necessary. Feel free to add in extra text, "
        "but don't change the meaning of the report.\n"
        "Use the 'edit_document' tool to edit the "
        "document. After the document has been edited, "
        "respond with the final version of the doc. "
        "Don't explain your changes."
    )
    return [base.UserMessage(prompt)]


if __name__ == "__main__":
    mcp.run(transport="stdio")
