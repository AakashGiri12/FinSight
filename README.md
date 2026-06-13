<div align="center">

# 📊 FinSight

### AI-Powered Financial Intelligence Dashboard

*Instant SEC filing analysis for the world's top companies — powered by DeepSeek LLM*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB?style=flat-square&logo=react&logoColor=black)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.4-3178C6?style=flat-square&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek-4A90D9?style=flat-square)](https://deepseek.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

</div>

---

## ✨ Overview

**FinSight** is a full-stack AI financial intelligence dashboard that lets you query **SEC 10-K and 10-Q filings** for 20 of the world's largest publicly traded companies. It simulates a multi-agent RAG (Retrieval-Augmented Generation) pipeline — complete with real-time progress streaming — and renders rich financial data through interactive charts and a clean, modern UI.

> Ask a question, pick a company and filing period, and watch FinSight ingest the filing, run vector search, call the LLM, and validate the output — all streamed live to your browser.

---

## 🚀 Features

| Feature | Details |
|---------|---------|
| 🤖 **AI-Powered Analysis** | DeepSeek LLM extracts structured financials from SEC filings with strict JSON schema enforcement |
| 📡 **Real-time Streaming** | Server-Sent Events (SSE) stream pipeline progress step-by-step to the UI |
| 📈 **Interactive Charts** | Revenue trends, profitability, cash-flow waterfalls, and segment breakdowns via Recharts |
| 🏢 **20 Top Companies** | AAPL, MSFT, NVDA, GOOGL, META, AMZN, TSLA, JPM, GS, BAC, and more |
| 📋 **10-K & 10-Q Support** | Annual and quarterly filing analysis with proper period-specific financial logic |
| 🔍 **Multi-Agent Pipeline** | Simulated Ingestion → Vector Store → LLM Engineer → Validation agents |
| 💡 **Key Metrics** | Revenue, margins, EPS, debt ratios, FCF, ROE, ROA, ROIC, and much more |
| ⚡ **Fast & Lightweight** | Vite + React 18 frontend, FastAPI async backend — starts in seconds |

---

## 🏗️ Architecture

```
FinSight/
├── backend/                  # FastAPI Python backend
│   ├── main.py               # API routes, SSE streaming, DeepSeek integration
│   ├── requirements.txt      # Python dependencies
│   └── .env                  # API keys (not committed)
│
├── frontend/                 # React + TypeScript + Vite frontend
│   ├── src/
│   │   ├── App.tsx           # Main application component
│   │   ├── components/       # UI components (charts, panels, etc.)
│   │   ├── styles/           # CSS stylesheets
│   │   └── types/            # TypeScript type definitions
│   ├── index.html
│   └── package.json
│
└── start.sh                  # One-command startup script
```

### Pipeline Flow

```
User Query
    │
    ▼
┌─────────────┐    ┌──────────────────┐    ┌───────────────┐    ┌──────────────┐
│  Ingestion  │───▶│  Vector Storing  │───▶│ LLM Engineer  │───▶│   Testing    │
│  SEC EDGAR  │    │  ANN Similarity  │    │  DeepSeek API │    │  Validation  │
│  Parsing    │    │  24 Chunks Ret.  │    │  JSON Schema  │    │  3 Agents    │
└─────────────┘    └──────────────────┘    └───────────────┘    └──────────────┘
                                                                        │
                                                                        ▼
                                                               📊 Rich Dashboard
```

---

## 🛠️ Tech Stack

