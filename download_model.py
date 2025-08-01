#!/usr/bin/env python3
"""
Helper script to download the dlib facial landmarks predictor model.
This file is required for drowsiness detection functionality.
"""

import os
import urllib.request
import bz2
import shutil

def download_model():
    """Download and extract the dlib facial landmarks predictor model."""
    
    model_url = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
    compressed_file = "shape_predictor_68_face_landmarks.dat.bz2"
    extracted_file = "shape_predictor_68_face_landmarks.dat"
    
    # Check if model already exists
    if os.path.exists(extracted_file):
        print(f"✓ Model file '{extracted_file}' already exists.")
        return True
    
    try:
        print("📥 Downloading dlib facial landmarks model...")
        print(f"URL: {model_url}")
        print("This may take a few minutes...")
        
        # Download the compressed file
        urllib.request.urlretrieve(model_url, compressed_file)
        print(f"✓ Downloaded: {compressed_file}")
        
        # Extract the bz2 file
        print("📦 Extracting model file...")
        with bz2.BZ2File(compressed_file, 'rb') as f_in:
            with open(extracted_file, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        print(f"✓ Extracted: {extracted_file}")
        
        # Clean up compressed file
        os.remove(compressed_file)
        print(f"🗑️  Removed: {compressed_file}")
        
        # Verify file size (should be around 99.7 MB)
        file_size = os.path.getsize(extracted_file) / (1024 * 1024)  # Convert to MB
        print(f"📊 Model file size: {file_size:.1f} MB")
        
        if file_size < 90:  # Sanity check
            print("⚠️  Warning: File size seems too small. Download may be incomplete.")
            return False
        
        print("✅ Dlib model download completed successfully!")
        print(f"The model file '{extracted_file}' is ready for use.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        
        # Clean up partial files
        for file in [compressed_file, extracted_file]:
            if os.path.exists(file):
                try:
                    os.remove(file)
                    print(f"🗑️  Cleaned up: {file}")
                except:
                    pass
        
        return False

def main():
    """Main function to run the download process."""
    print("🚗 Smart Vehicle System - Model Downloader")
    print("=" * 50)
    
    if download_model():
        print("\n🎉 Setup complete! You can now run the Smart Vehicle System.")
        print("Run: python smart_vehicle_system.py")
    else:
        print("\n💡 Manual download instructions:")
        print("1. Download: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
        print("2. Extract the .bz2 file to get: shape_predictor_68_face_landmarks.dat")
        print("3. Place the .dat file in the same directory as smart_vehicle_system.py")

if __name__ == "__main__":
    main()