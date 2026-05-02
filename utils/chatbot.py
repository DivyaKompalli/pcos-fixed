import streamlit as st
from utils.llm_client import chat_completion

def render_chatbot():
    st.subheader("🤖 Health Educator Assistant")
    st.write("Ask dynamic questions about PCOS, Anemia, diet, and lifestyle!")
    
    st.info("Note: This chatbot provides educational information powered by AI (OpenRouter / Hugging Face fallback), not medical diagnosis.")
    
    # 1. Fetch API Key securely
    openrouter_key = ""
    hf_key = ""
    
    if "OPENROUTER_API_KEY" in st.secrets and st.secrets["OPENROUTER_API_KEY"] != "paste_your_api_key_here":
        openrouter_key = st.secrets["OPENROUTER_API_KEY"]
    if "HUGGINGFACE_API_KEY" in st.secrets and st.secrets["HUGGINGFACE_API_KEY"] != "paste_your_hf_key_here":
        hf_key = st.secrets["HUGGINGFACE_API_KEY"]
        
    if not openrouter_key and not hf_key:
        st.warning("Please enter your free OpenRouter or HuggingFace API key to start the dynamic chat.")
        col1, col2 = st.columns(2)
        with col1:
            openrouter_key = st.text_input("OpenRouter API Key", type="password")
        with col2:
            hf_key = st.text_input("Hugging Face API Key (Fallback)", type="password")
            
        if not openrouter_key and not hf_key:
            return

    # 2. Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        
    system_prompt = (
        "You are a helpful, empathetic, and knowledgeable health educator focusing on Indian women's health, specifically PCOS and Anemia. "
        "You must clarify that you are an AI prototype and NEVER provide clinical diagnoses. "
        "Give practical, evidence-based lifestyle and dietary advice. Keep answers under 3 paragraphs."
    )
        
    # 3. Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # 4. Handle new question
    if prompt := st.chat_input("Ask a health question (e.g., 'What kind of diet helps with PCOS?')..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    bot_reply = chat_completion(
                        messages=st.session_state.messages,
                        openrouter_key=openrouter_key,
                        hf_key=hf_key,
                        system_prompt=system_prompt
                    )
                except Exception as e:
                    bot_reply = f"Sorry, I encountered an error with the API: {e}. Are the API keys correct?"
                st.markdown(bot_reply)
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})

