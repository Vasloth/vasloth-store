/*
 * BH1750 (modulo GY-302) - Sensor digital de luz ambiente (lux) por I2C
 * Placa: ESP32 (cualquiera)
 *
 * Conexion:
 *   VCC  -> 3.3V   (con ESP32 usa 3.3V)
 *   GND  -> GND
 *   SCL  -> GPIO22 (ESP32 clasico)  o  GPIO6 (ESP32-C3 SuperMini)
 *   SDA  -> GPIO21 (ESP32 clasico)  o  GPIO5 (ESP32-C3 SuperMini)
 *   ADDR -> libre (dir. 0x23). A VCC pasa a 0x5C (para usar dos sensores).
 *
 * Devuelve la iluminancia directamente en lux. Rango 1 - 65535 lx.
 *
 * Libreria: "BH1750" de Christopher Laws (Library Manager -> "BH1750").
 */

#include <Wire.h>
#include <BH1750.h>

// --- Pines I2C: descomenta el par que corresponda a tu placa ---
#define PIN_SDA 21      // ESP32 clasico (DevKit CH340C)
#define PIN_SCL 22

// #define PIN_SDA 5    // ESP32-C3 SuperMini: NO uses 8 y 9 (LED y boton BOOT)
// #define PIN_SCL 6

// Direccion 0x23 por defecto (ADDR libre). Para el segundo sensor: BH1750(0x5C)
BH1750 sensor(0x23);

void setup() {
  Serial.begin(115200);
  delay(500);

  Wire.begin(PIN_SDA, PIN_SCL);

  // Modos disponibles:
  //   CONTINUOUS_HIGH_RES_MODE    -> 1 lx   (por defecto, uso general)
  //   CONTINUOUS_HIGH_RES_MODE_2  -> 0.5 lx (luz baja, mas fino)
  //   CONTINUOUS_LOW_RES_MODE     -> 4 lx   (rapido, 16 ms)
  if (!sensor.begin(BH1750::CONTINUOUS_HIGH_RES_MODE, 0x23, &Wire)) {
    Serial.println("No se encontro el BH1750.");
    Serial.println("Revisa: 3.3V entre VCC y GND, y que SDA/SCL no esten cruzados.");
    while (1) delay(1000);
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

  delay(500);   // el modo H tarda ~120 ms por medicion
}
