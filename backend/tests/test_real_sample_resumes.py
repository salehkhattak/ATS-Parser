from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_RESUME_DIR = Path(__file__).resolve().parents[2] / "resume"


def test_real_sample_resumes_upload_and_parse(client: TestClient) -> None:
    if not REPO_RESUME_DIR.is_dir():
        pytest.skip("No sample resume folder present")

    sample_files = [
        p for p in REPO_RESUME_DIR.iterdir() if p.suffix.lower() in {".pdf", ".docx"}
    ]
    if not sample_files:
        pytest.skip("No sample PDF/DOCX files found")

    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "real_samples@example.com",
            "password": "SampleUser2026",
            "full_name": "Sample Tester",
        },
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    for file_path in sample_files[:2]:
        mime = (
            "application/pdf"
            if file_path.suffix.lower() == ".pdf"
            else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        resp = client.post(
            "/api/v1/resumes/upload",
            headers=headers,
            files={"file": (file_path.name, file_path.read_bytes(), mime)},
        )
        assert resp.status_code == 201, f"Failed on {file_path.name}: {resp.text}"
        payload = resp.json()
        assert payload["current_version"]["ats_score"] is not None
        assert len(payload["current_version"]["ats_report"]["category_scores"]) == 9
