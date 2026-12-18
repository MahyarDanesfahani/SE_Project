from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.audit import record_audit
from app.core.config import get_settings
from app.core.security import create_access_token, create_refresh_token, hash_password, hash_refresh_token, verify_password
from app.db.session import get_db
from app.models import AuthSession, StudentProfile, User
from app.modules.identity.dependencies import get_current_user
from app.modules.identity.schemas import LoginRequest, ProfileResponse, RefreshRequest, RegisterRequest, StudentProfileResponse, StudentProfileUpdate, TokenResponse

router = APIRouter(prefix="/auth", tags=["identity"])


def _issue_tokens(user: User, db: Session) -> TokenResponse:
    refresh_token, expires_at = create_refresh_token(user.id)
    db.add(AuthSession(user_id=user.id, refresh_token_hash=hash_refresh_token(refresh_token), expires_at=expires_at))
    db.commit()
    return TokenResponse(access_token=create_access_token(user.id), refresh_token=refresh_token)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = payload.email.strip().lower()
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="این ایمیل قبلاً ثبت شده است")
    user = User(email=email, password_hash=hash_password(payload.password), university_id=payload.university_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    record_audit(db, user.id, "auth.register", "user", str(user.id))
    return _issue_tokens(user, db)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = payload.email.strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="ایمیل یا رمز عبور نادرست است")
    record_audit(db, user.id, "auth.login", "user", str(user.id))
    return _issue_tokens(user, db)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    session = db.scalar(select(AuthSession).where(AuthSession.refresh_token_hash == hash_refresh_token(payload.refresh_token), AuthSession.revoked_at.is_(None)))
    if session is None or session.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="نشست منقضی یا لغو شده است")
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="کاربر معتبر نیست")
    session.revoked_at = datetime.now(timezone.utc)
    return _issue_tokens(user, db)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)) -> None:
    session = db.scalar(select(AuthSession).where(AuthSession.refresh_token_hash == hash_refresh_token(payload.refresh_token), AuthSession.revoked_at.is_(None)))
    if session is not None:
        session.revoked_at = datetime.now(timezone.utc)
        record_audit(db, session.user_id, "auth.logout", "auth_session", str(session.id))
        db.commit()


@router.get("/me", response_model=ProfileResponse)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("/profile", response_model=StudentProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> StudentProfile:
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
    if profile is None:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.put("/profile", response_model=StudentProfileResponse)
def update_profile(payload: StudentProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> StudentProfile:
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
    if profile is None:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value.strip() if isinstance(value, str) else value)
    db.commit()
    db.refresh(profile)
    return profile
