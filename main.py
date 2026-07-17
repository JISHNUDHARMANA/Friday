import os
import sys
from dotenv import load_dotenv
import speech_recognition as sr
from wake_word import listen_for_wake_word
from stt import capture_audio, transcribe_audio
from tts import speak
from brain import get_response
import voice_auth

load_dotenv()

# Initialize speech recognizer and microphone once globally
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.energy_threshold = 300
recognizer.pause_threshold = 0.6  # Response delay tuning
microphone = sr.Microphone()

def handle_command(text, language=None):
    return get_response(text, language=language)

def main():
    print("Calibrating microphone for ambient noise... Please stand by.")
    try:
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=1.0)
        print("Calibration complete.")
    except Exception as e:
        print(f"Microphone calibration warning: {e}. Check your microphone input device.")

    speak("Jarvis is online and standing by, Boss.")
    
    while True:
        try:
            # 1. Wait for wake word to wake up
            listen_for_wake_word(recognizer, microphone)
            
            speak("Yes, Boss?")
            
            # 2. Enter active conversation loop
            active = True
            consecutive_silences = 0
            media_cooldown_active = False
            base_energy_threshold = recognizer.energy_threshold
            
            while active:
                # Capture raw audio first (before spending an API call
                # transcribing it), then verify it's actually the owner's
                # voice before doing anything else with it.
                audio = capture_audio(recognizer, microphone)

                if audio is None:
                    consecutive_silences += 1
                    if consecutive_silences >= 2:
                        speak("Going to standby mode now. Call me when you need me, Sir.")
                        active = False
                    else:
                        speak("I'm still listening, Boss.")
                    continue

                if not voice_auth.verify_owner(audio.get_wav_data()):
                    print("[Jarvis] Voice did not match owner - ignoring command.")
                    # Deliberately no spoken response here: acknowledging an
                    # unrecognized speaker out loud just confirms someone is
                    # being listened to at all. Stay silent and keep listening.
                    continue

                text, detected_language = transcribe_audio(audio)

                if not text:
                    consecutive_silences += 1
                    if consecutive_silences >= 2:
                        speak("Going to standby mode now. Call me when you need me, Sir.")
                        active = False
                    else:
                        speak("I'm still listening, Boss.")
                    continue
                    
                consecutive_silences = 0  # Reset silence counter on success
                print(f"Command [{detected_language}]: {text}")

                if media_cooldown_active:
                    recognizer.dynamic_energy_threshold = True
                    recognizer.energy_threshold = base_energy_threshold
                    media_cooldown_active = False
                
                # Check for sleep or exit commands
                text_lower = text.lower()
                if any(sleep_word in text_lower for sleep_word in ["go to sleep", "sleep", "stop", "bye jarvis", "standby"]):
                    speak("Understood, Boss. Going to standby. Say Jarvis to reactivate.", language=detected_language)
                    active = False
                    break
                    
                if any(exit_word in text_lower for exit_word in ["goodbye", "exit"]):
                    speak("Goodbye, Boss. Jarvis signing off.", language=detected_language)
                    sys.exit(0)
                
                # Detect media-playback commands. Background song audio
                # bleeding into the mic can otherwise get transcribed as a
                # new command. Rather than forcing standby (which means
                # re-saying "Jarvis" every time), temporarily raise the
                # energy threshold so only clearly louder, direct speech
                # registers - background music usually won't clear that bar.
                media_keywords = ["play ", "youtube", "song", "music", "video", "spotify"]
                is_media_command = any(kw in text_lower for kw in media_keywords)

                # Handle and respond
                response = handle_command(text, language=detected_language)
                speak(response, language=detected_language)

                if is_media_command:
                    recognizer.dynamic_energy_threshold = False
                    recognizer.energy_threshold = base_energy_threshold * 3
                    media_cooldown_active = True
                else:
                    media_cooldown_active = False

                print("[Jarvis] Listening for follow-up command...")
                
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as e:
            print(f"[Jarvis Main Loop Error] {e}")
            continue

if __name__ == "__main__":
    main()