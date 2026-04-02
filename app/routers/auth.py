from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.models import User
from app.database import get_session
from passlib.context import CryptContext
from app.schemas import UserCreate, UserRead

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

from passlib.context import CryptContext

MAX_BCRYPT_BYTES = 72
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def safe_password(password: str) -> str:
    encoded = password.encode("utf-8")
    if len(encoded) <= MAX_BCRYPT_BYTES:
        return password
    truncated = encoded[:MAX_BCRYPT_BYTES]
    while True:
        try:
            return truncated.decode("utf-8")
        except UnicodeDecodeError:
            truncated = truncated[:-1]

def hash_password(password: str) -> str:
    safe_pw = safe_password(password)
    return pwd_context.hash(safe_pw)

@router.post("/signup")
def signup(email: str, password: str, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == email)).first()
    if user:
        raise HTTPException(400, "User exists")

    u = User(email=email, password_hash=hash_password(password))
    session.add(u)
    session.commit()
    return {"msg": "ok"}




@router.post("/login", response_model=UserRead)
def login(user: UserCreate, session: Session = Depends(get_session)):
    db_user = session.exec(select(User).where(User.email == user.email)).first()
    if not db_user or not pwd_context.verify(user.password, db_user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return db_user