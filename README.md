# Smart Vehicle Face Unlock & Drowsiness Detection System

A comprehensive vehicle security system that combines face recognition for vehicle unlocking and drowsiness detection for driver safety.

## Features

### 🔐 Vehicle Access Control
- **Face Registration**: Register vehicle owners with detailed information (name, car model, number, phone)
- **Face Recognition Unlock**: Secure vehicle unlocking using facial recognition
- **Access Logging**: Complete history of vehicle unlock attempts

### 😴 Driver Safety
- **Drowsiness Detection**: Real-time monitoring of driver alertness
- **Eye Aspect Ratio (EAR) Analysis**: Advanced algorithm to detect eye closure patterns
- **Smart Alerts**: Voice warnings with controlled frequency (5 alerts per minute maximum)

### 📊 Administration
- **User Management**: View all registered vehicle owners
- **Unlock History**: Detailed logs of all unlock events
- **Data Export**: CSV export functionality for record keeping

## Requirements

### Hardware
- Computer with camera (webcam)
- Microphone and speakers (for voice feedback)

### Software
- Python 3.7 or higher
- Required Python packages (see requirements.txt)

### Additional Files
- `shape_predictor_68_face_landmarks.dat` (required for drowsiness detection)
  - Download from: [dlib model repository](http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2)
  - Extract and place in the same directory as the script

## Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd smart-vehicle-system
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download the facial landmarks predictor**
   ```bash
   # Download and extract the dlib model
   wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
   bunzip2 shape_predictor_68_face_landmarks.dat.bz2
   ```

4. **For Linux systems, install additional packages for voice feedback**
   ```bash
   sudo apt-get install espeak festival
   ```

## Usage

### Starting the Application
```bash
python smart_vehicle_system.py
```

### Registration Process
1. Click "📝 Register New Vehicle Owner"
2. Fill in the registration form:
   - Owner Name
   - Car Model
   - Car Number/License Plate
   - Phone Number
3. Click "📸 Start Face Registration"
4. Follow the on-screen instructions:
   - Look directly at the camera
   - Move your head slightly for different angles
   - Wait for 300 face samples to be collected
   - Press ESC to cancel if needed

### Vehicle Unlocking
1. Click "🔓 Unlock Vehicle"
2. Position your face in front of the camera
3. Wait for recognition (requires 10 consecutive frames of recognition)
4. System will unlock if face is recognized with sufficient confidence
5. Press ESC to cancel

### Drowsiness Detection
1. Click "😴 Start Drowsiness Detection"
2. Position yourself in front of the camera
3. The system will monitor your eye aspect ratio (EAR)
4. If drowsiness is detected (EAR < 0.25 for 20+ frames):
   - Visual alert appears on screen
   - Voice warning: "Drowsiness detected. Please stay alert."
   - Maximum 5 alerts per minute to avoid annoyance
5. Press ESC to stop detection

### Administration
- **👥 View Registered Users**: See all registered vehicle owners with their details
- **📊 View Unlock History**: Check unlock logs and export to CSV

## System Architecture

### Database Schema
- **vehicle_owners**: Stores user registration data
- **unlock_logs**: Records all unlock attempts with timestamps

### File Structure
- `smart_vehicle_system.py`: Main application
- `vehicle_data.db`: SQLite database (created automatically)
- `vehicle_faces.pkl`: Pickled face recognition data
- `unlock_log.csv`: Exported unlock history
- `shape_predictor_68_face_landmarks.dat`: Dlib facial landmarks model

### Key Parameters
- **Face Recognition**: 
  - Sample collection: 300 samples per user
  - Confidence threshold: 0.6
  - Required recognition frames: 10
- **Drowsiness Detection**:
  - EAR threshold: 0.25
  - Consecutive frames: 20
  - Alert frequency: Maximum 5 per minute

## Troubleshooting

### Common Issues

1. **Camera not accessible**
   - Ensure no other applications are using the camera
   - Check camera permissions
   - Try unplugging and reconnecting USB cameras

2. **Voice feedback not working**
   - Windows: Ensure SAPI voice engine is available
   - Linux: Install `espeak` or `festival`
   - Voice failures are non-fatal and will print to console

3. **Face recognition accuracy issues**
   - Ensure good lighting during registration and unlock
   - Register with various head angles and expressions
   - Clean camera lens

4. **Missing dlib model file**
   - Download `shape_predictor_68_face_landmarks.dat`
   - Ensure it's in the same directory as the script

### Performance Tips
- Use good lighting for better face detection
- Keep the camera at eye level
- Ensure stable internet for voice feedback downloads (first time)

## Security Considerations

- Face data is stored locally in encrypted pickle files
- Database contains personal information - protect access
- Consider implementing additional security layers for production use
- Regular backup of database and face data recommended

## License

This project is for educational and demonstration purposes. Please ensure compliance with local privacy laws when using facial recognition technology.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## Support

For issues and questions, please create an issue in the repository or contact the development team.