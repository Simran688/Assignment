import os
from groq import Groq
from typing import List
from app.config import Settings

class Deduplicator:
    def __init__(self):
        self.client = Groq(api_key=Settings.GROQ_API_KEY)
        
    def load_prompt(self):
        with open("app/prompts/deduplication.txt", "r", encoding="utf-8") as f:
            return f.read()
    
    def deduplicate_memories(self, new_memories: List[str], existing_memories: List[str], user_id: str) -> List[str]:
        """Filter out duplicate or semantically similar memories"""
        if not new_memories:
            return []
            
        if not existing_memories:
            return new_memories
        
        prompt = self.load_prompt()
        existing_text = "\n".join([f"- {mem}" for mem in existing_memories])
        new_text = "\n".join([f"- {mem}" for mem in new_memories])
        
        formatted_prompt = prompt.format(
            user_id=user_id,
            existing_memories=existing_text,
            new_memories=new_text
        )
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a deduplication AI. Analyze memories carefully."},
                    {"role": "user", "content": formatted_prompt}
                ],
                max_tokens=300,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse the response to identify new memories
            filtered_memories = []
            lines = result.split('\n')
            
            for i, memory in enumerate(new_memories):
                if i < len(lines):
                    line = lines[i].strip().upper()
                    if "NEW" in line or line.startswith("NEW"):
                        filtered_memories.append(memory)
            
            return filtered_memories
            
        except Exception as e:
            print(f"Error in deduplication: {e}")
            return new_memories  # Return all memories on error
