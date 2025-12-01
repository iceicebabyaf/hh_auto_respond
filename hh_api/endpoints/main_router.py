from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware


import os, sys


SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from hh_api.endpoints.client import app as client_router
from hh_api.endpoints.resume import app as resume_router
from utils.logger import logger



@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("[SERIVCE]: starting lifespan")
    yield
    logger.info("[SERVICE]: shutting down lifespan")


app = FastAPI(
    title="HH Resume parsing",
    description="API service for auto respond && parsing vacancies from hh.ru",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(client_router, prefix="/auth", tags=["Authentication"])
app.include_router(resume_router, prefix="/vacancy", tags=["Resume actions"])

logger.info("[SERIVCE]: initialized")