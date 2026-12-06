from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    # ===========Database=========
    DATABASE_USER : str
    DATABASE_PASSWORD : str
    DATABASE_HOST : str
    DATABASE_PORT : int
    DATABASE_NAME : str

    # ============JWT Authentication=========
    SECRET_KEY : str
    ALGORITHM : str
    ACCESS_TOKEN_EXPIRE_MINUTES : int
    REFRESH_TOKEN_EXPIRE_MINUTES : int
    
    # ==========CORS===============
    BACKEND_CORS_ORIGINS : str

    # =========email===============
    EMAIL_ID:str
    EMAIL_PASSWORD:str
    EMAIL_FORM:str
    EMAIL_PORT:int
    EMAIL_HOST:str
    EMAIL_STARTTLS:str
    EMAIL_SSL_TLS:bool
    USE_CREDENTIALS:bool
    
    # finhub api 
    FINNHUB_API_KEY:str
    # ========env file================
    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore",
    )
    
settings = Settings()