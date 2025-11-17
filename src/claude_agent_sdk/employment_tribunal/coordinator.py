"""Main coordinator for Employment Tribunal multi-agent system."""

from typing import AsyncIterator

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, Message

from .agents import get_agent_for_document_type, get_all_agents
from .tools import create_employment_tribunal_server
from .types import DocumentRequest, DocumentResponse, DocumentType


class EmploymentTribunalCoordinator:
    """
    Coordinator for employment tribunal document generation using specialized agents.

    This class orchestrates multiple specialized agents to generate or edit
    employment tribunal documents for claimants.
    """

    def __init__(
        self,
        permission_mode: str = "default",
        model: str = "sonnet",
        cwd: str | None = None,
    ):
        """
        Initialize the Employment Tribunal Coordinator.

        Args:
            permission_mode: Permission mode for Claude CLI ("default", "acceptEdits", "bypassPermissions")
            model: Model to use for agents ("sonnet", "opus", "haiku")
            cwd: Working directory for file operations
        """
        self.permission_mode = permission_mode
        self.model = model
        self.cwd = cwd

        # Create MCP server for employment tribunal tools
        self.et_server = create_employment_tribunal_server()

        # Get all agents
        self.agents = get_all_agents()

        # Define allowed tools for employment tribunal work
        self.allowed_tools = [
            # File operations
            "Read",
            "Write",
            "Edit",
            # Employment tribunal tools
            "mcp__employment_tribunal__get_document_template",
            "mcp__employment_tribunal__validate_document",
            "mcp__employment_tribunal__format_evidence_reference",
            "mcp__employment_tribunal__organize_chronology",
            "mcp__employment_tribunal__calculate_loss",
            "mcp__employment_tribunal__check_legal_test",
        ]

    def _create_options(
        self, specific_agent: str | None = None
    ) -> ClaudeAgentOptions:
        """Create ClaudeAgentOptions for the session."""
        # If specific agent requested, use only that agent
        agents = (
            {specific_agent: self.agents[specific_agent]}
            if specific_agent
            else self.agents
        )

        options = ClaudeAgentOptions(
            agents=agents,
            mcp_servers={"employment_tribunal": self.et_server},
            allowed_tools=self.allowed_tools,
            permission_mode=self.permission_mode,
            model=self.model,
        )

        if self.cwd:
            options.cwd = self.cwd

        return options

    async def generate_document(
        self,
        document_type: DocumentType,
        case_details: str,
        additional_instructions: str = "",
        output_file: str | None = None,
    ) -> AsyncIterator[Message]:
        """
        Generate an employment tribunal document.

        Args:
            document_type: Type of document to generate
            case_details: Details about the case (facts, timeline, evidence, etc.)
            additional_instructions: Additional instructions for the agent
            output_file: Optional file path to save the document

        Yields:
            Message objects from the agent's work
        """
        # Get the appropriate agent for this document type
        agent_info = get_agent_for_document_type(document_type.value)

        if not agent_info:
            raise ValueError(f"No agent found for document type: {document_type}")

        agent_name, _ = agent_info

        # Build the prompt
        prompt_parts = [
            f"Generate a {document_type.value.upper().replace('_', ' ')} for an employment tribunal case.",
            "",
            "CASE DETAILS:",
            case_details,
        ]

        if additional_instructions:
            prompt_parts.extend(["", "ADDITIONAL INSTRUCTIONS:", additional_instructions])

        if output_file:
            prompt_parts.extend(
                [
                    "",
                    f"Save the final document to: {output_file}",
                ]
            )
        else:
            prompt_parts.extend(
                [
                    "",
                    "Provide the final document in your response.",
                ]
            )

        prompt_parts.extend(
            [
                "",
                "WORKFLOW:",
                "1. Use the get_document_template tool to review the template and guidelines",
                "2. Draft the document following the template and best practices",
                "3. Use validate_document to check against best practices",
                "4. Revise based on validation feedback",
                "5. Use check_legal_test to ensure all legal elements are addressed (if applicable)",
                "6. Finalize the document",
            ]
        )

        prompt = "\n".join(prompt_parts)

        # Create options with specific agent
        options = self._create_options(specific_agent=agent_name)

        # Run the agent
        async with ClaudeSDKClient(options=options) as client:
            # Activate the specific agent
            await client.query(f"Use the {agent_name} to {prompt}")

            async for message in client.receive_response():
                yield message

    async def edit_document(
        self,
        document_type: DocumentType,
        existing_document_path: str,
        edit_instructions: str,
        output_file: str | None = None,
    ) -> AsyncIterator[Message]:
        """
        Edit an existing employment tribunal document.

        Args:
            document_type: Type of document to edit
            existing_document_path: Path to the existing document
            edit_instructions: Instructions for editing the document
            output_file: Optional file path to save the edited document (defaults to overwriting original)

        Yields:
            Message objects from the agent's work
        """
        # Get the appropriate agent
        agent_info = get_agent_for_document_type(document_type.value)

        if not agent_info:
            raise ValueError(f"No agent found for document type: {document_type}")

        agent_name, _ = agent_info

        output_path = output_file or existing_document_path

        # Build the prompt
        prompt = f"""
Edit the {document_type.value.upper().replace('_', ' ')} at {existing_document_path}.

EDIT INSTRUCTIONS:
{edit_instructions}

WORKFLOW:
1. Read the existing document from {existing_document_path}
2. Use get_document_template to review best practices if needed
3. Make the requested edits
4. Use validate_document to check the edited document
5. Use check_legal_test to ensure legal elements are still addressed (if applicable)
6. Save the final edited document to {output_path}
"""

        # Create options with specific agent
        options = self._create_options(specific_agent=agent_name)

        # Run the agent
        async with ClaudeSDKClient(options=options) as client:
            await client.query(f"Use the {agent_name} to {prompt}")

            async for message in client.receive_response():
                yield message

    async def generate_full_case_package(
        self,
        case_details: str,
        output_directory: str,
        documents: list[DocumentType] | None = None,
    ) -> AsyncIterator[Message]:
        """
        Generate a complete package of employment tribunal documents.

        Args:
            case_details: Comprehensive case details
            output_directory: Directory to save all documents
            documents: List of document types to generate (if None, generates all standard documents)

        Yields:
            Message objects from the agents' work
        """
        if documents is None:
            # Standard case package
            documents = [
                DocumentType.ET1,
                DocumentType.CHRONOLOGY,
                DocumentType.WITNESS_STATEMENT,
                DocumentType.SCHEDULE_OF_LOSS,
                DocumentType.LIST_OF_ISSUES,
            ]

        prompt = f"""
Generate a complete employment tribunal case package for a claimant.

CASE DETAILS:
{case_details}

DOCUMENTS TO GENERATE:
{', '.join([doc.value.upper().replace('_', ' ') for doc in documents])}

OUTPUT DIRECTORY: {output_directory}

WORKFLOW:
1. Analyze the case details thoroughly
2. For each document type:
   a. Use the appropriate specialized agent
   b. Use get_document_template to review guidelines
   c. Generate the document
   d. Use validate_document to check quality
   e. Use check_legal_test where applicable
   f. Save to {output_directory}/[document_name].txt
3. Ensure consistency across all documents (dates, facts, evidence references)
4. Provide a summary of all generated documents

CRITICAL: All documents must be consistent with each other in terms of:
- Dates and timeline
- Factual assertions
- Evidence references
- Legal claims asserted
"""

        # Create options with all agents
        options = self._create_options()

        # Run with all agents available
        async with ClaudeSDKClient(options=options) as client:
            await client.query(prompt)

            async for message in client.receive_response():
                yield message

    async def review_document(
        self,
        document_type: DocumentType,
        document_path: str,
    ) -> AsyncIterator[Message]:
        """
        Review an existing document for quality and completeness.

        Args:
            document_type: Type of document to review
            document_path: Path to the document

        Yields:
            Message objects with review feedback
        """
        agent_info = get_agent_for_document_type(document_type.value)

        if not agent_info:
            raise ValueError(f"No agent found for document type: {document_type}")

        agent_name, _ = agent_info

        prompt = f"""
Review the {document_type.value.upper().replace('_', ' ')} at {document_path}.

REVIEW TASKS:
1. Read the document
2. Use get_document_template to compare against best practices
3. Use validate_document to identify issues
4. Use check_legal_test to verify legal elements are addressed (if applicable)
5. Provide detailed feedback on:
   - Strengths of the document
   - Areas needing improvement
   - Specific suggestions for enhancement
   - Compliance with the 5 key principles:
     * Clear chronology and facts
     * Direct engagement with legal test
     * Documentary evidence references
     * Proportionate detail
     * Professional tone and structure

Provide a comprehensive review with specific, actionable recommendations.
"""

        options = self._create_options(specific_agent=agent_name)

        async with ClaudeSDKClient(options=options) as client:
            await client.query(f"Use the {agent_name} to {prompt}")

            async for message in client.receive_response():
                yield message

    async def interactive_session(
        self,
        initial_request: str,
    ) -> ClaudeSDKClient:
        """
        Start an interactive session with all employment tribunal agents available.

        Args:
            initial_request: Initial request to start the session

        Returns:
            ClaudeSDKClient instance for continued interaction

        Example:
            ```python
            coordinator = EmploymentTribunalCoordinator()
            client = await coordinator.interactive_session(
                "I need help preparing documents for a disability discrimination case"
            )

            async for msg in client.receive_response():
                print(msg)

            # Continue the conversation
            await client.query("Now draft the witness statement")
            async for msg in client.receive_response():
                print(msg)
            ```
        """
        options = self._create_options()

        client = ClaudeSDKClient(options=options)
        await client.__aenter__()

        # Send initial request
        await client.query(initial_request)

        return client


