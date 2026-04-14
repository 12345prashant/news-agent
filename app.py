from fastapi import FastAPI
import asyncio
from agent import main

app = FastAPI()

@app.get("/")
def health():
    return {"status": "running"}

@app.get("/run")
async def run_agent():
    await main()
    return {"status": "news sent"}