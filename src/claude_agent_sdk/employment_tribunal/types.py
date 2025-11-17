"""Type definitions for Employment Tribunal document system."""

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class DocumentType(str, Enum):
    """Types of employment tribunal documents."""

    ET1 = "et1"  # Claim Form
    WITNESS_STATEMENT = "witness_statement"
    CHRONOLOGY = "chronology"
    SCHEDULE_OF_LOSS = "schedule_of_loss"
    LIST_OF_ISSUES = "list_of_issues"
    POSITION_STATEMENT = "position_statement"


class ClaimType(str, Enum):
    """Types of employment tribunal claims."""

    UNFAIR_DISMISSAL = "unfair_dismissal"
    DISCRIMINATION_AGE = "discrimination_age"
    DISCRIMINATION_DISABILITY = "discrimination_disability"
    DISCRIMINATION_RACE = "discrimination_race"
    DISCRIMINATION_SEX = "discrimination_sex"
    DISCRIMINATION_RELIGION = "discrimination_religion"
    DISCRIMINATION_SEXUAL_ORIENTATION = "discrimination_sexual_orientation"
    HARASSMENT = "harassment"
    VICTIMISATION = "victimisation"
    WRONGFUL_DISMISSAL = "wrongful_dismissal"
    BREACH_OF_CONTRACT = "breach_of_contract"
    REDUNDANCY_PAYMENT = "redundancy_payment"
    UNLAWFUL_DEDUCTION_WAGES = "unlawful_deduction_wages"


@dataclass
class CaseEvent:
    """Represents a single event in the case chronology."""

    date: date | str
    description: str
    evidence_references: list[str] = field(default_factory=list)
    significance: str = ""  # Why this event matters
    witnesses: list[str] = field(default_factory=list)


@dataclass
class EvidenceDocument:
    """Represents a document in the evidence bundle."""

    reference: str  # e.g., "B/123" for bundle page
    description: str
    date: date | str | None = None
    author: str = ""
    relevance: str = ""  # How this supports the case


@dataclass
class LossItem:
    """Represents a financial loss item."""

    category: str  # e.g., "Loss of earnings", "Pension loss"
    description: str
    amount: float
    calculation_basis: str
    from_date: date | str | None = None
    to_date: date | str | None = None
    evidence_references: list[str] = field(default_factory=list)


@dataclass
class LegalIssue:
    """Represents a legal issue in the case."""

    claim_type: ClaimType
    issue_description: str
    legal_test_elements: list[str] = field(default_factory=list)
    supporting_facts: list[str] = field(default_factory=list)
    evidence_references: list[str] = field(default_factory=list)


@dataclass
class ClaimantDetails:
    """Details about the claimant."""

    name: str
    address: str = ""
    date_of_birth: date | str | None = None
    employment_start_date: date | str | None = None
    employment_end_date: date | str | None = None
    job_title: str = ""
    salary: float | None = None


@dataclass
class RespondentDetails:
    """Details about the respondent (employer)."""

    name: str
    address: str = ""
    acas_number: str = ""  # Early conciliation certificate number


@dataclass
class CaseInformation:
    """Complete information about an employment tribunal case."""

    claimant: ClaimantDetails
    respondent: RespondentDetails
    claim_types: list[ClaimType]
    events: list[CaseEvent] = field(default_factory=list)
    evidence: list[EvidenceDocument] = field(default_factory=list)
    losses: list[LossItem] = field(default_factory=list)
    legal_issues: list[LegalIssue] = field(default_factory=list)
    key_facts: list[str] = field(default_factory=list)
    case_summary: str = ""


@dataclass
class DocumentRequest:
    """Request to generate or edit a document."""

    document_type: DocumentType
    case_info: CaseInformation
    existing_document: str | None = None  # For editing
    additional_instructions: str = ""
    focus_areas: list[str] = field(default_factory=list)


@dataclass
class DocumentResponse:
    """Response containing a generated or edited document."""

    document_type: DocumentType
    content: str
    validation_notes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
