from secrets import token_hex
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, SocialLoginRequest, Token
from app.schemas.user import UserRead
from app.utils.dependencies import get_current_user
from app.utils.email_validator import validate_real_email
from app.utils.security import create_access_token, hash_password, validate_strong_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    validated_email = validate_real_email(payload.email)
    validate_strong_password(payload.password)
    user = User(
        email=validated_email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        phone_number=payload.phone_number,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered") from exc
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=user,
    )


@router.post("/social-login", response_model=AuthResponse)
def social_login(payload: SocialLoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    validated_email = validate_real_email(payload.email)
    user = db.scalar(select(User).where(User.email == validated_email))
    if user is None:
        # Auto-provision new social user
        user = User(
            email=validated_email,
            full_name=payload.full_name or validated_email.split("@")[0].capitalize(),
            hashed_password=hash_password(f"social-oauth-{token_hex(16)}"),
            role=payload.role or UserRole.CUSTOMER,
            is_active=True,
        )
        db.add(user)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Could not create social account") from exc
        db.refresh(user)

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is deactivated")

    token = create_access_token(user.id, user.role)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=user,
    )


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> Token:
    validated_email = validate_real_email(form_data.username)
    user = db.scalar(select(User).where(User.email == validated_email))
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return Token(access_token=create_access_token(user.id, user.role))


@router.post("/login-json", response_model=AuthResponse)
def login_json(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    validated_email = validate_real_email(payload.email)
    user = db.scalar(select(User).where(User.email == validated_email))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    token = create_access_token(user.id, user.role)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=user,
    )


@router.get("/me", response_model=UserRead)
def read_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("/demo-accounts")
def list_demo_accounts():
    return [
        {"role": "admin", "email": "admin@greenline.app", "password": "greenline", "name": "Fleet Administrator"},
        {"role": "customer", "email": "customer@greenline.app", "password": "greenline", "name": "Priya Sharma (Earth Guardian)"},
        {"role": "driver", "email": "driver-042@greenline.app", "password": "greenline", "name": "Rajesh Kumar (Driver 042)"},
    ]

