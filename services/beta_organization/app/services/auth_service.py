import uuid
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.org_user import OrgUser

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_ctx.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)


def create_access_token(*, user_id: uuid.UUID, tenant_id: uuid.UUID, email: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "tid": str(tenant_id),
        "email": email,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(
            token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
        )
    except JWTError as exc:
        raise ValueError(f"invalid token: {exc}") from exc


async def authenticate_user(
    db: AsyncSession, *, email: str, password: str
) -> OrgUser | None:
    """v2: email is globally unique; status is uppercase ACTIVE."""
    result = await db.execute(
        select(OrgUser).where(OrgUser.email == email, OrgUser.status == "ACTIVE")
    )
    user = result.scalar_one_or_none()
    if not user or not user.password_hash:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


async def load_user_permissions(
    db: AsyncSession, *, user: OrgUser
) -> tuple[str | None, list[str]]:
    """v2: permissions are stored as an array on org_users; no role_id join needed."""
    return user.role, list(user.permissions or [])
