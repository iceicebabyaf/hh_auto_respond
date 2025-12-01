from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from pathlib import Path
import os, sys
SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

BASE_DIR = Path(__file__).resolve().parent.parent

"""
POSTGRES_USER=postgres
POSTGRES_PASSWORD=1234
POSTGRES_DB=hh_vacancies
POSTGRES_HOST=localhost
# POSTGRES_HOST = db
POSTGRES_PORT=5432

"""

class Settings(BaseSettings):
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str
    POSTGRES_PORT: str
    CLIENT_ID: str
    CLIENT_SECRET: str
    REDIRECTED_URI: str
    RESUME_ID: str
    
    CLIENT_ID_GIGACHAT: str
    AUTH_KEY_GIGACHAT: str
    SCOPE_GIGACHAT: str
    GIGACHAT_MODEL: str
    GIGACHAT_PROMPT_MESSAGE: str
    GIGACHAT_TEMPERATURE: float
    GIGACHAT_TOP_P: float
    GIGACHAT_MAX_TOKENS: int

    
    LOG_DIR: Path = BASE_DIR / "logs"  
    LOG_FILE: Path = LOG_DIR / "hh.log"
    LOG_DIR_TEMP_DATA: Path = BASE_DIR / "storage/temp_data"
    LOG_FILE_TEMP_DATA: Path = LOG_DIR_TEMP_DATA / "tokens.json"
    LOG_FILE_RESUME_DATA: Path = LOG_DIR_TEMP_DATA / "resume.json"
    LOG_FILE_VACANCY_DATA: Path = LOG_DIR_TEMP_DATA / "vacancy.json"
    LOG_FILE_VACANCY_RESPOND_STATUS: Path = LOG_DIR_TEMP_DATA / "respond_status.json"
    LOG_FILE_DICT_DATA: Path = LOG_DIR_TEMP_DATA / "dictionary.json"
    LOG_FILE_GCHAT_DATA: Path = LOG_DIR_TEMP_DATA / "gigachat_tokens.json"
    LOG_FILE_GHCHAT_MODELS: Path = LOG_DIR_TEMP_DATA / "gigachat_models.json"



    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
    )
settings = Settings()