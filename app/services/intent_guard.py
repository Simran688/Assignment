import os
import re
from groq import Groq
from app.config import Settings

GREETING_PATTERN = re.compile(
    r"^(hi|hello|hey|hiya|hola|greetings|sup|good morning|good afternoon|good evening)([\s!,.]*)$",
    re.IGNORECASE
)

ASTROLOGY_KEYWORDS = {
    "zodiac",
    "horoscope",
    "astro",
    "sign",
    "chart",
    "birth",
    "natal",
    "transit",
    "planet",
    "house",
    "compatibility",
    "astrology",
    "rising",
    "sun",
    "moon",
    "born",
    "birthday",
    "birthdate",
    "date",
}

class IntentGuard:
    def __init__(self):
        self.client = Groq(api_key=Settings.GROQ_API_KEY)
        
    def load_prompt(self):
        with open("app/prompts/intent_check.txt", "r", encoding="utf-8") as f:
            return f.read()
    
    def _is_simple_greeting(self, user_message: str) -> bool:
        """Catch short greetings to avoid unnecessary intent calls."""
        cleaned = user_message.strip()
        return bool(GREETING_PATTERN.match(cleaned))

    def _has_astrology_keyword(self, user_message: str) -> bool:
        lower = re.sub(r"[^\w\s]", " ", user_message.lower())
        tokens = set(lower.split())
        return not ASTROLOGY_KEYWORDS.isdisjoint(tokens)

    def check_intent(self, user_message: str) -> bool:
        """Returns True if message is astrology-related, False otherwise"""
        if self._is_simple_greeting(user_message):
            return False
        if not self._has_astrology_keyword(user_message):
            return False

        prompt = self.load_prompt()
        formatted_prompt = prompt.format(user_message=user_message)
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an intent classification AI. Respond only with 'ASTROLOGY' or 'NON_ASTROLOGY'."},
                    {"role": "user", "content": formatted_prompt}
                ],
                max_tokens=10,
                temperature=0
            )
            
            result = response.choices[0].message.content.strip().upper()
            return result == "ASTROLOGY"
            
        except Exception as e:
            print(f"Error checking intent: {e}")
            return False  # Default to non-astrology on error
