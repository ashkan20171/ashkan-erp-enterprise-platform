import base64, hashlib, hmac, secrets, struct, time
from datetime import datetime, timedelta, timezone
from cryptography.fernet import Fernet
from backend.app.core.config import settings


def _fernet() -> Fernet:
    key = base64.urlsafe_b64encode(hashlib.sha256(settings.secret_key.encode()).digest())
    return Fernet(key)

def encrypt_secret(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()

def decrypt_secret(value: str) -> str:
    return _fernet().decrypt(value.encode()).decode()

def generate_totp_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip('=')

def totp_code(secret: str, timestamp: int | None = None) -> str:
    timestamp = int(time.time()) if timestamp is None else timestamp
    key = base64.b32decode(secret + '=' * ((8 - len(secret) % 8) % 8), casefold=True)
    counter = int(timestamp // 30)
    digest = hmac.new(key, struct.pack('>Q', counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    value = (struct.unpack('>I', digest[offset:offset + 4])[0] & 0x7FFFFFFF) % 1000000
    return f'{value:06d}'

def verify_totp(secret: str, code: str, window: int = 1) -> bool:
    code = code.strip()
    now = int(time.time())
    return any(hmac.compare_digest(totp_code(secret, now + step * 30), code) for step in range(-window, window + 1))

def random_refresh_token() -> str:
    return secrets.token_urlsafe(48)

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def recovery_codes(count: int = 10) -> list[str]:
    return [f'{secrets.randbelow(100000000):08d}' for _ in range(count)]
