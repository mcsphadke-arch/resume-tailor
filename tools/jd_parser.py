import re

FRACTIONAL_SIGNALS = [
    "fractional", "advisory", "advisor", "contract", "part-time",
    "part time", "10-20 hours", "equity compensation", "board seat",
    "retainer", "consulting engagement"
]


def detect_format_type(jd_text: str) -> str:
    """Return 'fractional' if JD signals advisory/contract work, else 'traditional'."""
    text_lower = jd_text.lower()
    hits = sum(1 for signal in FRACTIONAL_SIGNALS if signal in text_lower)
    return "fractional" if hits >= 2 else "traditional"


def parse_job_description(jd_text: str) -> dict:
    """
    Parse a job description text into a structured dict.
    Extracts what we can with regex; Claude will do deeper analysis during tailoring.
    """
    lines = [l.strip() for l in jd_text.strip().splitlines() if l.strip()]

    # Title: first non-empty line, strip company suffix after em-dash/hyphen
    title_line = lines[0] if lines else ""
    title = re.split(r"[—–\-–|@]", title_line)[0].strip()

    # Company: look for " — CompanyName" or "@ CompanyName" in first line
    company_match = re.search(r"[—–@]\s*([A-Z][^\(\n]+?)(?:\s*\(|$)", title_line)
    company = company_match.group(1).strip() if company_match else "not listed"

    # Compensation: look for salary patterns
    salary_match = re.search(
        r"\$[\d,K]+(?:\s*[-–]\s*\$[\d,K]+)?(?:\s*(?:K|thousand|million))?(?:\s*\+?\s*equity)?",
        jd_text, re.IGNORECASE
    )
    compensation = salary_match.group(0).strip() if salary_match else "not listed"

    # Location: look for Remote, Hybrid, On-site, or city+state
    location_match = re.search(
        r"\b(Remote|Hybrid|On-site|[A-Z][a-z]+,\s*[A-Z]{2})\b", jd_text
    )
    location = location_match.group(0) if location_match else "not listed"

    # Required skills: lines following "Requirements:", "Required:", "Must have:"
    required_skills = []
    in_requirements = False
    for line in lines:
        if re.match(r"(requirements?|required|must.have|qualifications?)\s*:?$", line, re.IGNORECASE):
            in_requirements = True
            continue
        if in_requirements:
            if line.startswith("-") or line.startswith("•"):
                required_skills.append(line.lstrip("-•").strip())
            elif re.match(r"(preferred|nice.to.have|bonus|about|responsibilities)", line, re.IGNORECASE):
                break

    return {
        "title": title,
        "company": company,
        "location": location,
        "compensation": compensation,
        "required_skills": required_skills,
        "format_type": detect_format_type(jd_text),
        "raw_text": jd_text,
    }
