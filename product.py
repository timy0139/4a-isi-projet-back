# products.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models import Product, User
from schemas import ProductCreate, ProductUpdate
from security import require_admin

router = APIRouter(prefix="/product", tags=["Products"])



@router.get("", response_model=list[Product])
def list_products(
    available_only: bool = True,
    session: Session = Depends(get_session),
):
    query = select(Product)
    if available_only:
        query = query.where(Product.is_available == True, Product.stock >= 0)
    else:
        query = query.where(Product.is_available == False, Product.stock >= 0)
    return session.exec(query).all()

@router.get("/{product_id}", response_model=Product)
def get_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Produit introuvable")
    return product

@router.post("", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    product = Product(**data.model_dump())
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

@router.put("/{product_id}", response_model=Product)
def update_product(
    product_id: int,
    data: ProductUpdate,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Produit introuvable")

    for key, value in data.model_dump().items():
        setattr(product, key, value)

    session.add(product)
    session.commit()
    session.refresh(product)
    return product