from pydantic_settings import BaseSettings
from pydantic import ConfigDict, validator, field_validator


class Settings(BaseSettings):
    DB_URL: str = 'postgresql+asyncpg://{PG_USER}:{PG_PASSWORD}@{PG_DOMAIN}:{PG_PORT}/{PG_DB}'
    SECRET_KEY_JWT: str = 'liubyhasiludhyasiudl123'
    ALGORITHM: str = 'HS256'
    MAIL_USERNAME: str = 'example@email.com'
    MAIL_PASSWORD: str = 'Abc123'
    MAIL_FROM: str = 'name'
    MAIL_PORT: int = 2233
    MAIL_SERVER: str = 'server@gmail.com'
    REDIS_DOMAIN: str = 'localhost'
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str
    CLOUDINARY_NAME: str = 'name'
    CLOUDINARY_API_KEY: int = 123567
    CLOUDINARY_API_SECRET: str = 'secret'

# Validator example
    # @field_validator('ALGORITHM')
    # @classmethod
    # def validate_algorithm(cls, v):
    #     if v not in ['HS256','HS512']:
    #         raise ValueError('Algorithm must be HS256 or HS512')
    #     return v

    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8", extra='ignore')  # noqa


config = Settings()
