import cv2
import time
import threading
import pygame
import numpy as np
import sys

from utils import tts_engine
import face_auth
from eye_tracking import EyeTracker
from fuzzy_logic import FuzzyDecisionSystem
from keyboard import SmartKeyboard
import argparse

# We will import MCQExam later when we build it
try:
    from mcq_exam import MCQExam
except ImportError:
    MCQExam = None

# States
STATE_AUTH = 0
STATE_REGISTER = 1
STATE_KEYBOARD = 2

def cv2_to_pygame(frame_bgr):
    """ Converts an OpenCV BGR image into a pygame surface correctly oriented """
    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    
    # We must rotate 90 degrees counterclockwise to match pygame's x,y system
    # and then flip horizontally to fix the mirroring issue.
    surface = pygame.surfarray.make_surface(np.flipud(np.rot90(rgb)))
    return surface

def main():
    parser = argparse.ArgumentParser(description="GazeFlow Platform")
    parser.add_argument("--module", type=str, choices=["keyboard", "exam"], default="keyboard", help="Which module to launch")
    args = parser.parse_args()

    print("="*50)
    print(f"  GazeFlow Module Launched: {args.module.upper()}")
    print("="*50)
    
    # 1. Init Pygame
    pygame.init()
    screen_info = pygame.display.Info()
    
    # Start fullscreen mode
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Eye Gaze Assistive System")
    screen_w, screen_h = screen.get_size()
    clock = pygame.time.Clock()
    
    # Init Fonts
    try:
        overlay_font = pygame.font.SysFont("segoeui", 24, bold=True)
    except:
        overlay_font = pygame.font.Font(None, 32)
    
    # Init Modules
    tracker = EyeTracker()
    fuzzy_system = FuzzyDecisionSystem()
    
    if args.module == "keyboard":
        active_ui = SmartKeyboard(screen_w, screen_h)
    else:
        if MCQExam:
            active_ui = MCQExam(screen_w, screen_h)
        else:
            print("[ERROR] MCQ Exam module not found. Building it next.")
            sys.exit(1)

    # Initialize Webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Could not open webcam.")
        return

    current_state = STATE_AUTH
    auth_data = face_auth.load_encodings()
    unrecognized_start_time = None
    UNRECOGNIZED_TIMEOUT = 3.0
    pending_encoding = None

    print("[INFO] System Started. Looking for faces...")

    running = True
    while running:
        # 1. PyGame Event Loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False
            elif event.type == pygame.VIDEORESIZE:
                screen_w, screen_h = event.w, event.h
                screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)
                if args.module == "keyboard":
                    active_ui = SmartKeyboard(screen_w, screen_h)
                else:
                    active_ui = MCQExam(screen_w, screen_h)

        # 2. Camera Capture
        ret, frame = cap.read()
        if not ret:
            break
            
        frame = cv2.flip(frame, 1) # Mirror camera naturally
        h, w = frame.shape[:2]
        display_frame = frame.copy()

        # 3. Eye Tracking Physics
        tracking_data = tracker.process_frame(frame)
        selected_key = None
        
        # UI Input interaction
        if current_state in [STATE_REGISTER, STATE_KEYBOARD]:
            if tracking_data and "pitch" in tracking_data and "yaw" in tracking_data:
                active_ui.update_cursor(tracking_data["pitch"], tracking_data["yaw"])
                
            if tracking_data and tracking_data["blink_detected"]:
                duration = tracking_data["blink_duration"]
                stability = tracking_data["stability_time"]
                variance = tracking_data["movement_variance"]
                
                confidence = fuzzy_system.evaluate(duration, stability, variance)
                if confidence > 0.7:
                    selected_key = active_ui.select_current_key()
                    if selected_key == "ESC":
                        running = False

        # Draw 468-point Face Mesh exactly on the display frame natively via OpenCV
        if tracking_data and "landmarks" in tracking_data:
            for lm in tracking_data["landmarks"]:
                x, y = int(lm[0] * w), int(lm[1] * h)
                cv2.circle(display_frame, (x, y), 1, (0, 255, 0), -1)

        # 4. State Machine Rendering layer
        screen.fill((15, 15, 20)) # Dark background
        
        if current_state == STATE_AUTH:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            boxes, encodings = face_auth.get_face_locations_and_encodings(rgb_frame)
            
            cv2.putText(display_frame, "Authenticating user...", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
            
            if len(encodings) > 0:
                encoding = encodings[0]
                box = boxes[0]
                top, right, bottom, left = box
                cv2.rectangle(display_frame, (left, top), (right, bottom), (255, 0, 0), 2)
                
                name = face_auth.match_face(encoding, auth_data)
                
                if name:
                    # Recognized User
                    cv2.putText(display_frame, f"Access Granted: {name}", (left, top-10), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
                    py_frame = cv2_to_pygame(display_frame)
                    py_frame = pygame.transform.scale(py_frame, (screen_w, screen_h))
                    screen.blit(py_frame, (0,0))
                    pygame.display.flip()
                    
                    print(f"[INFO] Welcome back, {name}")
                    tts_engine.speak(f"Welcome back, {name}")
                    pygame.time.delay(2000)
                    current_state = STATE_KEYBOARD
                else:
                    # Unrecognized User
                    cv2.putText(display_frame, "Unknown User", (left, top-10), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
                    if unrecognized_start_time is None:
                        unrecognized_start_time = time.time()
                    elif time.time() - unrecognized_start_time > UNRECOGNIZED_TIMEOUT:
                        pending_encoding = encoding
                        tts_engine.speak("New user detected. Please enter your name using the keyboard, and press ENTER.")
                        if args.module == "keyboard":
                            active_ui.typed_text = ""
                        current_state = STATE_REGISTER
            else:
                unrecognized_start_time = None
                
            if current_state == STATE_AUTH:
                py_frame = cv2_to_pygame(display_frame)
                py_frame = pygame.transform.scale(py_frame, (screen_w, screen_h))
                screen.blit(py_frame, (0,0))
            
        elif current_state == STATE_REGISTER:
            # Scale PIP image (Picture in Picture size = 1/3.5 ratio)
            pip_h, pip_w = int(screen_h/3.5), int(screen_w/3.5)
            pip_frame_cv = cv2.resize(display_frame, (pip_w, pip_h))
            pip_surface = cv2_to_pygame(pip_frame_cv)
            
            # Pass to active ui to draw Glassmorphism layers
            active_ui.draw(screen, pip_surface)
            
            overlay_text = overlay_font.render("REGISTRATION MODE: Enter your name and select ENTER", True, (0, 165, 255))
            screen.blit(overlay_text, (20, 10))
            
            if selected_key == "ENTER":
                if args.module == "keyboard":
                    new_name = active_ui.typed_text.strip()
                else:
                    new_name = f"User_{int(time.time())}"
                    
                if not new_name:
                    new_name = f"User_{int(time.time())}"
                    
                face_auth.register_new_user(pending_encoding, new_name)
                tts_engine.speak(f"{new_name} has been formally registered.")
                auth_data = face_auth.load_encodings()
                if args.module == "keyboard":
                    active_ui.typed_text = ""
                unrecognized_start_time = None
                current_state = STATE_KEYBOARD
            
        elif current_state == STATE_KEYBOARD:
            # Scale PIP image 
            pip_h, pip_w = int(screen_h/3.5), int(screen_w/3.5)
            pip_frame_cv = cv2.resize(display_frame, (pip_w, pip_h))
            pip_surface = cv2_to_pygame(pip_frame_cv)
            
            # Draw UI Glassmorphism
            active_ui.draw(screen, pip_surface)
            
            # Draw telemetry data
            if tracking_data:
                gaze = tracking_data["gaze_direction"]
                is_blinking_now = tracking_data.get("is_blinking", False)
                blink_text = "[-BLINKING-]" if is_blinking_now else ""
                
                info_text = overlay_font.render(f"EAR: {tracking_data['ear']:.2f} | Pitch: {tracking_data['pitch']:.1f} | Yaw: {tracking_data['yaw']:.1f}  {blink_text}", True, (0, 255, 0))
                screen.blit(info_text, (20, 10))
                
        # Update display (Hardware accelerated swap)
        pygame.display.flip()
        clock.tick(60) # High framerate for beautiful interpolation

    cap.release()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
