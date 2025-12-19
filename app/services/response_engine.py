import os
from groq import Groq
from typing import List
from app.config import Settings

class ResponseEngine:
    def __init__(self):
        self.client = Groq(api_key=Settings.GROQ_API_KEY)
        
    def load_prompt(self, prompt_type: str):
        """Load different prompt types"""
        prompt_files = {
            "astrology_response": "app/prompts/astrology_response.txt",
            "follow_up": "app/prompts/follow_up.txt"
        }
        
        with open(prompt_files[prompt_type], "r", encoding="utf-8") as f:
            return f.read()
    
    def generate_astrology_response(self, user_message: str, user_profile: List[str], recent_history: List[str]) -> str:
        """Generate astrology response based on user context"""
        prompt = self.load_prompt("astrology_response")
        profile_text = "\n".join([f"- {mem}" for mem in user_profile])
        history_text = "\n".join(recent_history[-5:])  # Last 5 messages
        
        formatted_prompt = prompt.format(
            user_profile=profile_text,
            recent_history=history_text,
            user_message=user_message
        )
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an expert astrologer providing personalized guidance."},
                    {"role": "user", "content": formatted_prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating astrology response: {e}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again."
    
    def generate_follow_up(self, user_message: str, user_profile: List[str]) -> str:
        """Generate follow-up question if needed"""
        prompt = self.load_prompt("follow_up")
        profile_text = "\n".join([f"- {mem}" for mem in user_profile])
        
        formatted_prompt = prompt.format(
            user_message=user_message,
            user_profile=profile_text
        )
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an astrology consultation assistant."},
                    {"role": "user", "content": formatted_prompt}
                ],
                max_tokens=100,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            if result.upper() == "NO_FOLLOWUP":
                return ""
            
            return result
            
        except Exception as e:
            print(f"Error generating follow-up: {e}")
            return ""
