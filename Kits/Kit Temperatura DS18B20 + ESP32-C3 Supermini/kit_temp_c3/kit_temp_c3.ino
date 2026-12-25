// Kit Temperatura DS18B20 + ESP32-C3 Supermini - Vasloth Store
#include <OneWire.h>
#include <DallasTemperature.h>

#define PIN_DATOS 4      // cable amarillo

OneWire oneWire(PIN_DATOS);
DallasTemperature sensor(&oneWire);

void setup() {
  Serial.begin(115200);
  delay(2000);
  sensor.begin();
  Serial.print("Sensores encontrados: ");
  Serial.println(sensor.getDeviceCount());
}

void loop() {
  sensor.requestTemperatures();
  float t = sensor.getTempCByIndex(0);

  if (t == DEVICE_DISCONNECTED_C) {
    Serial.println("Sin respuesta: revisa cables y resistencia");
    sensor.begin();      // vuelve a buscar la sonda
  } else {
    Serial.print(t, 2);
    Serial.println(" C");
  }
  delay(2000);
}
