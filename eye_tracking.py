import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import time
import os

class EyeTracker:
    def __init__(self):
        # MediaPipe Tasks API for FaceLandmarker
        base_options = python.BaseOptions(model_asset_path='face_landmarker.task')
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=True,
            num_faces=1
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)
        # EAR thresholds based on empirical testing with FaceLandmarker
        self.EAR_THRESHOLD = 0.23
        self.CONSECUTIVE_FRAMES = 2
        
        self.blink_counter = 0
        self.is_blinking = False
        self.blink_start_time = 0
        self.last_blink_duration = 0
        self.last_blink_detected_flag = False
        
        self.gaze_history = []
        self.gaze_stable_start = time.time()
        self.current_gaze = "CENTER"
        self.stable_gaze = "CENTER"

        self.iris_history = []
        self.last_row_change_time = 0
        self.row_change_cooldown = 1.0

    def get_ear(self, landmarks, eye_indices, iw, ih):
        pts = [(landmarks[i].x * iw, landmarks[i].y * ih) for i in eye_indices]
        
        v1 = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
        v2 = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
        h = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
        
        if h == 0:
            return 0
        ear = (v1 + v2) / (2.0 * h)
        return ear

    def process_frame(self, frame):
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        detection_result = self.detector.detect(mp_image)
        
        blink_just_completed = False
        duration = 0
        variance = 0
        gaze_output = "CENTER"
        stability_time = 0.0
        
        if detection_result.face_landmarks:
            landmarks = detection_result.face_landmarks[0]
            
            # Left and Right eye indices
            left_eye_indices = [33, 160, 158, 133, 153, 144]
            right_eye_indices = [362, 385, 387, 263, 373, 380]
            
            left_ear = self.get_ear(landmarks, left_eye_indices, w, h)
            right_ear = self.get_ear(landmarks, right_eye_indices, w, h)
            avg_ear = (left_ear + right_ear) / 2.0
            
            if avg_ear < self.EAR_THRESHOLD:
                self.blink_counter += 1
                if not self.is_blinking and self.blink_counter >= self.CONSECUTIVE_FRAMES:
                    self.is_blinking = True
                    self.blink_start_time = time.time()
            else:
                if self.is_blinking:
                    duration = (time.time() - self.blink_start_time) * 1000
                    self.last_blink_duration = duration
                    blink_just_completed = True
                self.is_blinking = False
                self.blink_counter = 0

            # 468 = Left Iris Center, 473 = Right Iris Center
            left_iris = (landmarks[468].x * w, landmarks[468].y * h)
            right_iris = (landmarks[473].x * w, landmarks[473].y * h)
            avg_iris_x = (left_iris[0] + right_iris[0]) / 2.0
            avg_iris_y = (left_iris[1] + right_iris[1]) / 2.0
            
            self.iris_history.append((avg_iris_x, avg_iris_y))
            if len(self.iris_history) > 10:
                self.iris_history.pop(0)
            
            if len(self.iris_history) > 2:
                xs = [p[0] for p in self.iris_history]
                ys = [p[1] for p in self.iris_history]
                variance = np.std(xs) + np.std(ys)
            
            # Use points for eye bounding box to find UP or DOWN
            left_top = landmarks[159].y * h
            left_bottom = landmarks[145].y * h
            eye_height = left_bottom - left_top
            
            if eye_height > 0:
                relative_y = (left_iris[1] - left_top) / eye_height
                if relative_y < 0.40:
                    raw_gaze = "UP"
                elif relative_y > 0.60:
                    raw_gaze = "DOWN"
                else:
                    raw_gaze = "CENTER"
            else:
                raw_gaze = "CENTER"
                
            self.gaze_history.append(raw_gaze)
            if len(self.gaze_history) > 5:
                self.gaze_history.pop(0)
                
            most_common = max(set(self.gaze_history), key=self.gaze_history.count)
            
            if most_common != self.current_gaze:
                self.current_gaze = most_common
                self.gaze_stable_start = time.time()
                
            stability_time = time.time() - self.gaze_stable_start
            if stability_time >= 0.3:
                self.stable_gaze = self.current_gaze
                if self.stable_gaze in ["UP", "DOWN"]:
                    if time.time() - self.last_row_change_time > self.row_change_cooldown:
                        gaze_output = self.stable_gaze
                        self.last_row_change_time = time.time()
                    else:
                        gaze_output = "CENTER"
            
            # Face Pose Extraction
            pitch, yaw = 0.0, 0.0
            if detection_result.facial_transformation_matrixes:
                matrix = detection_result.facial_transformation_matrixes[0]
                # Assuming standard OpenCV camera projection format
                # Extract Euler angles from the rotation matrix
                import math
                r11, r12, r13, _ = matrix[0]
                r21, r22, r23, _ = matrix[1]
                r31, r32, r33, _ = matrix[2]
                
                sy = math.sqrt(r11 * r11 + r21 * r21)
                singular = sy < 1e-6
                
                if not singular:
                    x = math.atan2(r32, r33) # Pitch
                    y = math.atan2(-r31, sy) # Yaw
                    z = math.atan2(r21, r11) # Roll
                else:
                    x = math.atan2(-r23, r22)
                    y = math.atan2(-r31, sy)
                    z = 0
                
                # Convert to degrees
                pitch = x * (180.0 / math.pi)
                yaw   = y * (180.0 / math.pi)

            return {
                "blink_detected": blink_just_completed,
                "is_blinking": self.is_blinking,
                "blink_duration": duration if blink_just_completed else 0,
                "gaze_direction": gaze_output,
                "stability_time": stability_time,
                "movement_variance": variance,
                "ear": avg_ear,
                "pitch": pitch,
                "yaw": yaw,
                "landmarks": [(lm.x, lm.y) for lm in landmarks]
            }
            
        return None
