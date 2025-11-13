# Legal Verification Protocol Agent

A specialized Claude Agent SDK implementation for UK Employment Law document verification.

## 🎯 Overview

The Legal Verification Protocol Agent is a focused micro-tool that provides rigorous, systematic verification of UK employment tribunal and appellate documents. It enforces a mandatory verification protocol that checks documents against:

- Substantive employment law principles
- Tribunal/EAT procedures (2024 Rules)
- Properly pleaded case requirements
- Internal consistency and reasoning quality

## ⚠️ CRITICAL LEGAL DISCLAIMER

**This is an educational verification tool, NOT legal advice or representation:**

- ❌ **NOT regulated** by the Solicitors Regulation Authority (SRA) or Bar Standards Board (BSB)
- ❌ **NOT a solicitor's practice** or barrister's chambers
- ❌ **Does NOT create** a solicitor-client or barrister-client relationship
- ❌ **Does NOT provide** legal advice or formal representation
- ✅ **Provides** information-only document review and educational feedback
- ✅ **Users remain solely responsible** for all deadlines, filings, and legal decisions

**⚖️ Users MUST seek qualified legal representation from a regulated solicitor or barrister. This tool cannot and does not replace professional legal counsel.**

## ✨ Key Features

### 1. Extended Thinking Mode
Uses Claude's extended thinking capability (up to 10,000 tokens) for complex legal analysis and reasoning.

### 2. Web Search Integration
**MANDATORY** web search verification of:
- Case law citations (name, year, court, citation reference)
- Statutory provisions (section numbers, current wording)
- Current Employment Tribunal Rules 2024 and EAT Rules 2024
- ACAS Code provisions
- Recent legal developments

### 3. Low Temperature Analysis
Configured with temperature 0.2 to minimize randomness and maintain consistency in legal analysis - critical for legal work where precision is essential.

### 4. Document Input Handling
Supports multiple input formats:
- Plain text
- PDF documents
- Microsoft Word (DOCX) documents

### 5. Comprehensive Legal Disclaimers
Always displays prominent legal disclaimers before showing verification results.

### 6. Iterative Refinement
Allows users to ask follow-up questions about specific findings, enabling deeper exploration of issues.

### 7. Citation Verification
Specific verification step where the agent searches for and validates each case citation and statutory reference mentioned in the document.

## 📋 Supported Document Types

- **ET1** - Employment Tribunal Claim Form
- **ET3** - Employment Tribunal Response Form
- **Tribunal submissions**
- **Written reasons** from tribunals
- **EAT grounds of appeal**
- **Skeleton arguments**
- **Application for amendment**
- **Application for reconsideration**
- **Case management applications**
- Other employment law documents

## 🚀 Quick Start

### Installation

```bash
# Install the Claude Agent SDK
pip install claude-agent-sdk

# Or install from source
cd /path/to/claude-agent-sdk-python
pip install -e .
```

### Basic Usage

```python
import asyncio
from claude_agent_sdk import LegalVerificationAgent

async def main():
    # Create the agent
    async with LegalVerificationAgent() as agent:
        # Read your document
        with open("my_tribunal_submission.txt", "r") as f:
            document_text = f.read()

        # Verify the document
        async for output in agent.verify_document(
            document_text=document_text,
            document_type="Tribunal submission",
            verification_focus="case law citations"  # Optional
        ):
            print(output, end='', flush=True)

        # Ask follow-up questions
        async for output in agent.ask_followup(
            "Can you elaborate on the procedural issues?"
        ):
            print(output, end='', flush=True)

asyncio.run(main())
```

### One-Shot Verification

For simple, one-time verifications:

```python
import asyncio
from claude_agent_sdk import verify_legal_document

async def main():
    document_text = """
    [Your legal document text here]
    """

    report = await verify_legal_document(
        document_text=document_text,
        document_type="ET1"
    )

    print(report)

asyncio.run(main())
```

## 💻 Usage Examples

