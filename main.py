from utils.config import settings
from storage.db import init_database
from fastapi import FastAPI

init_database()

print(settings.LOG_DIR)

"""
https://hh.ru/oauth/authorize?response_type=code&client_id=R734OUG2T0D236IJNLDCAN0SSM5M48P48QQUC49SEA9QPN1G0IO76EPT099B046T&redirect_uri=http://localhost:8000/auth/callback
"""