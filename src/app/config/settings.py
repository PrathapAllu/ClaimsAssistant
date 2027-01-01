from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    model_name: str = "qwen3-0.6b"
    golden_path: str = "eval/golden.yaml"
    max_steps: int = 5
    timeout_s: float = 30.0
    max_retries: int = 3
    base_delay_s: float = 1.0
    max_pdf_mb: int = 10
    model_config = {"env_prefix": "CLAIMS_"}