### Command-Line Interface

See `legal_verification_agent_cli.py` for a full CLI implementation:

```bash
# Basic verification
python legal_verification_agent_cli.py \
    --file submission.txt \
    --type "Tribunal submission"

# With specific focus
python legal_verification_agent_cli.py \
    --file appeal.txt \
    --type "EAT grounds of appeal" \
    --focus "procedural compliance"

# Interactive mode (with follow-up questions)
python legal_verification_agent_cli.py \
    --file reasons.txt \
    --type "Written reasons" \
    --interactive
```

### Web Interface

See `web_interface/` for a complete Flask web application:

```bash
cd web_interface
pip install -r requirements.txt
python app.py
```

Then navigate to: http://localhost:5000

Features:
- Document upload (TXT, PDF, DOCX)
- Real-time verification streaming
- Interactive follow-up questions
- Session management
- Verification history

## 🔍 Verification Framework

The agent examines documents across five dimensions:

### 1. Substantive Law Verification
- Legal claims grounded in statute/common law
- Correct statutory provision citations
- Proper case law authorities
- Accurate legal tests and frameworks (e.g., Burchell test, protected disclosure test)
- Correct application of discrimination law, TUPE, etc.

### 2. Procedural Compliance Verification
- ET Rules 2024 / EAT Rules 2024 compliance
- Time limits and notice requirements
- Mandatory sections and formalities
- Practice Direction requirements
- Correct rule citations (e.g., Rule 29 for reconsideration)

### 3. Pleading & Particularisation Standards
- Sufficient factual particulars (dates, times, people, incidents)
- Clear identification of issues
- Distinction between fact and legal conclusion
- No bare assertions without foundation
- Proper comparator identification (for discrimination claims)

### 4. Internal Consistency & Reasoning Quality
- Logical flow and coherence
- No contradictions or gaps
- Proper connection between facts and legal arguments
- Coherent chronology

### 5. EAT-Specific Standards (if applicable)
- Clear question of law identified
- Proper appeal grounds (error of law, perversity, procedural irregularity)
- Stringent perversity test acknowledged
- Precise error identification with paragraph references

## 📊 Output Format

Verification results are structured as:

### Summary
- **Final Verdict**: Single clear sentence on overall validity
- **List of Findings**: Bulleted summary of all issues discovered

### Detailed Verification Log
Step-by-step verification with:
- Location quotes from document
- Issue classification (Critical Error or Justification Gap)
- Detailed explanation of problems
- Web search verification notes

### Categories of Issues

**Critical Errors** (❌)
- Break the logical chain of argument
- Misapplication of statutory tests
- Incorrect tribunal procedure
- Citing non-existent cases
- Misquoting statutes

**Justification Gaps** (⚠️)
- Correct conclusion but insufficient legal authority
- Missing case law citations
- Incomplete procedural steps
- Additional reasoning needed

## 🛠️ Configuration

### Agent Parameters

```python
agent = LegalVerificationAgent(
    model="claude-sonnet-4-5-20250929",  # Claude model
    max_thinking_tokens=10000,            # Extended thinking capacity
    temperature=0.2,                      # Low for legal consistency
    mcp_servers={}                        # Optional MCP servers
)
```

### Temperature Setting

**Why Low Temperature (0.2)?**
- Minimizes randomness in legal analysis
- Maintains consistency across similar documents
- Reduces risk of hallucination in citations
- Critical for reproducible legal verification

High temperature may lead to more random errors, which could be harmful in legal contexts.

### Extended Thinking

**Why 10,000 Tokens?**
- Complex legal reasoning requires extensive analysis
- Multiple claims often need independent verification
- Citation checking requires thorough web searches
- Procedural rules require careful cross-referencing

## 🔧 Advanced Usage

### Custom Focus Areas

```python
async for output in agent.verify_document(
    document_text=doc,
    document_type="Tribunal submission",
    verification_focus="time limits and early conciliation compliance"
):
    print(output, end='')
```

