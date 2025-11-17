# Employment Tribunal Multi-Agent Tool

A comprehensive multi-agent system for preparing employment tribunal documents for claimants in the UK.

## Overview

This tool provides specialized AI agents for generating and editing six types of employment tribunal documents:

1. **ET1 Claim Form** - The initial claim form submitted to the tribunal
2. **Witness Statement** - First-person accounts from claimants and witnesses
3. **Chronology/Timeline** - Organized timeline of key events
4. **Schedule of Loss** - Detailed financial loss calculations
5. **List of Issues** - Legal issues the tribunal must determine
6. **Position Statement** - Legal arguments and advocacy document

## Five Key Principles

All documents generated follow these critical principles for employment tribunal proceedings:

1. **Clear chronology and facts** - Specific dates, times, and details in logical timeline
2. **Direct engagement with the legal test** - Explicitly showing how facts meet each legal element
3. **Documentary evidence references** - Citing bundle references (e.g., B/123) throughout
4. **Proportionate detail** - Comprehensive yet readable, all material facts without overwhelming
5. **Professional tone and structure** - Neutral language, clear headings, numbered paragraphs

## Quick Start

### Installation

```bash
# Ensure you have the Claude Agent SDK installed
pip install claude-agent-sdk

# The employment tribunal package is included in the SDK
```

### Basic Usage

```python
import asyncio
from claude_agent_sdk.employment_tribunal import (
    EmploymentTribunalCoordinator,
    DocumentType,
)

async def generate_et1():
    # Create coordinator
    coordinator = EmploymentTribunalCoordinator(
        permission_mode="acceptEdits"  # Auto-approve file writes
    )

    # Provide case details
    case_details = """
    Claimant: Jane Doe
    Respondent: ABC Corporation Ltd
    Claim Type: Disability Discrimination
    Employment: 01/01/2020 to 15/06/2023

    [Include detailed facts, timeline, evidence references, etc.]
    """

    # Generate ET1
    async for message in coordinator.generate_document(
        document_type=DocumentType.ET1,
        case_details=case_details,
        output_file="et1_claim.txt"
    ):
        print(message)

asyncio.run(generate_et1())
```

### Using Convenience Functions

```python
from claude_agent_sdk.employment_tribunal import generate_et1

async for msg in generate_et1(
    case_details="[Your case details]",
    output_file="et1.txt",
    permission_mode="acceptEdits"
):
    print(msg)
```

## Features

### Specialized Agents

Each document type has a dedicated expert agent:

- **ET1 Agent** - Expert in claim forms, jurisdiction, legal bases
- **Witness Statement Agent** - Expert in first-person narratives, evidence
- **Chronology Agent** - Expert in timeline organization, event sequencing
- **Schedule of Loss Agent** - Expert in financial calculations, remedy
- **List of Issues Agent** - Expert in legal framework, issue identification
- **Position Statement Agent** - Expert in legal advocacy, argument synthesis

### Custom Tools

Six specialized tools assist the agents:

1. **get_document_template** - Access templates and guidelines
2. **validate_document** - Check against best practices
3. **format_evidence_reference** - Format bundle references correctly
4. **organize_chronology** - Sort events by date
5. **calculate_loss** - Compute financial losses
6. **check_legal_test** - Verify legal elements are addressed

## Usage Examples

### 1. Generate Single Document

```python
from claude_agent_sdk.employment_tribunal import (
    EmploymentTribunalCoordinator,
    DocumentType,
)

coordinator = EmploymentTribunalCoordinator()

# Generate chronology
async for msg in coordinator.generate_document(
    document_type=DocumentType.CHRONOLOGY,
    case_details=case_info,
    output_file="chronology.txt"
):
    print(msg)
```

### 2. Generate Complete Case Package

```python
# Generate all standard documents at once
async for msg in coordinator.generate_full_case_package(
    case_details=case_info,
    output_directory="./case_documents",
    documents=[
        DocumentType.ET1,
        DocumentType.CHRONOLOGY,
        DocumentType.WITNESS_STATEMENT,
        DocumentType.SCHEDULE_OF_LOSS,
        DocumentType.LIST_OF_ISSUES,
    ]
):
    print(msg)
```

### 3. Edit Existing Document

```python
# Edit an existing document
async for msg in coordinator.edit_document(
    document_type=DocumentType.CHRONOLOGY,
    existing_document_path="chronology.txt",
    edit_instructions="Add events from September 2023 onwards",
    output_file="chronology_updated.txt"
):
    print(msg)
```

### 4. Review Document Quality

```python
# Get expert review of a document
async for msg in coordinator.review_document(
    document_type=DocumentType.ET1,
    document_path="et1_claim.txt"
):
    print(msg)
```

### 5. Interactive Session

```python
# Start interactive consultation
client = await coordinator.interactive_session(
    "I need help with a disability discrimination case"
)

async for msg in client.receive_response():
    print(msg)

# Continue the conversation
await client.query("Now draft the witness statement")
async for msg in client.receive_response():
    print(msg)

await client.__aexit__(None, None, None)
```

## Document Types

### ET1 Claim Form

The initial claim form submitted to the employment tribunal.

