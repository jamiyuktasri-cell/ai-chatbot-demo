import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AI Chatbot Demo", page_icon="🤖")
st.title("AI Chatbot and Summarizer Demo")

api_key = os.getenv("GEMINI_API_KEY") or st.sidebar.text_input(
    "Gemini API key", type="password"
)
if not api_key:
    st.info("Enter your API key in the sidebar to start.")
    st.stop()

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"

with open("business_info.txt", "r", encoding="utf-8") as f:
    business_info = f.read()

SYSTEM_PROMPT = f"""You are a friendly customer support assistant for Sunrise Bakery.
Answer ONLY using the information below.
If the answer is not in it, say: "I'm not sure about that. Please email hello@sunrisebakery.example."
Keep answers short and polite.

BUSINESS INFORMATION:
{business_info}
"""

tab1, tab2 = st.tabs(["FAQ Chatbot", "Summarizer"])

# ---------- Tab 1: FAQ chatbot ----------
with tab1:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    question = st.chat_input("Ask a question about the bakery")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        try:
            contents = [
                types.Content(
                    role="model" if m["role"] == "assistant" else "user",
                    parts=[types.Part(text=m["content"])],
                )
                for m in st.session_state.messages
            ]
            reply = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    max_output_tokens=400,
                ),
            )
            answer = reply.text
        except Exception as e:
            answer = f"Error: {e}"
        st.session_state.messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.write(answer)

# ---------- Tab 2: Summarizer ----------
with tab2:
    text = st.text_area("Paste an email or document here", height=250)
    if st.button("Summarize"):
        if not text.strip():
            st.warning("Please paste some text first.")
        else:
            try:
                reply = client.models.generate_content(
                    model=MODEL,
                    contents="Summarize the text below in 3 short sentences. "
                    "Then list the action points as bullets. "
                    "Use only the text provided.\n\n" + text,
                )
                st.write(reply.text)
            except Exception as e:
                st.error(f"Error: {e}")