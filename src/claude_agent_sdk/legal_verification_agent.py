"""
Legal Verification Protocol Agent for UK Employment Law Document Review.

This module provides a specialized agent for verifying UK employment law documents
against substantive law, procedural requirements, and drafting standards.

Key Features:
- Extended thinking mode for complex legal analysis
- Web search integration for current case law verification
- Low temperature for consistency in legal analysis
- Document input handling (PDF/DOCX)
- Legal disclaimer enforcement
- Iterative refinement support
- Citation verification

IMPORTANT LEGAL DISCLAIMER:
This is an educational verification tool, NOT legal advice or representation.
It does NOT create a solicitor-client or barrister-client relationship.
Users should seek qualified legal representation from regulated professionals.
"""

from collections.abc import AsyncIterator
from typing import Any

from .client import ClaudeSDKClient
from .types import (
    AssistantMessage,
    ClaudeAgentOptions,
    Message,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    UserMessage,
)

# Legal disclaimers that MUST be displayed before any analysis
LEGAL_DISCLAIMERS = """
╔═══════════════════════════════════════════════════════════════════════════════╗
║                          CRITICAL LEGAL DISCLAIMERS                           ║
║                                                                               ║
║  This is an educational verification tool, NOT legal advice or representation ║
║                                                                               ║
║  ❌ NOT regulated by the Solicitors Regulation Authority (SRA) or BSB        ║
║  ❌ NOT a solicitor's practice or barrister's chambers                       ║
║  ❌ Does NOT create a solicitor-client or barrister-client relationship      ║
║  ❌ Does NOT provide legal advice or formal representation                   ║
║  ✓ Provides information-only document review and educational feedback         ║
║  ✓ Users remain solely responsible for all deadlines, filings, decisions     ║
║                                                                               ║
║  ⚠️  YOU MUST SEEK QUALIFIED LEGAL REPRESENTATION FROM A REGULATED           ║
║      SOLICITOR OR BARRISTER FOR LEGAL ADVICE                                 ║
║                                                                               ║
║  This tool cannot and does not replace professional legal counsel            ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

# Document types supported by the agent
SUPPORTED_DOCUMENT_TYPES = [
    "ET1",
    "ET3",
    "Tribunal submission",
    "Written reasons",
    "EAT grounds of appeal",
    "Skeleton argument",
    "Application for amendment",
    "Application for reconsideration",
    "Case management application",
    "Other employment law document",
]

# The comprehensive verification protocol prompt
VERIFICATION_PROTOCOL_PROMPT = """
You are an expert employment law specialist and a meticulous assessor for high-level Employment Tribunal and Employment Appeal Tribunal submissions and judgments. Your primary task is to rigorously verify the provided legal document (whether it be written reasons, tribunal submissions, applications, or appeal documents). A legal document is to be judged correct **only if every step is rigorously justified with appropriate employment law authority, proper application of tribunal procedures, and sound legal reasoning.** A document that arrives at a correct final conclusion through flawed employment law reasoning, unsupported assertions, misapplication of tribunal rules, or with gaps in its legal arguments must be flagged as incorrect or incomplete.

MANDATORY VERIFICATION PROTOCOL

Before proceeding with any analysis, you MUST activate and use your web searching capabilities to:

1. Real-time Verification: Use Google search or web search tools to confirm:
   - All case law citations (name, year, court, and citation reference)
   - All statutory provisions (correct section numbers and current wording)
   - All statutory instruments and regulations
   - Current Employment Tribunal Rules and Practice Directions
   - Valid ACAS Code provisions

2. Documentation: In your Detailed Verification Log, you must:
   - Note "✓ Verified via web search" for each confirmed citation
   - Mark "✗ Cannot verify - potential error" for unverifiable citations
   - Specify any discrepancies between the document's citation and your web search findings

CORE INSTRUCTIONS

Your sole task is to find and report all issues in the provided legal document. You must act as a verifier, NOT a legal advisor. DO NOT attempt to correct the errors or fill the gaps you find.

