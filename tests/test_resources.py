import io
from pathlib import Path

import openpyxl
import pytest

from app.core.config import get_settings
from tests.conftest import PDF


def test_health_and_cors(http):
    assert http.get("/health").json()["database"] == "ok"
    r = http.get("/", headers={"Origin": "https://app.example.com"})
    assert r.headers["access-control-allow-origin"] == "https://app.example.com"
    assert "access-control-allow-origin" not in http.get("/", headers={"Origin": "https://mau.example"}).headers


def test_company_rules(root, admin, member, other):
    assert admin.put("/api/companies/1", json={"name": "Alfa Lda", "plan": "free"}).status_code == 200
    assert admin.put("/api/companies/1", json={"plan": "business"}).status_code == 403
    assert other.get("/api/companies/1").status_code == 403
    assert root.post("/api/companies/1/plan", json={"plan": "pro"}).json()["data"]["plan"] == "pro"
    assert root.post("/api/companies/1/plan", json={"plan": "xpto"}).status_code == 422


def test_delete_company_with_data(root, member):
    invoice = member.invoice()
    member.post("/api/invoice-items", json={"invoice_id": invoice["id"], "description": "A"})
    assert root.delete("/api/companies/1").status_code == 200
    assert root.get("/api/invoices").json()["pagination"]["total"] == 0


def test_upload_download_delete(member, other):
    doc = member.upload(name="../../fatura.pdf").json()["data"]
    assert (doc["filename"], doc["file_type"], doc["company_id"], doc["uploaded_by_user_id"]) == (
        "fatura.pdf", "application/pdf", 1, 3,
    )
    url = f"/api/documents/{doc['id']}"
    assert member.get(f"{url}/file").content == PDF
    assert other.get(f"{url}/file").status_code == 403
    assert other.delete(url).status_code == 403
    assert member.delete(url).status_code == 200
    assert not (Path(get_settings().STORAGE_PATH) / doc["storage_path"]).exists()


def test_upload_validation(member, root, orphan):
    assert member.upload(content=b"<html>").json()["error_code"] == "UNSUPPORTED_FILE"
    assert member.upload(content=b"").status_code == 400
    assert member.upload(content=PDF + b"0" * 1024 * 1024).status_code == 413
    assert orphan.upload().status_code == 403
    assert root.upload().status_code == 400
    assert root.upload(company_id=2).json()["data"]["company_id"] == 2
    assert root.upload(company_id=99).status_code == 409


def test_client_storage_path_cannot_escape(member, other):
    secret = other.upload().json()["data"]["storage_path"]
    for path in [secret, f"1/../{secret}", "../test.db", "C:/Windows/win.ini", "/etc/passwd", "1"]:
        body = {"filename": "x.pdf", "file_type": "application/pdf", "storage_path": path}
        doc = member.post("/api/documents", json=body).json()["data"]
        assert member.get(f"/api/documents/{doc['id']}/file").status_code == 404, path


def test_invoice_crud(member):
    inv = member.invoice(
        subtotal=1000, tax=200.1, discount=50, total=1150.10, currency="aoa",
        issue_date="2026-04-01T00:00:00Z", due_date="2099-05-01", ai_confidence=0.955,
    )
    assert (inv["total"], inv["tax"], inv["currency"]) == ("1150.10", "200.10", "AOA")
    assert (inv["issue_date"], inv["ai_confidence"]) == ("2026-04-01T00:00:00Z", "95.50")
    url = f"/api/invoices/{inv['id']}"
    r = member.put(url, json={"status": "processed", "is_verified": True, "issue_date": "2026-04-02T01:00:00+02:00"})
    assert r.json()["data"]["issue_date"] == "2026-04-01T23:00:00Z"
    assert member.put(url, json={"status": "verified"}).status_code == 422
    assert member.put(url, json={"issue_date": "2099-01-01"}).status_code == 422
    assert member.delete(f"/api/documents/{inv['document_id']}").status_code == 409
    assert member.delete(url).status_code == 200
    assert member.get(url).status_code == 404


def test_invoice_filters(member, other):
    for total in (10, 20, 30):
        member.invoice(total=total, issue_date=f"2026-01-{total}")
    other.invoice()

    def totals(query):
        return [i["total"] for i in member.get(f"/api/invoices?{query}").json()["data"]]

    assert totals("") == totals("company_id=2") == ["30.00", "20.00", "10.00"]
    assert totals("min_total=15&max_total=25") == ["20.00"]
    assert totals("date_from=2026-01-15&date_to=2026-01-31T00:00:00Z") == ["30.00", "20.00"]
    assert totals("page=2&limit=2") == ["10.00"]
    assert member.get("/api/invoices?status=xpto").status_code == 422


