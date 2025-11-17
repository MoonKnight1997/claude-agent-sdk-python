"""Custom SDK MCP tools for Employment Tribunal document generation."""

import json
from typing import Any

from claude_agent_sdk import create_sdk_mcp_server, tool

from .templates import (
    CORE_PRINCIPLES,
    get_document_guidelines,
    get_template,
)
from .types import DocumentType


@tool(
    "get_document_template",
    "Get the template for a specific employment tribunal document type",
    {"document_type": str},
)
async def get_document_template_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Get the template for a specific document type."""
    try:
        doc_type_str = args["document_type"]
        doc_type = DocumentType(doc_type_str)
        template = get_template(doc_type)
        guidelines = get_document_guidelines(doc_type)

        result = f"""
DOCUMENT TYPE: {doc_type.value.upper().replace('_', ' ')}

{CORE_PRINCIPLES}

{guidelines}

{template}
"""
        return {"content": [{"type": "text", "text": result}]}
    except ValueError:
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Error: Invalid document type '{args['document_type']}'. Valid types are: {', '.join([t.value for t in DocumentType])}",
                }
            ],
            "is_error": True,
        }
    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Error: {str(e)}"}],
            "is_error": True,
        }


@tool(
    "validate_document",
    "Validate an employment tribunal document against best practices",
    {"document_type": str, "document_content": str},
)
async def validate_document_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Validate a document against employment tribunal best practices."""
    try:
        doc_type_str = args["document_type"]
        doc_type = DocumentType(doc_type_str)
        content = args["document_content"]

        # Validation checks
        issues = []
        warnings = []
        suggestions = []

        # Check 1: Length check (for ET1)
        if doc_type == DocumentType.ET1:
            word_count = len(content.split())
            if word_count > 3000:  # Approximately 10 pages
                warnings.append(
                    f"Document is approximately {word_count} words. ET1 forms should typically be under 3000 words (10 pages)."
                )

        # Check 2: Date formatting
        import re

        vague_dates = re.findall(
            r"\b(around|approximately|sometime|roughly)\s+(?:in\s+)?(?:January|February|March|April|May|June|July|August|September|October|November|December|\d{4})",
            content,
            re.IGNORECASE,
        )
        if vague_dates:
            issues.append(
                f"Found {len(vague_dates)} vague date reference(s). Use specific dates (DD/MM/YYYY) wherever possible."
            )
            suggestions.append(
                "Replace vague dates like 'around January 2023' with specific dates like '15/01/2023' or 'between 10/01/2023 and 20/01/2023'."
            )

        # Check 3: Evidence references
        bundle_refs = re.findall(r"\b[A-Z]/\d+", content)
        if doc_type in [
            DocumentType.WITNESS_STATEMENT,
            DocumentType.CHRONOLOGY,
            DocumentType.POSITION_STATEMENT,
        ]:
            if len(bundle_refs) < 5:
                warnings.append(
                    f"Only found {len(bundle_refs)} evidence bundle reference(s). Consider adding more documentary evidence references."
                )
                suggestions.append(
                    "Reference specific documents in the bundle (e.g., 'B/123') to support factual assertions."
                )

        # Check 4: Emotional language
        emotional_words = re.findall(
            r"\b(appalling|outrageous|disgraceful|shocking|terrible|awful|horrible|devastating|traumatic)\b",
            content,
            re.IGNORECASE,
        )
        if emotional_words:
            warnings.append(
                f"Found potentially emotional or hyperbolic language: {', '.join(set(w.lower() for w in emotional_words))}"
            )
            suggestions.append(
                "Use neutral, factual language. Let the facts speak for themselves rather than using emotive descriptions."
            )

        # Check 5: Legal test elements (for position statements)
        if doc_type == DocumentType.POSITION_STATEMENT:
            if "legal test" not in content.lower() and "legal framework" not in content.lower():
                issues.append(
                    "Position statement should explicitly address the legal test for each claim."
                )
                suggestions.append(
                    "Add a section on the legal framework and show how the facts satisfy each element of the legal test."
                )

        # Check 6: Numbered paragraphs
        if doc_type in [
            DocumentType.WITNESS_STATEMENT,
            DocumentType.POSITION_STATEMENT,
        ]:
            numbered_paras = re.findall(r"^\s*\d+\.", content, re.MULTILINE)
            if len(numbered_paras) < 5:
                suggestions.append(
                    "Consider using numbered paragraphs for easier cross-reference during hearings."
                )

        # Check 7: Schedule of Loss calculations
        if doc_type == DocumentType.SCHEDULE_OF_LOSS:
            if "£" not in content:
                issues.append(
                    "Schedule of Loss must include specific monetary amounts."
                )
            if "evidence:" not in content.lower() and "evidenced by" not in content.lower():
                warnings.append(
                    "Ensure all figures in Schedule of Loss are supported by evidence references."
                )

        # Compile validation report
        validation_report = []
        validation_report.append(
            f"VALIDATION REPORT: {doc_type.value.upper().replace('_', ' ')}"
        )
        validation_report.append("=" * 60)

        if not issues and not warnings and not suggestions:
            validation_report.append("\n✓ Document passes all validation checks.")
        else:
            if issues:
                validation_report.append("\nISSUES (should be addressed):")
                for i, issue in enumerate(issues, 1):
                    validation_report.append(f"  {i}. {issue}")

            if warnings:
                validation_report.append("\nWARNINGS (consider reviewing):")
                for i, warning in enumerate(warnings, 1):
                    validation_report.append(f"  {i}. {warning}")

            if suggestions:
                validation_report.append("\nSUGGESTIONS (best practices):")
                for i, suggestion in enumerate(suggestions, 1):
                    validation_report.append(f"  {i}. {suggestion}")

        validation_report.append("\n" + "=" * 60)
        validation_report.append("Remember the 5 key principles:")
        validation_report.append("1. Clear chronology and facts")
        validation_report.append("2. Direct engagement with the legal test")
        validation_report.append("3. Documentary evidence references")
        validation_report.append("4. Proportionate detail")
        validation_report.append("5. Professional tone and structure")

        return {"content": [{"type": "text", "text": "\n".join(validation_report)}]}

    except ValueError:
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Error: Invalid document type '{args['document_type']}'. Valid types are: {', '.join([t.value for t in DocumentType])}",
                }
            ],
            "is_error": True,
        }
    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Error during validation: {str(e)}"}],
            "is_error": True,
        }


