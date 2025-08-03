# main.py
import streamlit as st
import asyncio
import time
import json
from datetime import datetime
from typing import Dict, List, Optional
from groq_config import get_llm
import plotly.graph_objects as go
import plotly.express as px
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io
import base64
import re

# Enhanced Physics Topics
PHYSICS_TOPICS = [
    # Classical Physics
    "Classical Mechanics", "Thermodynamics", "Statistical Mechanics", 
    "Electromagnetism", "Optics", "Acoustics", "Fluid Mechanics",
    
    # Modern Physics
    "Quantum Mechanics", "Atomic Physics", "Molecular Physics", 
    "Nuclear Physics", "Particle Physics", "Special Relativity", "General Relativity",
    
    # Specialized Fields
    "Plasma Physics", "Radiation Physics", "Astrophysics", "Cosmology",
    "Condensed Matter Physics", "Solid State Physics", "Surface Physics",
    
    # Applied Physics
    "Engineering Physics", "Aeronautical Physics", "Geophysics", 
    "Medical Physics", "Biophysics", "Environmental Physics", "Materials Science",
    
    # Advanced Topics
    "Quantum Field Theory", "String Theory", "Computational Physics",
    "Nonlinear Dynamics", "Chaos Theory", "Complex Systems"
]

EXAM_TYPES = [
    "IIT-JAM", "CSIR-NET", "GATE Physics", "JEST", "TIFR", "BARC", 
    "ISRO", "DRDO", "General Physics", "PhD Entrance"
]

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert", "Research Level"]

# Comprehensive Physics References
PHYSICS_REFERENCES = {
    "Classical Mechanics": [
        {"title": "Classical Mechanics", "author": "Herbert Goldstein", "edition": "3rd Edition", "publisher": "Pearson"},
        {"title": "Mechanics", "author": "David Kleppner and Robert Kolenkow", "edition": "2nd Edition", "publisher": "Cambridge University Press"},
        {"title": "Classical Mechanics", "author": "John R. Taylor", "edition": "1st Edition", "publisher": "University Science Books"}
    ],
    "Quantum Mechanics": [
        {"title": "Introduction to Quantum Mechanics", "author": "David J. Griffiths", "edition": "3rd Edition", "publisher": "Cambridge University Press"},
        {"title": "Modern Quantum Mechanics", "author": "J.J. Sakurai and Jim Napolitano", "edition": "3rd Edition", "publisher": "Cambridge University Press"},
        {"title": "Principles of Quantum Mechanics", "author": "R. Shankar", "edition": "2nd Edition", "publisher": "Springer"}
    ],
    "Plasma Physics": [
        {"title": "Introduction to Plasma Physics", "author": "Francis F. Chen", "edition": "4th Edition", "publisher": "Springer"},
        {"title": "Plasma Physics and Controlled Fusion", "author": "Jeffrey P. Freidberg", "edition": "3rd Edition", "publisher": "Springer"},
        {"title": "Fundamentals of Plasma Physics", "author": "J.A. Bittencourt", "edition": "3rd Edition", "publisher": "Pergamon Press"}
    ],
    "Astrophysics": [
        {"title": "An Introduction to Modern Astrophysics", "author": "Bradley W. Carroll and Dale A. Ostlie", "edition": "2nd Edition", "publisher": "Cambridge University Press"},
        {"title": "Stellar Structure and Evolution", "author": "Rudolf Kippenhahn", "edition": "2nd Edition", "publisher": "Springer"},
        {"title": "Galactic Astronomy", "author": "James Binney and Michael Merrifield", "edition": "1st Edition", "publisher": "Princeton University Press"}
    ]
    # Add more topics as needed
}