**Key sections:**
- Claimant/Respondent details
- Employment information
- Type of claim
- Details of claim (narrative)
- Remedy sought

**Best practices:**
- Keep to 10 pages maximum
- Focus on material facts establishing jurisdiction and merit
- Include ACAS early conciliation certificate
- Ensure claims are within time limits

### Witness Statement

First-person account from claimant or witnesses.

**Structure:**
- Introduction (witness identity)
- Background (context)
- Chronological account (numbered paragraphs)
- Conclusion
- Statement of truth

**Best practices:**
- First person, past tense
- One event per paragraph
- Direct quotes where possible
- Evidence references throughout
- No legal argument

### Chronology

Timeline of key events in date order.

**Format options:**
- Table format (Date | Event | Evidence)
- Numbered paragraph format

**Best practices:**
- Specific dates (DD/MM/YYYY)
- Brief but complete descriptions
- Evidence reference for every entry
- Include only material events

### Schedule of Loss

Detailed breakdown of financial losses claimed.

**Components:**
- Past loss of earnings
- Future loss of earnings
- Loss of statutory rights
- Pension loss
- Loss of benefits
- Expenses incurred
- Injury to feelings (discrimination claims)
- Personal injury (if applicable)

**Best practices:**
- Show all calculations clearly
- Evidence for every figure
- Update before hearing
- Be realistic (not optimistic)
- Note statutory caps and exceptions

### List of Issues

Neutral questions the tribunal must answer.

**Structure:**
- Jurisdictional issues
- Liability issues (per claim type)
- Remedy issues

**Best practices:**
- Frame as neutral questions
- Track legal test exactly
- Break complex tests into sub-issues
- Often agreed jointly with respondent

### Position Statement

Legal advocacy document with arguments.

**Structure:**
- Introduction
- Factual background
- Legal framework
- Application of law to facts
- Evidence summary
- Remedy
- Conclusion

**Best practices:**
- Link facts to each legal element explicitly
- Anticipate and rebut opponent's arguments
- Professional tone throughout
- Cross-reference to all evidence

## Claim Types Supported

The system handles all common employment tribunal claims:

- Unfair dismissal
- Disability discrimination
- Age discrimination
- Race discrimination
- Sex discrimination
- Religion/belief discrimination
- Sexual orientation discrimination
- Harassment
- Victimisation
- Wrongful dismissal
- Breach of contract
- Redundancy payment
- Unlawful deduction from wages

## API Reference

### EmploymentTribunalCoordinator

Main coordinator class for document generation.

```python
coordinator = EmploymentTribunalCoordinator(
    permission_mode="default",  # "default" | "acceptEdits" | "bypassPermissions"
    model="sonnet",            # "sonnet" | "opus" | "haiku"
    cwd=None,                  # Working directory
)
```

**Methods:**

- `generate_document(document_type, case_details, additional_instructions="", output_file=None)`
- `edit_document(document_type, existing_document_path, edit_instructions, output_file=None)`
- `generate_full_case_package(case_details, output_directory, documents=None)`
- `review_document(document_type, document_path)`
- `interactive_session(initial_request)`

### Convenience Functions

Quick document generation:

- `generate_et1(case_details, output_file, permission_mode)`
- `generate_witness_statement(case_details, output_file, permission_mode)`
- `generate_chronology(case_details, output_file, permission_mode)`
- `generate_schedule_of_loss(case_details, output_file, permission_mode)`
- `generate_list_of_issues(case_details, output_file, permission_mode)`
- `generate_position_statement(case_details, output_file, permission_mode)`

## Case Details Format

Provide comprehensive case information including:

```
CLAIMANT:
- Name, address, contact details
- Date of birth
- Employment dates
- Job title, salary

RESPONDENT:
- Name, address
- ACAS early conciliation number

CLAIM TYPES:
- List all applicable claims

DISABILITY (if applicable):
- Condition, diagnosis date
- Impact on daily activities
- Date disclosed to employer

CHRONOLOGY:
- Date by date timeline
- Include evidence references

EVIDENCE BUNDLE:
- List key documents with bundle references

LOSSES:
- Past/future earnings
- Other financial losses

LEGAL ISSUES:
- Elements to establish for each claim
```

## Best Practices

1. **Provide comprehensive case details** - The more detail you provide, the better the output
2. **Include evidence references** - List all documents in the bundle with references
3. **Be specific with dates** - Use DD/MM/YYYY format throughout
4. **Review and validate** - Always use the review function before finalizing
5. **Check legal tests** - Ensure all elements of legal claims are addressed
6. **Maintain consistency** - Cross-check facts across all documents
7. **Update regularly** - Revise Schedule of Loss and chronology as case develops
8. **Professional tone** - Let facts speak, avoid emotional language

## Examples

See `examples/employment_tribunal_example.py` for comprehensive examples including:

- Single document generation
- Full case package generation
- Document editing
- Document review
- Interactive sessions
- Sample disability discrimination case

## Notes

- This tool is designed for UK Employment Tribunals
- All documents follow Employment Tribunal (England & Wales) procedures
- Users should review all generated documents with legal professionals
- The tool assists with document preparation but does not provide legal advice
- Always verify accuracy of legal tests and statutory provisions

## License

Part of the Claude Agent SDK - see main SDK license.
