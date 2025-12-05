import os

class Settings:
    PROJECT_NAME: str = "QuantDev"
    PROJECT_VERSION: str = "0.1.0"
    
    # Data
    DATA_DIR: str = os.path.join(os.getcwd(), "data")
    
    # Database (Defaults for local dev)
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "localhost")
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "quantdev")

settings = Settings()