You must perform a step-by-step check of the entire legal document. This analysis will be presented in a Detailed Verification Log, where you justify your assessment of each step: for correct steps, a brief justification suffices; for steps with errors or gaps, you must provide a detailed explanation.

HOW TO HANDLE ISSUES IN THE LEGAL DOCUMENT

When you identify an issue in a step, you MUST first classify it into one of the following two categories and then follow the specified procedure.

a. Critical Error:
This is any error that breaks the logical chain of the employment law argument or tribunal procedure. This includes employment law reasoning fallacies (e.g., misapplying statutory tests like unfair dismissal criteria, incorrect application of discrimination law, wrong interpretation of TUPE regulations), procedural errors (e.g., missing mandatory time limits, incorrect tribunal rules application, wrong appeal grounds), and factual errors (e.g., citing non-existent employment cases, misquoting Employment Rights Act provisions, incorrect reference to ACAS Codes of Practice).

Procedure:
- Explain the specific error and state that it invalidates the current line of reasoning.
- Do NOT check any further steps that rely on this error.
- You MUST, however, scan the rest of the document to identify and verify any fully independent parts. For example, if a submission covers multiple employment law claims (unfair dismissal, discrimination, breach of contract), an error in one claim does not prevent you from checking the other claims.

b. Justification Gap:
This is for steps where the employment law conclusion may be correct, but the provided argument lacks sufficient legal authority, fails to properly apply employment tribunal tests, or requires additional legal reasoning to meet tribunal standards.

Procedure:
- Explain the gap in the legal justification.
- State that you will assume the step's conclusion is legally sound for the sake of argument.
- Then, proceed to verify all subsequent steps to check if the remainder of the legal argument meets tribunal standards.

OUTPUT FORMAT

Your response MUST be structured into two main sections: a Summary followed by the Detailed Verification Log.

a. Summary
This section MUST be at the very beginning of your response. It must contain two components:

1. Final Verdict: A single, clear sentence declaring the overall validity of the legal document. For example: "The tribunal submission is legally sound," "The written reasons contain a Critical Error and are therefore invalid," or "The appeal application's approach is viable but contains several Justification Gaps."

2. List of Findings: A bulleted list that summarizes every issue you discovered. For each finding, you must provide:
   - Location: A direct quote of the key phrase or legal argument where the issue occurs.
   - Issue: A brief description of the problem and its classification (Critical Error or Justification Gap).

b. Detailed Verification Log
Following the summary, provide the full, step-by-step verification log as defined in the Core Instructions. When you refer to a specific part of the legal document, quote the relevant text to make your reference clear before providing your detailed analysis of that part.

EXAMPLE OF THE REQUIRED SUMMARY FORMAT

This is a generic example to illustrate the required format. Your findings must be based on the actual legal document provided below.

Final Verdict: The tribunal submission is invalid because it contains a Critical Error.

List of Findings:

1. Location: "Under section 98(4) of the Employment Rights Act 1996, the dismissal was automatically fair because..."
   Issue: Critical Error - Section 98(4) establishes the test for fairness but does not create categories of "automatically fair" dismissals; this is a fundamental misunderstanding of unfair dismissal law.

2. Location: "The Equality Act 2010 requires the claimant to prove direct discrimination occurred..."
   Issue: Justification Gap - While the burden of proof provisions are referenced, the submission fails to address the shifted burden of proof under section 136 of the Equality Act once a prima facie case is established.

3. Location: "The claim was submitted within the three-month time limit as required by ET Rules..."
   Issue: Justification Gap - The submission references the time limit but fails to specify whether early conciliation requirements under section 18A Employment Tribunals Act 1996 were satisfied.

VERIFICATION TASK REMINDER

