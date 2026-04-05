import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import serial
import serial.tools.list_ports
import time
import datetime

# Configuration
WEBCAM_INDEX = 0
BAUD_RATE = 115200

# Constants
MODE_MORNING = 'MORNING'
MODE_AFTERNOON = 'AFTERNOON'
MODE_EVENING = 'EVENING'
MODE_NIGHT = 'NIGHT'

BRIGHTNESS_MAP = {
    MODE_MORNING: 255,
    MODE_AFTERNOON: 200,
    MODE_EVENING: 128,
    MODE_NIGHT: 50
}

# Auto-detect COM port
def get_serial_connection():
    ports = serial.tools.list_ports.comports()
    available_ports = [str(p.device) for p in ports]
    
    if not available_ports:
        print("No COM ports found. Running in simulation mode without sending serial commands.")
        return None
        
    print("Available COM ports:")
    for i, port in enumerate(available_ports):
        print(f"[{i}] {port}")
        
    if len(available_ports) == 1:
        port = available_ports[0]
        print(f"Auto-selected {port}")
    else:
        # Defaults to the first port unless a Silicon Labs / CH340 device is found
        port = available_ports[0]
        for p in ports:
            if "Silicon Labs" in str(p.description) or "CH340" in str(p.description) or "CP210" in str(p.description):
                port = str(p.device)
                break
        print(f"Defaulting to {port}. (Modify get_serial_connection if needed)")

    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=0.1)
        time.sleep(2) # Wait for arduino to reset
        print(f"Successfully connected to {port}")
        return ser
    except Exception as e:
        print(f"Failed to connect to {port}: {e}")
        return None

# Mediapipe Tasks API initialization
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)

def count_fingers(hand_landmarks):
    # Landmark indices for fingertips
    tips = [4, 8, 12, 16, 20]
    pips = [2, 6, 10, 14, 18]
    mcps = [1, 5,  9, 13, 17]

    count = 0
    # Process fingers (index to pinky)
    for i in range(1, 5):
        # In mediapipe, y goes down. So tip < pip means finger is extended up.
        if hand_landmarks[tips[i]].y < hand_landmarks[pips[i]].y:
            count += 1
            
    # Thumb processing
    if hand_landmarks[tips[0]].y < hand_landmarks[mcps[0]].y:
        wrist_x = hand_landmarks[0].x
        thumb_tip_x = hand_landmarks[tips[0]].x
        if abs(thumb_tip_x - wrist_x) > 0.1: # Threshold
            count += 1

    if count == 4:
        count = 5 # Map 4 up fingers to 5 for the open palm gesture
        
    if count == 0 and hand_landmarks[tips[0]].y < hand_landmarks[mcps[0]].y - 0.05:
        count = 0

    return count

def determine_context_by_time():
    hour = datetime.datetime.now().hour
    if 6 <= hour < 12:
        return MODE_MORNING
    elif 12 <= hour < 18:
        return MODE_AFTERNOON
    elif 18 <= hour < 22:
        return MODE_EVENING
    else:
        return MODE_NIGHT

def main():
    ser = get_serial_connection()
    
    cap = cv2.VideoCapture(WEBCAM_INDEX)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    current_mode = determine_context_by_time()
    system_locked = False
    
    last_command_sent = ""

    print("System started.")
    print("Press 'q' to quit.")
    print("Press 'm', 'a', 'e', 'n' to manually override time of day modes.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Flip the frame horizontally for a later selfie-view display
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Mediapipe new tasks API execution
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        detection_result = detector.detect(mp_image)

        command_to_send = None
        fingers = -1

        if detection_result.hand_landmarks:
            for hand_landmarks in detection_result.hand_landmarks:
                # Custom basic drawing for tasks api
                for lm in hand_landmarks:
                    x, y = int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])
                    cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
                
                fingers = count_fingers(hand_landmarks)

        # Logic Mapping
        if fingers == 2:
            system_locked = True
        elif fingers == 5:
            system_locked = False
            command_to_send = "0:0"
        elif fingers == 0:
            if not system_locked:
                command_to_send = "0:0"
        elif fingers == 1:
            if not system_locked:
                command_to_send = f"1:{BRIGHTNESS_MAP[current_mode]}"
        elif fingers == 3:
            if not system_locked:
                command_to_send = f"3:{BRIGHTNESS_MAP[current_mode]}"

        # Send command
        if command_to_send and command_to_send != last_command_sent:
            if fingers == 5 or not system_locked:
                if ser:
                    ser.write((command_to_send + '\n').encode('utf-8'))
                last_command_sent = command_to_send
                print(f"Sent: {command_to_send}")

        # Overlays
        cv2.putText(frame, f"Mode: {current_mode} ({int((BRIGHTNESS_MAP[current_mode]/255)*100)}%)", 
                    (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if fingers != -1:
            cv2.putText(frame, f"Fingers: {fingers}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        if system_locked:
            cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 10)
            cv2.putText(frame, "LOCKED", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        else:
            cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 255, 0), 10)
            cv2.putText(frame, "UNLOCKED", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

        cv2.imshow("AI Smart Home Control", frame)

        # Key handling
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('m'):
            current_mode = MODE_MORNING
            print("Mode set to: Morning")
        elif key == ord('a'):
            current_mode = MODE_AFTERNOON
            print("Mode set to: Afternoon")
        elif key == ord('e'):
            current_mode = MODE_EVENING
            print("Mode set to: Evening")
        elif key == ord('n'):
            current_mode = MODE_NIGHT
            print("Mode set to: Night")

    if ser:
        ser.write("0:0\n".encode('utf-8'))
        ser.close()
        
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
