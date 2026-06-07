# T3 Trade Agent — AI Procurement Assistant with Blockchain-Verified Identity

> **An AI-powered B2B procurement agent that turns suspicious inquiries into verifiable business credentials using Terminal 3 Agent Dev Kit.**

## The Problem: The Trust Gap in B2B Trade

Over 40% of cross-border B2B inquiries are spam, competitor price-fishing, or outright fraud. Suppliers waste hours filtering fake leads. Buyers worry their contact info will be abused. Real buyers and sellers miss each other — because there's no trust.

## The Solution

T3 Trade Agent combines a conversational AI procurement assistant with Terminal 3's Agent Dev Kit (ADK) to create a verifiable identity layer for B2B trade.

**How it works:**

1. **Natural Language Procurement** — Buyers chat with the AI agent instead of filling forms: *"Find me stainless steel 304 pipes, 6m length, 5000 units, FOB Shanghai"*
2. **Smart Product Matching** — The agent searches the product catalog, matches specs and pricing, presents options
3. **T3 ADK Signing** — When the buyer confirms the inquiry, T3 ADK inside a Trusted Execution Environment (TEE):
   - Signs with the buyer's T3 DID (Decentralized Identifier)
   - Encrypts personal data (email, phone) inside TEE — suppliers see "Verified Buyer #8847", not raw data
   - Writes signature + DID + timestamp to the on-chain audit log
4. **Verifiable Credential** — The result is not just a form submission, but a cryptographically signed business credential that any supplier can verify on-chain

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Vue 3 +       │────▶│  FastAPI Backend  │────▶│  T3 ADK Signer   │
│   Tailwind CSS  │     │  (Python 3.11)    │     │  (Node.js)       │
└─────────────────┘     │                   │     │                  │
                        │  • Agent Chat     │     │  • T3nClient     │
                        │  • Product Search │     │  • TEE Handshake │
                        │  • Session Mgmt  │     │  • DID Auth      │
                        │  • SQLite DB     │     │  • Data Signing  │
                        └──────────────────┘     └──────────────────┘
                                                          │
                                                          ▼
                                                  ┌──────────────────┐
                                                  │  T3N Testnet     │
                                                  │  (On-chain)      │
                                                  │  • DID Registry  │
                                                  │  • Proof Hashes  │
                                                  │  • Audit Trail   │
                                                  └──────────────────┘
```

## Tech Stack

- **Frontend**: Vue 3 + Tailwind CSS (Vite build)
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy + SQLite
- **T3 Signer**: Node.js + @terminal3/t3n-sdk v3.5
- **Blockchain**: T3N Testnet (Ethereum-compatible)

## Quick Start

```bash
# 1. Clone and install
git clone https://github.com/Barsit/t3-trade-agent.git
cd t3-trade-agent

# 2. Backend
pip install -r backend/requirements.txt

# 3. T3 Signer
cd t3_signer && npm install && cd ..

# 4. Configure
cp .env.example .env
# Edit .env and add your T3 API Key from https://www.terminal3.io/claim-page

# 5. Run
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
# Open http://localhost:8000
```

## Demo Flow

| Step | User Input | Agent Response |
|------|-----------|---------------|
| 1. Search | "Find me stainless steel pipes" | Shows 3 matching products with specs & pricing |
| 2. Select | "I want the first option, 5000 units" | Confirms product + quantity, asks for identity |
| 3. Verify | "My name is John Chen, john@example.com" | T3 ADK signs in TEE → returns DID + proof hash |
| 4. Result | — | Shows T3 Verified badge + on-chain proof |

## Key Features

- **Verifiable Identity**: Every inquiry carries a T3 DID signature verifiable on-chain
- **Privacy Protection**: Buyer contact info encrypted in TEE, suppliers see only verified status
- **Audit Trail**: Signature + DID + timestamp permanently recorded on T3N blockchain
- **Natural Language**: No forms — buyers chat naturally, the agent handles the rest
- **Fallback Mode**: Works with mock signatures if T3 SDK is unavailable (for demo purposes)

## Built for Terminal 3 Agent Dev Kit Challenge

This project was built for the [T3 ADK Dev Challenge](https://dorahacks.io/hackathon/t3adkdevchallengebeta/detail) on DoraHacks.

### How T3 ADK is used

The T3 Agent Dev Kit is called at the critical moment — when a conversational inquiry is converted into a formal procurement request. The integration path:

```
Python FastAPI → subprocess → Node.js sign.mjs → @terminal3/t3n-sdk
  → T3nClient.handshake()          // TEE initialization
  → T3nClient.authenticate()       // DID-based authentication
  → T3nClient.signData(hash)       // Sign inquiry data inside TEE
  → Returns { did, proof_hash, tx_hash }
```

### Why Verifiable Identity Matters

Without verifiable identity, an AI agent's inquiry submission is just another form post — suppliers still can't judge credibility. With T3 DID signatures, suppliers can cryptographically verify "this inquiry genuinely came from a real buyer" without needing the buyer's actual email or phone — identity verification and data protection coexist.

## License

MIT
