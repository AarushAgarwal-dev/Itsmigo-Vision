import asyncio
import os
import requests
from typing import List, Dict

class MemoryService:
    def __init__(self):
        self.token_company_key = os.getenv("TOKEN_COMPANY_API_KEY")
        self.conversation_buffer: List[Dict] = []
        self.max_buffer_size = 50

    async def compress_context(self, conversation_history: str) -> str:
        """
        Uses The Token Company API to compress conversation context.
        Falls back to simple truncation if API unavailable.
        """
        if self.token_company_key and self.token_company_key != "ttc_sk_NWpo_PvGa1QJbtwpAySZ1XHenWcekQ5BXarbN2x48pc":
            try:
                return await self._call_token_company(conversation_history)
            except Exception as e:
                print(f"Token Company API failed: {e}, using fallback compression")
        
        # Fallback: Simple compression by keeping key sentences
        return self._simple_compress(conversation_history)

    async def _call_token_company(self, text: str) -> str:
        """Call Token Company API for context compression"""
        url = "https://api.tokencompany.ai/v1/compress"
        headers = {
            "Authorization": f"Bearer {self.token_company_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "text": text,
            "target_ratio": 0.4,  # Compress to 40% of original
            "preserve_entities": True
        }
        
        response = await asyncio.to_thread(
            requests.post,
            url,
            json=payload,
            headers=headers,
            timeout=3
        )
        response.raise_for_status()
        result = response.json()
        return result.get("compressed_text", text)

    def _simple_compress(self, text: str) -> str:
        """Fallback compression: keep first and last parts"""
        sentences = text.split('. ')
        if len(sentences) <= 3:
            return text
        
        # Keep first 2 and last 1 sentences
        compressed = '. '.join(sentences[:2] + sentences[-1:])
        return compressed + '.'

    async def add_to_memory(self, speaker: str, message: str):
        """Add a conversation turn to memory buffer"""
        self.conversation_buffer.append({
            "speaker": speaker,
            "message": message,
            "timestamp": asyncio.get_event_loop().time()
        })
        
        # Keep buffer size manageable
        if len(self.conversation_buffer) > self.max_buffer_size:
            self.conversation_buffer = self.conversation_buffer[-self.max_buffer_size:]

    async def get_context_summary(self) -> str:
        """Get compressed summary of recent conversation"""
        if not self.conversation_buffer:
            return "No previous conversation."
        
        # Format recent messages
        recent = self.conversation_buffer[-10:]  # Last 10 messages
        formatted = "\n".join([
            f"{msg['speaker']}: {msg['message']}"
            for msg in recent
        ])
        
        # Compress if too long
        if len(formatted) > 500:
            formatted = await self.compress_context(formatted)
        
        return formatted

    async def retrieve_person_history(self, person_name: str) -> str:
        """
        Retrieves conversation history with a specific person.
        In production, this would query a database.
        """
        # Filter messages involving this person
        person_messages = [
            msg for msg in self.conversation_buffer
            if person_name.lower() in msg['message'].lower() or 
               msg['speaker'].lower() == person_name.lower()
        ]
        
        if not person_messages:
            return f"No previous interactions with {person_name}."
        
        # Format and compress
        history = "\n".join([
            f"{msg['speaker']}: {msg['message']}"
            for msg in person_messages[-5:]  # Last 5 interactions
        ])
        
        return await self.compress_context(history)

memory_service = MemoryService()
