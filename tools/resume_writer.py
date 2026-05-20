import re
from datetime import date
from pathlib import Path

TAILORED_DIR = Path(__file__).parent.parent / "data" / "tailored"


def build_output_filename(jd_title: str, jd_company: str, run_date: str) -> str:
    def slugify(s: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:30]
    return f"{run_date}-{slugify(jd_company)}-{slugify(jd_title)}.md"


def _render_traditional(data: dict) -> str:
    lines = [
        "# MANAS PHADKE",
        "Frisco, TX | (312) 560-2401 | mcsphadke@gmail.com | linkedin.com/in/manas-phadke-79a6752a",
        "",
        f"## {data.get('headline', 'Grid Modernization & Digital Transformation Leader')}",
        "",
        data.get("summary", ""),
        "",
        "## CORE COMPETENCIES",
        "Grid Technologies: ADMS | DERMS | OMS/OMA | DMS | EMS | SCADA | FLISR | DTS | Distribution Automation | AMI",
        "Vendor Ecosystems: OSI (AspenTech) | Oracle Utilities | Schneider Electric | 15+ vendor assessments",
        "Leadership: Go-to-Market Strategy | Consultative Selling | Vendor Selection & RFPs | Program Delivery | Cross-Functional Team Leadership (25+) | AI Prompt Engineering | Regulatory & Interconnection Readiness",
        "",
        "## PROFESSIONAL EXPERIENCE",
    ]
    for employer, bullets in data.get("selected_bullets", {}).items():
        lines.append(f"### {employer}")
        for b in bullets:
            lines.append(f"- {b}")
        lines.append("")
    lines += [
        "## EDUCATION & CERTIFICATIONS",
        "- MBA – University of Chicago Booth School of Business",
        "- M.S., Electrical Engineering – Illinois Institute of Technology",
        "- B.S., Electrical Engineering – The MSU of Baroda",
        "- SAFe 6.0 Agilist Certified | Generative AI APIs (Skillsoft 2026) | Agentic AI (Accenture 2025)",
        "",
        "## THOUGHT LEADERSHIP",
        "- DistribuTech 2024: AEP ADMS/DERMS Integration",
        "- DistribuTech 2022: Consumers Energy FLISR Implementation",
        "- DistribuTech 2020: Operator Adoption During ADMS Implementation",
    ]
    return "\n".join(lines)


def _render_fractional(data: dict) -> str:
    lines = [
        "# MANAS PHADKE",
        "Fractional Advisor & Builder | Grid Modernization | ADMS / DERMS / OMS / EMS",
        "Frisco, TX | (312) 560-2401 | mcsphadke@gmail.com",
        "",
        f"_{data.get('summary', '')}_",
        "",
        "## HOW I WORK WITH STARTUPS & UTILITIES",
        "| AI-Powered POC Builds | Vendor Assessment Sprint | Fractional VP, Grid Strategy | Advisory Board / Equity Partner |",
        "|---|---|---|---|",
        "| Grid ops prototypes in weeks | 2-4 week ADMS/DERMS eval | 10-20 hrs/wk strategy & GTM | Open utility doors, shape PMF |",
        "",
        "## WHAT I BRING",
    ]
    for employer, bullets in data.get("selected_bullets", {}).items():
        lines.append(f"### {employer}")
        for b in bullets:
            lines.append(f"- {b}")
        lines.append("")
    lines += [
        "## BACKGROUND",
        "20+ years utilities consulting: Accenture (Senior Manager, 2015–Present) | Structure Group | CompuSharp | Collabera",
        "MBA, University of Chicago Booth | M.S. EE, Illinois Tech | SAFe 6.0 Agilist | Agentic AI Certified (Accenture 2025)",
        "",
        "## PUBLICATIONS",
        "DistribuTech 2024/2022/2020 — ADMS/DERMS/FLISR/Operator Adoption | DTECH 2027 Advisory Committee Candidate",
    ]
    return "\n".join(lines)


def write_tailored_resume(
    tailored_data: dict,
    output_dir: Path = TAILORED_DIR,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    run_date = date.today().isoformat()
    filename = build_output_filename(
        tailored_data.get("jd_title", "role"),
        tailored_data.get("jd_company", "company"),
        run_date,
    )
    output_path = output_dir / filename

    fmt = tailored_data.get("format_type", "traditional")
    content = _render_fractional(tailored_data) if fmt == "fractional" else _render_traditional(tailored_data)

    output_path.write_text(content, encoding="utf-8")
    print(f"Tailored resume saved: {output_path}")
    return output_path
