# Gesture Controlled Smart Home

This project uses Mediapipe for hand gesture recognition to control smart home devices via an ESP32.

## Project Structure

- `main.py`: Python script for hand-tracking and sending commands to ESP32.
- `esp32_firmware/`: Arduino IDE project for the ESP32 firmware.
- `requirements.txt`: Python dependencies.

## Features

- **Gesture Control**: Use hand gestures to toggle devices (e.g., LEDs).
- **ESP32 Integration**: Secure communication between the Python application and the hardware.
- **Real-time Performance**: Efficient image processing for low-latency control.

## Setup

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Upload the ESP32 firmware to your device.
3. Run the application:
   ```bash
   python main.py
   ```
