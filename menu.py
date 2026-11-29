# menus.py
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models import Menu, MenuProduct, Product
from schemas import MenuDetail

router = APIRouter(prefix="/menu", tags=["Menus"])


def build_menu_detail(menu: Menu, session: Session) -> MenuDetail:
    produits = session.exec(
        select(Product)
        .join(MenuProduct, MenuProduct.product_id == Product.id)
        .where(MenuProduct.menu_id == menu.id)
    ).all()
    return MenuDetail(
        id=menu.id,
        name=menu.name,
        description=menu.description,
        price=menu.price,
        available_from=menu.available_from,
        available_to=menu.available_to,
        products=list(produits),
    )


@router.get("", response_model=list[MenuDetail])
def list_menus(
    active_on: date | None = None,
    session: Session = Depends(get_session),
):
    query = select(Menu)
    if active_on is not None:
        date = active_on.isoformat()
        query = query.where(Menu.available_from <= date, Menu.available_to >= date)
    menus = session.exec(query).all()
    return [build_menu_detail(menu, session) for menu in menus]

@router.get("/{menu_id}", response_model=MenuDetail)
def get_menu(menu_id: int, session: Session = Depends(get_session)):
    menu = session.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Menu introuvable")
    return build_menu_detail(menu, session)