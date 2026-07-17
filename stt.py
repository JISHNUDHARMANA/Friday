import speech_recognition as sr
import io
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Maps Whisper/langdetect ISO codes to Google STT recognition locales,
# used only for the free-fallback path.
GOOGLE_STT_LANGUAGE_MAP = {
    "en": "en-IN",
    "hi": "hi-IN",
    "te": "te-IN",
    "ml": "ml-IN",
}


def capture_audio(recognizer, microphone):
    """
    Captures a single utterance from the mic and returns the raw
    sr.AudioData object (or None on timeout/no speech), without
    transcribing it yet. This lets the caller run voice verification
    on the raw audio before spending an API call transcribing it.
    """
    print("[STORM] Listening for command...")
    with microphone as source:
        try:
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)
            return audio
        except sr.WaitTimeoutError:
            print("[STORM] Listening timed out.")
            return None
        except Exception as e:
            print(f"[STORM Capture Error] {e}")
            return None


def transcribe_audio(audio):
    """
    Transcribes an already-captured sr.AudioData object.
    Returns a tuple: (text, language_code).
    """
    if audio is None:
        return "", None

    recognizer = sr.Recognizer()
    try:
        # Check if Groq API key is available
        api_key = os.getenv("GROQ_API_KEY")
        if api_key:
            try:
                client = Groq(api_key=api_key)
                wav_data = audio.get_wav_data()
                wav_file = io.BytesIO(wav_data)
                wav_file.name = "speech.wav"  # Groq requires a filename extension

                transcription = client.audio.transcriptions.create(
                    file=wav_file,
                    model="whisper-large-v3",
                    response_format="verbose_json",
                )
                text = transcription.text
                language = getattr(transcription, "language", None)
                print(f"You (Groq-Whisper) [{language}]: {text}")
                return text.strip(), language
            except Exception as groq_err:
                print(f"[STORM STT Groq Warning] {groq_err}. Falling back to Google STT...")

        # Free Fallback: Google Web Speech Recognition (English only reliably)
        text = recognizer.recognize_google(audio)
        print(f"You (Google-Web): {text}")
        return text.strip(), "en"

    except sr.UnknownValueError:
        print("[STORM] Audio unintelligible.")
        return "", None
    except Exception as e:
        print(f"[STORM STT Error] {e}")
        return "", None


def listen_and_transcribe(recognizer, microphone):
    """
    Convenience wrapper kept for backwards compatibility: captures and
    transcribes in one step, without voice verification. Prefer
    capture_audio() + transcribe_audio() directly if you need to verify
    the speaker first.
    Returns a tuple: (text, language_code).
    """
    audio = capture_audio(recognizer, microphone)
    return transcribe_audio(audio)