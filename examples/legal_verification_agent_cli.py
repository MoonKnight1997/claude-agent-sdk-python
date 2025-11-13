#!/usr/bin/env python3
"""
Example CLI for the Legal Verification Protocol Agent.

This example demonstrates how to use the LegalVerificationAgent for UK employment
law document verification through a command-line interface.

Usage:
    # Verify a document from a file
    python legal_verification_agent_cli.py --file document.txt --type "Tribunal submission"

    # Verify a document with specific focus areas
    python legal_verification_agent_cli.py --file document.txt --type "ET1" --focus "case law citations"

    # Interactive mode (verify then ask follow-up questions)
    python legal_verification_agent_cli.py --file document.txt --interactive

Requirements:
    - Claude CLI must be installed (see https://docs.anthropic.com/claude/docs/claude-cli)
    - API key configured for Claude Code
"""

import argparse
import asyncio
import sys
from pathlib import Path

try:
    from claude_agent_sdk import SUPPORTED_DOCUMENT_TYPES, LegalVerificationAgent
except ImportError:
    print(
        "Error: claude-agent-sdk not installed. Install with: pip install claude-agent-sdk"
    )
    sys.exit(1)


async def verify_document_cli(
    document_path: Path,
    document_type: str,
    verification_focus: str | None = None,
    interactive: bool = False,
) -> None:
    """
    Run the legal verification agent from the command line.

    Args:
        document_path: Path to the document file
        document_type: Type of document to verify
        verification_focus: Optional focus areas for verification
        interactive: Whether to enter interactive mode for follow-up questions
    """
    # Read the document
    try:
        document_text = document_path.read_text(encoding="utf-8")
    except Exception as e:
        print(f"Error reading document: {e}", file=sys.stderr)
        sys.exit(1)

    print("=" * 80)
    print("Legal Verification Protocol Agent")
    print("UK Employment Law Document Verification")
    print("=" * 80)
    print()

    # Create and use the agent
    async with LegalVerificationAgent() as agent:
        print(f"📄 Document: {document_path}")
        print(f"📋 Document Type: {document_type}")
        if verification_focus:
            print(f"🔍 Focus Areas: {verification_focus}")
        print()

        # Verify the document
        print("🔄 Starting verification...\n")
        async for output in agent.verify_document(
            document_text=document_text,
            document_type=document_type,
            verification_focus=verification_focus,
        ):
            print(output, end="", flush=True)

        # Interactive mode for follow-up questions
        if interactive:
            print("\n\n" + "=" * 80)
            print("Interactive Mode - Ask Follow-up Questions")
            print("=" * 80)
            print("(Type 'exit' or 'quit' to end the session)\n")

            while True:
                try:
                    # Get user question
                    question = input("\n❓ Your question: ").strip()

                    if question.lower() in ["exit", "quit", ""]:
                        print("\n👋 Ending interactive session.")
                        break

                    # Ask follow-up
                    print(f"\n💬 Claude's response:\n")
                    async for output in agent.ask_followup(question):
                        print(output, end="", flush=True)

                except KeyboardInterrupt:
                    print("\n\n👋 Ending interactive session.")
                    break
                except EOFError:
                    break


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Legal Verification Protocol Agent for UK Employment Law",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic verification
  %(prog)s --file submission.txt --type "Tribunal submission"

  # With specific focus
  %(prog)s --file appeal.txt --type "EAT grounds of appeal" --focus "procedural compliance"

  # Interactive mode
  %(prog)s --file reasons.txt --type "Written reasons" --interactive

Supported Document Types:
  - ET1
  - ET3
  - Tribunal submission
  - Written reasons
  - EAT grounds of appeal
  - Skeleton argument
  - Application for amendment
  - Application for reconsideration
  - Case management application
  - Other employment law document

Note:
  This is an educational verification tool, NOT legal advice.
  Always seek qualified legal representation for legal matters.
        """,
    )

    parser.add_argument(
        "--file",
        "-f",
        type=Path,
        required=True,
        help="Path to the document file to verify",
    )

    parser.add_argument(
        "--type",
        "-t",
        type=str,
        choices=SUPPORTED_DOCUMENT_TYPES,
        default="Other employment law document",
        help="Type of document being verified (default: Other employment law document)",
    )

    parser.add_argument(
        "--focus",
        type=str,
        help="Optional focus areas (e.g., 'case law citations', 'procedural compliance')",
    )

    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Enable interactive mode for follow-up questions after verification",
    )

    parser.add_argument(
        "--model",
        type=str,
        default="claude-sonnet-4-5-20250929",
        help="Claude model to use (default: claude-sonnet-4-5-20250929)",
    )

    parser.add_argument(
        "--thinking-tokens",
        type=int,
        default=10000,
        help="Maximum tokens for extended thinking (default: 10000)",
    )

    args = parser.parse_args()

    # Validate file exists
    if not args.file.exists():
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    # Run the verification
    try:
        asyncio.run(
            verify_document_cli(
                document_path=args.file,
                document_type=args.type,
                verification_focus=args.focus,
                interactive=args.interactive,
            )
        )
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