# Convenience functions for quick document generation


async def generate_et1(
    case_details: str,
    output_file: str | None = None,
    permission_mode: str = "default",
) -> AsyncIterator[Message]:
    """
    Convenience function to generate an ET1 claim form.

    Args:
        case_details: Details about the case
        output_file: Optional file path to save the document
        permission_mode: Permission mode for Claude CLI

    Yields:
        Message objects from the agent
    """
    coordinator = EmploymentTribunalCoordinator(permission_mode=permission_mode)
    async for msg in coordinator.generate_document(
        DocumentType.ET1, case_details, output_file=output_file
    ):
        yield msg


async def generate_witness_statement(
    case_details: str,
    output_file: str | None = None,
    permission_mode: str = "default",
) -> AsyncIterator[Message]:
    """
    Convenience function to generate a witness statement.

    Args:
        case_details: Details about the case and witness
        output_file: Optional file path to save the document
        permission_mode: Permission mode for Claude CLI

    Yields:
        Message objects from the agent
    """
    coordinator = EmploymentTribunalCoordinator(permission_mode=permission_mode)
    async for msg in coordinator.generate_document(
        DocumentType.WITNESS_STATEMENT, case_details, output_file=output_file
    ):
        yield msg


async def generate_chronology(
    case_details: str,
    output_file: str | None = None,
    permission_mode: str = "default",
) -> AsyncIterator[Message]:
    """
    Convenience function to generate a chronology.

    Args:
        case_details: Details about the case timeline
        output_file: Optional file path to save the document
        permission_mode: Permission mode for Claude CLI

    Yields:
        Message objects from the agent
    """
    coordinator = EmploymentTribunalCoordinator(permission_mode=permission_mode)
    async for msg in coordinator.generate_document(
        DocumentType.CHRONOLOGY, case_details, output_file=output_file
    ):
        yield msg


