from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Общее ---
    APP_NAME: str = "tea-store"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # --- База данных ---
    POSTGRES_SERVER: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "tea_user"
    POSTGRES_PASSWORD: str = "tea_password"
    POSTGRES_DB: str = "tea_store"
    DATABASE_URL: Optional[str] = None
    DATABASE_URL_SYNC: Optional[str] = None

    # --- Redis ---
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    REDIS_URL: Optional[str] = None

    # --- Безопасность ---
    SECRET_KEY: str = "change-me-secret-key"
    JWT_SECRET_KEY: str = "change-me-jwt-secret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- Первичный супер администратор ---
    SUPERADMIN_EMAIL: str = "admin@teastore.local"
    SUPERADMIN_PASSWORD: str = "change-me-admin-password"
    SUPERADMIN_USERNAME: str = "admin"
    SUPERADMIN_ROLE: str = "super_admin"

    # --- Telegram ---
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_BOT_USERNAME: str = "tea_store_bot"
    WEBHOOK_HOST: Optional[str] = None
    WEBHOOK_PATH: str = "/webhook/telegram"
    WEBHOOK_SECRET: str = "change-me-webhook-secret"
    USE_WEBHOOK: bool = False
    POLLING: bool = True
    BOT_WEBHOOK_URL: Optional[str] = None

    # --- Платежи ---
    PAYMENT_PROVIDER: str = "manual"
    NOWPAYMENTS_API_KEY: Optional[str] = None
    NOWPAYMENTS_IPN_SECRET_KEY: Optional[str] = None
    NOWPAYMENTS_CALLBACK_URL: Optional[str] = None
    CRYPTOMUS_MERCHANT_ID: Optional[str] = None
    CRYPTOMUS_API_KEY: Optional[str] = None
    CRYPTOMUS_PAY_METHOD: str = "ton"
    CRYPTOMUS_CALLBACK_URL: Optional[str] = None

    TON_WALLET_ADDRESS: Optional[str] = None
    USDT_TON_WALLET_ADDRESS: Optional[str] = None
    USDT_TRON_WALLET_ADDRESS: Optional[str] = None
    USDT_POLYGON_WALLET_ADDRESS: Optional[str] = None

    # --- Заказы / резерв ---
    DEFAULT_RESERVATION_MINUTES: int = 60
    MIN_ORDER_AMOUNT: float = 100.0
    DEFAULT_CURRENCY: str = "USDT"

    # --- Email ---
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: str = "noreply@teastore.local"

    # --- Логирование ---
    LOG_LEVEL: str = "INFO"

    # --- Frontend ---
    FRONTEND_URL: str = "http://localhost:5173"


settings = Settings()
