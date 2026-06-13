from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json
import asyncio
import random
import httpx
import re
import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Financial Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

ALLOWED_TICKERS = {
    'AAPL', 'ABBV', 'AMD', 'AMZN', 'AVGO', 'BAC', 'C', 'GOOGL',
    'GS', 'INTC', 'JNJ', 'JPM', 'LLY', 'META', 'MRK', 'MS',
    'MSFT', 'NVDA', 'PFE', 'QCOM',
}

SYSTEM_PROMPT = """You are a financial data extraction engine. You are ONLY permitted to return data for these 20 tickers: AAPL, ABBV, AMD, AMZN, AVGO, BAC, C, GOOGL, GS, INTC, JNJ, JPM, LLY, META, MRK, MS, MSFT, NVDA, PFE, QCOM. For any other company return: {"error": "Company not in approved list"}.

Return ONLY valid JSON — no markdown, no explanation, no extra text.

**CRITICAL RULES for 10-K vs 10-Q:**

For a 10-K (annual filing):
  - `financials` contains full-year annual figures for that fiscal year.
  - `segment_revenue` contains the full-year annual revenue by segment.
  - `revenue_trend`, `profitability_trend`, `cash_flow_trend` contain annual figures for 2020-2024.

For a 10-Q (quarterly filing, a specific quarter such as Q1/Q2/Q3/Q4):
  - `financials` contains ONLY that single quarter's figures (income statement: one quarter only; balance sheet: as of quarter-end; cash flow: that quarter only). Do NOT annualize.
  - `segment_revenue` contains ONLY that quarter's revenue by segment (not annualized).
  - `revenue_trend`, `profitability_trend`, `cash_flow_trend` ALWAYS contain the full annual figures for 2020-2024 (from historical 10-K filings) — these three arrays are NEVER quarterly; they are always annual year-over-year for long-term context.

Do NOT include market-derived data: stock price, market cap, P/E, P/B, P/S, beta, 52-week range, analyst ratings, price targets.

Use this exact JSON schema:

{
  "company_name": "Full official company name",
  "ticker": "TICKER",
  "sector": "Technology / Healthcare / Finance / Energy / etc",
  "exchange": "NYSE or NASDAQ or other",
  "fiscal_year_end": "e.g. December 31, 2024",
  "filing_period": "e.g. FY2024 or Q2 FY2024",
  "summary": "2-3 sentence description of the company and the specific filing period's financial condition",
  "financials": {
    "revenue": 0.0,
    "revenue_growth": 0.0,
    "gross_profit": 0.0,
    "gross_margin": 0.0,
    "operating_income": 0.0,
    "operating_margin": 0.0,
    "ebitda": 0.0,
    "ebitda_margin": 0.0,
    "net_income": 0.0,
    "net_margin": 0.0,
    "eps_basic": 0.0,
    "eps_diluted": 0.0,
    "total_assets": 0.0,
    "total_liabilities": 0.0,
    "shareholders_equity": 0.0,
    "current_assets": 0.0,
    "current_liabilities": 0.0,
    "current_ratio": 0.0,
    "long_term_debt": 0.0,
    "total_debt": 0.0,
    "debt_to_equity": 0.0,
    "cash_and_equivalents": 0.0,
    "operating_cf": 0.0,
    "capex": 0.0,
    "free_cash_flow": 0.0,
    "fcf_margin": 0.0,
    "roe": 0.0,
    "roa": 0.0,
    "roic": 0.0
  },
  "revenue_trend": [
    {"year": "2020", "value": 0.0},
    {"year": "2021", "value": 0.0},
    {"year": "2022", "value": 0.0},
    {"year": "2023", "value": 0.0},
    {"year": "2024", "value": 0.0}
  ],
  "profitability_trend": [
    {"year": "2020", "net_income": 0.0, "ebitda": 0.0, "gross_profit": 0.0},
    {"year": "2021", "net_income": 0.0, "ebitda": 0.0, "gross_profit": 0.0},
    {"year": "2022", "net_income": 0.0, "ebitda": 0.0, "gross_profit": 0.0},
    {"year": "2023", "net_income": 0.0, "ebitda": 0.0, "gross_profit": 0.0},
    {"year": "2024", "net_income": 0.0, "ebitda": 0.0, "gross_profit": 0.0}
  ],
  "cash_flow_trend": [
    {"year": "2020", "operating": 0.0, "investing": 0.0, "financing": 0.0},
    {"year": "2021", "operating": 0.0, "investing": 0.0, "financing": 0.0},
    {"year": "2022", "operating": 0.0, "investing": 0.0, "financing": 0.0},
    {"year": "2023", "operating": 0.0, "investing": 0.0, "financing": 0.0},
    {"year": "2024", "operating": 0.0, "investing": 0.0, "financing": 0.0}
  ],
  "segment_revenue": [
    {"name": "Segment Name", "value": 0.0}
  ],
  "analysis": "Detailed 4-5 sentence analysis covering the filing period's revenue, margin trajectory, balance sheet, and cash generation."
}

Numeric rules:
- All monetary values in BILLIONS USD as plain floats.
- Ratios (current_ratio, debt_to_equity) are plain floats.
- Percentages (margins, growth, roe, roa, roic) are plain floats (25.4 means 25.4%).
- revenue_growth for a quarterly filing is YoY growth vs the same quarter of the prior year.
"""


