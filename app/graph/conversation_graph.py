from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from dataclasses import dataclass
from app.services.intent_guard import IntentGuard
from app.services.memory_extractor import MemoryExtractor
from app.services.deduplicator import Deduplicator
from app.services.response_engine import ResponseEngine
from app.database import Database
from app.models.chat_history import ChatHistory
from app.models.user_profile import UserProfileMemory
from datetime import datetime

@dataclass
class ConversationState:
    user_id: str
    user_message: str
    is_astrology: bool = False
    response: str = ""
    follow_up: str = ""
    extracted_memories: List[str] = None
    filtered_memories: List[str] = None
    existing_memories: List[str] = None
    chat_history: List[str] = None
    
    def __post_init__(self):
        if self.extracted_memories is None:
            self.extracted_memories = []
        if self.filtered_memories is None:
            self.filtered_memories = []
        if self.existing_memories is None:
            self.existing_memories = []
        if self.chat_history is None:
            self.chat_history = []

class ConversationGraph:
    def __init__(self, database: Database):
        self.db = database
        self.intent_guard = IntentGuard()
        self.memory_extractor = MemoryExtractor()
        self.deduplicator = Deduplicator()
        self.response_engine = ResponseEngine()
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("intent_check", self.intent_check_node)
        workflow.add_node("store_chat_history", self.store_chat_history_node)
        workflow.add_node("profile_extraction", self.profile_extraction_node)
        workflow.add_node("deduplication", self.deduplication_node)
        workflow.add_node("memory_store", self.memory_store_node)
        workflow.add_node("astrology_response", self.astrology_response_node)
        workflow.add_node("follow_up", self.follow_up_node)
        
        # Set entry point
        workflow.set_entry_point("store_chat_history")
        
        # Add edges
        workflow.add_edge("store_chat_history", "intent_check")
        
        # Conditional routing from intent_check
        workflow.add_conditional_edges(
            "intent_check",
            self.route_after_intent,
            {
                "astrology": "profile_extraction",
                "non_astrology": END
            }
        )
        
        workflow.add_edge("profile_extraction", "deduplication")
        workflow.add_edge("deduplication", "memory_store")
        workflow.add_edge("memory_store", "astrology_response")
        workflow.add_edge("astrology_response", "follow_up")
        workflow.add_edge("follow_up", END)
        
        return workflow.compile()
    
    def intent_check_node(self, state: ConversationState) -> ConversationState:
        """Check if user message is astrology-related"""
        is_astrology = self.intent_guard.check_intent(state.user_message)
        state.is_astrology = is_astrology
        
        if not is_astrology:
            state.response = "I'm sorry, but I can only help with astrology-related questions. Please ask me about zodiac signs, horoscopes, birth charts, or any other astrology topics."
        
        return state
    
    def store_chat_history_node(self, state: ConversationState) -> ConversationState:
        """Store user message in chat history"""
        session = self.db.get_session()
        try:
            # Store user message
            user_chat = ChatHistory(
                user_id=state.user_id,
                role="user",
                message=state.user_message,
                timestamp=datetime.utcnow()
            )
            session.add(user_chat)
            
            # Get recent chat history for context
            recent_chats = session.query(ChatHistory).filter(
                ChatHistory.user_id == state.user_id
            ).order_by(ChatHistory.timestamp.desc()).limit(10).all()
            
            state.chat_history = [f"{chat.role}: {chat.message}" for chat in reversed(recent_chats)]
            
            session.commit()
        except Exception as e:
            print(f"Error storing chat history: {e}")
            session.rollback()
        finally:
            session.close()
        
        return state
    
    def profile_extraction_node(self, state: ConversationState) -> ConversationState:
        """Extract astrology-relevant profile information"""
        extracted = self.memory_extractor.extract_profile_info(
            state.user_message, 
            state.chat_history
        )
        state.extracted_memories = extracted
        return state
    
    def deduplication_node(self, state: ConversationState) -> ConversationState:
        """Deduplicate extracted memories against existing ones"""
        session = self.db.get_session()
        try:
            # Get existing memories
            existing = session.query(UserProfileMemory).filter(
                UserProfileMemory.user_id == state.user_id
            ).all()
            
            state.existing_memories = [mem.memory_text for mem in existing]
            
            # Deduplicate
            if state.extracted_memories:
                filtered = self.deduplicator.deduplicate_memories(
                    state.extracted_memories,
                    state.existing_memories,
                    state.user_id
                )
                state.filtered_memories = filtered
            
            session.commit()
        except Exception as e:
            print(f"Error in deduplication: {e}")
            session.rollback()
        finally:
            session.close()
        
        return state
    
    def memory_store_node(self, state: ConversationState) -> ConversationState:
        """Store new memories in database"""
        if not state.filtered_memories:
            return state
        
        session = self.db.get_session()
        try:
            for memory_text in state.filtered_memories:
                memory = UserProfileMemory(
                    user_id=state.user_id,
                    memory_text=memory_text,
                    last_updated=datetime.utcnow()
                )
                session.add(memory)
            
            session.commit()
        except Exception as e:
            print(f"Error storing memories: {e}")
            session.rollback()
        finally:
            session.close()
        
        return state
    
    def astrology_response_node(self, state: ConversationState) -> ConversationState:
        """Generate astrology response"""
        response = self.response_engine.generate_astrology_response(
            state.user_message,
            state.existing_memories,
            state.chat_history
        )
        state.response = response
        return state
    
    def follow_up_node(self, state: ConversationState) -> ConversationState:
        """Generate follow-up question if needed"""
        follow_up = self.response_engine.generate_follow_up(
            state.user_message,
            state.existing_memories
        )
        state.follow_up = follow_up
        
        # Store assistant response in chat history
        session = self.db.get_session()
        try:
            full_response = state.response
            if state.follow_up:
                full_response += f"\n\n{state.follow_up}"
            
            assistant_chat = ChatHistory(
                user_id=state.user_id,
                role="assistant",
                message=full_response,
                timestamp=datetime.utcnow()
            )
            session.add(assistant_chat)
            session.commit()
        except Exception as e:
            print(f"Error storing assistant response: {e}")
            session.rollback()
        finally:
            session.close()
        
        return state
    
    def route_after_intent(self, state: ConversationState) -> str:
        """Route based on intent check result"""
        return "astrology" if state.is_astrology else "non_astrology"
    
    def run(self, user_id: str, user_message: str) -> Dict[str, Any]:
        """Run the conversation graph"""
        initial_state = ConversationState(
            user_id=user_id,
            user_message=user_message
        )
        
        final_state = self.graph.invoke(initial_state)
        
        # Handle both dict and ConversationState objects
        if isinstance(final_state, dict):
            return {
                "response": final_state.get("response", ""),
                "follow_up": final_state.get("follow_up", ""),
                "is_astrology": final_state.get("is_astrology", False)
            }
        else:
            return {
                "response": final_state.response,
                "follow_up": final_state.follow_up,
                "is_astrology": final_state.is_astrology
            }
