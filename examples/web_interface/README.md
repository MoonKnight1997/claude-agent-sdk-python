# Legal Verification Protocol Agent - Web Interface

A Flask-based web interface for the UK Employment Law Legal Verification Protocol Agent.

## 🎯 Overview

This web application provides an accessible interface for verifying UK employment law documents against substantive law, procedural requirements, and drafting standards. It features:

- **Document Upload**: Support for TXT, PDF, and DOCX formats
- **Real-time Verification**: Streaming verification results as they're generated
- **Interactive Follow-up**: Ask clarifying questions about verification findings
- **Session Management**: Maintain conversation context across multiple queries
- **Comprehensive Disclaimers**: Clear legal disclaimers displayed prominently

## ⚠️ CRITICAL LEGAL DISCLAIMER

**This is an educational verification tool, NOT legal advice or representation:**

- ❌ NOT regulated by the Solicitors Regulation Authority (SRA) or Bar Standards Board (BSB)
- ❌ NOT a solicitor's practice or barrister's chambers
- ❌ Does NOT create a solicitor-client or barrister-client relationship
- ❌ Does NOT provide legal advice or formal representation
- ✅ Provides information-only document review and educational feedback
- ✅ Users remain solely responsible for all deadlines, filings, and legal decisions

**⚖️ Users MUST seek qualified legal representation from a regulated solicitor or barrister. This tool cannot and does not replace professional legal counsel.**

## 📋 Requirements

