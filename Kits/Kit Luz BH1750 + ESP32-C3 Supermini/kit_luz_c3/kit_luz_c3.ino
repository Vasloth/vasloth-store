// Kit Luz BH1750 + ESP32-C3 Supermini - Vasloth Store
#include <Wire.h>
#include <BH1750.h>

#define PIN_SDA 5
#define PIN_SCL 6

BH1750 sensor(0x23);

void setup() {
  Serial.begin(115200);
  delay(2000);
  Wire.begin(PIN_SDA, PIN_SCL);

  if (!sensor.begin(BH1750::CONTINUOUS_HIGH_RES_MODE, 0x23, &Wire)) {
    Serial.println("No se encontro el BH1750. Revisa los cables.");
    while (true) delay(1000);
  }
  Serial.println("BH1750 listo.");
}

void loop() {
  if (sensor.measurementReady()) {
    float lux = sensor.readLightLevel();

    if (lux < 0) {
      Serial.println("Error al leer el sensor");
    } else {
      Serial.print(lux, 1);
      Serial.println(" lx");
    }
  }
  delay(500);
}