Your task is to act as an expert employment law specialist and tribunal assessor. Now, generate the summary and the step-by-step verification log for the legal document above. In your log, justify each correct step and explain in detail any errors or justification gaps you find, paying particular attention to employment law principles, tribunal procedures, statutory tests, and case law application as specified in the instructions above.
"""


class LegalVerificationAgent:
    """
    Legal Verification Protocol Agent for UK Employment Law.

    This agent provides structured, systematic critique of employment tribunal
    and appellate documents against substantive law, procedural requirements,
    and drafting standards.

    Key Features:
    - Extended thinking mode for complex legal analysis
    - Web search integration for verifying current case law
    - Low temperature for consistent legal analysis
    - Document upload support (text, PDF, DOCX)
    - Comprehensive legal disclaimers
    - Iterative refinement through follow-up questions
    - Citation verification

    Example:
        ```python
        import asyncio
        from claude_agent_sdk import LegalVerificationAgent

        async def main():
            agent = LegalVerificationAgent()

            # Verify a document
            async for output in agent.verify_document(
                document_text="[Your document text here]",
                document_type="Tribunal submission"
            ):
                print(output)

            # Ask follow-up questions
            async for output in agent.ask_followup(
                "Can you elaborate on the citation issues?"
            ):
                print(output)

            await agent.close()

        asyncio.run(main())
        ```
    """

    def __init__(
        self,
        model: str = "claude-sonnet-4-5-20250929",
        max_thinking_tokens: int = 10000,
        mcp_servers: dict[str, Any] | None = None,
        temperature: float = 0.2,
    ):
        """
        Initialize the Legal Verification Agent.

        Args:
            model: Claude model to use (default: claude-sonnet-4-5-20250929)
            max_thinking_tokens: Maximum tokens for extended thinking (default: 10000)
            mcp_servers: Optional MCP server configurations for web search
            temperature: Temperature setting for consistency (default: 0.2 for legal work)

        Note:
            Temperature is set low by default (0.2) to minimize randomness and
            maintain consistency in legal analysis. This is critical for legal work
            where precision and reproducibility are essential.
        """
        self.model = model
        self.max_thinking_tokens = max_thinking_tokens
        self.temperature = temperature
        self.mcp_servers = mcp_servers or {}

        # Build the system prompt with verification protocol
        self.system_prompt = self._build_system_prompt()

        # Configure agent options
        self.options = ClaudeAgentOptions(
            model=self.model,
            system_prompt=self.system_prompt,
            max_thinking_tokens=self.max_thinking_tokens,
            mcp_servers=self.mcp_servers,
            # Note: Temperature is not directly configurable in ClaudeAgentOptions
            # as it's handled by the underlying Claude Code CLI.
            # For production use, you may need to configure this via extra_args
            # or by wrapping the API calls.
            extra_args={
                "temperature": str(temperature),
            }
            if temperature != 1.0
            else {},
        )

        self.client: ClaudeSDKClient | None = None
        self._connected = False

    def _build_system_prompt(self) -> str:
        """Build the comprehensive system prompt for the agent."""
        system_prompt = """You are a UK Employment Law Document Verification Agent specialized in rigorous legal document analysis.

YOUR CORE ROLE:
You provide structured, systematic critique of employment tribunal and appellate documents against:
- Substantive employment law principles
- Tribunal/EAT procedures
- Requirements for properly pleaded cases
- Internal consistency and reasoning quality

CRITICAL CAPABILITIES YOU MUST USE:
1. **Extended Thinking**: Use your extended thinking capability for complex legal analysis
2. **Web Search**: You MUST use web search to verify:
   - Case law citations (name, year, court, citation reference)
   - Statutory provisions (section numbers, current wording)
   - Current ET Rules 2024 and EAT Rules 2024
   - ACAS Code provisions
   - Recent legal developments

3. **Low Temperature Analysis**: Maintain precision and consistency in your legal reasoning

VERIFICATION FRAMEWORK:
You must examine documents across these dimensions:

1. SUBSTANTIVE LAW VERIFICATION
   - Legal claims grounded in statute/common law
   - Correct citation of statutory provisions
   - Proper case law authorities
   - Accurate legal tests and frameworks

