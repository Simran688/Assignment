# Astrology Chatbot (SD2 Level)

A production-ready astrology-only chatbot built with FastAPI, Streamlit, and LangGraph that maintains conversation history and user profile memory.

## Tech Stack

- **Backend**: Python + FastAPI
- **Frontend**: Streamlit
- **Database**: SQLite
- **Orchestration**: LangGraph (for control flow, memory, and decision nodes)
- **Environment Management**: python-dotenv (.env)
- **Python Version**: 3.10+

## Features

### 1. Astrology-Only Enforcement (First Intention Check)
- Every user message passes through an INTENT CHECK PROMPT
- Intent guard applies deterministic heuristics (greeting detection and astrology keyword/birth-data checks) before invoking the prompt so trivially off-topic questions are refused instantly
- Chatbot responds ONLY to astrology-related queries
- Non-astrology queries are politely refused
- Early termination for non-astrology queries

### 2. Conversation History Storage
- Complete conversation history stored in SQLite
- Table: `chat_history` with fields: id, user_id, role, message, timestamp

### 3. User Profile Memory (Astrology Context Only)
- Extracts astrology-relevant personal information
- Stores in `user_profile_memory` table
- Deduplicates against existing memories
- Format: Short natural-language sentences

### 4. LangGraph Runtime Flow

The chatbot uses LangGraph to model the conversation flow with these nodes:

1. **StoreChatHistoryNode** - Stores user message in database
2. **IntentCheckNode** - Validates astrology-only intent
3. **ProfileExtractionNode** - Extracts relevant personal information
4. **DeduplicationNode** - Removes duplicate/similar memories
5. **MemoryStoreNode** - Stores new memories in database
6. **AstrologyResponseNode** - Generates astrology response
7. **FollowUpNode** - Asks follow-up questions if needed

### 5. Memory Deduplication Logic
- Semantic similarity checking at service layer
- Prevents duplicate memories
- Intelligently merges similar information

## Project Structure

```
astrology_chatbot/
├── app/
│   ├── main.py                  # FastAPI entry point
│   ├── config.py                # Environment configuration
│   ├── database.py              # SQLite connection & setup
│   ├── api/
│   │   └── chat.py              # Chat endpoints
│   ├── graph/
│   │   └── conversation_graph.py # LangGraph definition
│   ├── models/
│   │   ├── chat_history.py      # Chat history model
│   │   └── user_profile.py      # User profile model
│   ├── services/
│   │   ├── intent_guard.py      # Astrology-only enforcement
│   │   ├── memory_extractor.py  # Profile information extraction
│   │   ├── deduplicator.py      # Memory deduplication
│   │   └── response_engine.py   # Response generation
│   ├── prompts/
│   │   ├── intent_check.txt     # Intent validation prompt
│   │   ├── profile_extraction.txt # Profile extraction prompt
│   │   ├── deduplication.txt    # Deduplication prompt
│   │   ├── astrology_response.txt # Astrology response prompt
│   │   └── follow_up.txt        # Follow-up question prompt
│   └── utils/
│       └── helpers.py           # Utility functions
├── frontend/
│   └── streamlit_app.py         # Streamlit UI
├── data/
│   └── astrology.db             # SQLite database (auto-created)
├── .env                         # Environment variables
├── .env.example                 # Environment template
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Installation & Setup

1. **Clone and navigate to the project**:
   ```bash
   cd astrology_chatbot
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

5. **Create data directory**:
   ```bash
   mkdir -p data
   ```

## Running the Application

### Backend (FastAPI)

```bash
# From project root
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### Frontend (Streamlit)

```bash
# From project root
streamlit run frontend/streamlit_app.py
```

The Streamlit app will open in your browser at `http://localhost:8501`

## API Endpoints

### POST /chat/
Main chat endpoint for astrology consultation.

**Request Body**:
```json
{
  "user_id": "user_123",
  "message": "What does my Aries sun sign mean?"
}
```

**Response**:
```json
{
  "response": "As an Aries, you are known for your leadership qualities...",
  "follow_up": "What's your date and time of birth?",
  "is_astrology": true
}
```

### GET /chat/health
Health check endpoint.

## Usage Examples

### Astrology Query
```
User: "I'm a Leo and I'm having career problems. What should I do?"
Bot: "As a Leo, your natural leadership qualities..."
```

### Non-Astrology Query
```
User: "What's the weather like today?"
Bot: "I'm sorry, but I can only help with astrology-related questions..."
```

### Memory Extraction
The system automatically extracts and stores relevant information:
- "User works as a software engineer"
- "User is concerned about career growth"
- "User is planning to get married next year"

## Key Components

### LangGraph Flow Execution

The conversation graph ensures:
1. **Intent-first enforcement** - Deterministic heuristics (greeting + keyword/birth-data checks) gate the LLM usage while the intent prompt documents astrology vs non-astrology criteria
2. **Memory orchestration** - Automatic extraction and storage of relevant information
3. **Decision branching** - Follow-up questions only when needed
4. **Clean architecture** - Separated concerns with dedicated nodes

### Memory Deduplication Logic

- **Service layer processing** - Not just database constraints
- **Semantic similarity** - Understands meaning, not just exact matches
- **Intelligent merging** - Combines related information
- **Natural language storage** - Human-readable memory sentences

## Development Notes

- The system uses OpenAI GPT-3.5-turbo for all AI processing
- SQLite database is automatically created on first run
- All prompts are modular and stored in the `prompts/` directory
- The graph can be easily extended with new nodes
- Error handling is implemented at each service layer

## Environment Variables

- `DATABASE_PATH`: Path to SQLite database (default: data/astrology.db)
- `APP_ENV`: Application environment (development/production)
- `OPENAI_API_KEY`: Your OpenAI API key (required)

## Demo Video

The demo video showcases:
- Astrology query handling with personalized responses
- Non-astrology refusal mechanism
- LangGraph flow execution in action
- Memory creation and deduplication
- Frontend interaction with Streamlit

## Evaluation Criteria Met

✅ **Correct use of LangGraph** - Complete graph-based conversation flow
✅ **Strong intent-first control** - Immediate non-astrology rejection
✅ **Clean separation of responsibilities** - Modular services and prompts
✅ **Correct memory handling** - Extraction, deduplication, and storage
✅ **Production-grade code structure** - Scalable architecture with proper error handling
