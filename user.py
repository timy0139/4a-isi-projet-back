from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from database import get_session
from models import User
from schemas import RegisterRequest, RegisterResponse, UserPublic
from security import generate_random_password, hash_password, require_admin

router = APIRouter(tags=["User"])


@router.post("/user", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: RegisterRequest, session: Session = Depends(get_session)):
    username = data.username.strip()
    existant = session.exec(select(User).where(User.username == username)).first()
    if existant:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ce nom d'utilisateur est déjà pris")

    plain_password = generate_random_password()
    new_user = User(
        username=username,
        password=hash_password(plain_password),
        is_admin=False,
        is_blocked=False,
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return RegisterResponse(
        id=new_user.id,
        username=new_user.username,
        generated_password=plain_password,
    )

@router.get("/user/{user_id}", response_model=UserPublic)
def get_user(
    user_id: int,
    _: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Utilisateur introuvable")
    return user

@router.patch("/user/{user_id}/block", response_model=UserPublic)
def toggle_block_user(
    user_id: int,
    admin: User = Depends(require_admin),
    session: Session = Depends(get_session),
):
    if user_id == admin.id:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Impossible de bloquer votre propre compte administrateur",
        )

    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Utilisateur introuvable")

    user.is_blocked = not user.is_blocked
    session.add(user)
    session.commit()
    session.refresh(user)
    return user