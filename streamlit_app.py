# streamlit_app.py
import streamlit as st
import os
import sys
from pathlib import Path

# Add current directory to path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Set page config first
st.set_page_config(
    page_title="🧠 Physics Tutor Pro",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

def check_environment():
    """Check if required environment variables are set"""
    api_key = os.getenv("GROQ_API_KEY")
    
    # Try Streamlit secrets if env var not found
    if not api_key and hasattr(st, 'secrets'):
        api_key = st.secrets.get("GROQ_API_KEY", "")
    
    if not api_key:
        st.error("🔑 GROQ API Key not configured!")
        st.info("""
        **Setup Instructions:**
        1. For Streamlit Cloud: Add GROQ_API_KEY to app secrets
        2. For local development: Add to .env file
        """)
        return False
    
    return True

def main():
    """Main application entry point"""
    if not check_environment():
        st.stop()
    
    try:
        from main import main as run_main_app
        run_main_app()
    except Exception as e:
        st.error(f"❌ Application Error: {str(e)}")

if __name__ == "__main__":
    main()
