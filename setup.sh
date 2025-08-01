#!/bin/bash

echo "Setting up Smart Vehicle Face Unlock & Drowsiness Detection System..."

# Install system dependencies for Linux
echo "Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y python3-pip python3-tk espeak cmake libopenblas-dev liblapack-dev

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Download dlib facial landmarks predictor
echo "Downloading facial landmarks predictor..."
if [ ! -f "shape_predictor_68_face_landmarks.dat" ]; then
    wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
    bunzip2 shape_predictor_68_face_landmarks.dat.bz2
    echo "Downloaded shape_predictor_68_face_landmarks.dat"
else
    echo "shape_predictor_68_face_landmarks.dat already exists"
fi

echo "Setup complete! You can now run: python3 smart_vehicle_system.py"