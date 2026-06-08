import io
from unittest.mock import patch


def _txt_file(content: str = "Hello world. This is a test document for processing.") -> tuple:
    return ("test.txt", io.BytesIO(content.encode()), "text/plain")


def test_upload_text_document(client, auth_headers):
    with patch("app.api.v1.endpoints.documents.s3_service.upload_file", return_value=True), \
         patch("app.api.v1.endpoints.documents._run_local_processing"):
        response = client.post(
            "/api/v1/documents/upload",
            files={"file": _txt_file()},
            headers=auth_headers,
        )
    assert response.status_code == 201
    data = response.json()
    assert data["original_filename"] == "test.txt"
    assert data["status"] == "pending"


def test_upload_disallowed_extension(client, auth_headers):
    with patch("app.api.v1.endpoints.documents.s3_service.upload_file", return_value=True):
        response = client.post(
            "/api/v1/documents/upload",
            files={"file": ("virus.exe", io.BytesIO(b"MZ"), "application/octet-stream")},
            headers=auth_headers,
        )
    assert response.status_code == 415


def test_list_documents_empty(client, auth_headers):
    response = client.get("/api/v1/documents/", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_list_documents_after_upload(client, auth_headers):
    with patch("app.api.v1.endpoints.documents.s3_service.upload_file", return_value=True), \
         patch("app.api.v1.endpoints.documents._run_local_processing"):
        client.post(
            "/api/v1/documents/upload",
            files={"file": _txt_file()},
            headers=auth_headers,
        )

    response = client.get("/api/v1/documents/", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_document_not_found(client, auth_headers):
    response = client.get("/api/v1/documents/999", headers=auth_headers)
    assert response.status_code == 404


def test_get_stats(client, auth_headers):
    response = client.get("/api/v1/documents/stats", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_documents"] == 0
    assert "pending" in data
    assert "completed" in data


def test_delete_document(client, auth_headers):
    with patch("app.api.v1.endpoints.documents.s3_service.upload_file", return_value=True), \
         patch("app.api.v1.endpoints.documents._run_local_processing"):
        upload_resp = client.post(
            "/api/v1/documents/upload",
            files={"file": _txt_file()},
            headers=auth_headers,
        )
    doc_id = upload_resp.json()["id"]

    with patch("app.api.v1.endpoints.documents.s3_service.delete_file", return_value=True):
        delete_resp = client.delete(f"/api/v1/documents/{doc_id}", headers=auth_headers)
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/api/v1/documents/{doc_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_upload_requires_auth(client):
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": _txt_file()},
    )
    assert response.status_code == 403
