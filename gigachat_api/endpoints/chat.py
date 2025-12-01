from fastapi import APIRouter

from gigachat_api.dependencies_prompt import GigaChatPromptManagerDep

app = APIRouter()
@app.post("/ask-gigachat")
async def ask(text: str, pm: GigaChatPromptManagerDep):
    result = await pm.send_text(text=text)
    return {"answer": result}