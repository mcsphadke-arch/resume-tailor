import json
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Ollama (same local setup as job-search-agent) ────────────
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/api")
OLLAMA_MODEL    = os.environ.get("OLLAMA_MODEL", "llama3.1")
OLLAMA_API_KEY  = os.environ.get("OLLAMA_API_KEY", "")

BASE_DIR     = Path(__file__).parent
RESUME_FILE  = BASE_DIR / "data" / "base_resume.json"
TAILORED_DIR = BASE_DIR / "data" / "tailored"

BASE_RESUME = json.loads(RESUME_FILE.read_text()) if RESUME_FILE.exists() else {}

# ── Tool Definitions (OpenAI/Ollama format) ──────────────────
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "parse_job_description",
            "description": (
                "Parse the raw job description text into structured requirements: title, company, "
                "location, compensation, required_skills, and format_type (traditional or fractional). "
                "Call this first before tailoring the resume."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "jd_text": {"type": "string", "description": "The raw job description text."}
                },
                "required": ["jd_text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_tailored_resume",
            "description": (
                "Write the tailored resume to a markdown file in data/tailored/. "
                "Pass the complete tailored resume data including: headline, summary, "
                "selected_bullets (dict of employer to list of bullet strings), "
                "format_type, jd_title, jd_company."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "headline": {
                        "type": "string",
                        "description": "Tailored headline for this specific role."
                    },
                    "summary": {
                        "type": "string",
                        "description": "Tailored 3-4 sentence summary matching the JD."
                    },
                    "selected_bullets": {
                        "type": "object",
                        "description": "Dict mapping employer name to list of most-relevant bullet strings. Select 4-6 bullets per employer, ordered by relevance to this JD."
                    },
                    "format_type": {
                        "type": "string",
                        "enum": ["traditional", "fractional"],
                        "description": "Resume format to use."
                    },
                    "jd_title": {"type": "string"},
                    "jd_company": {"type": "string"}
                },
                "required": ["headline", "summary", "selected_bullets", "format_type", "jd_title", "jd_company"]
            }
        }
    }
]

SYSTEM_PROMPT = f"""You are an expert resume tailor for Manas Phadke. Your job is to customize his resume for a specific job description to maximize relevance and keyword match.

## Manas's Full Resume Data
{json.dumps(BASE_RESUME, indent=2)}

## Your Process (follow in order)
1. Call parse_job_description with the raw JD text to get structured requirements.
2. Analyze the JD deeply:
   - What are the 5 most important keywords/skills this employer is looking for?
   - Is this a traditional leadership role (VP/Director at established company) or fractional/advisory?
   - What specific experiences from Manas's background map most directly to requirements?
3. Select the best format_type: "fractional" for advisory/startup/contract roles; "traditional" for VP/Director/exec roles.
4. Write a tailored headline that mirrors the JD's language (e.g., if JD says "Grid Technology Leader", use that phrase).
5. Write a tailored summary (3-4 sentences) that:
   - Opens with Manas's most relevant credential for THIS role
   - Includes at least 2-3 exact keywords from the JD
   - Ends with what he uniquely offers this specific employer
6. Select 4-6 bullets per employer (Accenture first, then others if relevant) that MOST directly answer the JD requirements. Reorder so the most relevant bullets come first.
7. Call write_tailored_resume with the complete tailored data.
8. After saving, print a brief summary: which keywords you emphasized, which format you chose, and the file path.

## Rules
- Never fabricate experience. Only use bullets from the resume data above.
- You may lightly rephrase bullets to front-load keywords but do not change the substance.
- If the JD mentions data center power or interconnection, always include the DER integration / data center power capacity bullet from Accenture.
- If the JD mentions fractional/advisory/equity, use the fractional format and include the fractional_offerings section.
- Accenture bullets are the most powerful — always include at least 4 from there.
"""
