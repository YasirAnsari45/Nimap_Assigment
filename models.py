from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base


class Category(Base):
    __tablename__ = "categories"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    # One Category has Many Products
    products = relationship("Product", back_populates="category")


class Product(Base):
    __tablename__ = "products"

    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String(150), nullable=False)
    description  = Column(Text, nullable=True)
    price        = Column(Float, nullable=False)
    is_available = Column(Boolean, default=True)
    category_id  = Column(Integer, ForeignKey("categories.id"), nullable=False)

    # Each Product belongs to one Category
    category = relationship("Category", back_populates="products")