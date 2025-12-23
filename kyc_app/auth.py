import jwt
import datetime
import os

SECRET_KEY = os.getenv("JWT_SECRET", "supersecret")

def create_jwt(user_id: int) -> str:
    payload = {
        "sub": str(user_id),  # store as string for consistency
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def verify_jwt(token: str) -> int | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        # Debug: print payload
        print("Decoded payload:", payload)
        user_id = payload.get("sub")
        if user_id is None:
            return None
        return int(user_id)
    except jwt.ExpiredSignatureError:
        print("Token expired")
        return None
    except jwt.InvalidTokenError as e:
        print("Invalid token:", e)
        return None

def get_current_user_id() -> int | None:
    """Convenience wrapper to fetch and verify the JWT stored in session_state."""
    token = st.session_state.get("jwt_token")
    if not token:
        return None
    return verify_jwt(token)
