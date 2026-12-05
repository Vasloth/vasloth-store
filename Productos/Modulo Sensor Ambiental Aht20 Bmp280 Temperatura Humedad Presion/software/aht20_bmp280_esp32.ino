/*
 * AHT20 + BMP280 - Sensor ambiental por I2C
 * Placa: ESP32 (cualquiera)
 *
 * Mide temperatura, humedad, presion y calcula altitud.
 * Son DOS chips distintos en la misma plaquita, cada uno con su
 * propia direccion I2C: se inicializan por separado.
 *   AHT20  -> 0x38 (fija)       temperatura + humedad
 *   BMP280 -> 0x76 o 0x77       presion (+ su propia temperatura)
 *
 * Conexion:
 *   VDD -> 3.3V   <<< NUNCA 5V: el BMP280 admite 3.6V como maximo
 *   GND -> GND         absoluto y se dana. El AHT20 si aguanta 5V,
 *   SDA -> GPIO21      pero comparten la misma alimentacion.
 *   SCL -> GPIO22
 *
 * Librerias (Library Manager):
 *   - "Adafruit AHTX0"
 *   - "Adafruit BMP280 Library"  (acepta las dependencias que pida)
 */

#include <Wire.h>
#include <Adafruit_AHTX0.h>
#include <Adafruit_BMP280.h>

// --- Pines I2C: descomenta el par que corresponda a tu placa ---
#define PIN_SDA 21      // ESP32 clasico (DevKit CH340C)
#define PIN_SCL 22

// #define PIN_SDA 5    // ESP32-C3 SuperMini: NO uses 8 y 9 (LED y boton BOOT)
// #define PIN_SCL 6

/* Presion al nivel del mar, en hPa, para calcular la altitud.
   1013.25 es la atmosfera estandar y casi nunca es la presion real de hoy.
   Para altitud absoluta, pone aca el QNH del aeropuerto mas cercano.
   Para medir CAMBIOS de altura no hace falta tocarlo. */
#define PRESION_NIVEL_MAR 1013.25

Adafruit_AHTX0   aht;
Adafruit_BMP280  bmp;

bool hayAht = false;
bool hayBmp = false;

void escanearBus();

void setup() {
  Serial.begin(115200);
  delay(500);

  Wire.begin(PIN_SDA, PIN_SCL);

  // Primero mostramos que hay en el bus: resuelve de entrada si el
  // BMP280 de tu placa vino en 0x76 o en 0x77.
  escanearBus();

  // --- AHT20: temperatura y humedad ---
  hayAht = aht.begin();
  Serial.println(hayAht ? "AHT20 OK." : "No se detecta el AHT20 (0x38).");

  // --- BMP280: presion. Probamos las dos direcciones posibles ---
  if (bmp.begin(0x77)) {
    hayBmp = true;
    Serial.println("BMP280 OK en 0x77.");
  } else if (bmp.begin(0x76)) {
    hayBmp = true;
    Serial.println("BMP280 OK en 0x76.");
  } else {
    Serial.println("No se detecta el BMP280 (ni 0x76 ni 0x77).");
    Serial.println("Si alguna vez lo alimentaste con 5V, puede estar danado.");
  }

  if (hayBmp) {
    // Modo normal con sobremuestreo: buena precision sin complicarse
    bmp.setSampling(Adafruit_BMP280::MODE_NORMAL,
                    Adafruit_BMP280::SAMPLING_X2,     // temperatura
                    Adafruit_BMP280::SAMPLING_X16,    // presion
                    Adafruit_BMP280::FILTER_X16,
                    Adafruit_BMP280::STANDBY_MS_500);
  }

  Serial.println();
}

void loop() {
  if (!hayAht && !hayBmp) {
    Serial.println("Sin sensores. Revisa alimentacion (3.3V) y cableado.");
    delay(3000);
    return;
  }

  if (hayAht) {
    sensors_event_t humedad, temp;
    aht.getEvent(&humedad, &temp);        // el AHT20 lee las dos de una

    Serial.print("Temp     ");
    Serial.print(temp.temperature, 1);
    Serial.print(" C");

    if (hayBmp) {
      // El BMP280 mide su propia temperatura para compensar la presion.
      // Suele dar un poco mas alta que la ambiente por autocalentamiento:
      // la de referencia es la del AHT20.
      Serial.print("      (BMP280: ");
      Serial.print(bmp.readTemperature(), 1);
      Serial.print(" C)");
    }
    Serial.println();

    Serial.print("Humedad  ");
    Serial.print(humedad.relative_humidity, 1);
    Serial.println(" %HR");
  }

  if (hayBmp) {
    Serial.print("Presion  ");
    Serial.print(bmp.readPressure() / 100.0F, 1);   // Pa -> hPa
    Serial.println(" hPa");

    Serial.print("Altitud  ");
    Serial.print(bmp.readAltitude(PRESION_NIVEL_MAR), 1);
    Serial.print(" m  (referencia ");
    Serial.print(PRESION_NIVEL_MAR, 2);
    Serial.println(" hPa - ver guia)");
  }

  Serial.println("---");

  /* 2 segundos entre lecturas. No lo bajes: el datasheet del AHT20 pide
     que el tiempo activo no supere el 10% del intervalo, porque si no el
     sensor se autocalienta y la temperatura empieza a leer de mas. */
  delay(2000);
}

// Recorre el bus I2C y lista lo que encuentra, con el nombre del chip
// cuando la direccion es una de las conocidas de este modulo.
void escanearBus() {
  Serial.println("Escaneando el bus I2C...");
  int encontrados = 0;

  for (uint8_t dir = 1; dir < 127; dir++) {
    Wire.beginTransmission(dir);
    if (Wire.endTransmission() == 0) {
      encontrados++;
      Serial.print("  0x");
      if (dir < 16) Serial.print("0");
      Serial.print(dir, HEX);

      if (dir == 0x38)                    Serial.print("  AHT20 (temperatura + humedad)");
      else if (dir == 0x76 || dir == 0x77) Serial.print("  BMP280 (presion)");
      Serial.println();
    }
  }

  if (encontrados == 0) {
    Serial.println("  Nada. Revisa alimentacion (3.3V), SDA/SCL y soldaduras.");
  }
}
