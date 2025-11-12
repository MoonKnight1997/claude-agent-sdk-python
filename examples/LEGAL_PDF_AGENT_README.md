# Legal PDF Extraction Agent

A specialized Claude Agent SDK example that extracts text from legal PDF documents and produces clean, well-formatted markdown files ready for LLM analysis.

## Overview

This agent combines:
- **Custom PDF extraction tool** - Extracts raw text from PDF files using PyPDF
- **Legal document processing agent** - AI-powered cleaning and formatting
- **Standardized workflow** - Follows legal document naming conventions

## Features

✓ **PDF Text Extraction** - Extracts text and metadata from PDF files
✓ **Intelligent Cleaning** - Removes headers, footers, page numbers, and artifacts
✓ **OCR Error Correction** - Fixes common OCR mistakes automatically
✓ **Structure Preservation** - Maintains sections, headings, and logical flow
✓ **Markdown Output** - Produces clean, formatted markdown for LLM processing
✓ **Legal Document Support** - Specialized for tribunal documents, evidence, correspondence, etc.
✓ **Metadata Preservation** - Includes document metadata and extraction info

## Installation

### 1. Install Dependencies

```bash
# Install the SDK and PDF processing library
pip install claude-agent-sdk
pip install "claude-agent-sdk[pdf]"  # Installs pypdf

# Or install pypdf separately
pip install pypdf>=3.0.0

# Optional: For creating test PDFs
pip install reportlab
```

### 2. Verify Claude Code Installation

```bash
# Make sure Claude Code is installed
npm install -g @anthropic-ai/claude-code

# Or use the local Claude CLI
# See: https://docs.anthropic.com/claude-code
```

## File Naming Convention

The agent expects and preserves this naming pattern for legal documents:

```
[CATEGORY]_[DATE]_[DESCRIPTION]_[VERSION].pdf
```

### Supported Categories

| Prefix | Description | Example |
|--------|-------------|---------|
| `CASE_` | Core tribunal documents (ET1, ET3, tribunal orders, judgments) | `CASE_20240115_judgment_v1.pdf` |
| `EVID_` | Evidence documents (contracts, policies, emails, records) | `EVID_20240110_employment_contract_v2.pdf` |
| `CORR_` | Correspondence (letters, emails with parties or tribunal) | `CORR_20240120_solicitor_letter_v1.pdf` |
| `HEAR_` | Hearing-related documents (hearing notices, case management orders) | `HEAR_20240201_notice_v1.pdf` |
| `SUBM_` | Submissions and drafts (witness statements, skeleton arguments) | `SUBM_20240125_witness_statement_v3.pdf` |
| `LEGAL_` | Legal research (case summaries, legislation notes) | `LEGAL_20240115_case_law_review_v1.pdf` |
| `NOTES_` | Personal notes, strategy documents, planning documents | `NOTES_20240118_case_strategy_v2.pdf` |

**Output**: The agent automatically converts `.pdf` to `.md` while preserving the rest of the filename.

## Usage

### Quick Start (with test PDF)

```bash
# Run the simple example (creates a test PDF and processes it)
python examples/legal_pdf_simple_example.py
```

### Process Your Own PDF

```bash
# Process any PDF file
python examples/legal_pdf_extraction_agent.py <path_to_pdf>

# Example
python examples/legal_pdf_extraction_agent.py CASE_20240115_tribunal_judgment_v1.pdf
```

### Programmatic Use

```python
import asyncio
from legal_pdf_extraction_agent import process_pdf_with_agent

async def main():
    # Process a PDF file
    output_path = await process_pdf_with_agent("CASE_20240115_judgment_v1.pdf")
    print(f"Output saved to: {output_path}")

asyncio.run(main())
```

## How It Works

### 1. PDF Extraction Tool

The agent uses a custom MCP tool (`extract_pdf_text`) that:
- Reads PDF files using PyPDF library
- Extracts text from all pages
- Captures PDF metadata (title, author, dates, etc.)
- Returns structured content with page markers

### 2. Document Processing Agent

The legal document processor agent:
- Receives the raw extracted text
- Applies intelligent cleaning rules:
  - Removes page numbers, headers, footers
  - Fixes OCR errors
  - Standardizes formatting
  - Converts tables to markdown
  - Normalizes spacing
- Preserves:
  - Document structure and hierarchy
  - Legal terminology
  - Key metadata
  - Substantive content
- Outputs clean markdown

### 3. Workflow

```mermaid
graph LR
    A[PDF File] --> B[extract_pdf_text Tool]
    B --> C[Raw Text + Metadata]
    C --> D[Legal Doc Agent]
    D --> E[Clean Markdown]
    E --> F[Output File]
```

## Agent Architecture

### Custom Tool Definition

```python
@tool("extract_pdf_text", "Extract raw text content from a PDF file", {"file_path": str})
async def extract_pdf_text(args: dict[str, Any]) -> dict[str, Any]:
    # Extracts text using PyPDF
    # Returns structured content with metadata
    ...
```

### Agent Definition

