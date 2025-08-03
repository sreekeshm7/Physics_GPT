# groq_config.py
import os
import logging
import streamlit as st
from typing import Optional
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_env_variable(key: str, default: str = "") -> str:
    """Get environment variable from multiple sources"""
    # Try environment variables first (local)
    value = os.getenv(key)
    if value:
        return value
    
    # Try Streamlit secrets (cloud deployment)
    try:
        if hasattr(st, 'secrets') and key in st.secrets:
            return str(st.secrets[key])
    except:
        pass
    
    return default

class AdvancedGroqConfig:
    """Enhanced configuration for Groq LLM"""
    
    def __init__(self):
        self.api_key = get_env_variable("GROQ_API_KEY")
        self.model_name = get_env_variable("GROQ_MODEL", "llama3-70b-8192")
        self.temperature = float(get_env_variable("GROQ_TEMPERATURE", "0.1"))
        self.max_tokens = int(get_env_variable("GROQ_MAX_TOKENS", "8192"))
        
    def get_llm(self, use_streaming: bool = False) -> ChatGroq:
        """Initialize and return ChatGroq instance"""
        if not self.api_key:
            st.error("🔑 GROQ_API_KEY not configured!")
            st.stop()
        
        try:
            llm = ChatGroq(
                model=self.model_name,
                api_key=self.api_key,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                streaming=use_streaming,
                verbose=False
            )
            return llm
        except Exception as e:
            st.error(f"❌ Failed to initialize AI model: {str(e)}")
            raise

def get_llm() -> ChatGroq:
    """Get configured LLM instance"""
    config = AdvancedGroqConfig()
    return config.get_llm()
