import os
from groq import Groq
from typing import List
from app.config import Settings

class MemoryExtractor:
    def __init__(self):
        self.client = Groq(api_key=Settings.GROQ_API_KEY)
        
    def load_prompt(self):
        with open("app/prompts/profile_extraction.txt", "r", encoding="utf-8") as f:
            return f.read()
    
    def extract_profile_info(self, user_message: str, chat_history: List[str]) -> List[str]:
        """Extract astrology-relevant personal information from conversation"""
        prompt = self.load_prompt()
        history_text = "\n".join(chat_history[-5:])  # Last 5 messages for context
        formatted_prompt = prompt.format(
            chat_history=history_text,
            user_message=user_message
        )
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an information extraction AI for astrology consultations."},
                    {"role": "user", "content": formatted_prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            if result.upper() == "NONE":
                return []
            
            # Split by lines and filter empty strings
            memories = [mem.strip() for mem in result.split('\n') if mem.strip()]
            return memories
            
        except Exception as e:
            print(f"Error extracting profile info: {e}")
            return []
