# Smart Vehicle Face Unlock & Drowsiness Detection System

import tkinter as tk
from tkinter import messagebox, ttk
import cv2
import os
import numpy as np
import pickle
import sqlite3
import csv
from datetime import datetime
from PIL import Image, ImageTk
from sklearn.neighbors import KNeighborsClassifier
import dlib
from imutils import face_utils
from scipy.spatial import distance as dist
import time
import threading
import platform

# --- Face Cascade ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- Voice Feedback (Cross-platform) ---
def speak(text):
    try:
        if platform.system() == "Windows":
            from win32com.client import Dispatch
            speaker = Dispatch("SAPI.SpVoice")
            speaker.Speak(text)
        else:
            # For Linux/Mac - using espeak or similar
            os.system(f'echo "{text}" | festival --tts 2>/dev/null || echo "{text}"')
    except Exception as e:
        print(f"[!] Voice not supported: {text}")

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect("vehicle_data.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS vehicle_owners
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  car_model TEXT,
                  car_number TEXT,
                  phone TEXT,
                  registration_time TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS unlock_logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  unlock_time TEXT)''')
    conn.commit()
    conn.close()

# --- Registration Form Popup ---
def open_registration_form():
    def register_user():
        name = name_var.get().strip()
        car_model = car_model_var.get().strip()
        car_number = car_number_var.get().strip()
        phone = phone_var.get().strip()
        
        if not all([name, car_model, car_number, phone]):
            messagebox.showwarning("Input Error", "Please fill all fields.")
            return
        
        # Check if user already exists
        conn = sqlite3.connect("vehicle_data.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM vehicle_owners WHERE name = ?", (name,))
        if cursor.fetchone():
            messagebox.showwarning("User Exists", f"User {name} is already registered.")
            conn.close()
            return
        conn.close()
        
        # Capture face data
        capture_face_data(name, car_model, car_number, phone, reg_window)
    
    # Registration form window
    reg_window = tk.Toplevel(window)
    reg_window.title("Vehicle Owner Registration")
    reg_window.geometry("400x350")
    reg_window.resizable(False, False)
    
    # Make it modal
    reg_window.grab_set()
    
    # Form fields
    tk.Label(reg_window, text="Vehicle Owner Registration", font=("Arial", 16, "bold")).pack(pady=10)
    
    # Name
    tk.Label(reg_window, text="Owner Name:", font=("Arial", 12)).pack(pady=5)
    name_var = tk.StringVar()
    tk.Entry(reg_window, textvariable=name_var, font=("Arial", 12), width=30).pack(pady=5)
    
    # Car Model
    tk.Label(reg_window, text="Car Model:", font=("Arial", 12)).pack(pady=5)
    car_model_var = tk.StringVar()
    tk.Entry(reg_window, textvariable=car_model_var, font=("Arial", 12), width=30).pack(pady=5)
    
    # Car Number
    tk.Label(reg_window, text="Car Number:", font=("Arial", 12)).pack(pady=5)
    car_number_var = tk.StringVar()
    tk.Entry(reg_window, textvariable=car_number_var, font=("Arial", 12), width=30).pack(pady=5)
    
    # Phone
    tk.Label(reg_window, text="Phone Number:", font=("Arial", 12)).pack(pady=5)
    phone_var = tk.StringVar()
    tk.Entry(reg_window, textvariable=phone_var, font=("Arial", 12), width=30).pack(pady=5)
    
    # Register button
    tk.Button(reg_window, text="📸 Start Face Registration", command=register_user, 
             font=("Arial", 12), bg="#4CAF50", fg="white", width=25).pack(pady=20)

def capture_face_data(name, car_model, car_number, phone, reg_window):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Camera Error", "Could not access camera.")
        return
    
    data = []
    sample_count = 0
    target_samples = 300
    
    messagebox.showinfo("Instructions", 
                       f"Face registration for {name}\n\n"
                       "Instructions:\n"
                       "• Look directly at the camera\n"
                       "• Move your head slightly in different angles\n"
                       "• Keep your face visible in the green rectangle\n"
                       "• Press ESC to cancel\n\n"
                       f"Target: {target_samples} samples")
    
    while sample_count < target_samples:
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for x, y, w, h in faces:
            # Ensure crop coordinates are within frame bounds
            x1 = max(x, 0)
            y1 = max(y, 0)
            x2 = min(x + w, frame.shape[1])
            y2 = min(y + h, frame.shape[0])
            
            face_crop = gray[y1:y2, x1:x2]
            if face_crop.size == 0:
                continue
                
            face = cv2.resize(face_crop, (100, 100))
            data.append(face.flatten())
            sample_count += 1
            
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, f"Samples: {sample_count}/{target_samples}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, name, (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        cv2.imshow("Face Registration", frame)
        if cv2.waitKey(1) == 27:  # ESC key
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    if sample_count < target_samples:
        messagebox.showerror("Registration Failed", 
                           f"Could not collect enough samples. Got {sample_count}/{target_samples}")
        return
    
    # Save face data
    X, y = [], []
    if os.path.exists("vehicle_faces.pkl"):
        with open("vehicle_faces.pkl", "rb") as f:
            X, y = pickle.load(f)
    
    X.extend(data)
    y.extend([name] * len(data))
    
    with open("vehicle_faces.pkl", "wb") as f:
        pickle.dump((X, y), f)
    
    # Save to database
    conn = sqlite3.connect("vehicle_data.db")
    conn.execute("INSERT INTO vehicle_owners VALUES (NULL, ?, ?, ?, ?, ?)", 
                (name, car_model, car_number, phone, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    
    reg_window.destroy()
    messagebox.showinfo("Success", f"{name} registered successfully with {sample_count} face samples!")
    speak(f"Registration completed for {name}")

# --- Face Recognition for Unlock ---
def unlock_vehicle():
    if not os.path.exists("vehicle_faces.pkl"):
        messagebox.showwarning("No Data", "No registered users found. Please register first.")
        return
    
    with open("vehicle_faces.pkl", "rb") as f:
        X, y = pickle.load(f)
    
    model = KNeighborsClassifier(n_neighbors=5)
    model.fit(X, y)
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Camera Error", "Could not access camera.")
        return
    
    recognized_name = None
    confidence_threshold = 0.6
    recognition_frames = 0
    required_frames = 10  # Need consistent recognition for 10 frames
    
    messagebox.showinfo("Vehicle Unlock", 
                       "Position your face in front of the camera\n"
                       "Press ESC to cancel")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for x, y, w, h in faces:
            x1 = max(x, 0)
            y1 = max(y, 0)
            x2 = min(x + w, frame.shape[1])
            y2 = min(y + h, frame.shape[0])
            
            face_crop = gray[y1:y2, x1:x2]
            if face_crop.size == 0:
                continue
                
            face = cv2.resize(face_crop, (100, 100)).flatten().reshape(1, -1)
            
            # Get prediction and confidence
            prediction = model.predict(face)[0]
            probabilities = model.predict_proba(face)[0]
            confidence = max(probabilities)
            
            if confidence > confidence_threshold:
                if prediction == recognized_name:
                    recognition_frames += 1
                else:
                    recognized_name = prediction
                    recognition_frames = 1
                
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, f"{prediction} ({confidence:.2f})", 
                           (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(frame, f"Frames: {recognition_frames}/{required_frames}", 
                           (x, y + h + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                if recognition_frames >= required_frames:
                    break
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                cv2.putText(frame, "Unknown", (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                recognition_frames = 0
        
        cv2.putText(frame, "Vehicle Unlock System", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.imshow("Vehicle Unlock", frame)
        
        if cv2.waitKey(1) == 27:  # ESC key
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    if recognition_frames >= required_frames and recognized_name:
        # Log the unlock
        conn = sqlite3.connect("vehicle_data.db")
        conn.execute("INSERT INTO unlock_logs VALUES (NULL, ?, ?)", 
                    (recognized_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        
        messagebox.showinfo("Vehicle Unlocked", f"Welcome {recognized_name}!\nVehicle unlocked successfully.")
        speak(f"Car unlocked. Welcome {recognized_name}. Safe driving!")
    else:
        messagebox.showwarning("Access Denied", "Face not recognized or insufficient confidence.")
        speak("Access denied. Face not recognized.")

# --- Drowsiness Detection System ---
def start_drowsiness_detection():
    # Check if dlib predictor file exists
    if not os.path.exists("shape_predictor_68_face_landmarks.dat"):
        messagebox.showerror("Missing File", 
                           "shape_predictor_68_face_landmarks.dat not found.\n"
                           "Please download it from dlib's website.")
        return
    
    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
    
    # Eye landmarks indices
    (lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
    (rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Camera Error", "Could not access camera.")
        return
    
    # Drowsiness detection parameters
    EYE_AR_THRESH = 0.25
    EYE_AR_CONSEC_FRAMES = 20
    COUNTER = 0
    ALARM_ON = False
    last_alarm_time = 0
    alarm_count = 0
    max_alarms = 5
    alarm_interval = 60  # 1 minute
    
    messagebox.showinfo("Drowsiness Detection", 
                       "Drowsiness detection started.\n"
                       "Position yourself in front of the camera.\n"
                       "Press ESC to stop.")
    
    def sound_drowsiness_alarm():
        nonlocal alarm_count, last_alarm_time
        current_time = time.time()
        
        if current_time - last_alarm_time >= alarm_interval and alarm_count < max_alarms:
            speak("Drowsiness detected. Please stay alert.")
            alarm_count += 1
            last_alarm_time = current_time
            print(f"Alarm {alarm_count}/{max_alarms} triggered")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rects = detector(gray)
        
        for rect in rects:
            shape = predictor(gray, rect)
            shape = face_utils.shape_to_np(shape)
            
            leftEye = shape[lStart:lEnd]
            rightEye = shape[rStart:rEnd]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            
            ear = (leftEAR + rightEAR) / 2.0
            
            # Draw eye contours
            leftEyeHull = cv2.convexHull(leftEye)
            rightEyeHull = cv2.convexHull(rightEye)
            cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
            cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)
            
            # Check for drowsiness
            if ear < EYE_AR_THRESH:
                COUNTER += 1
                if COUNTER >= EYE_AR_CONSEC_FRAMES:
                    if not ALARM_ON:
                        ALARM_ON = True
                        threading.Thread(target=sound_drowsiness_alarm, daemon=True).start()
                    
                    cv2.putText(frame, "DROWSINESS ALERT!", (10, 60),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                COUNTER = 0
                ALARM_ON = False
            
            # Display EAR value
            cv2.putText(frame, f"EAR: {ear:.2f}", (300, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame, f"Alarms: {alarm_count}/{max_alarms}", (300, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        cv2.putText(frame, "Drowsiness Detection Active", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Drowsiness Detection", frame)
        
        if cv2.waitKey(1) == 27:  # ESC key
            break
    
    cap.release()
    cv2.destroyAllWindows()
    messagebox.showinfo("Detection Stopped", "Drowsiness detection stopped.")

def eye_aspect_ratio(eye):
    # Compute the euclidean distances between the two sets of vertical eye landmarks
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    # Compute the euclidean distance between the horizontal eye landmarks
    C = dist.euclidean(eye[0], eye[3])
    # Compute the eye aspect ratio
    ear = (A + B) / (2.0 * C)
    return ear

# --- Admin Functions ---
def show_registered_users():
    conn = sqlite3.connect("vehicle_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, car_model, car_number, phone, registration_time FROM vehicle_owners")
    data = cursor.fetchall()
    conn.close()
    
    if not data:
        messagebox.showinfo("No Data", "No registered users found.")
        return
    
    # Create window to display data
    users_window = tk.Toplevel(window)
    users_window.title("Registered Vehicle Owners")
    users_window.geometry("800x400")
    
    # Create treeview
    columns = ("Name", "Car Model", "Car Number", "Phone", "Registered At")
    tree = ttk.Treeview(users_window, columns=columns, show="headings", height=15)
    
    # Define headings
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)
    
    # Insert data
    for row in data:
        tree.insert("", tk.END, values=row)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(users_window, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    # Pack elements
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

def show_unlock_logs():
    conn = sqlite3.connect("vehicle_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, unlock_time FROM unlock_logs ORDER BY unlock_time DESC")
    data = cursor.fetchall()
    conn.close()
    
    if not data:
        messagebox.showinfo("No Data", "No unlock logs found.")
        return
    
    # Create CSV file
    with open("unlock_log.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Unlock Time"])
        writer.writerows(data)
    
    # Create window to display data
    logs_window = tk.Toplevel(window)
    logs_window.title("Vehicle Unlock Logs")
    logs_window.geometry("600x400")
    
    # Create treeview
    columns = ("Name", "Unlock Time")
    tree = ttk.Treeview(logs_window, columns=columns, show="headings", height=15)
    
    # Define headings
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=200)
    
    # Insert data
    for row in data:
        tree.insert("", tk.END, values=row)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(logs_window, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    # Pack elements
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    messagebox.showinfo("CSV Export", "Unlock logs exported to unlock_log.csv")

# --- Main Application ---
def main():
    global window
    
    # Initialize database
    init_db()
    
    # Create main window
    window = tk.Tk()
    window.title("Smart Vehicle Face Unlock & Drowsiness Detection System")
    window.geometry("700x600")
    window.resizable(False, False)
    
    # Main title
    title_label = tk.Label(window, text="🚗 Smart Vehicle Security System 🚗", 
                          font=("Arial", 18, "bold"), fg="#2E86AB")
    title_label.pack(pady=20)
    
    # Subtitle
    subtitle_label = tk.Label(window, text="Face Recognition • Drowsiness Detection • Access Control", 
                             font=("Arial", 12), fg="#666666")
    subtitle_label.pack(pady=5)
    
    # Main frame for buttons
    main_frame = tk.Frame(window)
    main_frame.pack(pady=30, padx=50, fill="both", expand=True)
    
    # Button style configuration
    button_config = {
        "font": ("Arial", 12, "bold"),
        "width": 35,
        "height": 2,
        "relief": "raised",
        "bd": 3
    }
    
    # Registration section
    reg_frame = tk.LabelFrame(main_frame, text="Registration", font=("Arial", 14, "bold"), 
                             fg="#2E86AB", padx=10, pady=10)
    reg_frame.pack(fill="x", pady=10)
    
    tk.Button(reg_frame, text="📝 Register New Vehicle Owner", 
             command=open_registration_form, bg="#4CAF50", fg="white", 
             **button_config).pack(pady=5)
    
    # Vehicle Access section
    access_frame = tk.LabelFrame(main_frame, text="Vehicle Access", font=("Arial", 14, "bold"), 
                                fg="#2E86AB", padx=10, pady=10)
    access_frame.pack(fill="x", pady=10)
    
    tk.Button(access_frame, text="🔓 Unlock Vehicle", 
             command=unlock_vehicle, bg="#2196F3", fg="white", 
             **button_config).pack(pady=5)
    
    # Safety section
    safety_frame = tk.LabelFrame(main_frame, text="Safety Features", font=("Arial", 14, "bold"), 
                                fg="#2E86AB", padx=10, pady=10)
    safety_frame.pack(fill="x", pady=10)
    
    tk.Button(safety_frame, text="😴 Start Drowsiness Detection", 
             command=start_drowsiness_detection, bg="#FF9800", fg="white", 
             **button_config).pack(pady=5)
    
    # Admin section
    admin_frame = tk.LabelFrame(main_frame, text="Administration", font=("Arial", 14, "bold"), 
                               fg="#2E86AB", padx=10, pady=10)
    admin_frame.pack(fill="x", pady=10)
    
    tk.Button(admin_frame, text="👥 View Registered Users", 
             command=show_registered_users, bg="#9C27B0", fg="white", 
             **button_config).pack(pady=3)
    
    tk.Button(admin_frame, text="📊 View Unlock History", 
             command=show_unlock_logs, bg="#607D8B", fg="white", 
             **button_config).pack(pady=3)
    
    # Footer
    footer_label = tk.Label(window, text="Press ESC in any camera window to cancel operation", 
                           font=("Arial", 10), fg="#888888")
    footer_label.pack(side="bottom", pady=10)
    
    # Start the GUI
    window.mainloop()

if __name__ == "__main__":
    main()