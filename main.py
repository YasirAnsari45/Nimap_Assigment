from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import math

from database import engine, get_db, Base
from models import Category, Product
from schemas import CategoryCreate, CategoryResponse, ProductCreate, ProductResponse, ProductDetailResponse

# Create tables in DB on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Restaurant Menu API")


@app.get("/api/categories")
def get_categories(page: int = Query(default=1, ge=1), db: Session = Depends(get_db)):
    page_size = 5
    offset    = (page - 1) * page_size
    total     = db.query(Category).count()
    items     = db.query(Category).offset(offset).limit(page_size).all()
    return {
        "total": total,
        "page": page,
        "total_pages": math.ceil(total / page_size) if total else 1,
        "data": items
    }

@app.post("/api/categories", status_code=201)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    existing = db.query(Category).filter(Category.name == data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category name already exists")
    category = Category(name=data.name, description=data.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@app.get("/api/categories/{id}")
def get_category(id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@app.put("/api/categories/{id}")
def update_category(id: int, data: CategoryCreate, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    category.name        = data.name
    category.description = data.description
    db.commit()
    db.refresh(category)
    return category


@app.delete("/api/categories/{id}")
def delete_category(id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}

@app.get("/api/products")
def get_products(page: int = Query(default=1, ge=1), db: Session = Depends(get_db)):
    page_size = 5
    offset    = (page - 1) * page_size
    total     = db.query(Product).count()
    items     = db.query(Product).offset(offset).limit(page_size).all()
    return {
        "total": total,
        "page": page,
        "total_pages": math.ceil(total / page_size) if total else 1,
        "data": items
    }


@app.post("/api/products", status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == data.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get("/api/products/{id}", response_model=ProductDetailResponse)
def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/api/products/{id}")
def update_product(id: int, data: ProductCreate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    category = db.query(Category).filter(Category.id == data.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    product.name         = data.name
    product.description  = data.description
    product.price        = data.price
    product.is_available = data.is_available
    product.category_id  = data.category_id
    db.commit()
    db.refresh(product)
    return product


@app.delete("/api/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}