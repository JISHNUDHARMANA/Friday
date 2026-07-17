import edge_tts
import asyncio
import tempfile
import os
import pygame
import pyttsx3

# Default / fallback voice (English)
VOICE = "en-US-ChristopherNeural"

# Language code -> Edge-TTS voice. Add/swap voices here as needed.
LANGUAGE_VOICE_MAP = {
    "en": "en-US-ChristopherNeural",
    "hi": "hi-IN-MadhurNeural",
    "te": "te-IN-MohanNeural",
    "ml": "ml-IN-MidhunNeural",
}

# Initialize pygame mixer globally
try:
    pygame.mixer.init()
except Exception as e:
    print(f"[TTS Mixer Init Warning] {e}")

def speak_offline(text):
    """Fallback offline TTS engine using pyttsx3. English only."""
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        selected_voice = None
        
        # Try to find a male voice
        for voice in voices:
            name_lower = voice.name.lower()
            if any(term in name_lower for term in ["david", "male", "zira"]):
                selected_voice = voice.id
                break
        
        if selected_voice:
            engine.setProperty('voice', selected_voice)
            
        engine.setProperty('rate', 165)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"[Offline TTS Error] {e}")

async def speak_async(text, voice):
    print(f"Jarvis [{voice}]: {text}")
    
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            temp_path = f.name
        
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(temp_path)
        
        # Ensure mixer is initialized
        if not pygame.mixer.get_init():
            pygame.mixer.init()
            
        pygame.mixer.music.load(temp_path)
        pygame.mixer.music.play()
        
        # Monitor playback
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(20)  # Check 20 times per second
            
        pygame.mixer.music.unload()  # Release lock on the temporary file
    except Exception as e:
        print(f"[Online TTS failed: {e}]. Falling back to offline TTS...")
        speak_offline(text)
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except:
                pass

def speak(text, language=None):
    """
    language: short ISO code like 'en', 'hi', 'te', 'ml'. If None or
    unrecognized, falls back to the default English voice.
    """
    voice = LANGUAGE_VOICE_MAP.get(language, VOICE)
    try:
        # Run async event loop
        asyncio.run(speak_async(text, voice))
    except Exception as e:
        print(f"[TTS run error: {e}]. Running offline speech...")
        speak_offline(text)