import time
from typing import Optional, Dict
import jwt
from src.core.config import settings

class SecurityAuthEngine:
    """
    OWASP API Security Layer:
    Provides JWT generation, BOLA (Broken Object Level Authorization) verification,
    and token authorization for KGRINXT endpoints.
    """
    SECRET_KEY = settings.JWT_SECRET_KEY
    ALGORITHM = settings.JWT_ALGORITHM

    @classmethod
    def generate_access_token(cls, twin_id: str, role: str = "driver") -> str:
        payload = {
            "sub": twin_id,
            "role": role,
            "region": settings.AWS_REGION,
            "iat": int(time.time()),
            "exp": int(time.time()) + (settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
        }
        return jwt.encode(payload, cls.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def verify_token_and_object_access(cls, token: str, requested_twin_id: str) -> Dict[str, any]:
        """
        Mitigates OWASP API1: Broken Object Level Authorization (BOLA).
        Ensures client can only inspect and act upon their own Digital Twin.
        """
        try:
            payload = jwt.decode(token, cls.SECRET_KEY, algorithms=[cls.ALGORITHM])
            token_sub = payload.get("sub")
            if token_sub != requested_twin_id and payload.get("role") != "admin":
                return {
                    "valid": False,
                    "error": "BOLA_VIOLATION: Access denied to unowned Digital Twin resource."
                }
            return {"valid": True, "payload": payload}
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "TOKEN_EXPIRED"}
        except jwt.InvalidTokenError:
            return {"valid": False, "error": "INVALID_TOKEN"}
