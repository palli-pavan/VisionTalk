# VisionTalk (GazeFlow) - Eye Gaze Assistive System

VisionTalk (also known as GazeFlow) is an assistive technology platform designed to empower individuals with severe motor disabilities (such as ALS or locked-in syndrome) to communicate and interact with computers using only their eye movements and facial gestures.

## Features

- **Advanced Eye Tracking:** Utilizes MediaPipe's Face Landmarker and OpenCV to accurately track eye pitch, yaw, and calculate the Eye Aspect Ratio (EAR).
- **Fuzzy Logic Blink Detection:** Employs a fuzzy decision system to distinguish between natural blinking and intentional blinks/winks used for selection, analyzing blink duration, stability, and movement variance.
- **Facial Authentication:** Securely authenticates users using facial recognition, allowing personalized profiles and logging.
- **Smart Keyboard Module:** A predictive, glassmorphism-style on-screen keyboard that users can navigate via gaze and select keys via intentional blinking. Features Text-to-Speech (TTS) to speak typed sentences.
- **MCQ Exam Module:** An interactive multiple-choice question interface designed for educational or assessment purposes, fully navigable via eye tracking.
- **Web Interface Launcher:** A Flask-based web dashboard (`app.py`) to easily select and launch the desired modules.

## Project Structure

- `main.py`: The core entry point running the PyGame interface and state machine.
- `app.py`: Flask web application to launch the system.
- `eye_tracking.py`: Handles webcam feed, face meshing, and gaze physics calculation.
- `face_auth.py`: Manages user enrollment and facial recognition.
- `fuzzy_logic.py`: Confidence engine to validate intentional eye gestures.
- `keyboard.py`: The Smart Keyboard user interface module.
- `mcq_exam.py`: The Multiple Choice Question assessment module.
- `utils.py`: Contains helper functions like the Text-to-Speech (TTS) engine.
- `generate_graphs.py` & `generate_project_graphs.py`: Analytics scripts to visualize system accuracy and performance metrics.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/pavan-9550624721/VisionTalk-.git
   cd VisionTalk-
   ```

2. **Install dependencies:**
   Ensure you have Python 3.8+ installed. You will need the following primary libraries:
   ```bash
   pip install opencv-python mediapipe pygame numpy flask face_recognition pyttsx3
   ```
   *(Note: `face_recognition` may require `dlib` to be installed on your system).*

3. **Models:**
   The project requires the `face_landmarker.task` file from MediaPipe, which is already included in the repository.

## Usage

### Method 1: Using the Web Launcher (Recommended)
1. Start the Flask server:
   ```bash
   python app.py
   ```
2. Open your web browser and navigate to `http://localhost:5000`.
3. Select either the **Keyboard** or **Exam** module from the web interface to launch the PyGame application.

### Method 2: Running directly from Command Line
You can bypass the web UI and run the system directly:
```bash
# Launch the Smart Keyboard
python main.py --module keyboard

# Launch the MCQ Exam
python main.py --module exam
```

## How It Works (User Flow)
1. **Authentication State:** The system will attempt to recognize your face. If unrecognized, it will prompt you to register by looking at the camera and typing your name using the gaze keyboard.
2. **Navigation:** Move your eyes up, down, left, or right to move the cursor on the screen.
3. **Selection:** Perform a firm, intentional blink (hold slightly longer than a natural blink) to click or select the currently highlighted key/option.
4. **Exit:** Press the `ESC` key on your physical keyboard to safely terminate the system at any time.
