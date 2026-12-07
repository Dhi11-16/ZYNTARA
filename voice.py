import streamlit as st
from gtts import gTTS
from io import BytesIO

def speak_text(text, language="en"):
    try:
        audio = BytesIO()
        gTTS(text=text, lang=language).write_to_fp(audio)
        st.audio(audio.getvalue(), format="audio/mp3")
    except Exception:
        st.warning("Voice generation needs an internet connection. Please try again.")
