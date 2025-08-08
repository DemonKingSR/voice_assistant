import pyttsx3
import speech_recognition as sr
from googletrans import Translator

class Engine:
    def __init__(self):
        self.text_to_speech = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.translator = Translator()

    def listen_and_translate(self):
        with sr.Microphone() as source:
            print("Listening... Speak now.")
            self.recognizer.adjust_for_ambient_noise(source)  # Reduce background noise
            try:
                audio = self.recognizer.listen(source, timeout=5)  # Capture audio input
                detected_text = self.recognizer.recognize_google(audio)  # Convert speech to text
                print(f"Detected: {detected_text}")

                # Translate detected text to English
                translated = self.translator.translate(detected_text, dest='en').text
                print(f"Translated to English: {translated}")

                return translated

            except sr.UnknownValueError:
                print("Could not understand the audio")
                return None
            except sr.RequestError:
                print("Could not request results, check your internet connection")
                return None
            except Exception as e:
                print(f"Error: {e}")
                return None

    def output(self, input_string, mode=1):
        if mode == 1:
            self.text_to_speech.say(input_string)
            self.text_to_speech.runAndWait()
        elif mode == 0:
            print(input_string)

# Create an instance of Engine and use it
engine = Engine()
translated_text = engine.listen_and_translate()

if translated_text:
    engine.output(translated_text, mode=1)  # Speak out the translated text
