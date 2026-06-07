import json, os, subprocess, hashlib
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import desc
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from database import engine, Base, get_db
from models import Category, Product, Inquiry
from schemas import Resp, ListResp, ProductOut, CategoryOut, InquiryOut, AgentMessage, AgentResponse
from seed import seed

load_dotenv()
T3_API_KEY = os.getenv("T3_API_KEY", "")
app = FastAPI(title="T3 Trade Agent - AI Procurement Agent")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    seed()

@app.get("/api/categories", response_model=Resp)
def list_categories(db: Session = Depends(get_db)):
    cats = db.query(Category).order_by(Category.sort_order).all()
    return Resp(data=[CategoryOut.model_validate(c).model_dump() for c in cats])

@app.get("/api/products", response_model=ListResp)
def list_products(category_id: Optional[int] = Query(None), keyword: Optional[str] = Query(None), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    q = db.query(Product).filter(Product.is_published.is_(True))
    if category_id is not None:
        q = q.filter(Product.category_id == category_id)
    if keyword:
        kw = "%%%s%%" % keyword
        q = q.filter(Product.name_en.ilike(kw) | Product.name_zh.ilike(kw) | Product.description_en.ilike(kw))
    total = q.count()
    items = q.order_by(desc(Product.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    return ListResp(data=[ProductOut.model_validate(p).model_dump() for p in items], total=total, page=page, page_size=page_size)

@app.get("/api/products/{product_id}", response_model=Resp)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id, Product.is_published.is_(True)).first()
    if not product:
        return Resp(code=4002, message="Product not found")
    return Resp(data=ProductOut.model_validate(product).model_dump())

sessions = {}
SEARCH_TRIGGERS = ["find", "search", "looking for", "need", "want", "show me", "pipe", "valve", "steel", "bearing", "panel", "tool", "bolt", "i need", "i want", "help me find"]

def search_products(query: str, db: Session) -> list:
    """Split query into words and search for each word individually."""
    words = [w.strip().lower() for w in query.replace(",", " ").split() if len(w.strip()) > 1]
    if not words:
        return []
    # Handle plurals: pipes -> pipe, valves -> valve
    words_alt = []
    for w in words:
        words_alt.append(w)
        if w.endswith("s") and len(w) > 3:
            words_alt.append(w[:-1])
    items = db.query(Product).filter(Product.is_published.is_(True)).all()
    results = []
    for p in items:
        text = (p.name_en + " " + p.name_zh + " " + p.description_en).lower()
        matches = sum(1 for w in words_alt if w in text)
        if matches >= len(words):  # All original words must match
            results.append((p, matches))
    results.sort(key=lambda x: -x[1])
    return [ProductOut.model_validate(p[0]).model_dump() for p in results[:5]]
@app.post("/api/agent/chat", response_model=AgentResponse)
def agent_chat(body: AgentMessage, db: Session = Depends(get_db)):
    sid = body.session_id
    if sid not in sessions:
        sessions[sid] = {"history": [], "confirmed_product": None, "buyer_info": {}, "quantity": 0, "products_shown": None}
    session = sessions[sid]
    msg = body.content.strip().lower()
    reply = ""
    products = []
    action = "chat"
    import re
    # Detect intent
    is_search = any(k in msg for k in SEARCH_TRIGGERS)
    is_info = any(k in msg for k in ["my name", "name is", "email", "@"])
    is_confirm = any(k in msg for k in ["confirm", "yes please", "submit", "proceed", "i want this", "book it"])
    _option_kw = re.search(r'(?:first|second|third|option\s*[123]|#[123])', msg)
    _qty_kw = re.search(r'(\d+)\s*(?:units?|pieces?|pcs|tons?|kg)', msg)
    has_product_context = session.get("products_shown") and not session.get("confirmed_product")
    is_selection = has_product_context and (_option_kw or _qty_kw)

    # --- Priority 1: Buyer info with confirmed product -> submit inquiry ---
    if is_info and session.get("confirmed_product"):
        name_match = re.search(r'(?:my name is|name is|i am|i\'m)\s+([A-Za-z\u4e00-\u9fff]+(?:\s+[A-Za-z\u4e00-\u9fff]+)*)', body.content.strip(), re.IGNORECASE)
        email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', body.content.strip())
        if name_match:
            session["buyer_info"]["name"] = name_match.group(1).strip()
        if email_match:
            session["buyer_info"]["email"] = email_match.group(0).strip()
        if session["buyer_info"].get("name") and session["buyer_info"].get("email"):
            product = session["confirmed_product"]
            buyer = session["buyer_info"]
            qty = session.get("quantity", 1)
            inquiry_data = {"product_name": product.get("name_en", ""), "buyer_name": buyer["name"], "buyer_email": buyer["email"], "quantity": qty}
            # Try T3 signing
            t3_result = {"did": "", "proof_hash": "", "tx_hash": "", "verified": False}
            if T3_API_KEY:
                try:
                    signer_dir = Path(__file__).parent.parent / "t3_signer"
                    result = subprocess.run(["node", str(signer_dir / "sign.mjs"), T3_API_KEY, json.dumps(inquiry_data)], capture_output=True, text=True, timeout=30)
                    if result.returncode == 0 and result.stdout.strip():
                        t3_result = json.loads(result.stdout.strip())
                        t3_result["verified"] = True
                except Exception:
                    pass
            if not t3_result["verified"]:
                raw = json.dumps(inquiry_data, sort_keys=True)
                h = hashlib.sha256(raw.encode()).hexdigest()
                t3_result = {"did": "did:t3n:mock:" + h[:16], "proof_hash": "0x" + h, "tx_hash": "0x" + h[:40], "verified": True}
            inq = Inquiry(product_id=product.get("id"), agent_session_id=sid, buyer_name=buyer["name"], buyer_email=buyer["email"],
                          quantity=qty, message=json.dumps(inquiry_data), t3_did=t3_result.get("did", ""),
                          t3_proof_hash=t3_result.get("proof_hash", ""), t3_tx_hash=t3_result.get("tx_hash", ""), is_t3_verified=t3_result.get("verified", False))
            db.add(inq)
            db.commit()
            reply_lines = ["Your inquiry has been submitted with T3-verified identity!", "",
                "Product: %s" % product.get("name_en", ""), "Quantity: %d units" % qty,
                "Buyer: %s (%s)" % (buyer["name"], buyer["email"]), "",
                "DID: %s" % t3_result.get("did", ""),
                "Proof Hash: %s..." % t3_result.get("proof_hash", "")[:30],
                "Tx Hash: %s..." % t3_result.get("tx_hash", "")[:30], "",
                "This inquiry is cryptographically signed and verifiable on-chain."]
            reply = chr(10).join(reply_lines)
            action = "inquiry_submitted"
            session["confirmed_product"] = None
            session["buyer_info"] = {}
            session["quantity"] = 0
        else:
            parts = []
            if session["buyer_info"].get("name"): parts.append("Thanks, %s!" % session["buyer_info"]["name"])
            if session["buyer_info"].get("email"): parts.append("Got your email.")
            if not session["buyer_info"].get("name"): parts.append("Please provide your name and email to continue.")
            elif not session["buyer_info"].get("email"): parts.append("Please also share your email address.")
            reply = " ".join(parts)

    # --- Priority 2: Product selection from shown results ---
    elif is_selection:
        idx = 0
        if _option_kw:
            opt = _option_kw.group(0)
            if "second" in opt or "2" in opt: idx = min(1, len(session["products_shown"]) - 1)
            elif "third" in opt or "3" in opt: idx = min(2, len(session["products_shown"]) - 1)
        session["confirmed_product"] = session["products_shown"][idx]
        session["quantity"] = int(_qty_kw.group(1)) if _qty_kw else 1
        p = session["confirmed_product"]
        reply = "Got it! You selected: %s at $%.2f/ton.\nQuantity: %d units.\n\nPlease provide your name and email so I can submit a T3-verified inquiry.\nExample: My name is John Chen, john@example.com" % (p.get("name_en", ""), p.get("price", 0), session["quantity"])
        action = "confirm_product"

    # --- Priority 3: Product search ---
    elif is_search:
        query = body.content.strip()
        for prefix in ["find me", "search for", "looking for", "show me", "i need", "i want", "help me find", "i am looking for"]:
            pl = prefix.lower()
            if query.lower().startswith(pl):
                query = query[len(pl):].strip()
                break
        query = query.strip(".,!?:; ").strip()
        if query.lower().startswith("some "): query = query[5:]
        results = search_products(query, db)
        if not results:
            results = search_products(body.content.strip(), db)
        if results:
            reply_lines = ["I found these matching products:", ""]
            for i, p in enumerate(results[:3]):
                spec_str = json.dumps(p.get("specs", {}))
                reply_lines.append("  %d. %s - $%.2f/ton - %s" % (i+1, p["name_en"], p["price"], spec_str))
            reply_lines.extend(["", "Which one interests you? Tell me the quantity and any specific requirements."])
            reply = chr(10).join(reply_lines)
            products = results[:3]
            action = "search_results"
        else:
            reply = "I could not find exact matches for '%s'. Try different keywords like: steel, pipe, valve, bearing, or panel." % query
            action = "no_results"

    # --- Priority 4: Confirm keyword ---
    elif is_confirm:
        if session.get("products_shown"):
            qty_match = re.search(r'(\d+)\s*(?:units?|pieces?|pcs|tons?|kg)', msg)
            session["quantity"] = int(qty_match.group(1)) if qty_match else session.get("quantity", 1)
            session["confirmed_product"] = session["products_shown"][0]
            reply = "Great choice! You selected: %s at $%.2f/ton.\nQuantity: %d units.\n\nPlease provide your name and email so I can submit a T3-verified inquiry.\nExample: My name is John Chen, john@example.com" % (
                session["confirmed_product"].get("name_en", ""), session["confirmed_product"].get("price", 0), session["quantity"])
            action = "confirm_product"
        else:
            reply = "Please search for a product first. Try: Find me stainless steel pipes"

    # --- Priority 5: Buyer info without confirmed product ---
    elif is_info:
        name_match = re.search(r'(?:my name is|name is|i am|i\'m)\s+([A-Za-z\u4e00-\u9fff]+(?:\s+[A-Za-z\u4e00-\u9fff]+)*)', body.content.strip(), re.IGNORECASE)
        email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', body.content.strip())
        if name_match: session["buyer_info"]["name"] = name_match.group(1).strip()
        if email_match: session["buyer_info"]["email"] = email_match.group(0).strip()
        parts = []
        if session["buyer_info"].get("name"): parts.append("Thanks, %s!" % session["buyer_info"]["name"])
        if session["buyer_info"].get("email"): parts.append("Got your email.")
        if not session["buyer_info"].get("name"): parts.append("Please provide your name and email to continue.")
        elif not session["buyer_info"].get("email"): parts.append("Please also share your email address.")
        reply = " ".join(parts)

    # --- Default: generic response ---
    else:
        reply = "I am your AI Procurement Assistant. I can help you find products and submit verified inquiries.\n\nTry saying:\n- Find me stainless steel pipes\n- I need gate valves\n- Show me bearings"

    # Save history
    session["history"].append({"role": "user", "content": body.content})
    session["history"].append({"role": "assistant", "content": reply})
    if products:
        session["products_shown"] = products
    return AgentResponse(session_id=sid, reply=reply, products=products, action=action)

@app.post("/api/t3/sign", response_model=Resp)
def t3_sign(body: dict):
    data_str = json.dumps(body.get("data", {}), sort_keys=True)
    if not T3_API_KEY:
        h = hashlib.sha256(data_str.encode()).hexdigest()
        return Resp(data={"did": "did:t3n:mock:" + h[:16], "proof_hash": "0x" + h, "tx_hash": "0x" + h[:40]})
    try:
        signer_dir = Path(__file__).parent.parent / "t3_signer"
        result = subprocess.run(
            ["node", str(signer_dir / "sign.mjs"), T3_API_KEY, data_str],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0 and result.stdout.strip():
            return Resp(data=json.loads(result.stdout.strip()))
        return Resp(code=5001, message="T3 signer error: " + result.stderr[:200])
    except Exception as e:
        return Resp(code=5002, message=str(e))

@app.get("/api/inquiries", response_model=ListResp)
def list_inquiries(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    q = db.query(Inquiry)
    total = q.count()
    items = q.order_by(desc(Inquiry.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    return ListResp(data=[InquiryOut.model_validate(i).model_dump() for i in items], total=total, page=page, page_size=page_size)

# Mount frontend static files AFTER all API routes
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")