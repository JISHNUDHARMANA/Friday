"""
enroll_voice.py
Run this once (and re-run any time you want to re-enroll, e.g. if
recognition seems off) to record your voice and save it as the owner
voiceprint that Jarvis will check every command against.

Usage: python enroll_voice.py
"""
import speech_recognition as sr
from voice_auth import enroll_owner

NUM_SAMPLES = 4
PHRASES_TO_SAY = [
    "Jarvis, what is the weather today",
    "Open my browser and search for something",
    "Play some music for me",
    "This is my voice, please remember it",
]


def main():
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()

    print("=== Jarvis Voice Enrollment ===")
    print(f"You'll be asked to say {NUM_SAMPLES} short phrases so Jarvis can learn your voice.")
    print("Speak clearly and naturally, in a quiet room if possible.\n")

    with microphone as source:
        print("Calibrating for ambient noise...")
        recognizer.adjust_for_ambient_noise(source, duration=1.0)

    samples = []
    for i in range(NUM_SAMPLES):
        phrase = PHRASES_TO_SAY[i % len(PHRASES_TO_SAY)]
        input(f"\n[{i+1}/{NUM_SAMPLES}] Press Enter, then say: \"{phrase}\"")
        with microphone as source:
            print("Listening...")
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=6)
        samples.append(audio.get_wav_data())
        print("Captured.")

    print("\nProcessing and saving voiceprint...")
    enroll_owner(samples)
    print("Done! Jarvis will now only respond to this voice.")
    print("Re-run this script any time to re-enroll (e.g. if your mic/voice changes).")


if __name__ == "__main__":
    main()
