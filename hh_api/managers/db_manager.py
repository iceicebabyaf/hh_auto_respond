from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import Depends
from typing import List, Dict, Tuple

from storage.db import get_db

from utils.logger import logger
from storage.models import RespondedVacancy


class SessionManager:
    """
    Class for creating context manager to work with database asycn session
    """
    def __init__(self):
        self.db_session = None

    async def get_session(self) -> AsyncSession:
        logger.info(f'[SESSION_MANAGER]: database session initialized')
        if self.db_session is None:
            from storage.db import AsyncSessionLocal
            self.db_session = AsyncSessionLocal()
        return self.db_session
    
    async def close(self):
        if self.db_session:
            await self.db_session.close()
            self.db_session = None
            logger.info('[SESSION_MANAGER]: db session closed')
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
        


class BaseDbRepository:
    def __init__(self):
        pass

    async def save(self, entity):
        """
        saving any entities to db
        """
        async with SessionManager() as session_manager:
            try:
                db = await session_manager.get_session()
                db.add(entity)
                await db.commit()
                await db.refresh(entity)
                logger.info(f'[BASE_REPO]: entity saved')

            except Exception as e:
                logger.error(f'[BASE_REPO]: Exception while saving data to db: {e}')
                db = await session_manager.get_session()
                await db.rollback()
                raise

    async def get(self, table_class):
        """
        getting any entitty from any table || column
        """
        async with SessionManager() as session_manager:
            try:
                db = await session_manager.get_session()
                result = await db.execute(select(table_class))
                logger.info(f'[BASE_REPO]: Data succesfully recieved from {table_class}')
                return result.scalars().all()
            except Exception as e:
                logger.error(f'[BASE_DB]: Exception while reading {table_class}: {e}')
                return []

class RespondedVacancyRepository:
    def __init__(self):
        self.base_repo = BaseDbRepository()
    
    async def save_respond(self, vacancy_id: str, status: int, data: str) -> None:
        """
        saving a definite unit to RespondedVacancy ('responded' table)
        """
        entity = RespondedVacancy(
            vacancy_id=vacancy_id,
            status=status,
            data=data
        )
        await self.base_repo.save(entity=entity)

    async def bulk_save(self, entities):
        """
        saving n-entities bu one session
        """
        async with SessionManager() as session_manager:
            try:
                db = await session_manager.get_session()
                db.add_all(entities)
                await db.commit()
                for entity in entities:
                    await db.refresh(entity)
                logger.info(f'[BASE_REPO]: {len(entities)} entities saved successfully')
            except Exception as e:
                logger.error(f'[BASE_REPO]: Exception while bulk saving data to db: {e}')
                db = await session_manager.get_session()
                await db.rollback()
                raise
    
    async def is_responded(self, vacancy_id: str) -> bool:
        async with SessionManager() as session_manager:
            try:
                db = await session_manager.get_session()
                result = await db.execute(select(RespondedVacancy).where(RespondedVacancy.vacancy_id == vacancy_id))
                return result.scalars().first() is not None
            except Exception as e:
                logger.error(f"[RESP_REPO]: Error checking vacancy {vacancy_id}: {e}")
                return False
        
    async def get_responded_vacancy_details(self) -> Tuple[List[str], Dict[str, str], Dict[str, str], Dict[str, dict], List[str]]:
        """
        input: 
            - None
        returns:    
            - payload_201 ----- [vacancy_id] ------------------------------------ status 201: (data == Null)
            - payload_301 ----- {vacancy_id: data} ------------------------------ status 301: (data == external url to employe web-site)
            - payload_403 ----- {vacancy_id: data} ------------------------------ status 401: (data == error details)
            - payload_other --- {vacancy_id: {status: status, data: data}} ------ other statuses (mb. 400): (data == input params errors detatils)
            - payload_common -- [vacancy_id] ------------------------------------ id for all response statuses
        """
        responses = await self.base_repo.get(RespondedVacancy)
        payload_201 = []
        payload_301 = {}
        payload_403 = {}
        payload_other = {}
        payload_common = []
        for response in responses:
            if response.status == 201:
                payload_201.append(response.vacancy_id)
            elif response.status == 301:
                payload_301[response.vacancy_id] = response.data
            elif response.status == 403:
                payload_403[response.vacancy_id] = response.data
            else:
                payload_other[response.vacancy_id] = {
                    "status": response.status,
                    "data": response.data,
                }
            payload_common.append(response.vacancy_id)

        return payload_201, payload_301, payload_403, payload_other, payload_common
