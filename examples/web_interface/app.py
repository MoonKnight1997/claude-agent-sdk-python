#!/usr/bin/env python3
"""
Web Interface for the Legal Verification Protocol Agent.

This Flask application provides a simple web interface for UK employment law
document verification with:
- Document upload (text, PDF, DOCX)
- Real-time verification streaming
- Interactive follow-up questions
- Document history
- Optional donation integration

Usage:
    python app.py

Then navigate to: http://localhost:5000

Requirements:
    pip install flask flask-cors pypdf python-docx
"""

import asyncio
import io
import json
import os
import secrets
from datetime import datetime
from pathlib import Path
from typing import Any

from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)

try:
    from claude_agent_sdk import SUPPORTED_DOCUMENT_TYPES, LegalVerificationAgent
except ImportError:
    print("Error: claude-agent-sdk not installed.")
    print("Install with: pip install claude-agent-sdk")
    exit(1)

# Try to import document processing libraries
try:
    import pypdf
    from pypdf import PdfReader

    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    print("Warning: PDF support not available. Install with: pip install pypdf")

try:
    import docx

    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False
    print("Warning: DOCX support not available. Install with: pip install python-docx")

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max file size

# Store active agents per session (in production, use Redis or similar)
active_agents: dict[str, LegalVerificationAgent] = {}

# Store verification history per session
verification_history: dict[str, list[dict[str, Any]]] = {}


def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file."""
    if not PDF_SUPPORT:
        raise ValueError("PDF support not available. Install pypdf.")

    pdf_file = io.BytesIO(file_content)
    reader = PdfReader(pdf_file)

    text_parts = []
    for page in reader.pages:
        text_parts.append(page.extract_text())

    return "\n\n".join(text_parts)


def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file."""
    if not DOCX_SUPPORT:
        raise ValueError("DOCX support not available. Install python-docx.")

    docx_file = io.BytesIO(file_content)
    doc = docx.Document(docx_file)

    text_parts = []
    for paragraph in doc.paragraphs:
        text_parts.append(paragraph.text)

    return "\n\n".join(text_parts)


def get_or_create_agent() -> LegalVerificationAgent:
    """Get or create agent for current session."""
    session_id = session.get("session_id")
    if not session_id:
        session_id = secrets.token_hex(16)
        session["session_id"] = session_id

    if session_id not in active_agents:
        agent = LegalVerificationAgent()
        active_agents[session_id] = agent

    return active_agents[session_id]


def get_verification_history() -> list[dict[str, Any]]:
    """Get verification history for current session."""
    session_id = session.get("session_id")
    if not session_id:
        return []

    return verification_history.get(session_id, [])


def add_to_history(
    document_type: str, document_preview: str, verification_result: str
) -> None:
    """Add verification to history."""
    session_id = session.get("session_id")
    if not session_id:
        return

    if session_id not in verification_history:
        verification_history[session_id] = []

    verification_history[session_id].append(
        {
            "timestamp": datetime.now().isoformat(),
            "document_type": document_type,
            "document_preview": document_preview[:200] + "..."
            if len(document_preview) > 200
            else document_preview,
            "verification_result": verification_result[:500] + "..."
            if len(verification_result) > 500
            else verification_result,
        }
    )


@app.route("/")
def index() -> str:
    """Render main page."""
    history = get_verification_history()
    return render_template(
        "index.html",
        document_types=SUPPORTED_DOCUMENT_TYPES,
        pdf_support=PDF_SUPPORT,
        docx_support=DOCX_SUPPORT,
        history=history,
    )


