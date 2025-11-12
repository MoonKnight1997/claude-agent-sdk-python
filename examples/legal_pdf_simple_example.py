#!/usr/bin/env python3
"""Simple example of the Legal PDF Extraction Agent.

This example demonstrates how to create a test PDF and process it
with the legal document extraction agent.

Usage:
    python examples/legal_pdf_simple_example.py
"""

import asyncio
from pathlib import Path

# First, create a test PDF with sample legal content
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("Note: reportlab not installed. Cannot create test PDF.")
    print("Install with: pip install reportlab")


def create_sample_legal_pdf(output_path: str) -> bool:
    """Create a sample legal document PDF for testing.

    Args:
        output_path: Path where the PDF should be created

    Returns:
        True if successful, False otherwise
    """
    if not REPORTLAB_AVAILABLE:
        return False

    try:
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter

        # Page 1 - Title and introduction
        c.setFont("Helvetica-Bold", 16)
        c.drawString(72, height - 72, "EMPLOYMENT TRIBUNAL JUDGMENT")

        c.setFont("Helvetica", 12)
        c.drawString(72, height - 120, "Case Number: ET/2024/0123")
        c.drawString(72, height - 140, "Date: 15 January 2024")

        c.setFont("Helvetica-Bold", 12)
        c.drawString(72, height - 180, "Claimant:")
        c.setFont("Helvetica", 12)
        c.drawString(72, height - 200, "Jane Smith")

        c.setFont("Helvetica-Bold", 12)
        c.drawString(72, height - 240, "Respondent:")
        c.setFont("Helvetica", 12)
        c.drawString(72, height - 260, "ABC Corporation Limited")

        c.setFont("Helvetica-Bold", 14)
        c.drawString(72, height - 320, "SUMMARY")

        c.setFont("Helvetica", 11)
        y = height - 360
        lines = [
            "The claimant alleges unfair dismissal and discrimination.",
            "The hearing took place on 10-12 January 2024.",
            "The tribunal finds in favor of the claimant on the following grounds:",
            "",
            "1. The dismissal was procedurally unfair",
            "2. There was insufficient evidence of misconduct",
            "3. The investigation was inadequate",
        ]

        for line in lines:
            c.drawString(72, y, line)
            y -= 20

        # Footer with page number (this should be removed in cleaning)
        c.setFont("Helvetica", 9)
        c.drawString(width / 2 - 20, 40, "Page 1 of 2")

        c.showPage()

        # Page 2 - Detailed findings
        c.setFont("Helvetica-Bold", 14)
        c.drawString(72, height - 72, "DETAILED FINDINGS")

        c.setFont("Helvetica", 11)
        y = height - 120
        detailed_lines = [
            "The tribunal heard evidence from multiple witnesses and reviewed",
            "documentary evidence including emails, contracts, and company policies.",
            "",
            "Key Findings:",
            "",
            "• The claimant was dismissed without proper notice",
            "• No formal disciplinary procedure was followed",
            "• The respondent failed to consider alternative sanctions",
            "• There was a breach of the employment contract",
            "",
            "REMEDY",
            "",
            "The tribunal awards:",
            "1. Compensation for unfair dismissal: £15,000",
            "2. Notice pay: £3,000",
            "3. Loss of statutory rights: £500",
            "",
            "Total award: £18,500",
        ]

        for line in detailed_lines:
            if y < 100:  # Start new page if needed
                c.setFont("Helvetica", 9)
                c.drawString(width / 2 - 20, 40, "Page 2 of 2")
                c.showPage()
                c.setFont("Helvetica", 11)
                y = height - 72

            if line.startswith("•") or line.startswith("1.") or line.startswith("2."):
                c.drawString(90, y, line)
            elif ":" in line or line.isupper():
                c.setFont("Helvetica-Bold", 11)
                c.drawString(72, y, line)
                c.setFont("Helvetica", 11)
            else:
                c.drawString(72, y, line)
            y -= 18

        # Footer
        c.setFont("Helvetica", 9)
        c.drawString(width / 2 - 20, 40, "Page 2 of 2")

        c.save()
        return True

    except Exception as e:
        print(f"Error creating PDF: {e}")
        return False


async def main():
    """Main example function."""
    # Create test PDF
    test_pdf_path = "CASE_20240115_tribunal_judgment_v1.pdf"

    print("=" * 60)
    print("Legal PDF Extraction Agent - Simple Example")
    print("=" * 60)

    if REPORTLAB_AVAILABLE:
        print("\n1. Creating sample legal PDF...")
        if create_sample_legal_pdf(test_pdf_path):
            print(f"   ✓ Created: {test_pdf_path}")
        else:
            print(f"   ✗ Failed to create PDF")
            return
    else:
        print("\n⚠ Cannot create test PDF (reportlab not installed)")
        print("Please provide your own PDF file and use:")
        print(
            f"  python examples/legal_pdf_extraction_agent.py <your_pdf_file.pdf>"
        )
        return

    # Import and run the agent
    print("\n2. Processing PDF with agent...")
    try:
        from legal_pdf_extraction_agent import process_pdf_with_agent

        output_path = await process_pdf_with_agent(test_pdf_path)

        if output_path and Path(output_path).exists():
            print("\n3. ✓ Processing complete!")
            print(f"\n   Input:  {test_pdf_path}")
            print(f"   Output: {output_path}")

            # Show preview of the output
            print("\n4. Preview of output:")
            print("-" * 60)
            with open(output_path) as f:
                lines = f.readlines()
                # Show first 30 lines
                for line in lines[:30]:
                    print(line.rstrip())
                if len(lines) > 30:
                    print(f"\n... ({len(lines) - 30} more lines)")
            print("-" * 60)

            print(
                f"\n✓ Full output available in: {output_path}"
            )
        else:
            print("\n✗ Processing failed - no output file created")

    except ImportError:
        print("\n✗ Could not import legal_pdf_extraction_agent")
        print("   Make sure you're running from the examples directory")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback

        traceback.print_exc()

    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
