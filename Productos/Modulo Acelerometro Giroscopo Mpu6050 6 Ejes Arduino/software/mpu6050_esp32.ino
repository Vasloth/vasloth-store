/*
 * MPU-6050 (modulo GY-521) - Acelerometro + giroscopo de 6 ejes por I2C
 * Placa: ESP32 (cualquiera)
 *
 * Conexion:
 *   VCC -> 3.3V   (con ESP32 usa 3.3V: el chip no tolera 5V en I2C)
 *   GND -> GND
 *   SCL -> GPIO22 (ESP32 clasico)  o  GPIO6 (ESP32-C3 SuperMini)
 *   SDA -> GPIO21 (ESP32 clasico)  o  GPIO5 (ESP32-C3 SuperMini)
 *   AD0 -> sin conectar (queda en 0x68). A VCC pasa a 0x69.
 *   INT -> sin conectar (no se usa en este ejemplo).
 *
 * Direccion I2C: 0x68 por defecto. WHO_AM_I (reg 0x75) devuelve 0x68.
 *
 * Libreria: "Adafruit MPU6050" (Library Manager). Acepta instalar sus
 * dependencias: "Adafruit Unified Sensor" y "Adafruit BusIO".
 */

#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

// --- Pines I2C: descomenta el par que corresponda a tu placa ---
#define PIN_SDA 21      // ESP32 clasico (DevKit CH340C)
#define PIN_SCL 22

// #define PIN_SDA 5    // ESP32-C3 SuperMini: NO uses 8 y 9 (LED y boton BOOT)
// #define PIN_SCL 6

Adafruit_MPU6050 mpu;

// Offsets del giroscopo que se calculan en reposo al arrancar (rad/s)
float gyroOffX = 0, gyroOffY = 0, gyroOffZ = 0;

void calibrarGiroscopo() {
  // Promedia lecturas con el sensor quieto para restar el offset de fabrica.
  Serial.print("Calibrando giroscopo, dejalo quieto...  ");
  const int N = 300;
  for (int i = 0; i < N; i++) {
    sensors_event_t a, g, t;
    mpu.getEvent(&a, &g, &t);
    gyroOffX += g.gyro.x;
    gyroOffY += g.gyro.y;
    gyroOffZ += g.gyro.z;
    delay(5);
  }
  gyroOffX /= N;
  gyroOffY /= N;
  gyroOffZ /= N;
  Serial.println("ok");
}

void setup() {
  Serial.begin(115200);
  delay(500);

  Wire.begin(PIN_SDA, PIN_SCL);

  // Si usas dos sensores, al segundo (AD0 a VCC) pasale 0x69: mpu.begin(0x69, &Wire)
  if (!mpu.begin(0x68, &Wire)) {
    Serial.println("No se encontro el MPU6050.");
    Serial.println("Revisa: 3.3V entre VCC y GND, y que SDA/SCL no esten cruzados.");
    while (1) delay(1000);
  }
  Serial.println("MPU6050 listo.");

  // --- Escalas (opcional, estos son los valores por defecto) ---
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);   // +/-2g: inclinacion
  mpu.setGyroRange(MPU6050_RANGE_250_DEG);        // +/-250 deg/s
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);     // filtro pasabajos anti-ruido

  calibrarGiroscopo();
}

void loop() {
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);

  // Giro en deg/s, ya sin el offset (la libreria entrega rad/s)
  float gx = (g.gyro.x - gyroOffX) * 180.0 / PI;
  float gy = (g.gyro.y - gyroOffY) * 180.0 / PI;
  float gz = (g.gyro.z - gyroOffZ) * 180.0 / PI;

  Serial.print("Accel [m/s2]  X: "); Serial.print(a.acceleration.x, 2);
  Serial.print("  Y: ");             Serial.print(a.acceleration.y, 2);
  Serial.print("  Z: ");             Serial.print(a.acceleration.z, 2);
  Serial.print("    Giro [deg/s]  X: "); Serial.print(gx, 1);
  Serial.print("  Y: ");                 Serial.print(gy, 1);
  Serial.print("  Z: ");                 Serial.print(gz, 1);
  Serial.print("    Temp: ");            Serial.print(temp.temperature, 1);
  Serial.println(" C");

  // --- Angulo de inclinacion a partir del acelerometro (sin deriva) ---
  // Descomenta para ver pitch/roll en grados en vez de la aceleracion cruda:
  // float pitch = atan2(a.acceleration.x,
  //               sqrt(a.acceleration.y*a.acceleration.y +
  //                    a.acceleration.z*a.acceleration.z)) * 180.0 / PI;
  // float roll  = atan2(a.acceleration.y, a.acceleration.z) * 180.0 / PI;
  // Serial.print("Pitch: "); Serial.print(pitch, 1);
  // Serial.print("  Roll: "); Serial.println(roll, 1);

  delay(200);
}