@app.route("/api/verify", methods=["POST"])
def verify_document() -> Any:
    """
    API endpoint for document verification.

    Accepts:
    - Form data: document_text, document_type, verification_focus
    - File upload: document_file (text, PDF, or DOCX)

    Returns:
    - JSON with verification results
    """
    try:
        # Get document text
        document_text = None
        document_type = request.form.get("document_type", "Other employment law document")
        verification_focus = request.form.get("verification_focus", None)

        # Check if file was uploaded
        if "document_file" in request.files:
            file = request.files["document_file"]
            if file.filename and file.filename != "":
                file_content = file.read()
                file_ext = Path(file.filename).suffix.lower()

                if file_ext == ".pdf":
                    if not PDF_SUPPORT:
                        return jsonify(
                            {"error": "PDF support not available on this server"}
                        ), 400
                    document_text = extract_text_from_pdf(file_content)
                elif file_ext == ".docx":
                    if not DOCX_SUPPORT:
                        return jsonify(
                            {"error": "DOCX support not available on this server"}
                        ), 400
                    document_text = extract_text_from_docx(file_content)
                elif file_ext == ".txt":
                    document_text = file_content.decode("utf-8")
                else:
                    return jsonify(
                        {
                            "error": f"Unsupported file type: {file_ext}. Please upload .txt, .pdf, or .docx"
                        }
                    ), 400

        # Fall back to form text if no file
        if not document_text:
            document_text = request.form.get("document_text")

        if not document_text:
            return jsonify({"error": "No document text provided"}), 400

        # Get or create agent
        agent = get_or_create_agent()

        # Run verification
        async def run_verification() -> str:
            results = []
            if not agent._connected:
                await agent.connect()

            async for output in agent.verify_document(
                document_text=document_text,
                document_type=document_type,
                verification_focus=verification_focus if verification_focus else None,
            ):
                results.append(output)

            return "".join(results)

        # Run async verification
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(run_verification())
        loop.close()

        # Add to history
        add_to_history(document_type, document_text, result)

        return jsonify(
            {
                "success": True,
                "verification_result": result,
                "document_type": document_type,
            }
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/followup", methods=["POST"])
def ask_followup() -> Any:
    """
    API endpoint for follow-up questions.

    Accepts:
    - JSON: {"question": "..."}

    Returns:
    - JSON with response
    """
    try:
        data = request.get_json()
        question = data.get("question")

        if not question:
            return jsonify({"error": "No question provided"}), 400

        # Get agent
        agent = get_or_create_agent()

        # Run follow-up
        async def run_followup() -> str:
            results = []
            async for output in agent.ask_followup(question):
                results.append(output)
            return "".join(results)

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(run_followup())
        loop.close()

        return jsonify({"success": True, "response": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/clear-session", methods=["POST"])
def clear_session() -> Any:
    """Clear session and disconnect agent."""
    session_id = session.get("session_id")

    if session_id:
        # Disconnect agent
        if session_id in active_agents:
            agent = active_agents[session_id]
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(agent.disconnect())
            loop.close()
            del active_agents[session_id]

        # Clear history
        if session_id in verification_history:
            del verification_history[session_id]

    # Clear session
    session.clear()

    return jsonify({"success": True})


@app.route("/static/<path:filename>")
def serve_static(filename: str) -> Any:
    """Serve static files."""
    return send_from_directory("static", filename)


@app.route("/donate")
def donate() -> str:
    """Donation page (placeholder)."""
    return render_template("donate.html")


@app.route("/about")
def about() -> str:
    """About page with disclaimers."""
    return render_template("about.html")


# Cleanup on shutdown
@app.teardown_appcontext
def cleanup_agents(error: Any = None) -> None:
    """Clean up agents on shutdown."""
    # Note: In production, you'd want proper cleanup
    pass


if __name__ == "__main__":
    print("=" * 80)
    print("Legal Verification Protocol Agent - Web Interface")
    print("=" * 80)
    print()
    print("Starting server...")
    print()
    print("⚠️  IMPORTANT LEGAL DISCLAIMER:")
    print("   This is an educational tool, NOT legal advice.")
    print("   Users must seek qualified legal representation.")
    print()
    print("Access the application at: http://localhost:5000")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 80)

    app.run(debug=True, host="0.0.0.0", port=5000)