```python
options = ClaudeAgentOptions(
    agents={
        "legal-doc-processor": AgentDefinition(
            description="Legal document extraction and cleaning specialist",
            prompt=LEGAL_DOCUMENT_AGENT_PROMPT,
            tools=["mcp__pdf__extract_pdf_text", "Read", "Write"],
            model="sonnet",
        ),
    },
    mcp_servers={"pdf": pdf_extractor},
    allowed_tools=["mcp__pdf__extract_pdf_text", "Read", "Write"],
    permission_mode="acceptEdits",  # Auto-accept file writes
)
```

## Output Format

The agent produces markdown files with this structure:

```markdown
---
Document Type: Employment Tribunal Judgment
Source File: CASE_20240115_tribunal_judgment_v1.pdf
Extraction Date: 2024-01-20
Category: CASE
---

# EMPLOYMENT TRIBUNAL JUDGMENT

**Case Number:** ET/2024/0123
**Date:** 15 January 2024

## Claimant
Jane Smith

## Respondent
ABC Corporation Limited

## SUMMARY

The claimant alleges unfair dismissal and discrimination...

[... rest of document content ...]
```

## Cleaning Rules

The agent applies these cleaning transformations:

### Remove
- ❌ Page numbers (e.g., "Page 1 of 10")
- ❌ Headers and footers
- ❌ Watermarks
- ❌ Scanning artifacts
- ❌ Excessive whitespace

### Fix
- ✓ OCR errors (common mistakes)
- ✓ Inconsistent spacing
- ✓ Broken formatting

### Preserve
- ✓ Document structure
- ✓ Headings and sections
- ✓ Lists and tables
- ✓ Legal terminology
- ✓ Substantive content
- ✓ Key metadata

### Enhance
- ✓ Convert to proper markdown
- ✓ Add metadata section
- ✓ Improve readability
- ✓ Standardize formatting

## Examples

### Input PDF Content (Raw)
```
                EMPLOYMENT TRIBUNAL JUDGMENT

Case Number: ET/2024/0123                        Page 1 of 2
Date: 15 January 2024

Claimant: Jane Smith

_______________________________________________________________

                        SUMMARY

The claimant alleges unfair dismissal...

                                                  Page 1 of 2
```

### Output Markdown (Cleaned)
```markdown
---
Document Type: Employment Tribunal Judgment
Source File: CASE_20240115_tribunal_judgment_v1.pdf
Extraction Date: 2024-01-20
Category: CASE
---

# EMPLOYMENT TRIBUNAL JUDGMENT

**Case Number:** ET/2024/0123
**Date:** 15 January 2024

## Claimant
Jane Smith

## SUMMARY

The claimant alleges unfair dismissal...
```

## Advanced Usage

### Custom Processing

You can extend the agent by modifying the system prompt or adding new tools:

```python
# Customize the agent prompt
CUSTOM_PROMPT = """Your custom instructions here..."""

options = ClaudeAgentOptions(
    agents={
        "custom-processor": AgentDefinition(
            description="Custom document processor",
            prompt=CUSTOM_PROMPT,
            tools=["mcp__pdf__extract_pdf_text", "Read", "Write"],
        ),
    },
    # ... rest of configuration
)
```

### Batch Processing

```python
import asyncio
from pathlib import Path
from legal_pdf_extraction_agent import process_pdf_with_agent

async def batch_process(pdf_directory: str):
    """Process all PDFs in a directory."""
    pdf_files = Path(pdf_directory).glob("*.pdf")

    for pdf_file in pdf_files:
        print(f"Processing: {pdf_file}")
        await process_pdf_with_agent(str(pdf_file))

    print("Batch processing complete!")

asyncio.run(batch_process("./legal_documents"))
```

## Troubleshooting

### PyPDF Not Installed
```
Error: PyPDF not installed. Install with: pip install pypdf
```
**Solution:** `pip install pypdf>=3.0.0`

### Claude Code Not Found
```
CLINotFoundError: Claude Code not installed
```
**Solution:** `npm install -g @anthropic-ai/claude-code`

### File Not Found
```
Error: File not found: <path>
```
**Solution:** Check the file path and ensure the PDF exists

### Output File Not Created
**Solution:**
- Check file permissions in the output directory
- Ensure `permission_mode="acceptEdits"` is set
- Check agent logs for errors

## Technical Details

### Dependencies
- `claude-agent-sdk>=0.1.0` - Claude Agent SDK
- `pypdf>=3.0.0` - PDF text extraction
- `anyio>=4.0.0` - Async I/O (included with SDK)

### Performance
- Small PDFs (1-10 pages): ~5-15 seconds
- Medium PDFs (11-50 pages): ~15-45 seconds
- Large PDFs (50+ pages): ~1-3 minutes

### Cost Estimation
- Typical legal document (20 pages): ~$0.01-0.05 USD
- Depends on Claude model and document complexity

## Contributing

This is an example implementation. Feel free to:
- Extend the cleaning rules
- Add support for more document types
- Improve OCR error correction
- Add additional output formats

## License

MIT License - See main repository LICENSE file

## Related

- [Claude Agent SDK Documentation](https://docs.anthropic.com/claude-code/sdk)
- [MCP Servers](https://docs.anthropic.com/claude-code/mcp)
- [Agent Definitions](https://docs.anthropic.com/claude-code/agents)

## Support

For issues or questions:
- SDK Issues: https://github.com/anthropics/claude-agent-sdk-python/issues
- Documentation: https://docs.anthropic.com/claude-code
