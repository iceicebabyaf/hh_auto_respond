from fastapi import APIRouter
import os, sys

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from hh_api.managers.resume_manager import Resume
from hh_api.managers.vacancy_manager import VacancyManager, RespondForVacancy
from hh_api.managers.dictionary_manager import DictionaryManager
from utils.logger import logger


app = APIRouter()


@app.get("/mine_resume", description="parse all resumes", status_code=200)
async def get_my_resumes():
    resume = Resume()
    return await resume.get_resume()

@app.get("/get")
async def get_all_vacancies():
    vacancy = VacancyManager()
    return await vacancy.get_avaliable_vacancies()

@app.get("/respond")
async def respond_for_all_vacancies(limiter: int):
    vacancy = RespondForVacancy()
    return await vacancy.respond_for_all(limiter)

@app.get("/dictionaries")
async def get_dictionary():
    dict = DictionaryManager()
    status, payload = await dict.get_dict()
    return status, payload


    
