# Smart Vehicle Face Unlock & Drowsiness Detection System

A comprehensive vehicle security system that combines facial recognition for vehicle unlocking with real-time drowsiness detection for driver safety.

## Features

### 🚗 Vehicle Owner Registration
- **Comprehensive Registration Form**: Popup modal with fields for:
  - Owner Name
  - Car Model  
  - Car Number (License Plate)
  - Phone Number
- **Face Data Collection**: Captures 300 face samples for accurate recognition
- **Duplicate Prevention**: Prevents registration of duplicate car numbers
- **Database Storage**: Stores all owner and vehicle information securely

### 🔓 Smart Vehicle Unlock
- **Face Recognition**: Uses K-Nearest Neighbors classifier for accurate face matching
- **Security Features**: 
  - Requires 5 consecutive recognitions for unlock
  - Confidence threshold of 70% for security
  - Real-time face detection and verification
- **Access Logging**: Records all unlock attempts with timestamps
- **Voice Feedback**: "Vehicle unlocked. Welcome [Name]. Safe driving!"

### 😴 Drowsiness Detection System
- **Advanced Detection Methods**:
  - Eye Aspect Ratio (EAR) monitoring
  - Head pose estimation
  - Real-time eye tracking with visual indicators
- **Smart Alerting**:
  - Alerts only when drowsiness is detected
  - 5 voice alerts spaced 12 seconds apart every minute
  - Visual warnings on screen
- **Separate Operation**: Completely independent from unlock system

### 📊 Admin Panel
- **Registered Users**: View all registered vehicle owners with details
- **Unlock Logs**: Complete history of vehicle unlock events
- **CSV Export**: Export unlock logs for external analysis
- **Real-time Updates**: Live data from SQLite database

## Installation

### Linux (Recommended)
```bash
# Clone or download the project
# Navigate to project directory

# Run the setup script
./setup.sh
```

### Manual Installation
```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-tk espeak cmake libopenblas-dev liblapack-dev

# Install Python dependencies
pip3 install -r requirements.txt

# Download facial landmarks model
wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
bunzip2 shape_predictor_68_face_landmarks.dat.bz2
```

## Usage

### Starting the Application
```bash
python3 smart_vehicle_system.py
```

### Step-by-Step Guide

1. **Register Vehicle Owner**
   - Click "🚗 Register New Vehicle Owner"
   - Fill in all required details in the popup form
   - Click "Start Face Registration"
   - Look directly at camera for 300 face samples
   - Registration complete!

2. **Unlock Vehicle**
   - Click "🔓 Unlock Vehicle"
   - Look directly at camera
   - Wait for 5 consecutive recognitions
   - Vehicle unlocks with voice confirmation

3. **Monitor Drowsiness** 
   - Click "😴 Start Drowsiness Monitoring"
   - System monitors eye movements and head position
   - Alerts when drowsiness detected
   - Press ESC to stop monitoring

4. **Admin Functions**
   - "👥 View Registered Users": See all registered owners
   - "📊 View Unlock Logs": Check unlock history and export data

## System Requirements

- **Operating System**: Linux (Ubuntu/Debian recommended), Windows
- **Python**: 3.7+
- **Camera**: USB webcam or built-in camera
- **Storage**: 50MB for application + models
- **Memory**: 2GB RAM minimum

## File Structure

```
smart_vehicle_system/
├── smart_vehicle_system.py      # Main application
├── requirements.txt             # Python dependencies  
├── setup.sh                    # Installation script
├── README.md                   # This file
├── vehicle_data.db            # SQLite database (created on first run)
├── vehicle_faces.pkl          # Face recognition model (created during registration)
├── shape_predictor_68_face_landmarks.dat  # Dlib model (downloaded during setup)
└── unlock_logs.csv           # Exported logs (created when exporting)
```

## Key Improvements Made

### Fixed Issues
- ✅ **Separated drowsiness detection from unlock process** - No more false alarms during unlock
- ✅ **Linux compatibility** - Replaced Windows-only voice with espeak
- ✅ **Proper registration form** - Comprehensive popup with all vehicle details
- ✅ **Enhanced security** - Confidence thresholds and consecutive recognition requirements
- ✅ **Better drowsiness detection** - Improved algorithm with head pose estimation

### New Features
- ✅ **Modal registration form** with validation
- ✅ **Duplicate prevention** for car numbers
- ✅ **Enhanced database schema** with proper relationships
- ✅ **Visual feedback** during face recognition
- ✅ **Separate monitoring modes** for different functions
- ✅ **Professional UI design** with color coding and emojis

## Technical Details

### Face Recognition
- **Algorithm**: K-Nearest Neighbors (k=5)
- **Feature Extraction**: 100x100 pixel grayscale face images
- **Training Data**: 300 samples per person minimum
- **Confidence Threshold**: 70% for unlock authorization

### Drowsiness Detection  
- **Eye Aspect Ratio Threshold**: 0.25
- **Head Pose Detection**: Nose-to-chin distance analysis
- **Frame Requirements**: 20 consecutive frames for positive detection
- **Alert Interval**: 1 minute between alarm cycles

### Database Schema
```sql
vehicle_owners:
- id (PRIMARY KEY)
- owner_name
- car_model  
- car_number
- phone_number
- registration_time

unlock_logs:
- id (PRIMARY KEY)
- owner_name
- car_number  
- unlock_time
```

## Troubleshooting

### Common Issues

1. **Camera not detected**
   ```bash
   # Check camera permissions
   ls /dev/video*
   # Try different camera index in code (0, 1, 2...)
   ```

2. **dlib installation fails**
   ```bash
   # Install build dependencies
   sudo apt-get install cmake libopenblas-dev liblapack-dev
   pip3 install dlib
   ```

3. **Voice not working on Linux**
   ```bash
   # Install espeak
   sudo apt-get install espeak
   # Test: espeak "test"
   ```

4. **Permission denied for setup.sh**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

## Future Enhancements

- 🔄 **Multi-factor authentication** (face + PIN)
- 📱 **Mobile app integration** 
- 🌐 **Web dashboard** for fleet management
- 🚨 **Emergency features** for critical drowsiness
- 📊 **Analytics dashboard** with driver behavior insights
- 🔒 **Encrypted data storage**

## License

This project is open source. Use responsibly and ensure compliance with local privacy laws when implementing facial recognition systems.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all dependencies are installed correctly
3. Ensure camera permissions are granted
4. Check that `shape_predictor_68_face_landmarks.dat` exists in the project folder