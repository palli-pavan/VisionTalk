import threading
import queue
from gtts import gTTS
import pygame
import os
import time

class TTSEngine(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.queue = queue.Queue()
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init()
        
        self.start()
        
    def run(self):
        while True:
            text = self.queue.get()
            if text is None:
                break
            try:
                # Generate Google TTS Audio
                tts = gTTS(text=text, lang='en')
                filename = f"temp_audio_{int(time.time()*1000)}.mp3"
                tts.save(filename)
                
                # Play audio using pygame
                pygame.mixer.music.load(filename)
                pygame.mixer.music.play()
                
                # Wait for audio to finish
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
                    
                # Unload and clean up temp file
                pygame.mixer.music.unload()
                if os.path.exists(filename):
                    os.remove(filename)

            except Exception as e:
                print(f"[gTTS Error] {e}")
            finally:
                self.queue.task_done()
                
    def speak(self, text):
        if text and str(text).strip():
            self.queue.put(str(text))

# Global instance
tts_engine = TTSEngine()

def get_center(box):
    """
    Returns the center (x, y) of a bounding box.
    """
    return (box[0] + box[2]) // 2, (box[1] + box[3]) // 2

def is_point_in_box(point, box):
    """
    Checks if a given (x, y) point is inside a [x, y, w, h] box.
    """
    x, y = point
    bx, by, bw, bh = box
    return bx <= x <= bx + bw and by <= y <= by + bh

import cv2
def draw_rounded_rect(img, top_left, bottom_right, color, thickness=1, radius=15):
    """
    Draws a rectangle with rounded corners on an OpenCV image.
    """
    x1, y1 = top_left
    x2, y2 = bottom_right

    # Rect dimensions
    width = x2 - x1
    height = y2 - y1

    # Clamp radius
    radius = min(radius, width // 2, height // 2)

    if thickness < 0:
        # Filled
        cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
        cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
        cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
        cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
        cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
        cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)
    else:
        # Outline
        cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thickness)
        cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thickness)
        cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thickness)
        cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thickness)
        
        cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness)
        cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness)
    return img
