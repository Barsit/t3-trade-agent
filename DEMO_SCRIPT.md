# Demo Script

## Total Duration: ~2 minutes

## Scene 1: The Problem (0:00 - 0:20)

**Visual**: Split screen showing TradeGlobal inquiry form + a pile of spam emails

**Narrator**: "Every day, B2B suppliers receive hundreds of inquiries. Most of them are spam, price-shopping, or worse — fraud. Legitimate buyers get lost in the noise. TradeGlobal needed a way to separate real buyers from tire-kickers."

## Scene 2: Meet the Agent (0:20 - 0:50)

**Visual**: Open the app in browser. Type "Find me stainless steel 304 pipes" in the chat input. Hit Send.

**Narrator**: "Meet the AI Procurement Assistant. Instead of filling forms, buyers just talk. The agent understands natural language — it searches the product catalog, matches specs, and presents options with prices."

**Action**: Wait for response. Point to the product cards that appear in the chat.

**Narrator**: "The agent found matching products — stainless steel seamless pipes, carbon steel welded pipes. The buyer can review specs, ask questions, and confirm what they need."

## Scene 3: The T3 Moment (0:50 - 1:15)

**Visual**: Type "I want the first option, 5000 units" → agent asks for name/email → type "My name is John Chen, john@example.com"

**Narrator**: "Now the critical moment. The buyer provides their identity. But instead of just storing it in a database, the agent calls Terminal 3 Agent Dev Kit."

**Visual**: Superimpose code snippet showing the T3 signing call, then switch back to the response showing DID + proof hash.

**Narrator**: "Inside a TEE — a hardware-secured trusted execution environment — the T3 ADK signs the inquiry with a decentralized identity. The result: a DID, a proof hash, and a transaction hash. The inquiry is now cryptographically verifiable on-chain."

## Scene 4: The Result (1:15 - 1:45)

**Visual**: Scroll to the "Last Submitted Inquiry" panel on the right side of the screen. Then open a terminal and curl /api/inquiries.

**Narrator**: "Here is the result. The inquiry is marked T3 Verified. The DID, proof hash, and transaction hash are all stored alongside the inquiry record. Any supplier can verify this on-chain without ever seeing the buyer's private contact details."

**Visual**: Switch to a simple diagram showing:
- Buyer -> T3 ADK TEE -> Signed DID + Proof -> On-chain Audit -> Supplier Verification

**Narrator**: "The buyer's name and email are never exposed to third parties. The supplier gets a verifiable, tamper-proof proof that this inquiry comes from a real buyer. Trust is established without compromising privacy."

## Scene 5: Big Picture (1:45 - 2:00)

**Visual**: Fade to Terminal 3 branding + T3N Testnet logo

**Narrator**: "We built this for B2B trade. But the pattern applies everywhere agents act on behalf of users: travel booking, healthcare, finance. Any time an AI agent needs to prove it represents a real person without leaking their data — T3 ADK makes that possible."

## Technical Notes for Recording

- Start the backend first: `cd backend && python main.py`
- The frontend builds to `frontend/dist/` and is served by the backend at http://localhost:8000
- Make sure to pre-type the demo queries or have them ready to paste
- Suggested queries in order:
  1. "Find me stainless steel pipes"
  2. "I want stainless steel seamless pipe 304, 5000 units"
  3. "My name is John Chen, john@example.com"
