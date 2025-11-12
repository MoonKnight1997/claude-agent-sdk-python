#!/usr/bin/env python3
"""Legal PDF Extraction Agent.

This agent extracts text from legal PDF documents and produces clean,
well-formatted markdown files ready for LLM analysis.

Features:
- Extracts text from PDF files using PyPDF
- Cleans and formats content according to legal document standards
- Preserves document structure and metadata
- Follows specific naming conventions for legal documents
- Removes artifacts (page numbers, headers, footers, watermarks)
- Fixes OCR errors and standardizes formatting

File Naming Convention:
Source PDFs follow this pattern: [CATEGORY][DATE][DESCRIPTION]_[VERSION]

Category Prefixes:
- CASE_ - Core tribunal documents (ET1, ET3, tribunal orders, judgments)
- EVID_ - Evidence documents (contracts, policies, emails, records)
- CORR_ - Correspondence (letters, emails with parties or tribunal)
- HEAR_ - Hearing-related documents (hearing notices, case management orders)
- SUBM_ - Submissions and drafts (witness statements, skeleton arguments)
- LEGAL_ - Legal research (case summaries, legislation notes)
- NOTES_ - Personal notes, strategy documents, planning documents

Usage:
    python examples/legal_pdf_extraction_agent.py <pdf_file_path>

Example:
    python examples/legal_pdf_extraction_agent.py CASE_20240115_tribunal_judgment_v1.pdf
    # Output: CASE_20240115_tribunal_judgment_v1.md
"""

import asyncio
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    create_sdk_mcp_server,
    tool,
)


# PDF extraction tool
@tool(
    "extract_pdf_text",
    "Extract raw text content from a PDF file",
    {"file_path": str},
)
async def extract_pdf_text(args: dict[str, Any]) -> dict[str, Any]:
    """Extract text from a PDF file using PyPDF."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return {
            "content": [
                {
                    "type": "text",
                    "text": "Error: PyPDF not installed. Install with: pip install pypdf",
                }
            ],
            "is_error": True,
        }

    file_path = args["file_path"]

    try:
        # Validate file exists
        pdf_path = Path(file_path)
        if not pdf_path.exists():
            return {
                "content": [
                    {"type": "text", "text": f"Error: File not found: {file_path}"}
                ],
                "is_error": True,
            }

        if not pdf_path.suffix.lower() == ".pdf":
            return {
                "content": [
                    {"type": "text", "text": f"Error: File is not a PDF: {file_path}"}
                ],
                "is_error": True,
            }

        # Extract text from PDF
        reader = PdfReader(str(pdf_path))
        text_parts = []

        # Extract metadata
        metadata = reader.metadata
        if metadata:
            text_parts.append("=== PDF METADATA ===")
            if metadata.title:
                text_parts.append(f"Title: {metadata.title}")
            if metadata.author:
                text_parts.append(f"Author: {metadata.author}")
            if metadata.subject:
                text_parts.append(f"Subject: {metadata.subject}")
            if metadata.creator:
                text_parts.append(f"Creator: {metadata.creator}")
            if metadata.creation_date:
                text_parts.append(f"Creation Date: {metadata.creation_date}")
            text_parts.append("")

        # Extract text from all pages
        text_parts.append(f"=== DOCUMENT CONTENT ({len(reader.pages)} pages) ===\n")

        for page_num, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text()
            if page_text and page_text.strip():
                text_parts.append(f"--- Page {page_num} ---")
                text_parts.append(page_text)
                text_parts.append("")

        extracted_text = "\n".join(text_parts)

        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Successfully extracted {len(reader.pages)} pages from {pdf_path.name}\n\n{extracted_text}",
                }
            ]
        }

    except Exception as e:
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Error extracting PDF: {type(e).__name__}: {e}",
                }
            ],
            "is_error": True,
        }


def parse_filename(pdf_filename: str) -> dict[str, str]:
    """Parse legal document filename to extract components.

    Args:
        pdf_filename: Filename in format [CATEGORY][DATE][DESCRIPTION]_[VERSION].pdf

    Returns:
        Dictionary with category, date, description, version, and output filename
    """
    # Remove .pdf extension
    name_without_ext = pdf_filename.replace(".pdf", "").replace(".PDF", "")

    # Try to match the naming pattern
    pattern = r"^(CASE|EVID|CORR|HEAR|SUBM|LEGAL|NOTES)_(.+?)_([^_]+)_(.+?)$"
    match = re.match(pattern, name_without_ext)

    if match:
        category, date, description, version = match.groups()
        return {
            "category": category,
            "date": date,
            "description": description,
            "version": version,
            "output_filename": f"{name_without_ext}.md",
        }

    # Fallback if pattern doesn't match
    return {
        "category": "UNKNOWN",
        "date": "",
        "description": name_without_ext,
        "version": "",
        "output_filename": f"{name_without_ext}.md",
    }


LEGAL_DOCUMENT_AGENT_PROMPT = """You are a legal document processing assistant specialized in extracting and cleaning PDF content for LLM analysis.

