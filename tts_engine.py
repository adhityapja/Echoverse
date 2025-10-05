# tts_engine.py
from gtts import gTTS
import os

def text_to_speech(text, filename="output.mp3"):
    tts = gTTS(text)
    tts.save(filename)
    return filename
