import os
from typing import List

def ensure_directory_exists(file_path: str):
    """Ensure directory exists for the given file path"""
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

def format_chat_history(messages: List[dict]) -> str:
    """Format chat history for prompt context"""
    formatted = []
    for msg in messages:
        role = msg.get('role', 'unknown')
        content = msg.get('message', msg.get('content', ''))
        formatted.append(f"{role}: {content}")
    return "\n".join(formatted)

def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def sanitize_user_id(user_id: str) -> str:
    """Sanitize user ID for safe database usage"""
    return "".join(c for c in user_id if c.isalnum() or c in ('_', '-')).strip()
