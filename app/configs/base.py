# app/configs/base.py

from pydantic_settings import BaseSettings
from tortoise import fields


class Config(BaseSettings):
    SECRET_KEY: str = "default_secret_key"

    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "1234"
    MYSQL_DB: str = "fastapi_assignment"
    MYSQL_CONNECT_TIMEOUT: int = 5
    CONNECTION_POOL_MAXSIZE: int = 10
class BaseModel:
    id = fields.BigIntField(primary_key=True, autoincrement=True)
    created_at = fields.DatetimeField(auto_now_add=True)