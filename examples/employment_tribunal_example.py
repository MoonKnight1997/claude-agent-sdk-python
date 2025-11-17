#!/usr/bin/env python3
"""
Example: Employment Tribunal Multi-Agent Tool

This example demonstrates how to use the Employment Tribunal multi-agent system
to generate legal documents for employment tribunal cases.

The system includes specialized agents for:
- ET1 Claim Forms
- Witness Statements
- Chronologies
- Schedules of Loss
- Lists of Issues
- Position Statements

Each agent is an expert in their specific document type and has access to
custom tools for validation, evidence referencing, and legal test checking.
"""

import asyncio

from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock
from claude_agent_sdk.employment_tribunal import (
    DocumentType,
    EmploymentTribunalCoordinator,
    generate_et1,
)


def display_message(msg):
    """Display message content in a clean format."""
    if isinstance(msg, AssistantMessage):
        for block in msg.content:
            if isinstance(block, TextBlock):
                print(f"\n{block.text}\n")
            elif isinstance(block, ToolUseBlock):
                print(f"[Using tool: {block.name}]")
    elif isinstance(msg, ResultMessage):
        print("\n" + "=" * 60)
        print("Document generation completed")
        if msg.total_cost_usd:
            print(f"Cost: ${msg.total_cost_usd:.6f}")
        print("=" * 60)


# Sample case details for demonstration
SAMPLE_DISABILITY_DISCRIMINATION_CASE = """
CASE DETAILS:

CLAIMANT:
- Name: Sarah Johnson
- Date of Birth: 15/03/1985
- Address: 45 Oak Street, Manchester, M1 2AB
- Email: sarah.johnson@email.com
- Phone: 07700 900123

RESPONDENT:
- Name: TechCorp Solutions Limited
- Address: TechCorp House, 100 Business Park, Manchester, M3 5XY
- ACAS Early Conciliation Number: R123456/20/23

EMPLOYMENT DETAILS:
- Job Title: Software Developer
- Employment Start Date: 01/09/2018
- Employment End Date: 15/06/2023 (dismissed)
- Final Salary: £45,000 per annum (£865.38 per week net)
- Notice Period: 12 weeks

CLAIM TYPES:
- Disability discrimination (failure to make reasonable adjustments)
- Discrimination arising from disability
- Unfair dismissal

DISABILITY:
- Condition: Chronic Fatigue Syndrome (CFS/ME)
- Diagnosed: March 2021
- Impact: Substantial difficulty with sustained concentration, energy levels, requires rest breaks
- Disclosed to employer: 15/04/2021

KEY EVENTS CHRONOLOGY:

01/09/2018 - Claimant commenced employment as Software Developer. Good performance reviews.

15/04/2021 - Claimant diagnosed with CFS/ME, disclosed condition to line manager (James Williams) via email.
Evidence: Email at B/12

22/04/2021 - Meeting with line manager and HR (Karen Smith) to discuss adjustments. Claimant requested:
(1) Flexible working hours to start later (10am instead of 9am)
(2) Work from home 3 days per week to reduce commuting fatigue
(3) Regular rest breaks during the day
Evidence: Meeting notes at B/15, Claimant's email request at B/14

30/04/2021 - HR response: Flexible hours approved, but working from home denied as "all developers need to be in office for team collaboration". No mention of rest breaks.
Evidence: Email from Karen Smith at B/18

May-December 2021 - Claimant struggled with fatigue due to commuting. Performance began to decline. Took 15 days sick leave due to CFS symptoms.
Evidence: Sick leave records at B/25-30, Performance review at B/35

10/01/2022 - Claimant repeated request for working from home, explaining commute was causing severe fatigue. Provided occupational health report recommending working from home.
Evidence: Email at B/40, OH report at B/42

20/01/2022 - Request denied again. Manager stated "company policy requires developers to be in office. Other team members manage fine."
Evidence: Email at B/45

February-May 2023 - Claimant's performance continued to decline. Received performance warnings.
Evidence: Warning letters at B/50, B/55

01/06/2023 - Performance review meeting. Claimant raised that performance issues were directly related to fatigue from commuting and lack of reasonable adjustments. Manager dismissed this.
Evidence: Notes at B/60

15/06/2023 - Claimant dismissed for poor performance with immediate effect (payment in lieu of notice provided).
Evidence: Dismissal letter at B/65

20/06/2023 - Claimant appealed dismissal, citing discrimination.
Evidence: Appeal letter at B/70

05/07/2023 - Appeal rejected.
Evidence: Appeal outcome letter at B/75

10/07/2023 - ACAS Early Conciliation commenced
20/08/2023 - ACAS Early Conciliation certificate issued
15/09/2023 - ET1 submitted

EVIDENCE BUNDLE:
- B/12: Email disclosing disability
- B/14-18: Adjustment request correspondence
- B/25-30: Sick leave records
- B/35: Performance review showing decline
- B/40-45: Second adjustment request and refusal
- B/42: Occupational Health report
- B/50-55: Performance warnings
- B/60: Performance review notes
- B/65: Dismissal letter
- B/70-75: Appeal correspondence

LOSSES:
- Past loss of earnings: 15/06/2023 to present (approximately 15 months)
- During this period: 8 months unemployed, then secured new role at £38,000 (£730 per week net)
- Future loss: ongoing due to lower salary
- Pension loss: employer contributed 8% to pension
- Loss of benefits: private health insurance worth £100/month
- Job search expenses: £500
- Injury to feelings: significant distress from dismissal and discrimination

LEGAL ISSUES:
1. Failure to make reasonable adjustments:
   - PCP: Requirement to work in office 5 days per week
   - Substantial disadvantage: Severe fatigue from commuting
   - Respondent knew of disability from April 2021
   - Proposed adjustment (working from home) would have been reasonable
   - Other team members worked from home during COVID-19

2. Discrimination arising from disability (s.15):
   - Poor performance arose from disability (fatigue)
   - Dismissed for poor performance
   - Not a proportionate means of achieving a legitimate aim

3. Unfair dismissal:
   - No reasonable investigation into link between disability and performance
   - Failure to consider adjustments before dismissal
   - Outside range of reasonable responses

REMEDY SOUGHT:
- Compensatory award for financial losses
- Injury to feelings (middle-upper Vento band)
- ACAS uplift for failure to follow guidance on adjustments
"""