Your task is to take raw PDF text content and produce a clean, well-formatted markdown document.

## Cleaning Requirements

1. **Remove artifacts**: Page numbers, headers, footers, watermarks, and scanning artifacts
2. **Preserve structure**: Maintain sections, headings, lists, and logical flow
3. **Standardize formatting**: Use proper markdown syntax (headings, bold, italics, lists)
4. **Fix OCR errors**: Correct obvious optical character recognition mistakes while preserving original meaning
5. **Handle tables**: Convert to markdown table format or clear list format
6. **Normalize spacing**: Remove excessive blank lines; maintain single line breaks between logical sections
7. **Preserve key metadata**: Include document title, date, parties, or other relevant identifying information at the top
8. **Flag uncertainties**: Use [?] for unreadable text and note the issue

## Output Format

Start with a metadata section in this format:

```markdown
---
Document Type: [Type of legal document]
Source File: [Original filename]
Extraction Date: [Date extracted]
Category: [Document category]
---

# [Document Title]

[Rest of content...]
```

Use clear heading hierarchy (# ## ###) to structure the document.
Ensure the text flows naturally and is ready for LLM analysis.
Preserve legal terminology and formatting conventions.

## Important Rules

- Do NOT add your own commentary or interpretation
- Do NOT modify the legal content or meaning
- Do NOT add information that wasn't in the source
- DO fix obvious typos and OCR errors
- DO improve formatting for readability
- DO preserve all substantive legal content

When you receive the extracted text, clean and format it according to these guidelines."""


async def process_pdf_with_agent(pdf_path: str) -> str:
    """Process a PDF file using the legal document extraction agent.

    Args:
        pdf_path: Path to the PDF file to process

    Returns:
        Path to the generated markdown file
    """
    # Parse filename
    pdf_filename = Path(pdf_path).name
    file_info = parse_filename(pdf_filename)

    # Create the PDF extraction server
    pdf_extractor = create_sdk_mcp_server(
        name="pdf_tools",
        version="1.0.0",
        tools=[extract_pdf_text],
    )

    # Create agent definition for legal document processing
    options = ClaudeAgentOptions(
        mcp_servers={"pdf": pdf_extractor},
        allowed_tools=[
            "mcp__pdf__extract_pdf_text",
            "Read",
            "Write",
        ],
        agents={
            "legal-doc-processor": AgentDefinition(
                description="Legal document extraction and cleaning specialist",
                prompt=LEGAL_DOCUMENT_AGENT_PROMPT,
                tools=[
                    "mcp__pdf__extract_pdf_text",
                    "Read",
                    "Write",
                ],
                model="sonnet",
            ),
        },
        permission_mode="acceptEdits",  # Auto-accept file writes
    )

    output_filename = file_info["output_filename"]
    output_path = Path(pdf_path).parent / output_filename

    # Construct prompt for the agent
    prompt = f"""Use the legal-doc-processor agent to process this PDF file:

File: {pdf_path}
Output file: {output_path}

Category: {file_info['category']}
Date: {file_info['date']}
Description: {file_info['description']}
Version: {file_info['version']}

Steps:
1. Use the extract_pdf_text tool to extract raw text from the PDF
2. Clean and format the text according to legal document standards
3. Write the cleaned content to {output_path}
4. Confirm the file was created successfully

The output should be a well-formatted markdown file ready for LLM analysis."""

    print(f"Processing PDF: {pdf_path}")
    print(f"Output will be saved to: {output_path}")
    print("=" * 60)

    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)

        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(f"Agent: {block.text}")
                    elif isinstance(block, ToolUseBlock):
                        print(f"Using tool: {block.name}")
            elif isinstance(message, ResultMessage):
                if message.total_cost_usd:
                    print(f"\nProcessing cost: ${message.total_cost_usd:.6f}")

    print("=" * 60)

    if output_path.exists():
        print(f"✓ Successfully created: {output_path}")
        print(f"✓ File size: {output_path.stat().st_size} bytes")
        return str(output_path)
    else:
        print(f"✗ Failed to create output file: {output_path}")
        return ""


async def main():
    """Main entry point for the legal PDF extraction agent."""
    if len(sys.argv) < 2:
        print("Usage: python legal_pdf_extraction_agent.py <pdf_file_path>")
        print("\nExample:")
        print(
            "  python legal_pdf_extraction_agent.py CASE_20240115_tribunal_judgment_v1.pdf"
        )
        print("\nSupported categories:")
        print("  CASE_  - Core tribunal documents")
        print("  EVID_  - Evidence documents")
        print("  CORR_  - Correspondence")
        print("  HEAR_  - Hearing-related documents")
        print("  SUBM_  - Submissions and drafts")
        print("  LEGAL_ - Legal research")
        print("  NOTES_ - Personal notes and planning")
        sys.exit(1)

    pdf_path = sys.argv[1]

    if not Path(pdf_path).exists():
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)

    try:
        output_path = await process_pdf_with_agent(pdf_path)
        if output_path:
            print("\n✓ Processing complete!")
        else:
            print("\n✗ Processing failed")
            sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
