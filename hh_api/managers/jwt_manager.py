from pathlib import Path
import time
import aiohttp

from hh_api.managers.file_manager import StorageManager
from shemas.jwt_shema import TokenSchema
from utils.config import settings
from utils.logger import logger


FILENAME = settings.LOG_FILE_TEMP_DATA
DIRNAME = settings.LOG_DIR_TEMP_DATA


class TokenStorage:
    def __init__(self):
        self.saver = StorageManager(filename=FILENAME, dirname=DIRNAME)
    
    async def get_tokens(self) -> TokenSchema:
        try:
            tokens = await self.saver.open_file()
            logger.info(f"[JWT Storage]: Tokens load from storage: {tokens}, type: {type(tokens)}")
            return tokens
        except FileNotFoundError:
            logger.warning("[JWT Storage]: Tokens file not found")
            return {}
        except ValueError as e:
            logger.error(f"[JWT Storage]: Invalid tokens file: {e}")
            return {}
        
    async def save_tokens(self, data) -> None:
        await self.saver.save(data)


class TokenClient:
    def __init__(self, client_id, client_secret, redirect_uri):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.token_url = "https://api.hh.ru/token"
        self.headers = {"Content-Type": "application/x-www-form-urlencoded"}
    
    async def _request(self, payload):
        async with aiohttp.ClientSession() as session:
            async with session.post(self.token_url, data=payload, headers=self.headers) as response:
                data = await response.json()
                logger.debug(f'[JWT Client]: response status: {response.status}, data: {data}')
                return response.status, data
    
    async def exchange_code(self, code):
        payload = {
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "redirect_uri": self.redirected_uri,
        }
        return await self._request(payload)
    
    async def update_token(self, refresh_token):
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        return await self._request(payload)


class TokenValidate:
    def __init__(self):
        self.storage = TokenStorage()
        self.client = TokenClient(
            settings.CLIENT_ID,
            settings.CLIENT_SECRET,
            settings.REDIRECTED_URI
        )
        self.access_token = None
        self.refresh_token = None
        self.expires_in = 0
        self.issued_at = 0
    
    async def load_tokens(self):
        """
        загрузка токенов:
         - из хранилища (сейчас: storage/temp_data/tokens.json)
         - в TokenValidate
        """
        try:
            data = await self.storage.get_tokens()
            self.access_token = data.get('access_token')
            self.refresh_token = data.get('refresh_token')
            self.expires_in = data.get('expires_in')
            self.issued_at = data.get('issued_at')
        except ValueError as e:
            logger.error(f"[JWT Validate]: Value error: {e}")
    
    async def _save_and_update(self, data):
        data["issued_at"] = time.time()
        await self.storage.save_tokens(data)
        await self.load_tokens()
        logger.info("[JWT Validate]: Tokens updated and reloaded into memory")


    async def exchange_code(self, code):
        status, data = await self.client.exchange_code(code)
        logger.debug(f'[JWT Validate]: Status for exchange_code: {status}')
        if status != 200:
            raise RuntimeError(f"Exchange code failed: {data}")
        await self._save_and_update(data)

    async def update_access(self):
        if (not self.refresh_token):
            logger.error('[JWT Validate]: No refresh token')
            raise RuntimeError("No refresh token found")
        status, data = await self.client.update_token(self.refresh_token)
        if not (status in [200,201]):
            raise RuntimeError(f"Refresh failed: {data}")
        await self._save_and_update(data)

    async def ensure_valid_tokens(self):
        await self.load_tokens()
        if not self.access_token:
            logger.warning("[JWT Validate] No access_token, trying to refresh...")
            await self.update_access()
            return self.access_token

        time_left = (self.expires_in or 0) - (time.time() - (self.issued_at or 0))
        if time_left <= 0:
            logger.info("[JWT Validate] Token expired, refreshing...")
            await self.update_access()
        else:
            msg = f'{round(time_left / 3600, 2)} hours' if time_left > 3600 else f'{round(time_left / 60, 2)} min'
            logger.info(f"[JWT Validate] Token still valid for {msg}.")
        return self.access_token
