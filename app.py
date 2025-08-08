from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, jsonify
import os
import subprocess
import sys

app = Flask(__name__)
app.secret_key = "your_secret_key"

UPLOAD_FOLDER = "uploads"
LOG_FILE = "voice_assistant_log.txt"
ALLOWED_EXTENSIONS = {'ppt', 'pptx'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    """Checks if the file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Simplified output mapping for a friendlier chat interface
SIMPLIFIED_OUTPUT = {
    "Opening PowerPoint presentation": "Opening your slides!",
    "Listening for a command": "Waiting for you to speak...",
    "Command received": "Got your command!",
    "Could not understand the command": "Oops, didn’t catch that!",
    "Exiting the voice assistant": "Shutting down now!",
    "Moving to the next slide": "Next slide, here we go!",
    "Returning to the previous slide": "Back to the last slide!",
    "Reading slide title": "Reading the title for you!",
    "Reading slide content": "Reading the slide out loud!",
    "Highlighting the title": "Making the title pop!",
}

@app.route('/')
def home():
    """Renders the home page with a list of uploaded files."""
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    return render_template('index.html', files=files)

@app.route('/about')
def about():
    """Renders the about page."""
    return render_template('about.html')

@app.route('/features')
def features():
    """Renders the features page."""
    return render_template('features.html')

@app.route('/contact')
def contact():
    """Renders the contact page."""
    return render_template('contact.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handles file uploads."""
    if 'file' not in request.files:
        flash('No file part')
        return redirect(url_for('home'))
    
    file = request.files['file']
    if file.filename == '':
        flash('No selected file')
        return redirect(url_for('home'))

    if file and allowed_file(file.filename):
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        flash(f"File {filename} uploaded successfully!")
    else:
        flash('Invalid file type. Only .ppt or .pptx files are allowed.')
    
    return redirect(url_for('home'))

@app.route('/download/<filename>')
def download_file(filename):
    """Provides a file for download."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

@app.route('/start_voice_assistant/<filename>')
def start_voice_assistant(filename):
    """Starts the voice assistant as a separate process."""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    abs_filepath = os.path.abspath(filepath)
    
    if os.path.exists(abs_filepath):
        try:
            # For a production environment, consider more robust process management,
            # such as using Celery or RQ for background tasks.
            subprocess.Popen([sys.executable, 'main.py', abs_filepath])
            flash(f"Voice assistant started for {filename}. Check the chatbox below for updates!")
        except Exception as e:
            flash(f"Error starting voice assistant: {str(e)}")
    else:
        flash(f"File {filename} not found at {abs_filepath}.")
        
    return redirect(url_for('home'))

@app.route('/delete/<filename>', methods=['POST'])
def delete_file(filename):
    """Deletes an uploaded file."""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        flash(f"File {filename} deleted successfully.")
    else:
        flash(f"File {filename} not found.")
    
    return redirect(url_for('home'))

@app.route('/get_chat_output')
def get_chat_output():
    """Retrieves the latest chat output from the log file."""
    try:
        with open(LOG_FILE, 'r') as f:
            # Reading the last few lines is more efficient than reading the whole file.
            lines = f.readlines()[-5:]
        
        simplified_lines = [SIMPLIFIED_OUTPUT.get(line.strip(), line.strip()) for line in lines]
        return jsonify({"messages": simplified_lines})
    except FileNotFoundError:
        return jsonify({"messages": ["Chat is starting..."]})
    except Exception:
        return jsonify({"messages": ["Error reading chat log."]})

if __name__ == '__main__':
    app.run(debug=True)