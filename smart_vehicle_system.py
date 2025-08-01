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
import subprocess
import platform

# --- Face Cascade ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- Voice Feedback (Linux Compatible) ---
def speak(text):
    try:
        if platform.system() == "Windows":
            from win32com.client import Dispatch
            speaker = Dispatch("SAPI.SpVoice")
            speaker.Speak(text)
        elif platform.system() == "Linux":
            # Use espeak for Linux
            subprocess.run(['espeak', text], check=False, capture_output=True)
        else:
            print(f"[Voice]: {text}")
    except Exception as e:
        print(f"[Voice]: {text}")

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect("vehicle_data.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS vehicle_owners
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  owner_name TEXT,
                  car_model TEXT,
                  car_number TEXT,
                  phone_number TEXT,
                  registration_time TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS unlock_logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  owner_name TEXT,
                  car_number TEXT,
                  unlock_time TEXT)''')
    conn.commit()
    conn.close()

# --- Registration Form ---
class RegistrationForm:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Vehicle Owner Registration")
        self.window.geometry("500x600")
        self.window.grab_set()  # Make it modal
        
        # Form fields
        tk.Label(self.window, text="Vehicle Owner Registration", font=("Arial", 16, "bold")).pack(pady=20)
        
        # Owner Name
        tk.Label(self.window, text="Owner Name:", font=("Arial", 12)).pack(pady=5)
        self.owner_name = tk.Entry(self.window, font=("Arial", 12), width=30)
        self.owner_name.pack(pady=5)
        
        # Car Model
        tk.Label(self.window, text="Car Model:", font=("Arial", 12)).pack(pady=5)
        self.car_model = tk.Entry(self.window, font=("Arial", 12), width=30)
        self.car_model.pack(pady=5)
        
        # Car Number
        tk.Label(self.window, text="Car Number:", font=("Arial", 12)).pack(pady=5)
        self.car_number = tk.Entry(self.window, font=("Arial", 12), width=30)
        self.car_number.pack(pady=5)
        
        # Phone Number
        tk.Label(self.window, text="Phone Number:", font=("Arial", 12)).pack(pady=5)
        self.phone_number = tk.Entry(self.window, font=("Arial", 12), width=30)
        self.phone_number.pack(pady=5)
        
        # Instructions
        tk.Label(self.window, text="Instructions:", font=("Arial", 12, "bold")).pack(pady=(20, 5))
        instructions = tk.Text(self.window, height=4, width=50, font=("Arial", 10))
        instructions.insert("1.0", "1. Fill all the details above\n2. Click 'Start Face Registration'\n3. Look directly at camera\n4. Wait for 300 face samples to be collected\n5. Press ESC to stop early if needed")
        instructions.config(state="disabled")
        instructions.pack(pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.window)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Start Face Registration", command=self.start_registration, 
                 font=("Arial", 12), bg="#4CAF50", fg="white").pack(side="left", padx=10)
        tk.Button(btn_frame, text="Cancel", command=self.window.destroy, 
                 font=("Arial", 12), bg="#f44336", fg="white").pack(side="left", padx=10)
    
    def start_registration(self):
        # Validate form
        if not all([self.owner_name.get(), self.car_model.get(), self.car_number.get(), self.phone_number.get()]):
            messagebox.showwarning("Input Error", "Please fill all fields.")
            return
        
        # Check if car number already exists
        conn = sqlite3.connect("vehicle_data.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicle_owners WHERE car_number = ?", (self.car_number.get(),))
        existing = cursor.fetchone()
        conn.close()
        
        if existing:
            messagebox.showwarning("Duplicate Entry", "This car number is already registered.")
            return
        
        self.collect_face_data()
    
    def collect_face_data(self):
        owner_name = self.owner_name.get()
        messagebox.showinfo("Instructions", f"Face registration starting for {owner_name}.\nLook directly at the camera and wait for 300 samples.")
        
        cap = cv2.VideoCapture(0)
        data = []
        sample_count = 0
        
        while sample_count < 300:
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
                cv2.putText(frame, f"Samples: {sample_count}/300", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            cv2.imshow("Face Registration", frame)
            if cv2.waitKey(1) == 27:  # ESC key
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if sample_count < 100:
            messagebox.showerror("Error", "Could not collect enough samples. Please try again.")
            return
        
        # Save face data
        X, y = [], []
        if os.path.exists("vehicle_faces.pkl"):
            with open("vehicle_faces.pkl", "rb") as f:
                X, y = pickle.load(f)
        
        X += data
        y += [owner_name] * len(data)
        
        with open("vehicle_faces.pkl", "wb") as f:
            pickle.dump((X, y), f)
        
        # Save to database
        conn = sqlite3.connect("vehicle_data.db")
        conn.execute("INSERT INTO vehicle_owners VALUES (NULL, ?, ?, ?, ?, ?)", 
                    (owner_name, self.car_model.get(), self.car_number.get(), 
                     self.phone_number.get(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        
        messagebox.showinfo("Success", f"{owner_name} registered successfully with {sample_count} face samples!")
        self.window.destroy()

# --- Face Unlock System (Separate from Drowsiness) ---
def unlock_vehicle():
    if not os.path.exists("vehicle_faces.pkl"):
        messagebox.showwarning("No Data", "No registered users found. Please register first.")
        return

    with open("vehicle_faces.pkl", "rb") as f:
        X, y = pickle.load(f)

    model = KNeighborsClassifier(n_neighbors=5)
    model.fit(X, y)

    cap = cv2.VideoCapture(0)
    recognized_name = None
    recognition_count = 0
    required_recognitions = 5  # Need 5 consecutive recognitions
    
    messagebox.showinfo("Instructions", "Look directly at the camera for face recognition.\nPress ESC to cancel.")

    while True:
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
                
            face_img = cv2.resize(face_crop, (100, 100)).flatten().reshape(1, -1)
            prediction = model.predict(face_img)[0]
            confidence = model.predict_proba(face_img)[0].max()
            
            if confidence > 0.7:  # Confidence threshold
                if prediction == recognized_name:
                    recognition_count += 1
                else:
                    recognized_name = prediction
                    recognition_count = 1
                
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, f"{prediction} ({recognition_count}/5)", (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                if recognition_count >= required_recognitions:
                    break
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                cv2.putText(frame, "Unknown", (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                recognition_count = 0
                recognized_name = None

        cv2.imshow("Vehicle Unlock", frame)
        
        if recognition_count >= required_recognitions:
            break
            
        if cv2.waitKey(1) == 27:  # ESC key
            break

    cap.release()
    cv2.destroyAllWindows()

    if recognition_count >= required_recognitions and recognized_name:
        # Get car details
        conn = sqlite3.connect("vehicle_data.db")
        cursor = conn.cursor()
        cursor.execute("SELECT car_number FROM vehicle_owners WHERE owner_name = ?", (recognized_name,))
        result = cursor.fetchone()
        car_number = result[0] if result else "Unknown"
        
        # Log unlock
        cursor.execute("INSERT INTO unlock_logs VALUES (NULL, ?, ?, ?)", 
                      (recognized_name, car_number, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        
        speak(f"Vehicle unlocked. Welcome {recognized_name}. Safe driving!")
        messagebox.showinfo("Unlocked", f"Vehicle unlocked by {recognized_name}\nCar: {car_number}\nSafe driving!")
    else:
        speak("Access denied. Face not recognized.")
        messagebox.showwarning("Access Denied", "Face not recognized. Access denied.")

# --- Drowsiness Detection System ---
def start_drowsiness_monitoring():
    try:
        detector = dlib.get_frontal_face_detector()
        predictor_path = "shape_predictor_68_face_landmarks.dat"
        
        if not os.path.exists(predictor_path):
            messagebox.showerror("Missing File", 
                               f"Please download '{predictor_path}' from dlib website and place it in the project folder.")
            return
            
        predictor = dlib.shape_predictor(predictor_path)
    except Exception as e:
        messagebox.showerror("Error", f"Could not initialize face landmarks detector: {str(e)}")
        return
    
    (lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
    (rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

    cap = cv2.VideoCapture(0)
    
    # Drowsiness detection parameters
    EYE_AR_THRESH = 0.25
    HEAD_POSE_THRESH = 20  # degrees
    CONSECUTIVE_FRAMES = 20
    
    frame_counter = 0
    alarm_count = 0
    last_alarm_time = 0
    
    messagebox.showinfo("Drowsiness Monitor", "Drowsiness monitoring started.\nPress ESC to stop.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = detector(gray)

        for rect in faces:
            shape = predictor(gray, rect)
            shape = face_utils.shape_to_np(shape)
            
            # Eye aspect ratio calculation
            leftEye = shape[lStart:lEnd]
            rightEye = shape[rStart:rEnd]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            ear = (leftEAR + rightEAR) / 2.0
            
            # Head pose estimation (simplified)
            nose_tip = shape[30]
            chin = shape[8]
            head_tilt = abs(nose_tip[1] - chin[1])
            
            # Check for drowsiness indicators
            drowsy = False
            if ear < EYE_AR_THRESH:
                frame_counter += 1
                if frame_counter >= CONSECUTIVE_FRAMES:
                    drowsy = True
            else:
                frame_counter = 0
            
            # Head down detection (simplified)
            if head_tilt < 40:  # Head significantly down
                drowsy = True
            
            # Draw eye contours
            leftEyeHull = cv2.convexHull(leftEye)
            rightEyeHull = cv2.convexHull(rightEye)
            cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
            cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)
            
            # Draw face rectangle
            (x, y, w, h) = face_utils.rect_to_bb(rect)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Alert for drowsiness
            if drowsy:
                cv2.putText(frame, "DROWSINESS DETECTED!", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                current_time = time.time()
                if current_time - last_alarm_time > 60:  # 1 minute interval
                    threading.Thread(target=drowsiness_alarm).start()
                    last_alarm_time = current_time
            else:
                cv2.putText(frame, "Alert", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Display EAR
            cv2.putText(frame, f"EAR: {ear:.2f}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        cv2.imshow("Drowsiness Monitor", frame)
        if cv2.waitKey(1) == 27:  # ESC key
            break

    cap.release()
    cv2.destroyAllWindows()

def eye_aspect_ratio(eye):
    # Compute the euclidean distances between the two sets of vertical eye landmarks
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    # Compute the euclidean distance between the horizontal eye landmarks
    C = dist.euclidean(eye[0], eye[3])
    # Compute the eye aspect ratio
    ear = (A + B) / (2.0 * C)
    return ear

def drowsiness_alarm():
    for i in range(5):  # Alert 5 times
        speak("Drowsiness detected. Please stay alert.")
        time.sleep(12)  # 12 seconds between alerts (5 alerts in 1 minute)

# --- Admin Functions ---
def show_registered_users():
    conn = sqlite3.connect("vehicle_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT owner_name, car_model, car_number, phone_number, registration_time FROM vehicle_owners")
    data = cursor.fetchall()
    conn.close()

    window = tk.Toplevel()
    window.title("Registered Vehicle Owners")
    window.geometry("800x400")
    
    tree = ttk.Treeview(window, columns=("Name", "Car Model", "Car Number", "Phone", "Registered At"), show="headings")
    tree.heading("Name", text="Owner Name")
    tree.heading("Car Model", text="Car Model")
    tree.heading("Car Number", text="Car Number")
    tree.heading("Phone", text="Phone Number")
    tree.heading("Registered At", text="Registered At")
    
    for row in data:
        tree.insert("", tk.END, values=row)
    
    tree.pack(fill="both", expand=True, padx=10, pady=10)

def show_unlock_logs():
    conn = sqlite3.connect("vehicle_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT owner_name, car_number, unlock_time FROM unlock_logs ORDER BY unlock_time DESC")
    data = cursor.fetchall()
    conn.close()

    window = tk.Toplevel()
    window.title("Vehicle Unlock Logs")
    window.geometry("600x400")
    
    tree = ttk.Treeview(window, columns=("Name", "Car Number", "Unlock Time"), show="headings")
    tree.heading("Name", text="Owner Name")
    tree.heading("Car Number", text="Car Number")
    tree.heading("Unlock Time", text="Unlock Time")
    
    for row in data:
        tree.insert("", tk.END, values=row)
    
    tree.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Export button
    def export_csv():
        with open("unlock_logs.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Owner Name", "Car Number", "Unlock Time"])
            writer.writerows(data)
        messagebox.showinfo("Export", "Logs exported to unlock_logs.csv")
    
    tk.Button(window, text="Export to CSV", command=export_csv, 
             font=("Arial", 12)).pack(pady=10)

# --- Main Application ---
def main():
    init_db()
    
    root = tk.Tk()
    root.title("Smart Vehicle Face Unlock & Drowsiness Detection System")
    root.geometry("700x600")
    root.configure(bg="#f0f0f0")
    
    # Title
    title_label = tk.Label(root, text="Smart Vehicle Security System", 
                          font=("Arial", 20, "bold"), bg="#f0f0f0", fg="#2c3e50")
    title_label.pack(pady=20)
    
    # Main buttons frame
    main_frame = tk.Frame(root, bg="#f0f0f0")
    main_frame.pack(pady=20)
    
    # Registration button
    reg_btn = tk.Button(main_frame, text="🚗 Register New Vehicle Owner", 
                       command=lambda: RegistrationForm(root),
                       font=("Arial", 14), bg="#3498db", fg="white", 
                       width=35, height=2)
    reg_btn.pack(pady=10)
    
    # Unlock button
    unlock_btn = tk.Button(main_frame, text="🔓 Unlock Vehicle", 
                          command=unlock_vehicle,
                          font=("Arial", 14), bg="#2ecc71", fg="white", 
                          width=35, height=2)
    unlock_btn.pack(pady=10)
    
    # Drowsiness monitoring button
    drowsy_btn = tk.Button(main_frame, text="😴 Start Drowsiness Monitoring", 
                          command=start_drowsiness_monitoring,
                          font=("Arial", 14), bg="#e74c3c", fg="white", 
                          width=35, height=2)
    drowsy_btn.pack(pady=10)
    
    # Admin section
    admin_frame = tk.LabelFrame(root, text="Admin Panel", font=("Arial", 12, "bold"), 
                               bg="#f0f0f0", fg="#34495e")
    admin_frame.pack(pady=20, padx=20, fill="x")
    
    # Admin buttons
    users_btn = tk.Button(admin_frame, text="👥 View Registered Users", 
                         command=show_registered_users,
                         font=("Arial", 12), bg="#9b59b6", fg="white", width=25)
    users_btn.pack(pady=5)
    
    logs_btn = tk.Button(admin_frame, text="📊 View Unlock Logs", 
                        command=show_unlock_logs,
                        font=("Arial", 12), bg="#f39c12", fg="white", width=25)
    logs_btn.pack(pady=5)
    
    # Instructions
    instructions = tk.Text(root, height=6, width=80, font=("Arial", 10))
    instructions.insert("1.0", """INSTRUCTIONS:
1. Register Vehicle Owner: Fill the form and complete face registration
2. Unlock Vehicle: Use face recognition to unlock your vehicle
3. Drowsiness Monitoring: Monitor driver alertness during driving
4. Admin Panel: View registered users and unlock history

Note: For drowsiness detection, download 'shape_predictor_68_face_landmarks.dat' from dlib website.""")
    instructions.config(state="disabled")
    instructions.pack(pady=10, padx=20)
    
    root.mainloop()

if __name__ == "__main__":
    main()