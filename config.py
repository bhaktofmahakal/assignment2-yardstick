"""
Configuration file for Conversation Management & Classification
Centralizes API settings and configuration parameters
"""

import os

class Config:
    """Configuration class for API settings and model parameters."""
    
    # API Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY', 'gL9p*****************************************************TDI')
    GROQ_BASE_URL = "https://api.groq.com/openai/v1"
    
    # Model Configuration
    DEFAULT_MODEL = "llama-3.1-8b-instant"
    
    # Conversation Management Settings
    DEFAULT_MAX_TURNS = None
    DEFAULT_MAX_CHARS = None
    DEFAULT_MAX_WORDS = None
    DEFAULT_SUMMARIZE_EVERY_K = 5
    
    # Temperature settings for different tasks
    SUMMARIZATION_TEMPERATURE = 0.3
    EXTRACTION_TEMPERATURE = 0.1
    
    # API Limits and Timeouts
    MAX_TOKENS = 500
    REQUEST_TIMEOUT = 30
    
    @classmethod
    def get_api_key(cls):
        """Get API key from environment or default."""
        return cls.GROQ_API_KEY
    
    @classmethod
    def validate_config(cls):
        """Validate configuration settings."""
        if not cls.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set")
        
        if not cls.GROQ_BASE_URL:
            raise ValueError("GROQ_BASE_URL is not set")
        
        return True