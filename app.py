import streamlit as st
from openai import OpenAI
from gtts import gTTS
import os

# Connect to LM Studio local server
client = OpenAI(base_url="http://localhost:1234/v1", api_key="not-needed")

st.set_page_config(page_title="EchoVerse – AI Audiobook Creator", layout="wide")
st.title("🎧 EchoVerse – AI Audiobook Creator")

# Sidebar for past narrations
if "history" not in st.session_state:
    st.session_state.history = []

st.sidebar.title("📜 Past Narrations")
for i, item in enumerate(st.session_state.history):
    st.sidebar.markdown(f"**{item['tone']} – {item['voice']}**")
    st.sidebar.write(item["text"])
    st.sidebar.audio(item["audio"], format="audio/mp3")

# File uploader
uploaded_file = st.file_uploader("📂 Upload a .txt file", type=["txt"])
input_text = ""
if uploaded_file is not None:
    input_text = uploaded_file.read().decode("utf-8")

# Text area for manual input
user_text = st.text_area("✍️ Enter your text here:", value=input_text, height=150)

# Tone selection
tone = st.selectbox("🎭 Select tone:", ["Neutral", "Suspenseful", "Inspiring"])

# Voice selection (gTTS supports only limited accents/languages)
voice = st.selectbox("🎤 Select voice:", ["Default (gTTS)", "UK English", "US English", "French", "German"])

# Function: Rewrite text with Granite (via LM Studio)
def rewrite_with_tone(user_text, tone):
    prompt = f"Rewrite the following text in a {tone} tone:\n\n{user_text}"
    response = client.chat.completions.create(
        model="granite-3.3-2b-instruct",  # Must match model loaded in LM Studio
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=500
    )
    return response.choices[0].message.content

# Generate audio + downloads
if st.button("🚀 Generate Audio"):
    if user_text.strip():
        with st.spinner("🔄 Rewriting text with Granite..."):
            rewritten_text = rewrite_with_tone(user_text, tone)

        st.subheader("✨ Rewritten Text")
        st.write(rewritten_text)

        # Save rewritten text file
        text_file = f"echoverse_text_{len(st.session_state.history)}.txt"
        with open(text_file, "w", encoding="utf-8") as f:
            f.write(rewritten_text)

        # Generate speech
        with st.spinner("🎙️ Generating audio..."):
            tts_lang = "en"
            if voice == "UK English":
                tts_lang = "en-uk"
            elif voice == "US English":
                tts_lang = "en-us"
            elif voice == "French":
                tts_lang = "fr"
            elif voice == "German":
                tts_lang = "de"

            audio_file = f"echoverse_audio_{len(st.session_state.history)}.mp3"
            tts = gTTS(rewritten_text, lang=tts_lang)
            tts.save(audio_file)

        # Play + downloads
        st.audio(audio_file, format="audio/mp3")

        # ✅ Download rewritten text
        with open(text_file, "rb") as f:
            st.download_button(
                label="⬇️ Download Text",
                data=f,
                file_name="echoverse_output.txt",
                mime="text/plain"
            )

        # ✅ Download audio
        with open(audio_file, "rb") as f:
            st.download_button(
                label="⬇️ Download Audio",
                data=f,
                file_name="echoverse_output.mp3",
                mime="audio/mp3"
            )

        # Save to history
        st.session_state.history.append({
            "tone": tone,
            "voice": voice,
            "text": rewritten_text,
            "audio": audio_file
        })

    else:
        st.warning("⚠️ Please enter some text first!")
