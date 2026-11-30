from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlmodel import Session, select

from database import get_session
from models import User
from schemas import LoginRequest, TokenResponse, UserPublic, PasswordChange
from security import create_access_token, verify_password, get_current_user, hash_password

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, reponse: Response, session: Session = Depends(get_session)):  
    user = session.exec(select(User).where(User.username == data.username)).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Identifiants invalides")
    if user.is_blocked:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Compte bloqué")
    token = create_access_token(user.id)
    reponse.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=False,
        max_age=3600
    )
    return TokenResponse(access_token=token)


@router.get("/current", response_model=UserPublic)
def get_current(user: User = Depends(get_current_user)):
    return user


@router.put("/password")
def change_password(
    data: PasswordChange,
    user: User = Depends(get_current_user),  
    session: Session = Depends(get_session),  
):
    if not verify_password(data.old_password, user.password):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Ancien mot de passe incorrect")
    if data.old_password == data.new_password:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "ton nouveau mot de passe doit être différent")
    user.password = hash_password(data.new_password)
    session.add(user)
    session.commit()
    return {"message": "Mot de passe mis à jour"}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Déconnecté"}