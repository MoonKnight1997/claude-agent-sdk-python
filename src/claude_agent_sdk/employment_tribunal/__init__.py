"""
Employment Tribunal Multi-Agent Tool for Claude Agent SDK.

This package provides a comprehensive multi-agent system for preparing
employment tribunal documents for claimants, including:

- ET1 Claim Forms
- Witness Statements
- Chronologies/Timelines
- Schedules of Loss
- Lists of Issues
- Position Statements

The system uses specialized agents, each expert in a specific document type,
along with custom tools for validation, evidence referencing, and legal test checking.

Example usage:
    ```python
    from claude_agent_sdk.employment_tribunal import (
        EmploymentTribunalCoordinator,
        DocumentType,
    )

    # Create coordinator
    coordinator = EmploymentTribunalCoordinator()

    # Generate an ET1 claim form
    case_details = '''
    Claimant: Jane Doe
    Respondent: ABC Corporation Ltd
    Claim Type: Disability Discrimination
    Employment dates: 01/01/2020 to 15/06/2023
    ...
    '''

    async for message in coordinator.generate_document(
        DocumentType.ET1,
        case_details,
        output_file="et1_claim.txt"
    ):
        print(message)
    ```

Quick start with convenience functions:
    ```python
    from claude_agent_sdk.employment_tribunal import generate_et1

    async for msg in generate_et1(
        case_details="...",
        output_file="et1.txt"
    ):
        print(msg)
    ```
"""

from .agents import (
    CHRONOLOGY_AGENT,
    ET1_AGENT,
    LIST_OF_ISSUES_AGENT,
    POSITION_STATEMENT_AGENT,
    SCHEDULE_OF_LOSS_AGENT,
    WITNESS_STATEMENT_AGENT,
    get_agent_for_document_type,
    get_all_agents,
)
from .coordinator import (
    EmploymentTribunalCoordinator,
    generate_chronology,
    generate_et1,
    generate_list_of_issues,
    generate_position_statement,
    generate_schedule_of_loss,
    generate_witness_statement,
)
from .tools import create_employment_tribunal_server
from .types import (
    CaseEvent,
    CaseInformation,
    ClaimantDetails,
    ClaimType,
    DocumentRequest,
    DocumentResponse,
    DocumentType,
    EvidenceDocument,
    LegalIssue,
    LossItem,
    RespondentDetails,
)

__all__ = [
    # Main coordinator
    "EmploymentTribunalCoordinator",
    # Convenience functions
    "generate_et1",
    "generate_witness_statement",
    "generate_chronology",
    "generate_schedule_of_loss",
    "generate_list_of_issues",
    "generate_position_statement",
    # Types
    "DocumentType",
    "ClaimType",
    "DocumentRequest",
    "DocumentResponse",
    "CaseInformation",
    "ClaimantDetails",
    "RespondentDetails",
    "CaseEvent",
    "EvidenceDocument",
    "LossItem",
    "LegalIssue",
    # Agents
    "ET1_AGENT",
    "WITNESS_STATEMENT_AGENT",
    "CHRONOLOGY_AGENT",
    "SCHEDULE_OF_LOSS_AGENT",
    "LIST_OF_ISSUES_AGENT",
    "POSITION_STATEMENT_AGENT",
    "get_all_agents",
    "get_agent_for_document_type",
    # Tools
    "create_employment_tribunal_server",
]