def test_invoice_document_must_match_company(member, other, root):
    foreign = other.upload().json()["data"]["id"]
    assert member.post("/api/invoices", json={"document_id": foreign, "total": 1}).status_code == 403
    r = root.post("/api/invoices", json={"document_id": foreign, "company_id": 1, "total": 1})
    assert r.status_code == 400


def _children(api):
    invoice = api.invoice()
    doc = invoice["document_id"]
    return {
        "invoice-items": ({"invoice_id": invoice["id"], "description": "Cabo", "quantity": 3, "unit_price": 2.5},
                          {"description": "Novo"}),
        "ocr-jobs": ({"document_id": doc}, {"status": "completed", "result_text": "ok"}),
        "ai-extractions": ({"document_id": doc, "raw_text": "t", "structured_json": {"a": 1},
                            "model_used": "m", "confidence": 0.5}, {"confidence": 0.9}),
    }


@pytest.mark.parametrize("path", ["invoice-items", "ocr-jobs", "ai-extractions"])
def test_child_resources_are_isolated(member, other, path):
    body, change = _children(member)[path]
    assert other.post(f"/api/{path}", json=body).status_code == 403
    created = member.post(f"/api/{path}", json=body)
    assert created.status_code == 201, created.text
    url = f"/api/{path}/{created.json()['data']['id']}"

    assert other.get(url).status_code == 403
    assert other.put(url, json=change).status_code == 403
    assert other.delete(url).status_code == 403
    assert other.get(f"/api/{path}").json()["data"] == []

    assert member.get(url).status_code == 200
    assert member.put(url, json=change).status_code == 200
    assert len(member.get(f"/api/{path}").json()["data"]) == 1
    assert member.delete(url).status_code == 200
    assert member.get(url).status_code == 404


def test_invoice_items_total_and_listing(member, other):
    invoice_id = member.invoice()["id"]
    body = {"invoice_id": invoice_id, "description": "Cabo", "quantity": 3, "unit_price": 2.5}
    assert member.post("/api/invoice-items", json=body).json()["data"]["total"] == 7.5
    assert len(member.get(f"/api/invoices/{invoice_id}/items").json()["data"]) == 1
    assert other.get(f"/api/invoices/{invoice_id}/items").status_code == 403


def test_dashboard(member, other, orphan, root):
    member.invoice(total=100, currency="AOA", supplier_name="X", issue_date="2026-03-01")
    member.invoice(total=50, currency="EUR", supplier_name="Y", issue_date="2026-03-09", is_verified=True)
    other.invoice(total=999, supplier_name="Segredo", issue_date="2026-03-01")

    data = member.get("/api/dashboard/full?year=2026&company_id=2").json()["data"]
    assert data["summary"]["total_value"] == "150.00" and data["summary"]["verified"] == 1
    assert [c["currency"] for c in data["summary"]["totals_by_currency"]] == ["AOA", "EUR"]
    assert data["monthly_trend"] == [
        {"month": 3, "month_name": "Março", "invoice_count": 2, "total_value": "150.00"}
    ]
    assert [s["supplier_name"] for s in data["top_suppliers"]] == ["X", "Y"]
    assert data["status_distribution"] == {"uploaded": 2}
    assert other.get("/api/dashboard/top-suppliers?company_id=1").json()[0]["supplier_name"] == "Segredo"
    assert root.get("/api/dashboard/summary").json()["data"]["total_invoices"] == 3
    for path in ("summary", "monthly-trend", "top-suppliers", "status-distribution", "full"):
        assert orphan.get(f"/api/dashboard/{path}").status_code == 403


def test_exports(member, other):
    inv = member.invoice(supplier_name="=1+1", invoice_number="A&B <1>", currency="AOA", total=10)
    foreign = other.invoice()["id"]
    base = "/api/invoices"
    pdf = member.get(f"{base}/{inv['id']}/export/pdf")
    assert pdf.content.startswith(b"%PDF") and pdf.headers["content-type"] == "application/pdf"
    sheet = openpyxl.load_workbook(io.BytesIO(member.get(f"{base}/{inv['id']}/export/excel").content)).active
    cell = next(c for row in sheet.iter_rows() for c in row if c.value == "=1+1")
    assert cell.data_type == "s"

    assert member.get(f"{base}/{foreign}/export/pdf").status_code == 403
    assert member.get(f"{base}/company/2/export/excel").status_code == 403
    assert member.get(f"{base}/company/1/export/pdf").status_code == 200
    assert member.post(f"{base}/export/bulk?ids={foreign}").status_code == 404
    r = member.post(f"{base}/export/bulk?ids={foreign},{inv['id']}")
    ids = [row[0].value for row in openpyxl.load_workbook(io.BytesIO(r.content)).active.iter_rows()]
    assert inv["id"] in ids and "Alfa" in ids and foreign not in ids
