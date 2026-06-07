from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, DECIMAL, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from database import Base

def _utcnow():
    return datetime.now(timezone.utc)

class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name_zh = Column(String(100), nullable=False, unique=True)
    name_en = Column(String(100), nullable=False, unique=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=_utcnow)
    products = relationship("Product", back_populates="category")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    name_zh = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=False)
    description_zh = Column(Text, default="")
    description_en = Column(Text, default="")
    specs = Column(Text, default="{}")
    cover_image = Column(String(500), default="")
    price = Column(DECIMAL(10, 2), default=0)
    images = Column(Text, default="[]")
    is_published = Column(Boolean, default=True)
    created_at = Column(DateTime, default=_utcnow)
    category = relationship("Category", back_populates="products")

class Inquiry(Base):
    __tablename__ = "inquiries"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    agent_session_id = Column(String(100), default="")
    buyer_name = Column(String(100), default="")
    buyer_email = Column(String(200), default="")
    quantity = Column(Integer, default=0)
    message = Column(Text, default="")
    t3_did = Column(String(200), default="")
    t3_proof_hash = Column(String(200), default="")
    t3_tx_hash = Column(String(200), default="")
    is_t3_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utcnow)
