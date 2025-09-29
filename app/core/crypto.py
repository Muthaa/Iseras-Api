from cryptography.fernet import Fernet, InvalidToken
from app.core.config import settings

_fernet = None
def get_fernet():
    global _fernet
    if _fernet is None:
        _fernet = Fernet(settings.FERNET_KEY.encode() if isinstance(settings.FERNET_KEY, str) else settings.FERNET_KEY)
    return _fernet

def encrypt_text(plain: str) -> str:
    if plain is None:
        return None
    return get_fernet().encrypt(plain.encode()).decode()

def decrypt_text(token: str) -> str:
    if token is None:
        return None
    try:
        return get_fernet().decrypt(token.encode()).decode()
    except InvalidToken:
        return ""  # or raise