@tool(
    "format_evidence_reference",
    "Format an evidence reference in the standard tribunal format",
    {"bundle_letter": str, "page_number": int, "description": str},
)
async def format_evidence_reference_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Format an evidence reference in standard tribunal format."""
    try:
        bundle_letter = args["bundle_letter"].upper()
        page_number = args["page_number"]
        description = args["description"]

        reference = f"{description} (Bundle {bundle_letter}/{page_number})"
        short_ref = f"{bundle_letter}/{page_number}"

        result = f"""
FORMATTED EVIDENCE REFERENCE:

Full reference: {reference}
Short reference: {short_ref}

Usage examples:
- In narrative: "As shown in {reference}, the claimant was..."
- In chronology: "{description} - {short_ref}"
- In witness statement: "This is evidenced by {reference}."
"""
        return {"content": [{"type": "text", "text": result}]}

    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"Error formatting reference: {str(e)}"}
            ],
            "is_error": True,
        }


@tool(
    "organize_chronology",
    "Organize case events into chronological order",
    {"events": str},  # JSON string of events
)
async def organize_chronology_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Organize events in chronological order."""
    try:
        events_data = json.loads(args["events"])

        # Sort events by date
        from datetime import datetime

        def parse_date(date_str: str) -> datetime:
            """Parse date from various formats."""
            for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"]:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            # If all parsing fails, return a very old date to put at bottom
            return datetime(1900, 1, 1)

        sorted_events = sorted(events_data, key=lambda x: parse_date(x.get("date", "")))

        # Format as chronology
        chronology_lines = ["CHRONOLOGY OF KEY EVENTS", "=" * 60, ""]

        for i, event in enumerate(sorted_events, 1):
            date = event.get("date", "Date unknown")
            description = event.get("description", "")
            evidence = event.get("evidence", "")
            significance = event.get("significance", "")

            chronology_lines.append(f"{i}. {date}")
            chronology_lines.append(f"   {description}")
            if evidence:
                chronology_lines.append(f"   Evidence: {evidence}")
            if significance:
                chronology_lines.append(f"   Significance: {significance}")
            chronology_lines.append("")

        return {"content": [{"type": "text", "text": "\n".join(chronology_lines)}]}

    except json.JSONDecodeError:
        return {
            "content": [
                {
                    "type": "text",
                    "text": "Error: Events must be provided as valid JSON. Example format: [{\"date\": \"2023-01-15\", \"description\": \"Event description\", \"evidence\": \"B/123\", \"significance\": \"Why it matters\"}]",
                }
            ],
            "is_error": True,
        }
    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Error organizing chronology: {str(e)}"}],
            "is_error": True,
        }


