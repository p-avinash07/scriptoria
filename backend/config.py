import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-prod'
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True
    
    # Gemini AI Configuration
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    GEMINI_MODEL = os.environ.get('GEMINI_MODEL') or 'gemini-2.5-flash'

    # Groq AI Configuration
    GROQ_API_KEY = os.environ.get('GROQ_API_KEY')
    GROQ_MODEL = os.environ.get('GROQ_MODEL') or 'llama-3.1-70b-versatile'
    
    # Legacy/Fallback
    # OLLAMA_API_URL = os.environ.get('OLLAMA_API_URL') 
    MAX_CONTEXT_TOKENS = 6000 # Extended context for Groq Llama models