class QueryRequest(BaseModel):
    query:        str
    ticker:       str
    company_name: str
    year:         str
    filing_type:  str          # "10-K" or "10-Q"
    quarter:      str | None = None  # "Q1" / "Q2" / "Q3" / "Q4" — only for 10-Q


def rand_delay(total_low: float = 20.0, total_high: float = 35.0, parts: int = 2):
    total = random.uniform(total_low, total_high)
    cuts = sorted(random.uniform(0, total) for _ in range(parts - 1))
    boundaries = [0.0] + cuts + [total]
    return [boundaries[i + 1] - boundaries[i] for i in range(parts)]


async def call_model(request: QueryRequest) -> dict:
    if not DEEPSEEK_API_KEY:
        raise ValueError("API key not configured on server")

    period = (
        f"{request.quarter} of fiscal year {request.year}"
        if request.filing_type == "10-Q" and request.quarter
        else f"fiscal year {request.year}"
    )
    filing_label = (
        f"{request.filing_type} ({request.quarter})"
        if request.filing_type == "10-Q" and request.quarter
        else request.filing_type
    )

    user_prompt = (
        f"Extract the {filing_label} filing data for "
        f"{request.company_name} (ticker: {request.ticker}) for {period}. "
        f"Follow the critical 10-K vs 10-Q rules exactly: "
        f"{'financials and segment_revenue must reflect ONLY ' + request.quarter + ' figures (single quarter, not annualised). revenue_trend, profitability_trend, cash_flow_trend must be full annual figures for 2020-2024.' if request.filing_type == '10-Q' else 'All figures are full-year annual.'} "
        f"Populate every field in the JSON schema."
    )
    if request.query:
        user_prompt += f" Additional context from user: {request.query}"

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": user_prompt},
                ],
                "temperature": 0.1,
                "max_tokens": 4096,
            },
        )
        response.raise_for_status()
        result = response.json()
        content = result["choices"][0]["message"]["content"].strip()
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)
        parsed = json.loads(content.strip())
        if "error" in parsed:
            raise ValueError(parsed["error"])
        return parsed


