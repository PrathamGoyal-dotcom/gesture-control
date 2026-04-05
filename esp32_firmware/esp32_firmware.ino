const int RED_LED_PIN = 25;
const int GREEN_LED_PIN = 26;

// Frequencies for PWM
const int FREQ = 5000;
const int RESOLUTION = 8;

void setup() {
  Serial.begin(115200);
  
  // ESP32 core 3.0.0+ API for PWM
  ledcAttach(RED_LED_PIN, FREQ, RESOLUTION);
  ledcAttach(GREEN_LED_PIN, FREQ, RESOLUTION);
  
  // Initial state: both off
  ledcWrite(RED_LED_PIN, 0);
  ledcWrite(GREEN_LED_PIN, 0);

  Serial.println("ESP32 Ready");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim(); // Remove whitespace / \r
    
    if (command.length() > 0) {
      int colonIndex = command.indexOf(':');
      if (colonIndex != -1) {
        String ledStr = command.substring(0, colonIndex);
        String brightStr = command.substring(colonIndex + 1);
        
        int ledIndex = ledStr.toInt();
        int brightness = brightStr.toInt();
        
        // Turn off both LEDs first
        ledcWrite(RED_LED_PIN, 0);
        ledcWrite(GREEN_LED_PIN, 0);
        
        // Execute the command
        if (ledIndex == 1) {
          ledcWrite(RED_LED_PIN, brightness);
        } else if (ledIndex == 3) {
          ledcWrite(GREEN_LED_PIN, brightness);
        }
      }
    }
  }
}
