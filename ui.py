import streamlit as st
from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Blog Generator",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        padding: 0.75rem 2rem;
        border-radius: 10px;
        border: none;
        font-size: 1.1rem;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
    }
    .blog-output {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-top: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: #2c3e50;
        line-height: 1.8;
    }
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .info-box {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'generated_blog' not in st.session_state:
    st.session_state.generated_blog = None
if 'generation_history' not in st.session_state:
    st.session_state.generation_history = []

# Header
st.markdown("<h1>✍️ AI-Powered Blog Generator</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Create engaging blog posts with the power of AI</p>", unsafe_allow_html=True)

# Sidebar for settings and history
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Key check
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        st.success("✅ API Key Loaded")
    else:
        st.error("❌ API Key Not Found")
        st.info("Please add your GEMINI_API_KEY to the .env file")
    
    st.divider()
    
    # Model selection
    st.subheader("🤖 Model Settings")
    model_name = st.selectbox(
        "Select Model",
        ["gemini-2.5-flash", "gemini-1.5-pro", "gemini-1.5-flash"],
        index=0
    )
    
    st.divider()
    
    # Generation history
    st.subheader("📜 Recent Generations")
    if st.session_state.generation_history:
        for i, item in enumerate(reversed(st.session_state.generation_history[-5:])):
            with st.expander(f"{item['topic'][:30]}..."):
                st.write(f"**Length:** {item['length']}")
                st.write(f"**Tone:** {item['tone']}")
    else:
        st.info("No generation history yet")
    
    st.divider()
    
    # Clear history button
    if st.button("🗑️ Clear History"):
        st.session_state.generation_history = []
        st.session_state.generated_blog = None
        st.rerun()

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Blog Configuration")
    
    # Topic input
    topic = st.text_input(
        "Blog Topic",
        placeholder="e.g., The Future of Artificial Intelligence",
        help="Enter the main topic or subject for your blog post"
    )
    
    # Length selection
    length = st.selectbox(
        "Blog Length",
        ["Short (600–800 words)", "Medium (1000–1200 words)", "Long (1500+ words)"],
        index=0,
        help="Select the desired word count for your blog post"
    )
    
    # Tone selection
    tone = st.selectbox(
        "Writing Tone",
        ["professional", "casual", "technical", "friendly", "formal", "conversational"],
        index=0,
        help="Choose the tone that best fits your audience"
    )
    
    # Additional options
    with st.expander("🎨 Advanced Options"):
        include_intro = st.checkbox("Include Introduction", value=True)
        include_conclusion = st.checkbox("Include Conclusion", value=True)
        add_headings = st.checkbox("Add Section Headings", value=True)
        add_examples = st.checkbox("Include Examples", value=False)
    
    # Generate button
    st.markdown("<br>", unsafe_allow_html=True)
    generate_button = st.button("🚀 Generate Blog Post")

with col2:
    st.subheader("ℹ️ Quick Tips")
    st.markdown("""
    <div class='info-box'>
    <strong>💡 Pro Tips:</strong>
    <ul>
        <li>Be specific with your topic for better results</li>
        <li>Choose the appropriate length based on your needs</li>
        <li>Match the tone to your target audience</li>
        <li>Use advanced options to customize structure</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class='info-box'>
    <strong>📊 Length Guide:</strong>
    <ul>
        <li><strong>Short:</strong> Detailed overview (600–800 words)</li>
        <li><strong>Medium:</strong> Comprehensive guide (1000–1200 words)</li>
        <li><strong>Long:</strong> In-depth authoritative article (1500+ words)</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# Generate blog post
if generate_button:
    if not topic:
        st.error("⚠️ Please enter a blog topic!")
    elif not api_key:
        st.error("⚠️ API Key not found. Please check your .env file!")
    else:
        with st.spinner("🔍 Validating topic..."):
            try:
                # Initialize Gemini client
                client = genai.Client(api_key=api_key)
                
                # Validate the topic
                val_prompt = f"Topic to validate: '{topic}'"
                validation_response = client.models.generate_content(
                    model=model_name,
                    config=genai.types.GenerateContentConfig(
                        system_instruction="You are a strict topic validator. Your only job is to determine if the input is a meaningful blog topic. If the input is random characters, gibberish, or nonsensical, respond with 'INVALID'. If it is a real subject someone would write a blog about, respond with 'VALID'. Do not explain your reasoning."
                    ),
                    contents=val_prompt
                )
                
                is_valid = "VALID" in validation_response.text.strip().upper() and "INVALID" not in validation_response.text.strip().upper()
                
                if not is_valid:
                    st.error("⚠️ Please enter the correct topic. The provided input does not seem like a valid blog subject.")
                else:
                    with st.spinner("✨ Generating your blog post... This may take a moment."):
                        # Build the prompt based on options
                        prompt_parts = [f"write a {length} blog post on {topic} in a {tone} tone"]
                        
                        if add_headings:
                            prompt_parts.append("with clear section headings")
                        if include_intro:
                            prompt_parts.append("including an engaging introduction")
                        if include_conclusion:
                            prompt_parts.append("and a compelling conclusion")
                        if add_examples:
                            prompt_parts.append("with relevant examples")
                        
                        prompt = " ".join(prompt_parts)
                        
                        # Generate content
                        response = client.models.generate_content(
                            model=model_name,
                            config=genai.types.GenerateContentConfig(
                                system_instruction="You are a professional blog writer who creates engaging, well-structured, and informative content."
                            ),
                            contents=prompt
                        )
                        
                        # Store the generated blog
                        st.session_state.generated_blog = response.text
                        
                        # Add to history
                        st.session_state.generation_history.append({
                            'topic': topic,
                            'length': length,
                            'tone': tone,
                            'model': model_name
                        })
                        
                        st.success("✅ Blog post generated successfully!")
                
            except Exception as e:
                st.error(f"❌ Error during process: {str(e)}")

# Display generated blog
if st.session_state.generated_blog:
    st.divider()
    st.subheader("📄 Generated Blog Post")
    
    # Create tabs for different views
    tab1, tab2 = st.tabs(["📖 Preview", "📋 Raw Text"])
    
    with tab1:
        st.markdown(f"""
        <div class='blog-output'>
        {st.session_state.generated_blog}
        </div>
        """, unsafe_allow_html=True)
    
    with tab2:
        st.text_area(
            "Raw Blog Content",
            st.session_state.generated_blog,
            height=400,
            label_visibility="collapsed"
        )
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.download_button(
            label="💾 Download as TXT",
            data=st.session_state.generated_blog,
            file_name=f"blog_{topic.replace(' ', '_')}.txt",
            mime="text/plain"
        )
    
    with col2:
        if st.button("📋 Copy to Clipboard"):
            st.code(st.session_state.generated_blog, language=None)
            st.info("👆 Select and copy the text above")
    
    with col3:
        if st.button("🔄 Generate New"):
            st.session_state.generated_blog = None
            st.rerun()

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>Powered by Google Gemini AI | Built with Streamlit</p>
        <p style='font-size: 0.9rem;'>💡 Tip: Experiment with different tones and lengths to find your perfect style!</p>
    </div>
""", unsafe_allow_html=True)
