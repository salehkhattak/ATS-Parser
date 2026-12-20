import io
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str = "candidate@example.com") -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "CandidatePass2026",
            "full_name": "Candidate One",
        },
    )
    assert resp.status_code == 201
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_upload_parse_extract_and_9_category_ats_report_pdf(
    client: TestClient, sample_pdf_bytes: bytes, test_storage_dir: Path
) -> None:
    headers = _auth_headers(client, "pdf_user@example.com")

    upload_resp = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("alex_mercer_resume.pdf", sample_pdf_bytes, "application/pdf")},
        data={"title": "Alex Mercer Backend Resume", "is_primary": "true"},
    )
    assert upload_resp.status_code == 201
    resume_data = upload_resp.json()
    resume_id = resume_data["id"]
    assert resume_data["title"] == "Alex Mercer Backend Resume"
    assert resume_data["is_primary"] is True

    current_ver = resume_data["current_version"]
    assert current_ver["version_number"] == 1
    assert current_ver["file_format"] == "pdf"
    assert current_ver["parse_status"] == "completed"

    profile = current_ver["structured_profile"]
    assert profile["full_name"] == "Alex Mercer"
    assert profile["contact_info"]["email"] == "alex.mercer@example.com"
    assert "Python" in profile["technical_skills"]
    assert "FastAPI" in profile["technical_skills"]
    assert "PostgreSQL" in profile["technical_skills"]
    assert "Docker" in profile["tools_and_technologies"]
    assert len(profile["work_experience"]) >= 2
    assert len(profile["education"]) >= 1
    assert len(profile["certifications"]) >= 1

    # Verify dedicated report endpoint & all 9 ATS rubric categories
    report_resp = client.get(f"/api/v1/resumes/{resume_id}/report", headers=headers)
    assert report_resp.status_code == 200
    report = report_resp.json()["report"]
    assert 65.0 <= report["overall_score"] <= 100.0
    category_keys = {c["key"] for c in report["category_scores"]}
    assert category_keys == {
        "contact_completeness",
        "resume_structure",
        "section_completeness",
        "keyword_relevance",
        "experience_descriptions",
        "achievement_quality",
        "skills_presentation",
        "formatting_readability",
        "spelling_grammar",
    }

    # Re-analyze endpoint works seamlessly
    reanalyze_resp = client.post(f"/api/v1/resumes/{resume_id}/analyze", headers=headers)
    assert reanalyze_resp.status_code == 200

    # Uploading a new version increments version_number
    v2_resp = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("alex_mercer_v2.pdf", sample_pdf_bytes, "application/pdf")},
        data={"resume_id": resume_id},
    )
    assert v2_resp.status_code == 201
    assert v2_resp.json()["current_version"]["version_number"] == 2
    assert len(v2_resp.json()["versions"]) == 2

    # User-controlled deletion purges DB records AND object storage files
    stored_files_before = list(test_storage_dir.rglob("*.pdf"))
    assert len(stored_files_before) == 2

    del_resp = client.delete(f"/api/v1/resumes/{resume_id}", headers=headers)
    assert del_resp.status_code == 204
    assert client.get(f"/api/v1/resumes/{resume_id}", headers=headers).status_code == 404
    assert len(list(test_storage_dir.rglob("*.pdf"))) == 0


def test_docx_resume_upload_and_cross_user_isolation(
    client: TestClient, sample_docx_bytes: bytes
) -> None:
    user_a_headers = _auth_headers(client, "user_a@example.com")
    user_b_headers = _auth_headers(client, "user_b@example.com")

    resp = client.post(
        "/api/v1/resumes/upload",
        headers=user_a_headers,
        files={
            "file": (
                "maya_lin_resume.docx",
                sample_docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert resp.status_code == 201
    resume_id = resp.json()["id"]
    profile = resp.json()["current_version"]["structured_profile"]
    assert profile["contact_info"]["email"] == "maya.lin@example.com"
    assert "TypeScript" in profile["technical_skills"]

    # User B cannot view, report on, or delete User A's resume
    assert client.get(f"/api/v1/resumes/{resume_id}", headers=user_b_headers).status_code == 404
    assert (
        client.get(f"/api/v1/resumes/{resume_id}/report", headers=user_b_headers).status_code
        == 404
    )
    assert (
        client.delete(f"/api/v1/resumes/{resume_id}", headers=user_b_headers).status_code == 404
    )


def test_malicious_and_invalid_uploads_are_rejected(client: TestClient) -> None:
    headers = _auth_headers(client, "sec_tester@example.com")

    # 1. Unsupported extension
    r_ext = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("payload.exe", b"MZ\x90\x00", "application/octet-stream")},
    )
    assert r_ext.status_code == 400

    # 2. Spoofed PDF without %PDF- magic header
    r_fake_pdf = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("fake.pdf", b"<html>not a pdf</html>", "application/pdf")},
    )
    assert r_fake_pdf.status_code == 400

    # 3. Malicious PDF containing embedded /JavaScript trigger
    malicious_pdf = b"%PDF-1.7\n1 0 obj << /Type /Catalog /OpenAction << /S /JavaScript /JS (app.alert(1)) >> >> endobj"
    r_js_pdf = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("exploit.pdf", malicious_pdf, "application/pdf")},
    )
    assert r_js_pdf.status_code == 400
    assert "scripting" in r_js_pdf.json()["detail"].lower()

    # 4. DOCX containing macro payload (vbaProject.bin)
    macro_buf = io.BytesIO()
    with zipfile.ZipFile(macro_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types></Types>")
        zf.writestr("word/document.xml", "<w:document></w:document>")
        zf.writestr("word/vbaProject.bin", b"macro-binary-payload")
    r_macro = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("macro_resume.docx", macro_buf.getvalue(), "application/octet-stream")},
    )
    assert r_macro.status_code == 400
    assert "macro" in r_macro.json()["detail"].lower()
