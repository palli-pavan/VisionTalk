import cv2
import face_recognition
import os
import pickle
import numpy as np

DATASET_DIR = "d:/lsm_final/project/dataset"
ENCODINGS_FILE = os.path.join(DATASET_DIR, "encodings.pickle")

def load_encodings():
    if os.path.exists(ENCODINGS_FILE):
        with open(ENCODINGS_FILE, "rb") as f:
            return pickle.load(f)
    return {"encodings": [], "names": []}

def save_encodings(data):
    if not os.path.exists(DATASET_DIR):
        os.makedirs(DATASET_DIR)
    with open(ENCODINGS_FILE, "wb") as f:
        pickle.dump(data, f)
        
def get_face_locations_and_encodings(rgb_frame):
    """
    Returns (boxes, encodings) for faces in the frame.
    """
    boxes = face_recognition.face_locations(rgb_frame)
    if not boxes:
        return [], []
    encodings = face_recognition.face_encodings(rgb_frame, boxes)
    return boxes, encodings

def match_face(encoding, data, tolerance=0.5):
    """
    Checks if there's a match. Returns the specific name or None.
    """
    if not data["encodings"]:
        return None
        
    matches = face_recognition.compare_faces(data["encodings"], encoding, tolerance=tolerance)
    if True in matches:
        match_idx = matches.index(True)
        return data["names"][match_idx]
    return None

def register_new_user(encoding, name):
    """
    Saves the user permanently to the dataset.
    """
    data = load_encodings()
    data["encodings"].append(encoding)
    data["names"].append(name)
    save_encodings(data)
    print(f"[INFO] User '{name}' successfully registered and saved!")
