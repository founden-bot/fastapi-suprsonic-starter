"""Production async FastAPI starter powered by one SUPRSONIC_API_KEY."""
import os
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="FastAPI Suprsonic Starter", version="1.0.0")
BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")


def _headers() -> dict[str, str]:
    key = os.environ.get("SUPRSONIC_API_KEY", "").strip()
    if not key:
        raise HTTPException(status_code=500, detail="Set SUPRSONIC_API_KEY (100 free credits at https://suprsonic.ai/app/api)")
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


async def suprsonic_post(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(f"{BASE_URL}{path}", headers=_headers(), json=payload)
        if resp.status_code >= 400:
            raise HTTPException(status_code=resp.status_code, detail=resp.text[:300])
        return resp.json()


class ResearchRequest(BaseModel):
    query: str
    domain: str
    email: str | None = None


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "upstream": BASE_URL}


@app.post("/research")
async def research_company(req: ResearchRequest) -> dict[str, Any]:
    serp = await suprsonic_post("/v1/search", {"query": req.query, "mode": "serp", "num_results": 5})
    intel = await suprsonic_post("/v1/sites/intel", {"domain": req.domain})
    verify = await suprsonic_post("/v1/emails/verify", {"email": req.email}) if req.email else None
    return {"serp": serp.get("data"), "site_intel": intel.get("data"), "email_verify": verify.get("data") if verify else None}


class ScrapeRequest(BaseModel):
    url: str
    mode: str = "fast"


@app.post("/scrape")
async def scrape_url(req: ScrapeRequest) -> dict[str, Any]:
    return await suprsonic_post("/v1/scrape", {"url": req.url, "mode": req.mode})
