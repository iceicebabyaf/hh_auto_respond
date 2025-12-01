import aiohttp
import json
from typing import List


from utils.config import settings
from utils.logger import logger
from hh_api.managers.jwt_manager import TokenValidate
from hh_api.managers.file_manager import StorageManager
from hh_api.managers.db_manager import RespondedVacancyRepository
from storage.models import RespondedVacancy


class VacancyManager:
    """
    Получение вакансий, подходящих под резюме.
    """
    def __init__(self):
        self.tokens = TokenValidate()
        self.resume_id = settings.RESUME_ID
        self.url = f'https://api.hh.ru/resumes/{self.resume_id}/similar_vacancies'
        self.saver = StorageManager(
            filename=settings.LOG_FILE_VACANCY_DATA,
            dirname=settings.LOG_DIR_TEMP_DATA
        )
        self.avaliable_vacancies = []

    async def get_avaliable_vacancies(self, query=None) -> List[str]:
        access_token = await self.tokens.ensure_valid_tokens()
        logger.info("[Vacancy] Fetching available vacancies...")
        logger.info('[Vacancy]: access_token received')


        headers = {
            "Authorization": f"Bearer {access_token}",
            "User-Agent": "HH-AutoParser/1.0",
            "Accept": "application/json",
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(self.url, headers=headers, params=query) as response:
                logger.debug(f'[Vacancy]: response status: {response.status}')
                text = await response.text()

                try:
                    result = await response.json()
                    self.avaliable_vacancies = [item["id"] for item in result.get("items", [])]
                    logger.info(f"[VACANCIES ID]: {self.avaliable_vacancies}")
                    count = len(self.avaliable_vacancies)
                    logger.info(f"[Vacancy] Received {count} suitable vacancies.")
                    logger.debug(f"[Vacancy] IDs: {self.avaliable_vacancies}")
                    await self.saver.save(result)
                except Exception as e:
                    logger.error(f"Failed to parse JSON from vacancies: {e}")
                    logger.debug(f"[Vacancy RAW TEXT]: {text}")
                    result = {"raw": text}

                return self.avaliable_vacancies.copy()

class VacancyInfo:
    def __init__(self):
        self.saver = StorageManager(
            filename=settings.LOG_FILE_VACANCY_DATA,
            dirname=settings.LOG_DIR_TEMP_DATA
        )
    
    async def get_main_info(self, name) -> dict:
        payload = await self.saver.open_file()
        data = {
            'url': payload.get('alternate_url'),
            'area': payload['area']['name'],
            'description': payload.get('description'),
            'is_archived': payload.get('archived'),
            'contacts': payload.get('contacts'),
            'experience': payload['experience']['name'],
            'employer': payload['employer']['name'],
            'vacancy_name': payload.get('name'),
        }
        if name is None:
            return data
        try:
            response = data[str(name)]
        except:
            logger.error(f'[Vacancy Info]: no point {name} for vacancy: {data["vacancy_name"]}')
            response = 0
            raise
        return response

    





class RespondForVacancy:
    def __init__(self):
        self.saver = StorageManager(
            filename=settings.LOG_FILE_VACANCY_RESPOND_STATUS,
            dirname=settings.LOG_DIR_TEMP_DATA
        )
        self.db_saver = RespondedVacancyRepository()
        self.tokens = TokenValidate()
        self.vacancies = VacancyManager()
        self.vacancy_info = VacancyInfo()
        self.url = "https://api.hh.ru/negotiations"
        self.resume_id = settings.RESUME_ID

    async def respond_single(self, session, access_token, vacancy_id):
        params = {"host": "hh.ru", "locale": "RU"}
        headers = {
            "Authorization": f"Bearer {access_token}",
            "User-Agent": "HH-AutoParser/1.0 (halfhpp@gmail.com)",
            "Accept": "application/json",
        }
        vacancy_name = await self.vacancy_info.get_main_info(name='vacancy_name')
        form = aiohttp.FormData()
        form.add_field("message", "Здравствуйте! Меня заинтересовала Ваша вакансия. Хотел бы обсудить детали.")
        form.add_field("resume_id", self.resume_id)
        form.add_field("vacancy_id", vacancy_id)

        async with session.post(self.url, params=params, data=form, headers=headers) as response:
            text = await response.text()
            logger.debug(f'[RESPOND]: status {response.status} for vacancy_id={vacancy_id}')
            return response.status, text

    async def respond_for_all(self, respond_limiter):

        """
        отклик на подходящие вакансии
        не откликаетя повторно на те же самые вакансии
        """
        vacancy_ids = await self.vacancies.get_avaliable_vacancies()
        responded_vacancy_ids = await self._get_responded_vacancies()
        responded_vacancy_ids = set(responded_vacancy_ids)
        filtred_vacancy_ids = [vacancy for vacancy in vacancy_ids if vacancy not in responded_vacancy_ids]
        limited_vacancy_ids = filtred_vacancy_ids[:respond_limiter]

        access_token = await self.tokens.ensure_valid_tokens()
        results = []
        db_payload = []
        async with aiohttp.ClientSession() as session:
            logger.info(f"[Respond] Starting responding to {len(limited_vacancy_ids)} vacancies...")
            for vacancy_id in limited_vacancy_ids:
                status, data = await self.respond_single(session, access_token, vacancy_id)
            
                # ========= DB saving ============
                entity = RespondedVacancy(
                    vacancy_id=vacancy_id,
                    status=status,
                    data=data
                )
                db_payload.append(entity)
                # ============================
                
                results.append({"vacancy_id": vacancy_id, "status": status, "data": data})
                

                logger.info(f"[Respond] Vacancy {vacancy_id} → status {status}")
                logger.debug(f"[Respond JSON] {data}")
            logger.info("[Respond] All responses processed.")
            
            await self.db_saver.bulk_save(db_payload)

            return results
    
    async def _get_responded_vacancies(self) -> List[str]:
        try:
            _, _, _, _, payload_common = await self.db_saver.get_responded_vacancy_details()
            logger.info(f'[RESPOND]: count of responded vacancies: {len(payload_common)}')
            return payload_common
        except Exception as e:
            logger.error(f'[RESPOND]: error while reading vacancies: {e}')
            return []
    
    # async def main_vacancy_info(self, vacancy_id):
        
    #     url = f'https://api.hh.ru/vacancies/{vacancy_id}'
    #     access_token = await self.tokens.ensure_valid_tokens()        
    #     headers = {
    #         "User-Agent": "HH-AutoParser/1.0 (halfhpp@gmail.com)",
    #         "Authorization": f"Bearer {access_token}",
    #         "Accept": "application/json",
    #     }

    #     async with aiohttp.ClientSession() as session:
    #         async with session.get(url=url, headers=headers) as response:
    #             logger.debug(f'[vacancy info]: response status: {response.status}')
    #             try:
    #                 payload = await response.json()
    #                 data = {
    #                     'url': payload.get('alternate_url'),
    #                     'area': payload['area']['name'],
    #                     'description': payload.get('description'),
    #                     'is_archived': payload.get('archived'),
    #                     'contacts': payload.get('contacts'),
    #                     'experience': payload['experience']['name'],
    #                     'employer': payload['employer']['name'],
    #                     'vacancy_name': payload.get('name'),
    #                 }
    #                 logger.info(f'[vacancy info]: data succesfully recieved for vacancy: {data["vacancy_name"]}')
    #                 return data

    #             except Exception as e:
    #                 data = await response.text()
                



    