### Backend
- **[FastAPI](https://fastapi.tiangolo.com/)** — Async Python web framework
- **[Uvicorn](https://www.uvicorn.org/)** — ASGI server
- **[httpx](https://www.python-httpx.org/)** — Async HTTP client for DeepSeek API
- **[Pydantic v2](https://docs.pydantic.dev/)** — Request validation & data modeling
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — Environment variable management

### Frontend
- **[React 18](https://reactjs.org/)** — UI framework
- **[TypeScript 5](https://www.typescriptlang.org/)** — Type-safe JavaScript
- **[Vite 5](https://vitejs.dev/)** — Lightning-fast build tool
- **[Recharts](https://recharts.org/)** — Composable React charts
- **[Lucide React](https://lucide.dev/)** — Beautiful icon set

### AI / Data
- **[DeepSeek](https://deepseek.com/)** — LLM for financial data extraction
- **SEC EDGAR** — Source of truth for 10-K / 10-Q filings (simulated pipeline)

---

## ⚙️ Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- A **DeepSeek API key** ([get one here](https://platform.deepseek.com/))

### 1. Clone the repository

```bash
git clone https://github.com/AakashGiri12/FinSight.git
cd FinSight
```

### 2. Configure environment variables

```bash
# Create a root-level .env file
cp .env.example .env   # or create manually
```

Add your DeepSeek API key:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
```

### 3. Start everything with one command

```bash
chmod +x start.sh
./start.sh
```

This script will:
1. Create a Python virtual environment and install backend dependencies
2. Start the FastAPI backend on **http://localhost:8000**
3. Install frontend npm packages (first run only)
4. Start the Vite dev server on **http://localhost:5173**

Open **http://localhost:5173** in your browser. 🎉

---

### Manual Setup (Alternative)

<details>
<summary><b>Backend</b></summary>

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Set your API key
echo "DEEPSEEK_API_KEY=your_key_here" > .env

uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
</details>

<details>
<summary><b>Frontend</b></summary>

```bash
cd frontend
npm install
npm run dev
```
</details>

---

## 📊 Supported Companies

FinSight supports **20 major tickers** across Technology, Healthcare, and Finance:

| Ticker | Company | Sector |
|--------|---------|--------|
| AAPL | Apple Inc. | Technology |
| MSFT | Microsoft Corporation | Technology |
| NVDA | NVIDIA Corporation | Technology |
| GOOGL | Alphabet Inc. | Technology |
| META | Meta Platforms | Technology |
| AMZN | Amazon.com Inc. | Technology |
| AMD | Advanced Micro Devices | Technology |
| AVGO | Broadcom Inc. | Technology |
| INTC | Intel Corporation | Technology |
| QCOM | Qualcomm Inc. | Technology |
| JPM | JPMorgan Chase | Finance |
| GS | Goldman Sachs | Finance |
| BAC | Bank of America | Finance |
| MS | Morgan Stanley | Finance |
| C | Citigroup | Finance |
| JNJ | Johnson & Johnson | Healthcare |
| LLY | Eli Lilly | Healthcare |
| MRK | Merck & Co. | Healthcare |
| ABBV | AbbVie Inc. | Healthcare |
| PFE | Pfizer Inc. | Healthcare |

---

## 📡 API Reference

### `POST /api/query`

Streams financial filing data via Server-Sent Events.

**Request body:**
```json
{
  "query": "Analyze revenue growth and margins",
  "ticker": "AAPL",
  "company_name": "Apple Inc.",
  "year": "2024",
  "filing_type": "10-K",
  "quarter": null
}
```

**SSE event types:**
| Type | Description |
|------|-------------|
| `step` | Pipeline step progress update |
| `result` | Final structured financial data payload |
| `error` | Error message |

### `GET /health`

Returns `{"status": "ok"}` — use for health checks.

---

## 📈 Financial Metrics Extracted

FinSight extracts **30+ financial metrics** per filing:

**Income Statement** — Revenue, Gross Profit, Operating Income, EBITDA, Net Income, EPS (Basic & Diluted)

**Balance Sheet** — Total Assets, Liabilities, Shareholders' Equity, Current Ratio, Long-term Debt, D/E Ratio

**Cash Flow** — Operating CF, CapEx, Free Cash Flow, FCF Margin

**Returns & Profitability** — ROE, ROA, ROIC, all margin percentages

**Trend Data** — 5-year annual data for Revenue, Profitability, and Cash Flow (2020–2024)

**Segment Revenue** — Business segment breakdowns

---

## 🔒 Security Notes

- **Never commit your `.env` file** — it's listed in `.gitignore`
- The backend validates all ticker symbols against an approved allowlist before making API calls
- CORS is configured for localhost development; update `allow_origins` for production deployment

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ by [Aakash Giri](https://github.com/AakashGiri12)**

*FinSight is for educational and demonstration purposes. Financial data is AI-generated and should not be used for investment decisions.*

</div>