async def generate_schedule_of_loss(
    case_details: str,
    output_file: str | None = None,
    permission_mode: str = "default",
) -> AsyncIterator[Message]:
    """
    Convenience function to generate a schedule of loss.

    Args:
        case_details: Details about financial losses
        output_file: Optional file path to save the document
        permission_mode: Permission mode for Claude CLI

    Yields:
        Message objects from the agent
    """
    coordinator = EmploymentTribunalCoordinator(permission_mode=permission_mode)
    async for msg in coordinator.generate_document(
        DocumentType.SCHEDULE_OF_LOSS, case_details, output_file=output_file
    ):
        yield msg


async def generate_list_of_issues(
    case_details: str,
    output_file: str | None = None,
    permission_mode: str = "default",
) -> AsyncIterator[Message]:
    """
    Convenience function to generate a list of issues.

    Args:
        case_details: Details about the legal claims
        output_file: Optional file path to save the document
        permission_mode: Permission mode for Claude CLI

    Yields:
        Message objects from the agent
    """
    coordinator = EmploymentTribunalCoordinator(permission_mode=permission_mode)
    async for msg in coordinator.generate_document(
        DocumentType.LIST_OF_ISSUES, case_details, output_file=output_file
    ):
        yield msg


async def generate_position_statement(
    case_details: str,
    output_file: str | None = None,
    permission_mode: str = "default",
) -> AsyncIterator[Message]:
    """
    Convenience function to generate a position statement.

    Args:
        case_details: Details about the case and legal arguments
        output_file: Optional file path to save the document
        permission_mode: Permission mode for Claude CLI

    Yields:
        Message objects from the agent
    """
    coordinator = EmploymentTribunalCoordinator(permission_mode=permission_mode)
    async for msg in coordinator.generate_document(
        DocumentType.POSITION_STATEMENT, case_details, output_file=output_file
    ):
        yield msg