async def example_1_generate_et1():
    """Example 1: Generate an ET1 claim form."""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Generate ET1 Claim Form")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(
        permission_mode="acceptEdits",  # Auto-accept file writes
    )

    async for message in coordinator.generate_document(
        document_type=DocumentType.ET1,
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        output_file="et1_sarah_johnson.txt",
    ):
        display_message(message)


async def example_2_generate_chronology():
    """Example 2: Generate a chronology."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Generate Chronology")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    async for message in coordinator.generate_document(
        document_type=DocumentType.CHRONOLOGY,
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        output_file="chronology_sarah_johnson.txt",
    ):
        display_message(message)


async def example_3_generate_schedule_of_loss():
    """Example 3: Generate a Schedule of Loss."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Generate Schedule of Loss")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    async for message in coordinator.generate_document(
        document_type=DocumentType.SCHEDULE_OF_LOSS,
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        additional_instructions="""
        Calculate past loss from 15/06/2023 to 15/09/2024 (15 months).
        8 months unemployed, then new job at £38,000 (£730/week net vs £865.38/week net before).
        Include pension loss (8% employer contribution).
        Include injury to feelings in middle-upper Vento band.
        """,
        output_file="schedule_of_loss_sarah_johnson.txt",
    ):
        display_message(message)


async def example_4_generate_witness_statement():
    """Example 4: Generate a witness statement."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Generate Witness Statement")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    async for message in coordinator.generate_document(
        document_type=DocumentType.WITNESS_STATEMENT,
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        additional_instructions="""
        This is the witness statement for the claimant, Sarah Johnson.
        Include her personal account of:
        - How CFS/ME affects her daily life and work
        - The conversation when she disclosed her disability
        - Her requests for adjustments and the responses
        - The impact of not receiving adjustments
        - The performance issues and how they related to her disability
        - The dismissal process
        - The impact of the dismissal on her
        """,
        output_file="witness_statement_sarah_johnson.txt",
    ):
        display_message(message)


async def example_5_generate_full_case_package():
    """Example 5: Generate a complete case package."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Generate Complete Case Package")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    # Generate all standard documents
    async for message in coordinator.generate_full_case_package(
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        output_directory="./sarah_johnson_case",
        documents=[
            DocumentType.ET1,
            DocumentType.CHRONOLOGY,
            DocumentType.WITNESS_STATEMENT,
            DocumentType.SCHEDULE_OF_LOSS,
            DocumentType.LIST_OF_ISSUES,
        ],
    ):
        display_message(message)