### Multiple Document Verification

```python
async with LegalVerificationAgent() as agent:
    for doc_path in document_paths:
        doc_text = Path(doc_path).read_text()
        async for output in agent.verify_document(doc_text, "ET1"):
            save_to_file(output, f"{doc_path}.verification.txt")
```

### Integration with Document Processing

```python
from pypdf import PdfReader
from claude_agent_sdk import LegalVerificationAgent

async def verify_pdf(pdf_path: str):
    # Extract text from PDF
    reader = PdfReader(pdf_path)
    text = "\n\n".join(page.extract_text() for page in reader.pages)

    # Verify
    async with LegalVerificationAgent() as agent:
        async for output in agent.verify_document(text, "Tribunal submission"):
            print(output, end='')
```

## 📚 Technical Details

### Architecture

The agent is built on:
- **Claude Agent SDK**: Provides the foundation for Claude interactions
- **Claude Sonnet 4.5**: Latest model with extended thinking
- **Streaming Responses**: Real-time output as verification progresses
- **Session Management**: Maintains context for follow-up questions

### Implementation Files

- `src/claude_agent_sdk/legal_verification_agent.py` - Core agent implementation
- `examples/legal_verification_agent_cli.py` - Command-line interface
- `examples/web_interface/` - Flask web application

### Dependencies

```
claude-agent-sdk>=0.1.6
pypdf>=3.17.0          # For PDF support
python-docx>=1.1.0     # For DOCX support
flask>=3.0.0           # For web interface
```

## 🧪 Testing

### Test the CLI

```bash
# Create a test document
cat > test_submission.txt << 'EOF'
1. The Claimant was employed from January 2022 to March 2024.

2. The Claimant was dismissed on grounds of misconduct under section 98(2)(b).

3. The dismissal was fair under section 98(4) because the employer followed a fair procedure.

4. The Claimant claims unfair dismissal under the Employment Rights Act 1996.
EOF

# Run verification
python legal_verification_agent_cli.py \
    --file test_submission.txt \
    --type "Tribunal submission"
```

### Expected Issues
The agent should identify:
- ❌ Vague dates ("January 2022" - needs specific dates)
- ⚠️ Missing case law (no Burchell test mentioned)
- ⚠️ Missing procedural details (what procedure was followed?)
- ⚠️ No time limit analysis
- ⚠️ No early conciliation mention

## 🔒 Privacy & Security

- **No Data Storage**: Documents are processed in real-time and not stored
- **Session-Based**: Context maintained only during active sessions
- **API Key Security**: Uses Claude CLI's secure credential management
- **No Third-Party Sharing**: All processing via Claude API only

## 📖 Further Reading

- [Claude Agent SDK Documentation](https://docs.anthropic.com/claude/docs/claude-code/sdk)
- [Employment Tribunal Rules 2024](https://www.gov.uk/government/publications/employment-tribunals-rules-of-procedure-2013)
- [Employment Appeal Tribunal Rules 2024](https://www.gov.uk/government/publications/employment-appeal-tribunal-rules)
- [ACAS Codes of Practice](https://www.acas.org.uk/acas-codes-of-practice)

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional document type templates
- Enhanced citation database
- More comprehensive procedural rule checking
- Integration with legal databases
- Automated testing suite

## ⚖️ Legal Notes

This tool is provided for educational purposes only. The creators make no warranties about accuracy or suitability for any purpose. Users are solely responsible for:

- Verifying all information
- Meeting all deadlines
- Seeking professional legal advice
- Ensuring compliance with all applicable laws and rules

**This tool does not replace professional legal representation.**

## 📧 Support

For questions, issues, or contributions:
- GitHub: https://github.com/anthropics/claude-agent-sdk-python
- Documentation: https://docs.anthropic.com/claude/docs/claude-code/sdk

---

**Remember: This is an educational tool. Always seek qualified legal representation for legal matters.**
