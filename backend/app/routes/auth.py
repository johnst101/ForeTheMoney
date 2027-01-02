from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import Request, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.db.database import get_db
from app.models.users import Users
from app.schemas.user import UserCreate, UserLogin, UserResponse, UserLoginResponse, UserUpdate
from app.utils.security import hash_password, verify_password, create_jwt_token, decode_jwt_token

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_DAYS = settings.access_token_expire_days
SESSION_COOKIE_NAME = "forethemoney_session"

auth_router = APIRouter(prefix="/auth", tags=["auth"])

http_bearer = HTTPBearer()


def _create_access_token(user: Users) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    return create_jwt_token(
        {"user_id": user.id, "exp": expires_at}, SECRET_KEY, ALGORITHM
    )


def _authenticate_user(user: UserLogin, db: Session) -> Users:
    db_user = db.query(Users).filter(Users.email == user.email).first()
    if db_user is None or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    return db_user


def _require_same_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if origin is None or not _origins_match(origin, settings.app_origin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cross-origin request rejected",
        )


def _origins_match(origin: str, expected_origin: str) -> bool:
    """Compare serialized origins, rejecting paths, credentials, and malformed values."""
    try:
        parsed_origin = urlsplit(origin)
        parsed_expected = urlsplit(expected_origin)
        if (
            parsed_origin.scheme not in {"http", "https"}
            or parsed_expected.scheme not in {"http", "https"}
            or not parsed_origin.hostname
            or not parsed_expected.hostname
            or parsed_origin.username is not None
            or parsed_origin.password is not None
            or parsed_expected.username is not None
            or parsed_expected.password is not None
            or parsed_origin.path
            or parsed_origin.query
            or parsed_origin.fragment
            or parsed_expected.path
            or parsed_expected.query
            or parsed_expected.fragment
        ):
            return False
        return (
            parsed_origin.scheme.lower() == parsed_expected.scheme.lower()
            and parsed_origin.hostname.lower() == parsed_expected.hostname.lower()
            and parsed_origin.port == parsed_expected.port
        )
    except ValueError:
        return False


def _session_cookie_secure() -> bool:
    """Require Secure cookies in deployed environments while supporting local HTTP."""
    return settings.app_env in {"stage", "prod"}


def _set_session_cookie(response: Response, db_user: Users):
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=_create_access_token(db_user),
        httponly=True,
        secure=_session_cookie_secure(),
        samesite="lax",
        path="/",
    )


def get_current_user_dependency(credentials: HTTPAuthorizationCredentials = Depends(http_bearer), db: Session = Depends(get_db)):
    token = credentials.credentials  # HTTPBearer strips the "Bearer " prefix automatically
    try:
        decoded_token = decode_jwt_token(token, SECRET_KEY, [ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user_id = decoded_token.get("user_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = db.query(Users).filter(Users.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return user


def _create_user(user: UserCreate, db: Session) -> Users:
    """Insert a new user, turning a duplicate-email race into a 409 response."""
    existing_user = db.query(Users).filter(Users.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    db_user = Users(
        email=user.email,
        password_hash=hash_password(user.password),
        first_name=user.first_name,
        last_name=user.last_name,
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError as exc:
        # Another request may insert the same email between the check and commit.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        ) from exc
    db.refresh(db_user)
    return db_user
    

# POST /register
@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
    ## Take UserCreate schema data and DB session as input
def register(user: UserCreate, db: Session = Depends(get_db)) -> UserResponse:
    db_user = _create_user(user, db)
        
    ## Return the created user through UserResponse schema and a success message
    return UserResponse.model_validate(db_user)


@auth_router.post("/session/register", status_code=status.HTTP_201_CREATED)
def browser_register(
    user: UserCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
) -> UserResponse:
    _require_same_origin(request)
    db_user = _create_user(user, db)

    _set_session_cookie(response, db_user)

    return UserResponse.model_validate(db_user)
    

# POST /update
@auth_router.post("/update", status_code=status.HTTP_200_OK)
def update_user(user_update: UserUpdate, db: Session = Depends(get_db), current_user: Users = Depends(get_current_user_dependency)):
    return _update_user_profile(user_update, current_user.id, db)


def _update_user_profile(user_update: UserUpdate, user_id: int, db: Session) -> UserResponse:
    db_user = db.query(Users).filter(Users.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    db_user.email = user_update.email
    db_user.first_name = user_update.first_name
    db_user.last_name = user_update.last_name
    db.commit()
    db.refresh(db_user)

    return UserResponse.model_validate(db_user)


# POST /login
@auth_router.post("/login", status_code=status.HTTP_200_OK)
    ## Take UserLogin schema data and DB session as input
def login(user: UserLogin, db: Session = Depends(get_db)) -> UserLoginResponse:
    db_user = _authenticate_user(user, db)
    access_token = _create_access_token(db_user)
    return UserLoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(db_user),
    )


@auth_router.post("/session/login", status_code=status.HTTP_200_OK)
def browser_login(
    user: UserLogin,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> UserResponse:
    _require_same_origin(request)
    db_user = _authenticate_user(user, db)
    _set_session_cookie(response, db_user)
    return UserResponse.model_validate(db_user)


@auth_router.get("/session", response_model=UserResponse)
def get_browser_session(
    request: Request,
    db: Session = Depends(get_db),
) -> UserResponse:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    try:
        decoded_token = decode_jwt_token(token, SECRET_KEY, [ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session",
        ) from exc

    user_id = decoded_token.get("user_id")
    db_user = db.query(Users).filter(Users.id == user_id).first()
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session",
        )
    return UserResponse.model_validate(db_user)


@auth_router.post("/session/update", status_code=status.HTTP_200_OK)
def browser_update_user(
    user_update: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_browser_session),
) -> UserResponse:
    _require_same_origin(request)
    return _update_user_profile(user_update, current_user.id, db)


@auth_router.post("/session/logout", status_code=status.HTTP_204_NO_CONTENT)
def browser_logout(request: Request) -> Response:
    _require_same_origin(request)
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        secure=_session_cookie_secure(),
        httponly=True,
        samesite="lax",
    )
    return response


@auth_router.get("/me")
def get_current_user(current_user: Users = Depends(get_current_user_dependency)):
    return UserResponse.model_validate(current_user)


# POST /refresh_token??