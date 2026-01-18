import asyncio
import logging
import os
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import google, silero
from services.vision import vision_service
from monitoring import setup_monitoring
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("itsmigo-vision")

# Initialize Observability (Arize Phoenix)
setup_monitoring()

async def entrypoint(ctx: JobContext):
    # Initialize the Voice Assistant with Gemini
    initial_ctx = llm.ChatContext().append(
        role="system",
        text=(
            "You are Itsmigo Vision, a helpful AI assistant for a blind user. "
            "You receive visual context from the camera. "
            "Keep your responses concise and safety-oriented. "
            "If you see a safety hazard, warn immediately. "
            "Otherwise, be social and helpful."
        ),
    )

    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # Use Google Gemini for the Brain (LLM)
    # Note: We can also use Google for STT/TTS if desired, 
    # but simplest migration is ensuring the 'Brain' is Gemini.
    assistant = VoiceAssistant(
        vad=silero.VAD.load(),
        stt=google.STT(), # Using Google Speech-to-Text
        llm=google.LLM(model="gemini-pro"), # Using Gemini Pro
        tts=google.TTS(), # Using Google Text-to-Speech
        chat_ctx=initial_ctx,
    )

    assistant.start(ctx.room)

    # Simulation: Periodically check vision (in a real app, Client sends DataPackets)
    @ctx.room.on("data_received")
    def on_data_received(data, participant, kind):
        # Handle incoming camera frames or triggers
        logger.info(f"Received data: {data}")
        # Process frame...
        pass

    await asyncio.sleep(1)
    await assistant.say("I am ready. I can see now.", allow_interruptions=True)

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
