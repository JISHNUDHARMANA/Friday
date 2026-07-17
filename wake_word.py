import speech_recognition as sr
import time

def listen_for_wake_word(recognizer, microphone):
    print("Jarvis is listening for wake word ('Jarvis' or 'Hey Jarvis')...")
    
    while True:
        with microphone as source:
            try:
                # Listen for speech with a limit of 2.5 seconds per phrase
                audio = recognizer.listen(source, timeout=None, phrase_time_limit=2.5)
                # Recognize using Google Web Speech (free, no API key required)
                text = recognizer.recognize_google(audio).lower().strip()
                
                print(f"[Wake Word Debug] Heard: '{text}'")
                
                # Check for "jarvis" and common phonetic variations
                if any(word in text for word in ["jarvis", "travis", "jarves", "java", "service", "harvis"]):
                    print("Wake word 'Jarvis' detected!")
                    return True
            except sr.UnknownValueError:
                # Unintelligible noise/speech, keep listening
                continue
            except sr.RequestError as e:
                print(f"[Wake Word Error] Speech API connection error: {e}")
                time.sleep(1)
                continue
            except Exception as e:
                time.sleep(0.5)
                continue
