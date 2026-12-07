import os
from dataclasses import dataclass

from dotenv import find_dotenv, load_dotenv

try:
    import boto3
except ImportError:  # pragma: no cover - boto3 is optional in local development
    boto3 = None


def _load_env_file() -> None:
    """Load .env, then let DB_TARGET (e.g. LOCAL, DEV) pick DATABASE_URL_<TARGET> as DATABASE_URL."""
    load_dotenv(find_dotenv())
    target = os.getenv("DB_TARGET")
    if target:
        url = os.getenv(f"DATABASE_URL_{target.upper()}")
        if url is None:
            raise RuntimeError(f"DB_TARGET={target} but DATABASE_URL_{target.upper()} is not set")
        os.environ["DATABASE_URL"] = url


_load_env_file()


class MissingRequiredSettingError(RuntimeError):
    """Raised when a required setting cannot be resolved in a deployed environment."""


@dataclass(frozen=True)
class Settings:
    app_env: str = "local"
    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/forethemoney_dev"
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_days: int = 7
    app_origin: str = "http://localhost:8000"


def _get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default

    try:
        return int(value)
    except ValueError:
        return default


def _fetch_ssm_parameter(name: str) -> str:
    if boto3 is None:
        raise RuntimeError("boto3 is required to read AWS SSM parameters")

    region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION") or "us-east-2"
    client = boto3.client("ssm", region_name=region)
    response = client.get_parameter(Name=name, WithDecryption=True)
    return response["Parameter"]["Value"]


def _resolve_runtime_value(name: str, default: str, env_name: str, required: bool = False) -> str:
    """Resolve a setting from env, then Parameter Store in stage/prod; required settings raise instead of defaulting."""
    value = os.getenv(env_name)
    if value is not None:
        return value

    app_env = os.getenv("APP_ENV", "local")
    if app_env in {"stage", "prod"}:
        parameter_path = f"/forethemoney/{app_env}/{name}"
        try:
            return _fetch_ssm_parameter(parameter_path)
        except Exception as exc:
            if required:
                raise MissingRequiredSettingError(
                    f"Could not resolve required setting {name} from {parameter_path}: {exc}"
                ) from exc
            return default

    return default


def get_settings() -> Settings:
    app_env = os.getenv("APP_ENV", "local")
    return Settings(
        app_env=app_env,
        database_url=_resolve_runtime_value("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/forethemoney_dev", "DATABASE_URL", required=True),
        secret_key=_resolve_runtime_value("SECRET_KEY", "change-me-in-production", "SECRET_KEY", required=True),
        algorithm=_resolve_runtime_value("ALGORITHM", "HS256", "ALGORITHM"),
        access_token_expire_days=_get_int_env(
            "ACCESS_TOKEN_EXPIRE_DAYS",
            int(_resolve_runtime_value("ACCESS_TOKEN_EXPIRE_DAYS", "7", "ACCESS_TOKEN_EXPIRE_DAYS")),
        ),
        app_origin=_resolve_runtime_value(
            "APP_ORIGIN",
            "http://localhost:8000",
            "APP_ORIGIN",
            required=True,
        ),
    )


settings = get_settings()
