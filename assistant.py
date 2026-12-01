import os
import subprocess
import webbrowser
from typing import Any, cast

import numpy as np
import pyttsx3
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr

# --- Configuration ---
engine: Any = pyttsx3.init()
voices: Any = engine.getProperty('voices')
if isinstance(voices, list) and len(voices) > 0:
    engine.setProperty('voice', voices[0].id)
engine.setProperty('rate', 170)


def speak(text: str) -> None:
    """Make the assistant speak text."""
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()


def take_command() -> str:
    """Listen for voice commands using sounddevice and speech_recognition."""
    fs = 44100
    seconds = 4  # Duration of recording
    filename = "temp_audio.wav"

    print("Listening... (Speak now)")

    # Record audio
    myrecording = sd.rec(
        int(seconds * fs),
        samplerate=fs,
        channels=1,
        dtype='float32'
    )
    sd.wait()

    # Normalize audio volume safely
    max_val = float(np.max(np.abs(myrecording)))
    if max_val > 0:
        myrecording = myrecording / max_val

    sf.write(filename, myrecording, fs)

    # Recognize audio
    r = sr.Recognizer()
    query = "None"

    try:
        with sr.AudioFile(filename) as source:
            audio_data = r.record(source)

        print("Recognizing...")
        # recognize_google is added dynamically by SpeechRecognition
        recognize_func = getattr(r, "recognize_google", None)
        if callable(recognize_func):
            result = recognize_func(audio_data, language='en-in')
            query = cast(str, result)
        print(f"User said: {query}\n")
    except sr.UnknownValueError:
        print("Could not understand audio...")
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
    except Exception as e:
        print(f"Recognition error: {e}")
    finally:
        # Clean up temporary audio file safely
        try:
            if os.path.exists(filename):
                os.remove(filename)
        except OSError:
            pass

    return query.lower()


# --- Main Application Loop ---
if __name__ == "__main__":
    speak("System activated. How can I help you?")

    while True:
        query = take_command()

        if 'hello' in query or 'hey' in query:
            speak("Hello! How are you?")

        elif 'open youtube' in query:
            speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com")

        elif 'open google' in query:
            speak("Opening Google")
            webbrowser.open("https://www.google.com")

        elif 'open desktop' in query:
            speak("Opening Desktop")
            try:
                desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
                if hasattr(os, "startfile"):
                    os.startfile(desktop_path)
                else:
                    subprocess.run(["explorer.exe", desktop_path])
            except Exception as e:
                speak("I couldn't open the desktop.")
                print(e)

        elif 'lock screen' in query:
            speak("Locking the screen")
            subprocess.run("rundll32.exe user32.dll,LockWorkStation")

        elif 'exit' in query or 'stop' in query:
            speak("Goodbye! Have a nice day.")
            break
