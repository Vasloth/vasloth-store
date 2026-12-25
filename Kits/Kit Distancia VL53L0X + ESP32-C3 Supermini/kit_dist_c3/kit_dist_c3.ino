// Kit Distancia VL53L0X + ESP32-C3 Supermini - Vasloth Store
#include <Wire.h>
#include <VL53L0X.h>

#define PIN_SDA 5
#define PIN_SCL 6

VL53L0X sensor;

void setup() {
  Serial.begin(115200);
  delay(2000);
  Wire.begin(PIN_SDA, PIN_SCL);
  sensor.setTimeout(500);

  if (!sensor.init()) {
    Serial.println("No se detecta el VL53L0X. Revisa los cables.");
    while (true) delay(1000);
  }
  Serial.println("VL53L0X listo.");
  sensor.startContinuous();
}

void loop() {
  uint16_t mm = sensor.readRangeContinuousMillimeters();

  if (sensor.timeoutOccurred()) {
    Serial.println("El sensor dejo de responder");
  } else if (mm >= 8190) {
    Serial.println("Fuera de rango");
  } else {
    Serial.print(mm);
    Serial.println(" mm");
  }
  delay(200);
}
