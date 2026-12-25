import json
from types import SimpleNamespace

import httpx
import openai
import pytest
from openai.resources.chat.completions import AsyncCompletions

ANALYSIS = {
    "document_type": "invoice", "invoice_number": "F-1", "issue_date": "2026-04-28", "due_date": "ilegível",
    "confidence": 0.95, "supplier": {"name": "TechParts", "tax_id": "54178"},
    "financial_summary": {"subtotal": 100, "tax_amount": 14, "discount": None, "total": 114, "currency": "aoa"},
    "items": [{"description": "Cabo", "quantity": 2, "unit_price": 50, "total": 100}],
    "compliance": {"potential_fraud_flags": [], "recommendations": []},
}
EXTRACTION = {
    "document_type": "invoice", "total": 5, "confidence": 0.9, "confidence_reason": "ok",
    "validation": {"math_consistency": True, "items_sum_matches_total": True, "ocr_quality": "high"},
    "learning_signals": {},
}


@pytest.fixture
def openai_api(monkeypatch, ai_key):
    """Substitui a chamada HTTP; `replies` são devolvidas (ou lançadas) por ordem."""
    state = SimpleNamespace(calls=[], replies=[])

    async def create(self, **params):
        state.calls.append(params)
        reply = state.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        content = reply if isinstance(reply, str) else json.dumps(reply)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content), finish_reason="stop")],
            usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15),
        )

    monkeypatch.setattr(AsyncCompletions, "create", create)
    return state


def _status(api, doc_id):
    return api.get(f"/api/documents/{doc_id}").json()["data"]["status"]


def test_process_creates_everything(member, other, openai_api):
    doc_id = member.upload().json()["data"]["id"]
    url = f"/api/documents/{doc_id}/process"
    assert other.post(url).status_code == 403

    openai_api.replies = [ANALYSIS]
    r = member.post(url)
    assert r.status_code == 201, r.text
    data = r.json()["data"]
    invoice = data["invoice"]
    assert (invoice["status"], invoice["total"], invoice["currency"]) == ("processed", "114.00", "AOA")
    assert (invoice["issue_date"], invoice["due_date"]) == ("2026-04-28T00:00:00Z", None)
    assert data["items"][0]["total"] == 100 and data["review_reasons"] == []
    assert data["extraction"]["tokens_used"] == 15
    assert openai_api.calls[0]["messages"][1]["content"][1]["type"] == "file"
    assert _status(member, doc_id) == "completed"
    assert member.post(url).status_code == 409


def test_process_flags_inconsistent_totals(member, openai_api):
    summary = {**ANALYSIS["financial_summary"], "total": 999, "currency": None}
    openai_api.replies = [{**ANALYSIS, "confidence": 0.3, "financial_summary": summary}]
    doc_id = member.upload().json()["data"]["id"]
    data = member.post(f"/api/documents/{doc_id}/process").json()["data"]
    assert data["invoice"]["status"] == "needs_review" and len(data["review_reasons"]) == 3


def _error(cls, status):
    return cls("x", response=httpx.Response(status, request=httpx.Request("POST", "http://x")), body=None)


@pytest.mark.parametrize(
    "reply, status",
    [
        ("isto não é json", 422),
        ({"document_type": "invoice"}, 422),
        (_error(openai.RateLimitError, 429), 429),
        (_error(openai.AuthenticationError, 401), 503),
        (_error(openai.InternalServerError, 500), 502),
        (RuntimeError("detalhe interno"), 500),
    ],
)
def test_failed_processing_can_be_retried(member, openai_api, reply, status):
    doc_id = member.upload().json()["data"]["id"]
    openai_api.replies = [reply, ANALYSIS]
    r = member.post(f"/api/documents/{doc_id}/process")
    assert r.status_code == status and "detalhe interno" not in r.text
    assert _status(member, doc_id) == "failed"
    assert member.get("/api/invoices").json()["data"] == []
    assert member.post(f"/api/documents/{doc_id}/process").status_code == 201


def test_concurrent_processing_is_refused(member, openai_api):
    doc_id = member.upload().json()["data"]["id"]
    member.put(f"/api/documents/{doc_id}", json={"status": "processing"})
    assert member.post(f"/api/documents/{doc_id}/process").status_code == 409
    assert openai_api.calls == []


def test_without_key_nothing_is_invented(member, http):
    doc_id = member.upload().json()["data"]["id"]
    assert member.post(f"/api/documents/{doc_id}/process").status_code == 503
    assert _status(member, doc_id) == "pending"
    for model in ("qwen", "cost-optimized"):
        body = {"document_id": doc_id, "ocr_text": "x", "model_type": model}
        assert member.post("/api/ai-extractions/process", json=body).status_code == 503
    assert http.get("/api/v1/analysis/health").status_code == 503


def test_extraction_pipeline_retries_invalid_json(member, other, openai_api):
    doc_id = member.upload().json()["data"]["id"]
    body = {"document_id": doc_id, "ocr_text": "Total 5"}
    assert other.post("/api/ai-extractions/process", json=body).status_code == 403
    openai_api.replies = ["lixo", EXTRACTION]
    data = member.post("/api/ai-extractions/process", json=body).json()["data"]
    assert data["tokens_used"] == 30 and data["model_used"] == "gpt-4.1-mini"
    assert member.post("/api/ai-extractions/process", json={"document_id": doc_id}).status_code == 422


def test_analysis_endpoints(member, http, openai_api):
    base = "/api/v1/analysis/analyze"
    openai_api.replies = [ANALYSIS] * 3
    assert member.post(f"{base}/text", json={"texto": "Fatura"}).json()["analysis"]["invoice_number"] == "F-1"
    r = member.post(f"{base}/file", files={"file": ("a", b"\x89PNG\r\n\x1a\n")}, data={"document_type": "receipt"})
    assert r.json()["file_type"] == "image/png" and r.json()["document_type"] == "receipt"
    r = member.post(f"{base}/base64", data={"file_data": "data:application/pdf;base64,JVBERi0xLjQ="})
    assert r.json()["file_type"] == "application/pdf"
    assert member.post(f"{base}/base64", data={"file_data": "%%%"}).status_code == 400
    assert http.post(f"{base}/text", json={"texto": "x"}).status_code == 401
