from fastapi import FastAPI, Request, APIRouter
import uvicorn
import os, sys


SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

# from hh_api.managers.jwt_manager import Tokens
from hh_api.managers.jwt_manager import TokenValidate
from utils.logger import logger


# app = FastAPI()
app = APIRouter()

@app.get('/callback')
async def get_code(request: Request):
    logger.debug(f'[API]: receiving code ... ')
    code = request.query_params.get("code")
    if not code:
        logger.error(f"[CLIENT API]: No code reciever")
        return {"status": "error", "message": "no code recieved"}
    logger.info(f'[API]: code succesfully recieved')
    tokens = TokenValidate()
    try:
        await tokens.exchange_code(code)
        return {'status': 'success', 'tokens': tokens.access_token}
    except Exception as e:
        logger.error(f"[CLIENT API]: Failed to exchange code: {e}")
        return {"status": "error", "details": str(e)}

    

@app.get("/update")
async def update_tokens():
    tokens = TokenValidate()
    try:
        result = await tokens.ensure_valid_tokens()
        logger.info("[API]: access_token have got")
        return {
            "your access token: ": result,
        }
    except Exception as e:
        logger.error(f"[CLIENT API]: Failed to update token: {e}")
        return {"status": "error", "details": str(e)}



