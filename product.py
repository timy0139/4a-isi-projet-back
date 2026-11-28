# products.py
from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from database import get_session
from models import Product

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