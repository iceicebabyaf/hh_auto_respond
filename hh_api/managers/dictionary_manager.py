import aiohttp 

from hh_api.managers.file_manager import StorageManager
from hh_api.managers.jwt_manager import TokenValidate
from utils.logger import logger
from utils.config import settings

class DictionaryManager:
    def __init__(self):
        self.tokens = TokenValidate()
        self.saver = StorageManager(filename=settings.LOG_FILE_DICT_DATA, dirname=settings.LOG_DIR_TEMP_DATA)
        self.url = "https://api.hh.ru/dictionaries"
    
    async def get_dict(self):
        access_token = await self.tokens.ensure_valid_tokens()
        headers = {
                "Authorization": f"Bearer {access_token}",
                "User-Agent": "HH-AutoParser/1.0",
                "Accept": "application/json",
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url=self.url, headers=headers) as resposne:
                try:
                    payload = await resposne.json()
                    logger.info(f'[DICT]: dict loads in json with status')
                except Exception as e:
                    payload = await resposne.text()
                    logger.error(f'[DICT]: dict loads in text')
                finally:
                    logger.debug(f'[DICT]: status: {resposne.status}')
                    await self.saver.save(payload)
                    return resposne.status, payload

                    
