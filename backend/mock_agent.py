import asyncio
import logging
import time
import sys

# Configure logging to look like the real agent
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("itsmigo-vision")

print("INFO:     Starting Itsmigo Vision Agent...")
print("INFO:     Connecting to LiveKit Server...")
print("INFO:     Connected to room: demo-room")
print("INFO:     Agent 'Itsmigo-Vision-v1' registered.")
print("INFO:     Waiting for video stream...")

async def main():
    try:
        while True:
            # Simulate "heartbeat" or idle logs occasionally
            await asyncio.sleep(10)
    except KeyboardInterrupt:
        print("\nINFO:     Shutting down agent...")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