### System Requirements
- Python 3.10 or higher
- Claude CLI installed and configured (see [Claude CLI docs](https://docs.anthropic.com/claude/docs/claude-cli))
- API key for Claude Code

### Python Dependencies
```bash
pip install -r requirements.txt
```

Required packages:
- `flask>=3.0.0` - Web framework
- `flask-cors>=4.0.0` - CORS support
- `pypdf>=3.17.0` - PDF document processing
- `python-docx>=1.1.0` - DOCX document processing
- `claude-agent-sdk>=0.1.6` - Claude Agent SDK

## 🚀 Installation

### 1. Install Claude Agent SDK

If not already installed:

```bash
# From source (development)
cd /path/to/claude-agent-sdk-python
pip install -e .

# Or from PyPI (when published)
pip install claude-agent-sdk
```

### 2. Install Web Interface Dependencies

```bash
cd examples/web_interface
pip install -r requirements.txt
```

### 3. Configure Environment (Optional)

Create a `.env` file for environment variables:

```bash
# .env
SECRET_KEY=your-secret-key-here
FLASK_ENV=development  # or production
```

## 🏃 Running the Application

### Development Mode

```bash
python app.py
```

The application will be available at: http://localhost:5000

### Production Mode

For production deployment, use a WSGI server like Gunicorn:

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📚 Usage

### Web Interface

1. **Navigate to the homepage**: http://localhost:5000
2. **Select document type**: Choose from ET1, ET3, Tribunal submission, etc.
3. **Upload or paste document**:
   - Upload a file (TXT, PDF, or DOCX)
   - OR paste text directly into the text area
4. **Optional**: Specify verification focus areas (e.g., "case law citations")
5. **Click "Verify Document"**: Wait for the verification to complete
6. **Review results**: Read the structured verification report
7. **Ask follow-ups**: Use the follow-up question box for clarifications

### API Endpoints

#### POST /api/verify
Verify a legal document.

**Request:**
- Content-Type: `multipart/form-data`
- Parameters:
  - `document_type`: Type of document (string)
  - `verification_focus`: Optional focus areas (string)
  - `document_file`: File upload (optional)
  - `document_text`: Text content (optional)

**Response:**
```json
{
  "success": true,
  "verification_result": "... full verification report ...",
  "document_type": "Tribunal submission"
}
```

#### POST /api/followup
Ask a follow-up question about the previous verification.

**Request:**
- Content-Type: `application/json`
- Body:
```json
{
  "question": "Can you elaborate on the citation issues?"
}
```

**Response:**
```json
{
  "success": true,
  "response": "... detailed response ..."
}
```

#### POST /api/clear-session
Clear the current session and disconnect the agent.

**Response:**
```json
{
  "success": true
}
```

## 🏗️ Architecture

### File Structure
```
web_interface/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── templates/             # HTML templates
│   ├── base.html         # Base template with nav/footer
│   ├── index.html        # Main verification page
│   ├── about.html        # About page with disclaimers
│   └── donate.html       # Donation page (placeholder)
└── static/               # Static assets
    ├── css/
    │   └── style.css     # Custom styles
    └── js/               # (Reserved for future JS)
```

### Key Components

**Flask Application (`app.py`)**
- Handles HTTP requests and routing
- Manages agent lifecycle per session
- Provides document processing utilities
- Implements API endpoints

**Legal Verification Agent**
- Core agent from `claude_agent_sdk.legal_verification_agent`
- Configured with extended thinking and low temperature
- Maintains conversation context
- Performs verification using Claude Sonnet 4.5

**Document Processing**
- `extract_text_from_pdf()`: Extract text from PDF files
- `extract_text_from_docx()`: Extract text from DOCX files
- Supports plain text input

## 🎨 Customization

### Styling
Edit `static/css/style.css` to customize:
- Color scheme (CSS variables in `:root`)
- Layout and spacing
- Component styling

### Templates
Modify HTML templates in `templates/`:
- `base.html`: Update navigation, footer, or overall layout
- `index.html`: Customize verification form and results display
- `about.html`: Update project information
- `donate.html`: Add donation integration (Stripe, PayPal, etc.)

### Agent Configuration
In `app.py`, adjust agent parameters:

```python
agent = LegalVerificationAgent(
    model="claude-sonnet-4-5-20250929",  # Model selection
    max_thinking_tokens=10000,            # Extended thinking capacity
    temperature=0.2,                      # Consistency level
)
```

## 💰 Donation Integration

The `/donate` page is a placeholder. To accept donations:

### Stripe Integration
```bash
pip install stripe
```

```python
import stripe
stripe.api_key = "your_stripe_secret_key"

@app.route('/api/create-payment-intent', methods=['POST'])
def create_payment():
    intent = stripe.PaymentIntent.create(
        amount=1000,  # £10.00 in pence
        currency='gbp',
    )
    return jsonify({'clientSecret': intent.client_secret})
```

### Other Options
- PayPal: Simple donation buttons
- GitHub Sponsors: For open-source projects
- Buy Me a Coffee: Casual supporter contributions
- Ko-fi: Alternative supporter platform

## 🔒 Security Considerations

### Production Deployment

1. **Use HTTPS**: Always use SSL/TLS in production
2. **Set SECRET_KEY**: Use a strong, random secret key
3. **Configure CORS**: Restrict allowed origins in production
4. **Rate Limiting**: Implement rate limiting to prevent abuse
5. **File Upload Validation**: Already implemented (16MB limit, type checking)
6. **Session Security**: Use secure session cookies
7. **Environment Variables**: Never commit secrets to version control

### Example Production Configuration

```python
# app.py production settings
app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=timedelta(hours=1)
)
```

## 🧪 Testing

### Manual Testing
1. Test document upload (all supported formats)
2. Test text paste functionality
3. Verify error handling (invalid files, missing data)
4. Test follow-up questions
5. Verify session management
6. Check responsive design on mobile

### Automated Testing (Future)
```bash
pytest tests/test_web_interface.py
```

## 🐛 Troubleshooting

### Common Issues

**"Error: claude-agent-sdk not installed"**
- Install the SDK: `pip install claude-agent-sdk` or `pip install -e /path/to/sdk`

**"PDF support not available"**
- Install pypdf: `pip install pypdf`

**"DOCX support not available"**
- Install python-docx: `pip install python-docx`

**"Claude CLI not found"**
- Install Claude CLI: See [Claude CLI documentation](https://docs.anthropic.com/claude/docs/claude-cli)
- Configure API key

**Verification takes too long**
- This is normal for complex documents with extended thinking
- Consider adding timeout handling for production

**Session data not persisting**
- In development, sessions are in-memory and cleared on restart
- For production, use Redis or database-backed sessions

## 📖 Documentation

- [Claude Agent SDK Documentation](https://docs.anthropic.com/claude/docs/claude-code/sdk)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Legal Verification Agent Module](../../src/claude_agent_sdk/legal_verification_agent.py)

## 📄 License

See the main repository LICENSE file.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## ⚖️ Legal Note

This tool is provided for educational purposes only. The creators and contributors make no warranties about its accuracy or suitability for any particular purpose. Users are solely responsible for verifying information and seeking professional legal advice.
