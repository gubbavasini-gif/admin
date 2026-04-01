# admin_logger.py
import bcrypt
import jwt
from datetime import datetime, timedelta
from app.repositories.admin.audit_repo import save_audit_log
from app.core.settings import settings  # <-- import your settings

# Use secret & algorithm from settings
SECRET_KEY = settings.jwt_secret_key
ALGORITHM = settings.jwt_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expires_minutes

async def log_admin_action(admin_id, action, target_id, reason):
    await save_audit_log(
        admin_id=admin_id,
        action=action,
        target_id=target_id,
        reason=reason
    )

# Password hashing functions
def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# JWT token creation
def create_access_token(data: dict, expires_delta: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