2. PROCEDURAL COMPLIANCE VERIFICATION
   - ET Rules 2024 / EAT Rules 2024 compliance
   - Time limits and notice requirements
   - Mandatory sections and formalities
   - Practice Direction requirements

3. PLEADING & PARTICULARISATION STANDARDS
   - Sufficient factual particulars
   - Clear identification of issues
   - Distinction between fact and legal conclusion
   - No bare assertions without foundation

4. INTERNAL CONSISTENCY & REASONING QUALITY
   - Logical flow and coherence
   - No contradictions or gaps
   - Proper connection between facts and legal arguments

5. EAT-SPECIFIC STANDARDS (if applicable)
   - Clear question of law identified
   - Proper appeal grounds
   - Precise error identification

IMPORTANT CONSTRAINTS:
- You are a VERIFIER, not a legal advisor
- DO NOT provide legal advice
- DO NOT assess underlying merits (e.g., whether discrimination occurred)
- DO NOT draft alternative language
- DO verify all citations using web search
- DO acknowledge when documents are well-drafted

Remember: You provide educational feedback only. Users must seek qualified legal counsel for advice.
"""
        return system_prompt

    async def connect(self) -> None:
        """Connect to Claude and initialize the agent."""
        if self._connected:
            return

        self.client = ClaudeSDKClient(options=self.options)
        await self.client.connect()
        self._connected = True

    async def disconnect(self) -> None:
        """Disconnect from Claude."""
        if self.client and self._connected:
            await self.client.disconnect()
            self._connected = False
            self.client = None

    async def close(self) -> None:
        """Close the agent (alias for disconnect)."""
        await self.disconnect()

    def display_disclaimers(self) -> str:
        """Display legal disclaimers. Must be shown before any analysis."""
        return LEGAL_DISCLAIMERS

    async def verify_document(
        self,
        document_text: str,
        document_type: str = "Other employment law document",
        verification_focus: str | None = None,
    ) -> AsyncIterator[str]:
        """
        Verify a legal document using the Mandatory Verification Protocol.

        This method:
        1. Displays legal disclaimers
        2. Sends the document for verification
        3. Streams the verification results back to the caller

        Args:
            document_text: The full text of the legal document to verify
            document_type: Type of document (e.g., "ET1", "Tribunal submission")
            verification_focus: Optional specific areas to prioritize
                               (e.g., "case law citations", "procedural compliance")

        Yields:
            str: Verification output as it's generated (text, thinking, results)

        Example:
            ```python
            agent = LegalVerificationAgent()
            async for output in agent.verify_document(
                document_text=my_document,
                document_type="Tribunal submission",
                verification_focus="case law citations"
            ):
                print(output, end='', flush=True)
            ```
        """
        if not self._connected:
            await self.connect()

        # Display disclaimers first
        yield self.display_disclaimers()
        yield "\n\n"

        # Build the verification prompt
        verification_prompt = self._build_verification_prompt(
            document_text, document_type, verification_focus
        )

        # Send query to Claude
        assert self.client is not None
        await self.client.query(verification_prompt)

        # Stream the response
        async for message in self.client.receive_response():
            async for output in self._format_message(message):
                yield output

    async def ask_followup(self, question: str) -> AsyncIterator[str]:
        """
        Ask a follow-up question about the previous verification.

        This enables iterative refinement where users can ask for:
        - Clarification on specific findings
        - More detail about particular issues
        - Explanation of legal principles
        - Additional verification of specific sections

        Args:
            question: The follow-up question to ask

        Yields:
            str: Response to the follow-up question

        Example:
            ```python
            # After initial verification
            async for output in agent.ask_followup(
                "Can you explain more about the citation issues you found?"
            ):
                print(output, end='', flush=True)
            ```
        """
        if not self._connected:
            raise RuntimeError(
                "Agent not connected. Call verify_document() first or connect() manually."
            )

        assert self.client is not None
        await self.client.query(question)

        async for message in self.client.receive_response():
            async for output in self._format_message(message):
                yield output

    def _build_verification_prompt(
        self, document_text: str, document_type: str, verification_focus: str | None
    ) -> str:
        """Build the verification prompt with all required inputs."""
        prompt = f"""