async def example_6_review_document():
    """Example 6: Review an existing document."""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Review Existing Document")
    print("=" * 60)

    # First, generate a document to review
    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    print("Generating ET1 for review...")
    async for message in coordinator.generate_document(
        document_type=DocumentType.ET1,
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        output_file="et1_for_review.txt",
    ):
        pass  # Generate silently

    print("\nReviewing the generated ET1...")
    async for message in coordinator.review_document(
        document_type=DocumentType.ET1,
        document_path="et1_for_review.txt",
    ):
        display_message(message)


async def example_7_edit_document():
    """Example 7: Edit an existing document."""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Edit Existing Document")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    # First generate a document
    print("Generating initial chronology...")
    async for message in coordinator.generate_document(
        document_type=DocumentType.CHRONOLOGY,
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        output_file="chronology_to_edit.txt",
    ):
        pass

    # Now edit it
    print("\nEditing chronology to add new events...")
    async for message in coordinator.edit_document(
        document_type=DocumentType.CHRONOLOGY,
        existing_document_path="chronology_to_edit.txt",
        edit_instructions="""
        Add the following events to the chronology:

        25/08/2023 - Claimant received ACAS Early Conciliation certificate
        Evidence: Certificate at B/80

        15/09/2023 - ET1 claim form submitted to Employment Tribunal
        Evidence: Acknowledgment at B/85

        Ensure these are placed in correct chronological order.
        """,
        output_file="chronology_updated.txt",
    ):
        display_message(message)


async def example_8_convenience_function():
    """Example 8: Using convenience functions."""
    print("\n" + "=" * 60)
    print("EXAMPLE 8: Using Convenience Functions")
    print("=" * 60)

    # Quick generation using convenience function
    async for message in generate_et1(
        case_details=SAMPLE_DISABILITY_DISCRIMINATION_CASE,
        output_file="et1_quick.txt",
        permission_mode="acceptEdits",
    ):
        display_message(message)


async def example_9_interactive_session():
    """Example 9: Interactive session with multiple queries."""
    print("\n" + "=" * 60)
    print("EXAMPLE 9: Interactive Session")
    print("=" * 60)

    coordinator = EmploymentTribunalCoordinator(permission_mode="acceptEdits")

    # Start interactive session
    client = await coordinator.interactive_session(
        "I need help with a disability discrimination case. "
        "The claimant has CFS/ME and was denied reasonable adjustments for working from home. "
        "She was then dismissed for poor performance. "
        "What documents should I prepare first?"
    )

    # Receive initial response
    print("Initial consultation:")
    async for msg in client.receive_response():
        display_message(msg)

    # Follow-up query
    print("\n\nFollow-up: Requesting ET1")
    await client.query(
        f"Please draft the ET1 claim form using this information:\n\n{SAMPLE_DISABILITY_DISCRIMINATION_CASE}\n\nSave to et1_interactive.txt"
    )

    async for msg in client.receive_response():
        display_message(msg)

    # Another follow-up
    print("\n\nFollow-up: Requesting chronology")
    await client.query("Now create a chronology for the same case. Save to chronology_interactive.txt")

    async for msg in client.receive_response():
        display_message(msg)

    # Close the session
    await client.__aexit__(None, None, None)


async def main():
    """Run all examples."""
    examples = [
        ("Generate ET1", example_1_generate_et1),
        ("Generate Chronology", example_2_generate_chronology),
        ("Generate Schedule of Loss", example_3_generate_schedule_of_loss),
        ("Generate Witness Statement", example_4_generate_witness_statement),
        ("Generate Full Case Package", example_5_generate_full_case_package),
        ("Review Document", example_6_review_document),
        ("Edit Document", example_7_edit_document),
        ("Convenience Function", example_8_convenience_function),
        ("Interactive Session", example_9_interactive_session),
    ]

    print("\n" + "=" * 60)
    print("EMPLOYMENT TRIBUNAL MULTI-AGENT TOOL - EXAMPLES")
    print("=" * 60)
    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"{i}. {name}")

    print("\n0. Run all examples")
    print("=" * 60)

    # For demonstration, run the first example
    # In interactive use, you could prompt for user selection
    choice = 1  # Change this to run different examples

    if choice == 0:
        for name, func in examples:
            print(f"\n\nRunning: {name}")
            await func()
    elif 1 <= choice <= len(examples):
        name, func = examples[choice - 1]
        print(f"\n\nRunning: {name}")
        await func()
    else:
        print("Invalid choice")


if __name__ == "__main__":
    # Run the first example by default
    # Modify the code above to select different examples
    asyncio.run(example_1_generate_et1())
