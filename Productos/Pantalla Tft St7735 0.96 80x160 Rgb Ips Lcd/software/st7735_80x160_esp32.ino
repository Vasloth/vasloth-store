/*
 * Pantalla TFT ST7735S 0.96" 80x160 IPS - SPI
 * Placa: ESP32 (cualquiera)
 *
 * IMPORTANTE: este panel necesita el inicializador INITR_MINI160x80
 * (si no, la imagen sale corrida con basura en los bordes) y casi
 * siempre invertDisplay(true). Si los colores salen raros, probar
 * INITR_MINI160x80_PLUGIN y/o invertDisplay(false). Depende del lote.
 *
 * Conexion (ESP32 clasico):
 *   GND -> GND
 *   VCC -> 3.3V
 *   SCL/SCK  -> GPIO18   (SPI por hardware)
 *   SDA/MOSI -> GPIO23   (SPI por hardware)
 *   RES/RST  -> GPIO4
 *   DC/A0    -> GPIO2
 *   CS       -> GPIO5
 *   BLK/LED  -> 3.3V     (si queda suelto, la pantalla no ilumina)
 *
 * Libreria: "Adafruit ST7735 and ST7789 Library" + "Adafruit GFX" + "Adafruit BusIO".
 */

#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>
#include <SPI.h>

// --- Pines de control: descomenta el bloque que corresponda a tu placa ---
// ESP32 clasico (DevKit CH340C). SPI HW: SCK=18, MOSI=23.
#define PIN_CS   5
#define PIN_DC   2
#define PIN_RST  4

// ESP32-C3 SuperMini (SPI flexible; evita GPIO8 y GPIO9).
// Conecta ademas SCK a GPIO4 y MOSI a GPIO6.
// #define PIN_CS   7
// #define PIN_DC   2
// #define PIN_RST  3

Adafruit_ST7735 tft = Adafruit_ST7735(PIN_CS, PIN_DC, PIN_RST);

void dibujarTest() {
  tft.fillScreen(ST7735_BLACK);
  tft.setTextWrap(false);

  // Titulo
  tft.setCursor(6, 6);
  tft.setTextColor(ST7735_WHITE);
  tft.setTextSize(2);
  tft.println("VASLOTH");

  tft.setCursor(6, 28);
  tft.setTextColor(ST7735_CYAN);
  tft.setTextSize(1);
  tft.println("ST7735 0.96\"");
  tft.setCursor(6, 40);
  tft.println("80 x 160 IPS");

  // Tres barras de color para verificar RGB
  tft.fillRect(6,  58, 68, 14, ST7735_RED);
  tft.fillRect(6,  76, 68, 14, ST7735_GREEN);
  tft.fillRect(6,  94, 68, 14, ST7735_BLUE);
}

void setup() {
  Serial.begin(115200);
  delay(300);

  // Inicializador para el panel 0.96" 80x160 (aplica el offset correcto)
  tft.initR(INITR_MINI160x80);

  // Inversion de color: si el negro se ve blanco, cambia a false.
  tft.invertDisplay(true);

  tft.setRotation(0);   // 0/2 = vertical, 1/3 = horizontal

  Serial.println("ST7735 0.96 (80x160) listo.");
  Serial.println("Dibujando test...");

  dibujarTest();
}

void loop() {
  // Contador que sube, para ver que refresca bien
  static uint32_t n = 0;
  tft.fillRect(6, 118, 74, 12, ST7735_BLACK);
  tft.setCursor(6, 118);
  tft.setTextColor(ST7735_YELLOW);
  tft.setTextSize(1);
  tft.print("n = ");
  tft.print(n++);

  delay(500);
}