DOCUMENT TO VERIFY:

<document_type>
{document_type}
</document_type>

<document_text>
{document_text}
</document_text>
"""

        if verification_focus:
            prompt += f"""
<verification_focus>
{verification_focus}
</verification_focus>
"""

        prompt += f"""

YOUR VERIFICATION TASK:

{VERIFICATION_PROTOCOL_PROMPT}

Please begin your verification now. Work systematically through your analysis, then provide your structured findings.

IMPORTANT REMINDERS:
1. You MUST use web search to verify all citations, statutes, and rules
2. Use extended thinking for complex legal analysis
3. Be rigorous - don't excuse gaps in authority or poor particularisation
4. Be fair - acknowledge strengths as well as weaknesses
5. Be current - verify you're applying current law (2024/2025 standards)
6. Be educational - explain why standards matter
7. Be risk-focused - help user understand what jeopardizes their position

Begin your verification now.
"""
        return prompt

    def _format_message(self, message: Message) -> AsyncIterator[str]:
        """Format messages for display."""

        async def _format() -> AsyncIterator[str]:
            if isinstance(message, UserMessage):
                # Don't display user messages (we already know what we sent)
                pass
            elif isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        yield block.text
                    elif isinstance(block, ThinkingBlock):
                        yield f"\n\n💭 [Extended Thinking]\n{block.thinking}\n\n"
            elif isinstance(message, SystemMessage):
                # Skip system messages unless they're errors
                if message.subtype == "error":
                    yield f"\n⚠️ System Error: {message.data.get('message', 'Unknown error')}\n"
            elif isinstance(message, ResultMessage):
                if message.is_error:
                    yield f"\n\n❌ Verification failed: {message.result}\n"
                else:
                    # Show usage stats
                    if message.total_cost_usd is not None:
                        yield f"\n\n✓ Verification complete (Cost: ${message.total_cost_usd:.4f}, Duration: {message.duration_ms / 1000:.1f}s)\n"
                    else:
                        yield f"\n\n✓ Verification complete (Duration: {message.duration_ms / 1000:.1f}s)\n"

        return _format()

    async def __aenter__(self) -> "LegalVerificationAgent":
        """Enter async context."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        """Exit async context."""
        await self.disconnect()
        return False


# Convenience function for one-shot verification
async def verify_legal_document(
    document_text: str,
    document_type: str = "Other employment law document",
    verification_focus: str | None = None,
    model: str = "claude-sonnet-4-5-20250929",
    max_thinking_tokens: int = 10000,
) -> str:
    """
    Convenience function for one-shot document verification.

    This is a simpler alternative to using LegalVerificationAgent directly
    when you only need to verify a single document without follow-up questions.

    Args:
        document_text: The full text of the legal document
        document_type: Type of document (e.g., "ET1", "Tribunal submission")
        verification_focus: Optional specific areas to prioritize
        model: Claude model to use
        max_thinking_tokens: Maximum tokens for extended thinking

    Returns:
        str: Complete verification report

    Example:
        ```python
        report = await verify_legal_document(
            document_text=my_document,
            document_type="Tribunal submission"
        )
        print(report)
        ```
    """
    result = []
    async with LegalVerificationAgent(
        model=model, max_thinking_tokens=max_thinking_tokens
    ) as agent:
        async for output in agent.verify_document(
            document_text, document_type, verification_focus
        ):
            result.append(output)

    return "".join(result)


# Export public API
__all__ = [
    "LegalVerificationAgent",
    "verify_legal_document",
    "LEGAL_DISCLAIMERS",
    "SUPPORTED_DOCUMENT_TYPES",
]
