from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    model_name: str = "qwen3-0.6b"
    golden_path: str = "eval/golden.json"
    max_steps: int = 5

    model_config = {"env_prefix": "CLAIMS_"}