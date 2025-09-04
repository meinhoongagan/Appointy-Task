from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db_session
from app.auth import schemas, services
from app.metrics import login_attempts_total, users_registered_total
from app.auth.models import User

router = APIRouter()

security = HTTPBearer()


def get_current_user(
    db: Session = Depends(get_db_session),
    creds: HTTPAuthorizationCredentials = Depends(security),
) -> User:
    token = creds.credentials
    email = services.decode_access_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = services.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


@router.post("/register", response_model=schemas.UserOut)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db_session)):
    if services.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = services.create_user(db, payload.email, payload.password)
    # metric: successful registration
    users_registered_total.inc()
    return user


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db_session)):
    user = services.get_user_by_email(db, form_data.username)
    if not user or not services.verify_password(form_data.password, user.hashed_password):
        # metric: login failure
        login_attempts_total.labels(outcome="failure").inc()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    token = services.create_access_token(user.email)
    # metric: login success
    login_attempts_total.labels(outcome="success").inc()
    return {"access_token": token, "token_type": "bearer"}