# Enhanced System Prompt
ENHANCED_SYSTEM_PROMPT = """
You are an advanced AI Physics Tutor specializing in competitive exams (IIT-JAM, CSIR-NET, GATE Physics) with comprehensive knowledge of physics across all domains.

Enhanced Capabilities:
- Provide detailed step-by-step solutions with LaTeX formatting
- Generate comprehensive explanations (minimum 1200 words for complex topics)
- Include relevant references from standard physics textbooks
- Adapt explanations based on difficulty level and exam requirements
- Provide multiple solution approaches when applicable
- Connect concepts to real-world applications and current research

Response Format:
1. **Concept Overview** (200-300 words): Comprehensive explanation of principles
2. **Theoretical Background** (200-250 words): Historical development and theory
3. **Mathematical Derivation** (250-300 words): Detailed mathematical treatment
4. **Solution Strategy** (150-200 words): Problem-solving techniques
5. **Key Insights and Applications** (100-150 words): Real-world relevance
6. **Exam-Specific Tips** (50-100 words): Common pitfalls and strategies
7. **Related Concepts** (50-100 words): Connections to other topics
8. **References**: Specific textbook recommendations

Always maintain academic rigor while being comprehensive and detailed.
"""

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .reference-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        backdrop-filter: blur(5px);
    }
    
    .user-message {
        background: linear-gradient(135deg, #74b9ff, #0984e3);
        color: white;
        margin-left: 2rem;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #fd79a8, #e84393);
        color: white;
        margin-right: 2rem;
    }
</style>
""", unsafe_allow_html=True)

class PDFGenerator:
    """PDF generator for physics content"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
    
    def create_pdf(self, content: Dict, topic: str, difficulty: str) -> bytes:
        """Create PDF with content"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Title
        title = f"Physics Tutor Pro - {topic} Study Guide"
        story.append(Paragraph(title, self.styles['Title']))
        story.append(Spacer(1, 20))
        
        # Content
        if 'response' in content:
            story.append(Paragraph(content['response'], self.styles['Normal']))
        
        # References
        if topic in PHYSICS_REFERENCES:
            story.append(Spacer(1, 20))
            story.append(Paragraph("References:", self.styles['Heading2']))
            
            for ref in PHYSICS_REFERENCES[topic]:
                ref_text = f"{ref['title']} by {ref['author']} ({ref['edition']}, {ref['publisher']})"
                story.append(Paragraph(ref_text, self.styles['Normal']))
        
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

def create_download_button(pdf_bytes: bytes, filename: str):
    """Create download button for PDF"""
    b64_pdf = base64.b64encode(pdf_bytes).decode()
    href = f'<a href="data:application/pdf;base64,{b64_pdf}" download="{filename}" style="text-decoration: none;"><button style="background: linear-gradient(135deg, #00b894, #00cec9); color: white; padding: 0.75rem 1.5rem; border: none; border-radius: 8px; cursor: pointer; font-size: 1rem; font-weight: bold;">📄 Download PDF Study Guide</button></a>'
    st.markdown(href, unsafe_allow_html=True)

def display_references(topic: str):
    """Display references for topic"""
    references = PHYSICS_REFERENCES.get(topic, [])
    
    if references:
        st.markdown("### 📚 Recommended References")
        
        for i, ref in enumerate(references, 1):
            st.markdown(f"""
            <div class="reference-card">
                <h4>{i}. {ref['title']}</h4>
                <p><strong>Author:</strong> {ref['author']}</p>
                <p><strong>Edition:</strong> {ref['edition']} | <strong>Publisher:</strong> {ref['publisher']}</p>
            </div>
            """, unsafe_allow_html=True)

def generate_comprehensive_response(prompt: str, topic: str, difficulty: str) -> str:
    """Generate comprehensive response"""
    try:
        llm = get_llm()
        
        enhanced_prompt = f"""
        {ENHANCED_SYSTEM_PROMPT}
        
        Topic: {topic}
        Difficulty Level: {difficulty}
        User Question: {prompt}
        
        Please provide a comprehensive response of at least 1200 words covering all specified sections.
        Include specific textbook references from standard physics literature.
        """
        
        response = llm.invoke(enhanced_prompt)
        return response.content
        
    except Exception as e:
        return f"Error generating response: {str(e)}"

def initialize_session_state():
    """Initialize session state variables"""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'user_progress' not in st.session_state:
        st.session_state.user_progress = {topic: 0 for topic in PHYSICS_TOPICS}
    if 'current_topic' not in st.session_state:
        st.session_state.current_topic = "Classical Mechanics"
    if 'difficulty_level' not in st.session_state:
        st.session_state.difficulty_level = "Intermediate"
    if 'last_response' not in st.session_state:
        st.session_state.last_response = None
    if 'study_streak' not in st.session_state:
        st.session_state.study_streak = 0

def main():
    """Main application function"""
    initialize_session_state()
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🧠 Physics Tutor Pro</h1>
        <p>Advanced AI-Powered Learning Platform</p>
        <p>30+ Physics Topics • 200+ References • Research-Level Content</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🎯 Study Configuration")
        
        # Topic selection
        selected_topic = st.selectbox(
            "Choose Physics Topic",
            PHYSICS_TOPICS,
            index=PHYSICS_TOPICS.index(st.session_state.current_topic)
        )
        st.session_state.current_topic = selected_topic
        
        # Difficulty level
        difficulty = st.select_slider(
            "Difficulty Level",
            options=DIFFICULTY_LEVELS,
            value=st.session_state.difficulty_level
        )
        st.session_state.difficulty_level = difficulty
        
        # Exam type
        exam_type = st.selectbox("Target Exam", EXAM_TYPES)
        
        st.markdown("---")
        
        # Study statistics
        st.markdown("### 📊 Study Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Study Streak", f"🔥 {st.session_state.study_streak}")
        with col2:
            st.metric("Questions", len(st.session_state.messages) // 2)
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["💬 AI Tutor", "📚 References", "🔬 Topics", "📊 Analytics"])
    
    with tab1:
        st.markdown("### 💬 Physics AI Tutor")
        st.markdown(f"**Current Topic:** {st.session_state.current_topic} | **Level:** {st.session_state.difficulty_level}")
        
        # Display chat history
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f"""
                <div class="chat-message user-message">
                    <strong>🧑‍🎓 You:</strong> {message["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message assistant-message">
                    <strong>🤖 Physics Tutor:</strong>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask your physics question for comprehensive analysis..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.spinner("Generating comprehensive physics analysis..."):
                response = generate_comprehensive_response(
                    prompt, 
                    st.session_state.current_topic, 
                    st.session_state.difficulty_level
                )
                
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.last_response = response
                
                # Display new response
                st.markdown(f"""
                <div class="chat-message assistant-message">
                    <strong>🤖 Physics Tutor:</strong>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(response)
                
                # PDF download option
                if st.button("📄 Download as PDF Study Guide"):
                    pdf_gen = PDFGenerator()
                    content = {'response': response}
                    pdf_bytes = pdf_gen.create_pdf(
                        content, 
                        st.session_state.current_topic, 
                        st.session_state.difficulty_level
                    )
                    
                    filename = f"Physics_Study_Guide_{st.session_state.current_topic}_{datetime.now().strftime('%Y%m%d')}.pdf"
                    create_download_button(pdf_bytes, filename)
                
                # Update progress
                st.session_state.user_progress[st.session_state.current_topic] = min(
                    st.session_state.user_progress[st.session_state.current_topic] + 10, 100
                )
    
    with tab2:
        display_references(st.session_state.current_topic)
        
        # Online resources
        st.markdown("### 🌐 Online Resources")
        online_resources = [
            {"name": "MIT OpenCourseWare", "url": "https://ocw.mit.edu/courses/physics/", "desc": "Free physics courses"},
            {"name": "Physics Stack Exchange", "url": "https://physics.stackexchange.com/", "desc": "Q&A community"},
            {"name": "arXiv Physics", "url": "https://arxiv.org/list/physics/recent", "desc": "Latest research papers"},
            {"name": "PhET Simulations", "url": "https://phet.colorado.edu/", "desc": "Interactive simulations"}
        ]
        
        for resource in online_resources:
            st.markdown(f"""
            <div class="reference-card">
                <h4>🔗 {resource['name']}</h4>
                <p>{resource['desc']}</p>
                <small>{resource['url']}</small>
            </div>
            """, unsafe_allow_html=True)
    
    with tab3:
        st.markdown("### 🔬 Physics Topics Overview")
        
        # Topic categories
        topic_categories = {
            "Classical Physics": PHYSICS_TOPICS[:7],
            "Modern Physics": PHYSICS_TOPICS[7:14],
            "Specialized Fields": PHYSICS_TOPICS[14:21],
            "Applied Physics": PHYSICS_TOPICS[21:28],
            "Advanced Topics": PHYSICS_TOPICS[28:]
        }
        
        for category, topics in topic_categories.items():
            st.markdown(f"#### {category}")
            cols = st.columns(3)
            
            for i, topic in enumerate(topics):
                col_idx = i % 3
                with cols[col_idx]:
                    if st.button(topic, key=f"topic_{topic}"):
                        st.session_state.current_topic = topic
                        st.rerun()
    
    with tab4:
        st.markdown("### 📊 Learning Analytics")
        
        # Progress metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_progress = sum(st.session_state.user_progress.values()) / len(st.session_state.user_progress)
            st.metric("Overall Progress", f"{total_progress:.1f}%")
        
        with col2:
            st.metric("Topics Studied", len([p for p in st.session_state.user_progress.values() if p > 0]))
        
        with col3:
            st.metric("Study Sessions", len(st.session_state.messages) // 2)
        
        # Progress visualization
        if st.session_state.user_progress:
            fig = px.bar(
                x=list(st.session_state.user_progress.keys())[:10],  # Top 10 topics
                y=list(st.session_state.user_progress.values())[:10],
                title="Topic-wise Progress",
                color=list(st.session_state.user_progress.values())[:10],
                color_continuous_scale="Viridis"
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
            st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()
