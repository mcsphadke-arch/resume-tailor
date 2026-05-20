from tools.jd_parser import parse_job_description, detect_format_type

SAMPLE_JD_VP = """
VP of Grid Technology — GridAI Inc (Remote)

We are looking for a VP of Grid Technology to lead our ADMS and DERMS product strategy.
Requirements:
- 10+ years utility industry experience
- Deep knowledge of ADMS, DERMS, OMS systems
- MBA or equivalent business background preferred
- Experience selling to or working within IOUs
- Remote, $200K-$250K + equity
"""

SAMPLE_JD_FRACTIONAL = """
Fractional Chief Grid Advisor — EnergyStartup (Contract, 10-20 hrs/week)

Early-stage grid-tech startup seeking fractional advisor with deep utility relationships
and DERMS/VPP expertise. Equity compensation. Help us open doors at top IOUs.
"""


def test_parse_jd_extracts_title():
    result = parse_job_description(SAMPLE_JD_VP)
    assert "title" in result
    assert "VP" in result["title"] or "Grid Technology" in result["title"]


def test_parse_jd_extracts_required_skills():
    result = parse_job_description(SAMPLE_JD_VP)
    assert "required_skills" in result
    assert isinstance(result["required_skills"], list)
    assert len(result["required_skills"]) >= 1


def test_parse_jd_extracts_compensation():
    result = parse_job_description(SAMPLE_JD_VP)
    assert "compensation" in result


def test_detect_format_type_traditional():
    assert detect_format_type(SAMPLE_JD_VP) == "traditional"


def test_detect_format_type_fractional():
    assert detect_format_type(SAMPLE_JD_FRACTIONAL) == "fractional"


def test_parse_jd_returns_company_name():
    result = parse_job_description(SAMPLE_JD_VP)
    assert "company" in result
