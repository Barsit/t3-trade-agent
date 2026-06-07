# T3 Trade Agent - AI Procurement Assistant

![Terminal 3](https://img.shields.io/badge/Terminal3-T3N_Testnet-blue) ![Hackathon](https://img.shields.io/badge/DoraHacks-Bounty-orange)

## Overview

An **AI Procurement Agent** built on Terminal 3's Agent Dev Kit that brings verifiable identity to B2B trade inquiries. Buyers talk to the agent in natural language to find products, and every submitted inquiry is cryptographically signed with the T3 ADK — creating a verifiable, on-chain proof of identity that suppliers can trust.

## The Problem

In cross-border B2B trade, **over 40% of inquiries are spam, price-shopping, or fraud**. Suppliers waste countless hours filtering fake leads, while legitimate buyers struggle to be taken seriously. There is no trust layer between "someone filled a form" and "this is a genuine buyer."

## The Solution

1. **AI Agent** understands natural language procurement requests ("Find me stainless steel 304 pipes, 5000 units, FOB Shanghai")
2. **Product Search** intelligently matches requests against the product catalog
3. **Conversation Flow** confirms details, quantity, and buyer information
4. **T3 ADK Signing** wraps the inquiry with verifiable identity inside a TEE
5. **On-chain Proof** produces a DID + proof hash that suppliers can verify without seeing private buyer data

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Frontend   │────▶│   Backend    │────▶│  T3 ADK Signer  │
│  (Vue 3)    │     │  (FastAPI)   │     │  (Node.js)      │
└─────────────┘     └──────┬───────┘     └────────┬────────┘
                           │                       │
                           ▼                       ▼
                     ┌──────────┐          ┌──────────────┐
                     │ SQLite   │          │ T3N Testnet  │
                     │ (Catalog │          │ (DID + Proof)│
                     │ + Inq.)  │          └──────────────┘
                     └──────────┘
```

## Tech Stack

- **Backend**: FastAPI + SQLAlchemy + SQLite
- **Frontend**: Vue 3 + Vite + Tailwind CSS
- **Identity**: Terminal 3 Agent Dev Kit (T3N Testnet)
- **Environment**: Python 3.10+, Node.js 18+

## Quick Start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env  # Add your T3_API_KEY
python main.py
# Server starts at http://localhost:8000
```

### 2. T3 Signer (optional, for real T3 integration)

```bash
cd t3_signer
npm install
# The backend will use mock proofs if T3 SDK is unavailable
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Dev server at http://localhost:5173
```

### 4. Build for production

```bash
cd frontend && npm run build
# FastAPI will serve the static files at /
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/categories` | GET | List product categories |
| `/api/products` | GET | Search products |
| `/api/agent/chat` | POST | Chat with AI Procurement Agent |
| `/api/t3/sign` | POST | Sign data with T3 ADK |
| `/api/inquiries` | GET | List submitted inquiries |

## Demo Flow

1. Open the app and type: "Find me stainless steel pipes"
2. The agent searches the product catalog and returns matching results
3. Confirm your interest and provide quantity details
4. Share your name and email when prompted
5. The agent submits a T3-verified inquiry with on-chain proof
6. Check `/api/inquiries` to see the verified record

## What Makes This Different

- **Verifiable Identity**: Every inquiry carries a T3 DID signature — suppliers can verify it on-chain
- **Privacy-Preserving**: Buyer contact details are handled inside a TEE, not exposed to third parties
- **Audit Trail**: All inquiries are logged with cryptographically signed proof hashes
- **Natural Language Interface**: No more filling forms — just talk to the agent

## License

MIT