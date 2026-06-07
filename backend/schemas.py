from decimal import Decimal
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, field_validator
import json

class Resp(BaseModel):
    code: int = 200
    message: str = "ok"
    data: Any = None

class ListResp(Resp):
    total: int = 0
    page: int = 1
    page_size: int = 20

class CategoryOut(BaseModel):
    id: int
    name_zh: str
    name_en: str
    sort_order: int
    class Config: from_attributes = True

class ProductOut(BaseModel):
    id: int; category_id: int; name_zh: str; name_en: str
    description_zh: str = ""; description_en: str = ""
    specs: Any = {}; cover_image: str = ""
    price: Optional[float] = 0; images: Any = []
    is_published: bool = True; created_at: Any = None
    @field_validator("specs", mode="before")
    @classmethod
    def parse_specs(cls, v):
        if isinstance(v, str): return json.loads(v) if v else {}
        return v or {}
    @field_validator("images", mode="before")
    @classmethod
    def parse_images(cls, v):
        if isinstance(v, str): return json.loads(v) if v else []
        return v or []
    @field_validator("price", mode="before")
    @classmethod
    def parse_price(cls, v):
        if isinstance(v, Decimal): return float(v)
        return v
    class Config: from_attributes = True

class InquiryCreate(BaseModel):
    product_id: Optional[int] = None
    agent_session_id: str = ""
    buyer_name: str = ""; buyer_email: str = ""
    quantity: int = 0; message: str = ""

class InquiryOut(BaseModel):
    id: int; product_id: Optional[int] = None
    agent_session_id: str = ""; buyer_name: str = ""; buyer_email: str = ""
    quantity: int = 0; message: str = ""
    t3_did: str = ""; t3_proof_hash: str = ""; t3_tx_hash: str = ""
    is_t3_verified: bool = False; created_at: Any = None
    class Config: from_attributes = True

class AgentMessage(BaseModel):
    session_id: str; content: str

class AgentResponse(BaseModel):
    session_id: str; reply: str
    products: List[Dict] = []; action: str = "chat"
