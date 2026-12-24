import json
from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENVIRONMENT: str = "local"
    PORT: int = 8000

    ORG_SERVICE_URL: str = "http://beta_organization:8001"
    BILLING_SERVICE_URL: str = "http://beta_billing:8002"
    INVENTORY_SERVICE_URL: str = "http://beta_inventory:8003"
    REPORTS_SERVICE_URL: str = "http://beta_reports:8004"

    CORS_ORIGINS: List[str] = [
        "http://localhost:4200",
        "http://127.0.0.1:4200",
        "http://localhost:3000",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("["):
                return json.loads(v)
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
