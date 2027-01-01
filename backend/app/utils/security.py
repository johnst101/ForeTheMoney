from argon2 import PasswordHasher, exceptions as argon2_exceptions
import jwt

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(plaintext: str, hashed: str) -> bool:
    try:
        ph.verify(hashed, plaintext)
        return True
    except argon2_exceptions.VerificationError:
        return False
    except argon2_exceptions.InvalidHashError:
        return False

def create_jwt_token(data: dict, key: str, algorithm: str = "HS256") -> str:
    encoded_jwt = jwt.encode(data, key, algorithm=algorithm)
    return encoded_jwt

def decode_jwt_token(token: str, key: str, algorithms: list[str] = ["HS256"]) -> dict:
    decoded_jwt = jwt.decode(token, key, algorithms=algorithms)
    return decoded_jwt