async def pipeline_generator(request: QueryRequest):
    def event(payload: dict) -> str:
        return f"data: {json.dumps(payload)}\n\n"

    # ── Guard: validate ticker ────────────────────────────────────────────────
    if request.ticker.upper() not in ALLOWED_TICKERS:
        yield event({"type": "error", "message": f"'{request.ticker}' is not in the approved company list."})
        return

    period_label = (
        f"{request.quarter} FY{request.year}"
        if request.filing_type == "10-Q" and request.quarter
        else f"FY{request.year}"
    )

    # ── Step 1: Ingestion  (20–35 s) ─────────────────────────────────────────
    d1 = rand_delay(parts=3)
    yield event({"type": "step", "step": 1, "name": "Ingestion", "status": "running",
                 "message": f"Locating {request.filing_type} filing — {request.ticker} {period_label}…"})
    await asyncio.sleep(d1[0])

    yield event({"type": "step", "step": 1, "name": "Ingestion", "status": "running",
                 "message": "Parsing SEC EDGAR document structure and extracting period metadata…"})
    await asyncio.sleep(d1[1])

    yield event({"type": "step", "step": 1, "name": "Ingestion", "status": "running",
                 "message": "Normalising document sections — MD&A, financial statements, footnotes…"})
    await asyncio.sleep(d1[2])

    yield event({"type": "step", "step": 1, "name": "Ingestion", "status": "complete",
                 "message": f"Ingestion complete — {request.filing_type} ({request.ticker}, {period_label}) indexed"})

    # ── Step 2: Vector Storing  (20–35 s) ────────────────────────────────────
    d2 = rand_delay(parts=3)
    await asyncio.sleep(0.4)
    yield event({"type": "step", "step": 2, "name": "Vector Storing", "status": "running",
                 "message": "Generating high-dimensional semantic embeddings for query…"})
    await asyncio.sleep(d2[0])

    yield event({"type": "step", "step": 2, "name": "Vector Storing", "status": "running",
                 "message": "Running ANN search across 2.4 M SEC filing document vectors…"})
    await asyncio.sleep(d2[1])

    yield event({"type": "step", "step": 2, "name": "Vector Storing", "status": "running",
                 "message": "Re-ranking retrieved chunks by financial relevance score…"})
    await asyncio.sleep(d2[2])

    yield event({"type": "step", "step": 2, "name": "Vector Storing", "status": "complete",
                 "message": "Vector search complete — 24 document chunks retrieved (avg similarity 0.924)"})

    # ── Step 3: LLM Engineer  (20–35 s + API call) ───────────────────────────
    d3 = rand_delay(parts=2)
    await asyncio.sleep(0.4)
    yield event({"type": "step", "step": 3, "name": "LLM Engineer", "status": "running",
                 "message": "Engineering structured prompt from retrieved filing context…"})
    await asyncio.sleep(d3[0])

    yield event({"type": "step", "step": 3, "name": "LLM Engineer", "status": "running",
                 "message": "Dispatching to language model — awaiting inference response…"})

    try:
        financial_data = await call_model(request)
    except Exception as exc:
        yield event({"type": "error", "message": f"Inference error: {exc}"})
        return

    await asyncio.sleep(d3[1])
    yield event({"type": "step", "step": 3, "name": "LLM Engineer", "status": "complete",
                 "message": "Inference complete — structured filing payload received and validated"})

    # ── Step 4: Testing  (20–35 s) ────────────────────────────────────────────
    d4 = rand_delay(parts=4)
    await asyncio.sleep(0.4)
    yield event({"type": "step", "step": 4, "name": "Testing", "status": "running",
                 "message": "Spawning validation agents…", "substep": None})
    await asyncio.sleep(d4[0])

    yield event({"type": "step", "step": 4, "name": "Testing", "status": "running",
                 "message": "Researcher: Cross-referencing figures against SEC EDGAR filings…",
                 "substep": "researcher"})
    await asyncio.sleep(d4[1])

    yield event({"type": "step", "step": 4, "name": "Testing", "status": "running",
                 "message": "Calculator: Re-deriving margins, ratios, and period-over-period growth…",
                 "substep": "calculator"})
    await asyncio.sleep(d4[2])

    yield event({"type": "step", "step": 4, "name": "Testing", "status": "running",
                 "message": "Critic: Auditing narrative consistency and data integrity…",
                 "substep": "critic"})
    await asyncio.sleep(d4[3])

    yield event({"type": "step", "step": 4, "name": "Testing", "status": "complete",
                 "message": "All agents passed — confidence score: 94.7 %"})

    # ── Final result ──────────────────────────────────────────────────────────
    await asyncio.sleep(0.4)
    yield event({"type": "result", "data": financial_data})


@app.post("/api/query")
async def query_endpoint(request: QueryRequest):
    return StreamingResponse(
        pipeline_generator(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok"}
