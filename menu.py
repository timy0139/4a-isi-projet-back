# menus.py
from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models import Menu, MenuProduct, OrderLine, Product, User
from schemas import MenuAvailabilityUpdate, MenuCreate, MenuDetail, MenuUpdate
from security import require_admin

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

@router.post("", response_model=MenuDetail, status_code=status.HTTP_201_CREATED)
def create_menu(
    data: MenuCreate,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    if data.available_to < data.available_from:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "la date de fin doit être après la date de début",
        )

    unique_id = list(dict.fromkeys(data.product_ids))
    produits = session.exec(select(Product).where(Product.id.in_(unique_id))).all()
    if len(produits) != len(unique_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "un ou plusieurs produits sont introuvables")

    menu = Menu(
        name=data.name,
        description=data.description,
        price=data.price,
        available_from=data.available_from.isoformat(),
        available_to=data.available_to.isoformat(),
    )
    session.add(menu)
    session.commit()
    session.refresh(menu)

    for produit_id in unique_id:
        session.add(MenuProduct(menu_id=menu.id, product_id=produit_id))
    session.commit()

    return build_menu_detail(menu, session)

@router.put("/{menu_id}", response_model=MenuDetail)
def update_menu(
    menu_id: int,
    data: MenuUpdate,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    menu = session.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Menu introuvable")

    if data.available_to < data.available_from:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "la date de fin doit après la date de début",
        )

    unique_id = list(dict.fromkeys(data.product_ids))
    produits = session.exec(select(Product).where(Product.id.in_(unique_id))).all()
    if len(produits) != len(unique_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "un ou plusieurs produits sont introuvables")

    menu.name = data.name
    menu.description = data.description
    menu.price = data.price
    menu.available_from = data.available_from.isoformat()
    menu.available_to = data.available_to.isoformat()
    session.add(menu)

    anciens_liens = session.exec(
        select(MenuProduct).where(MenuProduct.menu_id == menu_id)
    ).all()
    for lien in anciens_liens:
        session.delete(lien)

    for produit_id in unique_id:
        session.add(MenuProduct(menu_id=menu_id, product_id=produit_id))

    session.commit()
    session.refresh(menu)
    return build_menu_detail(menu, session)

@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu(
    menu_id: int,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    menu = session.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Menu introuvable")

    utilise_dans_commande = session.exec(
        select(OrderLine).where(OrderLine.menu_id == menu_id)
    ).first()
    if utilise_dans_commande:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Impossible de supprimer ce menu car il est lié à une commande",
        )

    liens = session.exec(select(MenuProduct).where(MenuProduct.menu_id == menu_id)).all()
    for lien in liens:
        session.delete(lien)

    session.delete(menu)
    session.commit()

@router.patch("/{menu_id}/availability", response_model=MenuDetail)
def update_menu_availability(
    menu_id: int,
    data: MenuAvailabilityUpdate,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    menu = session.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Menu introuvable")

    debut = data.start_date or date.today()
    if data.period == "day":
        fin = debut
    elif data.period == "week":
        fin = debut + timedelta(days=6)
    else:
        fin = date(2099, 12, 31)

    menu.available_from = debut.isoformat()
    menu.available_to = fin.isoformat()
    session.add(menu)
    session.commit()
    session.refresh(menu)
    return build_menu_detail(menu, session)