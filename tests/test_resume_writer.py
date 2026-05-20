from tools.resume_writer import write_tailored_resume, build_output_filename

SAMPLE_TAILORED = {
    "headline": "VP of Grid Technology & AI Strategy | ADMS / DERMS / OMS",
    "summary": "Tailored summary for GridAI Inc VP role...",
    "selected_bullets": {
        "Accenture": [
            "Led consultative selling efforts securing $10M+ in grid modernization deals",
            "Directed ADMS program for Midwest IOU ($5.4B)"
        ]
    },
    "format_type": "traditional",
    "jd_title": "VP of Grid Technology",
    "jd_company": "GridAI Inc"
}


def test_build_output_filename():
    name = build_output_filename("VP of Grid Technology", "GridAI Inc", "2026-05-15")
    assert "gridai" in name.lower()
    assert "vp" in name.lower() or "grid" in name.lower()
    assert name.endswith(".md")


def test_write_tailored_resume_creates_file(tmp_path):
    path = write_tailored_resume(SAMPLE_TAILORED, output_dir=tmp_path)
    assert path.exists()
    content = path.read_text()
    assert "MANAS PHADKE" in content
    assert "VP of Grid Technology & AI Strategy" in content


def test_write_tailored_resume_includes_accenture_bullets(tmp_path):
    path = write_tailored_resume(SAMPLE_TAILORED, output_dir=tmp_path)
    content = path.read_text()
    assert "$10M+" in content


def test_write_tailored_resume_fractional_format(tmp_path):
    fractional = {**SAMPLE_TAILORED, "format_type": "fractional",
                  "jd_title": "Fractional Advisor", "jd_company": "EnergyStartup"}
    path = write_tailored_resume(fractional, output_dir=tmp_path)
    content = path.read_text()
    assert "Fractional" in content or "Advisory" in content
