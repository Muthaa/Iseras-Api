from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.core.config import settings
from app.models.user import User
# from app.core.deps import get_current_user
from app.models.permission import get_user_permissions

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/auth/login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user

# def require_role(required_roles: list[str]):
#     def role_dependency(current_user: User = Depends(get_current_user)):
#         if current_user.role not in required_roles:
#             raise HTTPException(status_code=403, detail="Not authorized")
#         return current_user
#     return role_dependency

def require_role(required_roles: list[str]):
    def role_dependency(current_user: User = Depends(get_current_user)):
        if not current_user.role or current_user.role.name not in required_roles:
            raise HTTPException(status_code=403, detail="Not authorized")
        return current_user
    return role_dependency

def require_permission(permission_name: str):
    def _permission_check(user = Depends(get_current_user)):
        user_permissions = get_user_permissions(user)
        if permission_name not in user_permissions:
            raise HTTPException(status_code=403, detail=f"Permission '{permission_name}' required.")
        return user
    return _permission_check
