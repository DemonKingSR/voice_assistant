import sys
import os
import speech_recognition as sr
import re
from PPT_Controls import PPTControl
from PPT_Highlighters import PPTHighlighter
from PPTReaderSimplified import PPTReaderSimplified
from Command_Manager import match_command, add_command, delete_command, clear_all_commands
from Accessing_Project import Engine
from Noise_Cancellation import reduce_noise

LOG_FILE = "voice_assistant_log.txt"

def log_output(message):
    """Appends a message to the log file."""
    with open(LOG_FILE, 'a') as f:
        f.write(f"{message}\n")

class VoiceAssistant:
    def __init__(self, filepath=None):
        self.ppt_control = PPTControl()
        self.ppt_highlighter = PPTHighlighter(self.ppt_control)
        self.ppt_reader = PPTReaderSimplified(self.ppt_control)
        self.engine = Engine()
        self.mode = 1  # 1 for active, 0 for silent
        self.recognizer = sr.Recognizer()
        self.filepath = filepath

        self.commands = {
            "open_ppt": self.open_presentation,
            "close_ppt": self.close_presentation,
            "start_presentation": self.start_presentation,
            "end_presentation": self.end_presentation,
            "next_slide": self.next_slide,
            "previous_slide": self.previous_slide,
            "go_to_slide": self.go_to_slide,
            "highlight_title": self.highlight_title,
            "highlight_lines": self.highlight_lines,
            "highlight_word": self.highlight_word,
            "read_title": self.read_title,
            "read_slide": self.read_slide_content,
            "active_mode": self.activate_mode,
            "silent_mode": self.silence_mode,
        }

    def start(self):
        """Starts the main loop of the voice assistant."""
        if self.filepath:
            self.open_presentation(self.filepath)
        
        self.run()

    def run(self):
        """The main loop to listen for and process commands."""
        while True:
            command = self.listen_for_command()
            if not command:
                continue

            if "exit" in command:
                self.handle_output("Exiting the voice assistant. Goodbye!")
                self.ppt_control.close_ppt()
                break
            
            self.process_command(command)

    def listen_for_command(self):
        """Listens for a voice command and returns it as text."""
        with sr.Microphone() as source:
            self.handle_output("Listening for a command...")
            audio = self.recognizer.listen(source)
            try:
                cleaned_audio = reduce_noise(audio.get_wav_data())
                command = self.recognizer.recognize_google(
                    sr.AudioData(cleaned_audio, source.SAMPLE_RATE, source.SAMPLE_WIDTH)
                ).lower()
                self.handle_output(f"Command received: {command}")
                return command
            except sr.UnknownValueError:
                self.handle_output("Could not understand the command. Please try again.")
            except sr.RequestError as e:
                self.handle_output(f"Speech recognition error: {e}")
            return None

    def process_command(self, command):
        """Matches a command to an action and executes it."""
        action = match_command(command)
        if action in self.commands:
            self.commands[action](command)
        elif "add command" in command:
            self.add_new_command(command)
        elif "delete command" in command:
            self.delete_existing_command(command)
        elif "clear all commands" in command:
            clear_all_commands()
            self.handle_output("All custom commands have been cleared.")
        else:
            self.handle_output(f"Command '{command}' not recognized.")

    def handle_output(self, message):
        """Outputs a message through the engine and logs it."""
        self.engine.output(message, self.mode)
        log_output(message)

    def open_presentation(self, command_or_path):
        """Opens a PowerPoint presentation."""
        path = self.filepath if self.filepath else input("Enter the path to the PPT file: ")
        abs_filepath = os.path.abspath(path)
        if not os.path.exists(abs_filepath):
            self.handle_output(f"Error: File not found at {abs_filepath}")
            return
        try:
            self.handle_output("Opening PowerPoint presentation...")
            self.ppt_control.open_ppt(abs_filepath)
        except Exception as e:
            self.handle_output(f"Error opening file: {e}")

    def close_presentation(self, command=None):
        self.handle_output("Closing PowerPoint presentation...")
        self.ppt_control.close_ppt()

    def start_presentation(self, command=None):
        self.handle_output("Starting the presentation.")
        self.ppt_control.start_presentation()

    def end_presentation(self, command=None):
        self.handle_output("Ending the presentation.")
        self.ppt_control.close_presentation()

    def next_slide(self, command=None):
        self.handle_output("Moving to the next slide.")
        self.ppt_control.next_slide()

    def previous_slide(self, command=None):
        self.handle_output("Returning to the previous slide.")
        self.ppt_control.previous_slide()

    def go_to_slide(self, command):
        try:
            slide_number = int(re.findall(r'\d+', command)[0])
            self.handle_output(f"Going to slide {slide_number}.")
            self.ppt_control.go_to_slide(slide_number)
        except (ValueError, IndexError):
            self.handle_output("Invalid slide number. Please provide a valid number.")

    def highlight_title(self, command=None):
        self.handle_output("Highlighting the title of the current slide...")
        self.ppt_highlighter.highlight_title()

    def highlight_lines(self, command):
        try:
            line_number = int(re.findall(r'\d+', command)[0])
            self.handle_output(f"Highlighting line {line_number}...")
            self.ppt_highlighter.highlight_lines(line_number)
        except (ValueError, IndexError):
            self.handle_output("Invalid line number. Please specify a valid number to highlight.")

    def highlight_word(self, command):
        parts = command.split("highlight word ")
        if len(parts) > 1:
            word = parts[1].strip()
            self.handle_output(f"Highlighting occurrences of the word '{word}'...")
            self.ppt_highlighter.highlight_word(word)
        else:
            self.handle_output("Please specify a word to highlight.")

    def read_title(self, command=None):
        self.handle_output("Reading slide title.")
        title = self.ppt_reader.read_slide_title()
        self.handle_output(f"Title: {title}")

    def read_slide_content(self, command=None):
        self.handle_output("Reading slide content.")
        content = self.ppt_reader.read_slide_content()
        self.handle_output(f"Slide content: {' '.join(content) if isinstance(content, list) else content}")

    def activate_mode(self, command=None):
        self.mode = 1
        self.handle_output("Switching to active mode.")

    def silence_mode(self, command=None):
        self.mode = 0
        self.handle_output("Switching to silent mode.")
    
    def add_new_command(self, command):
        parts = command.split("add command ")
        if len(parts) > 1:
            command_to_add = parts[1]
            category = match_command(command_to_add)
            if category:
                add_command(command_to_add, category)
                self.handle_output(f"Added command '{command_to_add}' to category '{category}'.")
            else:
                self.handle_output(f"Command '{command_to_add}' not recognized.")

    def delete_existing_command(self, command):
        parts = command.split("delete command ")
        if len(parts) > 1:
            command_to_delete = parts[1]
            category = match_command(command_to_delete)
            if category:
                delete_command(command_to_delete, category)
                self.handle_output(f"Deleted command '{command_to_delete}' from category '{category}'.")
            else:
                self.handle_output(f"Command '{command_to_delete}' not recognized.")


if __name__ == "__main__":
    # Clear log file on startup
    open(LOG_FILE, 'w').close()
    
    filepath = sys.argv[1] if len(sys.argv) > 1 else None
    assistant = VoiceAssistant(filepath)
    assistant.start()