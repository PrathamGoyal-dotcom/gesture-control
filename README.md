# 🖐️ Gesture-Controlled Smart Home System

A real-time hand gesture recognition system that controls smart home devices (like LEDs) via an ESP32 microcontroller. Built with Python, OpenCV, and Google's Mediapipe Tasks API, this project enables seamless, touchless control over your physical environment.

## ✨ Key Features

- **Real-Time Hand Tracking:** Utilizes Mediapipe's high-performance `hand_landmarker.task` model to accurately detect hand landmarks and count fingers.
- **Context-Aware Lighting:** Automatically adjusts the output brightness based on the time of day (Morning: 100%, Afternoon: 78%, Evening: 50%, Night: 20%).
- **Security Lock:** Use specific gestures to "Lock" the system, preventing accidental triggers until explicitly "Unlocked".
- **Auto-Detects Hardware:** Automatically scans and connects to the appropriate COM port for the ESP32 (specifically looking for Silicon Labs, CH340, or CP210 serial bridges).
- **On-Screen UI:** Provides an OpenCV-based overlay showing current mode, brightness percentage, detected fingers, and system lock status.

## 🎛️ Gesture Commands

The system maps the number of extended fingers to specific actions:

| Fingers | Action | Serial Command Sent |
| :---: | --- | --- |
| **0** (Fist) | Turn off devices | `0:0` |
| **1** | Turn on Device 1 (with time-based brightness) | `1:<brightness>` |
| **2** | **LOCK** System (Ignores other gestures) | *None* |
| **3** | Turn on Device 3 (with time-based brightness) | `3:<brightness>` |
| **5** (Palm) | **UNLOCK** System & Turn off devices | `0:0` |

*Note: Brightness values map from 50 (Night) to 255 (Morning).*

## ⌨️ Keyboard Overrides

While running the Python script, you can use the following keys to manually override the time-of-day context:
- `m`: Morning Mode (Max Brightness)
- `a`: Afternoon Mode
- `e`: Evening Mode
- `n`: Night Mode (Min Brightness)
- `q`: Quit the application

## 📂 Project Structure

```bash
📦 gesture-control
 ┣ 📂 esp32_firmware        # Arduino IDE project for the ESP32
 ┃ ┗ 📜 esp32_firmware.ino  # Handles incoming serial strings to control GPIOs
 ┣ 📜 main.py               # Main Python script for computer vision and serial comms
 ┣ 📜 hand_landmarker.task  # Pre-trained Mediapipe model asset
 ┗ 📜 requirements.txt      # Python dependencies
```

## 🚀 Setup & Installation

### 1. Hardware Setup (ESP32)
1. Open `esp32_firmware/esp32_firmware.ino` in the Arduino IDE.
2. Select your ESP32 board and COM port.
3. Compile and upload the sketch to your ESP32.

### 2. Software Setup (Python)
Ensure you have Python 3.8+ installed. 

1. Clone or navigate to this repository.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Dependencies include `opencv-python`, `mediapipe`, and `pyserial`)*

### 3. Running the System
1. Connect your programmed ESP32 to your computer via USB.
2. Run the main Python script:
   ```bash
   python main.py
   ```
3. A webcam window will open. Show your hand to the camera to start controlling your devices!

---

**Note on Simulation Mode:** If the script cannot find a connected ESP32, it will automatically fall back to "Simulation Mode", allowing you to test the computer vision and gesture logic without hardware connected.
