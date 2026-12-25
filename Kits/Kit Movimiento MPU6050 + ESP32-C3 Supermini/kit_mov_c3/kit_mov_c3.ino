// Kit Movimiento MPU6050 + ESP32-C3 Supermini - Vasloth Store
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

#define PIN_SDA 5
#define PIN_SCL 6

Adafruit_MPU6050 mpu;
sensors_event_t a, g, t;
float cx = 0, cy = 0, cz = 0;      // correccion del giroscopio

void setup() {
  Serial.begin(115200);
  delay(2000);
  Wire.begin(PIN_SDA, PIN_SCL);

  if (!mpu.begin(0x68, &Wire)) {
    Serial.println("No se encontro el MPU6050. Revisa los cables.");
    while (true) delay(1000);
  }
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  Serial.println("Calibrando, dejalo quieto...");
  for (int i = 0; i < 300; i++) {
    mpu.getEvent(&a, &g, &t);
    cx += g.gyro.x / 300;  cy += g.gyro.y / 300;  cz += g.gyro.z / 300;
    delay(5);
  }
  Serial.println("MPU6050 listo.");
}

void loop() {
  mpu.getEvent(&a, &g, &t);
  Serial.printf("Acel m/s2  X:%.1f Y:%.1f Z:%.1f   ",
                a.acceleration.x, a.acceleration.y, a.acceleration.z);
  Serial.printf("Giro grados/s  X:%.0f Y:%.0f Z:%.0f\n",
                (g.gyro.x - cx) * RAD_TO_DEG,
                (g.gyro.y - cy) * RAD_TO_DEG,
                (g.gyro.z - cz) * RAD_TO_DEG);
  delay(200);
}
