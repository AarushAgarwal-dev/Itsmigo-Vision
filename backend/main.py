import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from livekit.agents import WorkerOptions, CliArgs
from livekit.agents.llm import LLM
from livekit.agents.voice_assistant import VoiceAssistant

load_dotenv()

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Itsmigo Vision Backend Running"}

@app.post("/vision/analyze")
async def analyze_frame(request: Request):
    # Placeholder for Overshoot/Face Rec logic
    data = await request.json()
    return {"result": "Face detected", "person": "Unknown"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
