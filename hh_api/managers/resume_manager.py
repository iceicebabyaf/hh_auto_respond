import aiohttp
from pathlib import Path

from utils.config import settings
from hh_api.managers.jwt_manager import TokenValidate
from hh_api.managers.file_manager import StorageManager
from utils.logger import logger

class Resume:
    def __init__(self):
        self.tokens = TokenValidate()
        self.saver = StorageManager(filename=settings.LOG_FILE_RESUME_DATA, dirname=settings.LOG_DIR_TEMP_DATA)
        self.url = 'https://api.hh.ru/resumes/mine'

    async def get_resume(self):
        access_token = await self.tokens.ensure_valid_tokens()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "User-Agent": "HH-AutoParser/1.0",
            "Accept": "application/json",
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(url=self.url, headers=headers) as response:
                text = await response.text()
                try:
                    result = await response.json()
                except Exception:
                    result = {"raw": text}

                if response.status != 200:
                    logger.error(f"[Resume]: HH API error: {response.status}")
                    return {
                        'status': 'error',
                        'code': response.status,
                        'details': result,
                    }

                await self.saver.save(result)
                return {"status": "success", "found": result.get('found')}