@tool(
    "calculate_loss",
    "Calculate financial loss for Schedule of Loss",
    {
        "weekly_net_wage": float,
        "weeks_of_loss": int,
        "earnings_in_mitigation": float,
        "benefits_received": float,
    },
)
async def calculate_loss_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Calculate loss for Schedule of Loss."""
    try:
        weekly_wage = args["weekly_net_wage"]
        weeks = args["weeks_of_loss"]
        mitigation = args.get("earnings_in_mitigation", 0.0)
        benefits = args.get("benefits_received", 0.0)

        gross_loss = weekly_wage * weeks
        net_loss = gross_loss - mitigation - benefits

        calculation = f"""
LOSS CALCULATION:

Net weekly wage:                    £{weekly_wage:,.2f}
Weeks of loss:                      {weeks} weeks
Gross loss:                         £{gross_loss:,.2f}

Less: Earnings in mitigation        £{mitigation:,.2f}
Less: Benefits received             £{benefits:,.2f}

NET LOSS:                           £{net_loss:,.2f}

Note: Benefits received will typically be recouped by DWP/HMRC, but must be deducted from the award.
"""
        return {"content": [{"type": "text", "text": calculation}]}

    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Error calculating loss: {str(e)}"}],
            "is_error": True,
        }


@tool(
    "check_legal_test",
    "Check if document addresses all elements of a legal test",
    {"claim_type": str, "document_content": str},
)
async def check_legal_test_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Check if document addresses required legal test elements."""
    try:
        claim_type = args["claim_type"].lower()
        content = args["document_content"].lower()

        # Define legal test elements for different claim types
        legal_tests = {
            "unfair_dismissal": [
                "dismissal occurred",
                "reason for dismissal",
                "potentially fair reason",
                "s.98(4) or section 98(4)",
                "reasonable investigation",
                "range of reasonable responses",
            ],
            "disability_discrimination": [
                "disability",
                "s.6 or section 6",
                "substantial disadvantage",
                "knowledge",
                "reasonable adjustment",
                "provision, criterion or practice",
            ],
            "discrimination": [
                "protected characteristic",
                "less favourable treatment",
                "comparator",
                "reason why",
                "burden of proof",
            ],
            "wrongful_dismissal": [
                "breach of contract",
                "notice period",
                "payment in lieu",
                "contractual entitlement",
            ],
        }

        # Get relevant test
        test_elements = legal_tests.get(
            claim_type, ["legal test", "statutory provision", "case law"]
        )

        # Check which elements are addressed
        addressed = []
        missing = []

        for element in test_elements:
            if element in content:
                addressed.append(element)
            else:
                missing.append(element)

        # Generate report
        report_lines = [
            f"LEGAL TEST CHECK: {claim_type.upper().replace('_', ' ')}",
            "=" * 60,
            "",
        ]

        if addressed:
            report_lines.append("✓ Elements addressed:")
            for elem in addressed:
                report_lines.append(f"  - {elem}")
            report_lines.append("")

        if missing:
            report_lines.append("✗ Elements potentially missing:")
            for elem in missing:
                report_lines.append(f"  - {elem}")
            report_lines.append("")
            report_lines.append(
                "Ensure document explicitly addresses all elements of the legal test."
            )
        else:
            report_lines.append("✓ All key elements appear to be addressed.")

        report_lines.append("")
        report_lines.append(
            "Note: This is an automated check. Review carefully to ensure each element"
        )
        report_lines.append("is substantively addressed with supporting facts and evidence.")

        return {"content": [{"type": "text", "text": "\n".join(report_lines)}]}

    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Error checking legal test: {str(e)}"}],
            "is_error": True,
        }


# Create the employment tribunal MCP server
def create_employment_tribunal_server():
    """Create the employment tribunal MCP server with all tools."""
    return create_sdk_mcp_server(
        name="employment_tribunal",
        version="1.0.0",
        tools=[
            get_document_template_tool,
            validate_document_tool,
            format_evidence_reference_tool,
            organize_chronology_tool,
            calculate_loss_tool,
            check_legal_test_tool,
        ],
    )
