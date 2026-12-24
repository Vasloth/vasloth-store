# Vasloth Store — Documentación de productos

Fichas técnicas, guías de conexión y código de ejemplo de los componentes que vendemos. Todo verificado contra los datasheets oficiales de cada fabricante, con la fuente citada en cada dato.

Cada producto tiene:

- **Ficha técnica** (PDF): qué es, pinout dibujado, especificaciones con fuente, para qué sirve, contra qué compite, y qué lo hace fallar.
- **Guía de software** (PDF): conexión pin a pin a ESP32, librerías, pasos para correrlo y errores comunes con su solución.
- **Código de ejemplo** (`.ino`): programa mínimo y comentado para Arduino IDE, listo para subir.

---

## Productos

### 🔵 Placa ESP32 USB-C · CH340C (30 pines)
Placa de desarrollo con ESP32-WROOM-32: doble núcleo, WiFi + Bluetooth clásico y BLE, USB-C.

- [Ficha técnica](Productos/Placa%20ESP32%20USB%20C%20CH340C/ficha%20tecnica/ESP32%20USB-C%20CH340C%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Placa%20ESP32%20USB%20C%20CH340C/software/ESP32%20USB-C%20CH340C%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Placa%20ESP32%20USB%20C%20CH340C/software/esp32_ch340c_test.ino)

### 🟢 Placa ESP32-C3 SuperMini
Placa compacta de 22,5 × 18 mm con ESP32-C3: RISC-V, WiFi + Bluetooth 5 LE, USB-C nativo.

- [Ficha técnica](Productos/Placa%20Desarrollo%20Esp32%20C3%20Super%20Mini/ficha%20tecnica/ESP32-C3%20SuperMini%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Placa%20Desarrollo%20Esp32%20C3%20Super%20Mini/software/ESP32-C3%20SuperMini%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Placa%20Desarrollo%20Esp32%20C3%20Super%20Mini/software/esp32c3_supermini_test.ino)

> ⚠️ Antes de usarla: en el IDE de Arduino activá **USB CDC On Boot → Enabled**. Sin eso, el Monitor Serie no muestra nada. Está explicado en la guía.

### 🌡️ Sensor de temperatura DS18B20 — sonda sumergible
Termómetro digital 1-Wire en vaina de acero inoxidable. −55 a +125 °C, ±0,5 °C.

- [Ficha técnica](Productos/Sensor%20Digital%20Temperatura%20Ds18b20/ficha%20tecnica/DS18B20%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Sensor%20Digital%20Temperatura%20Ds18b20/software/DS18B20%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Sensor%20Digital%20Temperatura%20Ds18b20/software/ds18b20_esp32.ino)

> ⚠️ Necesita una **resistencia de 4,7 kΩ** entre el cable de datos y el de alimentación. Viene incluida con la sonda, y sin ella no funciona.

### 📏 Sensor láser de distancia VL53L0X (módulo I²C de 4 pines)
Medidor de distancia por tiempo de vuelo, hasta 2 m con resolución de 1 mm. Cuatro pines: VIN, GND, SCL, SDA.

- [Ficha técnica](Productos/Vl53l0x%20Modulo%20Sensor%20De%20Serie%20Pwm%20Salida%20L%C3%A1ser/ficha%20tecnica/VL53L0X%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Vl53l0x%20Modulo%20Sensor%20De%20Serie%20Pwm%20Salida%20L%C3%A1ser/software/VL53L0X%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Vl53l0x%20Modulo%20Sensor%20De%20Serie%20Pwm%20Salida%20L%C3%A1ser/software/vl53l0x_i2c_esp32.ino)

> ⚠️ Alimentalo con **3,3 V**, no con 5 V. Necesita la librería **VL53L0X de Pololu** (se instala desde el Library Manager). Si la ventana del sensor trae una película protectora, sacala antes de usarlo.

### 🧭 Acelerómetro + giróscopo MPU-6050 (6 ejes, módulo GY-521)
Sensor de movimiento: 3 ejes de acelerómetro + 3 de giróscopo en un chip, por I²C. Para drones, robots autobalanceados, inclinómetros y gestos.

- [Ficha técnica](Productos/Modulo%20Acelerometro%20Giroscopo%20Mpu6050%206%20Ejes%20Arduino/ficha%20tecnica/MPU6050%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Modulo%20Acelerometro%20Giroscopo%20Mpu6050%206%20Ejes%20Arduino/software/MPU6050%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Modulo%20Acelerometro%20Giroscopo%20Mpu6050%206%20Ejes%20Arduino/software/mpu6050_esp32.ino)

> ⚠️ Con ESP32 alimentalo con **3,3 V** (las líneas I²C del chip no toleran 5 V). El giróscopo **deriva**: el ejemplo lo calibra al arrancar, así que dejá el sensor quieto los primeros segundos. Librería **Adafruit MPU6050** (con sus dependencias).

### 🖥️ Pantalla TFT ST7735 0,96" · 80×160 IPS
Display color de 80×160 px en 0,96", IPS, controlador ST7735S, por SPI. Para tableros de datos, menúes, relojes y medidores.

- [Ficha técnica](Productos/Pantalla%20Tft%20St7735%200.96%2080x160%20Rgb%20Ips%20Lcd/ficha%20tecnica/ST7735%200.96%2080x160%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Pantalla%20Tft%20St7735%200.96%2080x160%20Rgb%20Ips%20Lcd/software/ST7735%200.96%2080x160%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Pantalla%20Tft%20St7735%200.96%2080x160%20Rgb%20Ips%20Lcd/software/st7735_80x160_esp32.ino)

> ⚠️ **No es plug-and-play.** Necesita el inicializador `INITR_MINI160x80` (si no, la imagen sale corrida) y casi siempre `invertDisplay(true)` para que los colores no salgan invertidos. El pin **BLK** tiene que ir a 3,3 V o la pantalla no ilumina. Es de **3,3 V**. Todo explicado en la guía.

### 💡 Sensor de luz ambiente BH1750 (lux, módulo GY-302)
Medidor de iluminancia que entrega el valor **directo en lux** por I²C, de 1 a 65.535 lx. Para brillo automático, domótica, estaciones meteo y detección día/noche.

- [Ficha técnica](Productos/Modulo%20Sensor%20Digital%20Luz%20Ambiente%20Lux%20Bh1750%20Arduino/ficha%20tecnica/BH1750%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Modulo%20Sensor%20Digital%20Luz%20Ambiente%20Lux%20Bh1750%20Arduino/software/BH1750%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Modulo%20Sensor%20Digital%20Luz%20Ambiente%20Lux%20Bh1750%20Arduino/software/bh1750_esp32.ino)

> ⚠️ Con ESP32 alimentalo con **3,3 V**. Entrega lux ya calculados, sin calibrar. Librería **BH1750 de Christopher Laws**.

### 🌦️ Sensor ambiental AHT20 + BMP280 (temperatura, humedad y presión)
Dos chips en una plaquita de 4 pines: el **AHT20** mide temperatura y humedad, y el **BMP280** presión atmosférica (de ahí se calcula la altitud). Los dos por el mismo bus I²C. Para estaciones meteorológicas, monitoreo ambiental y domótica.

- [Ficha técnica](Productos/Modulo%20Sensor%20Ambiental%20Aht20%20Bmp280%20Temperatura%20Humedad%20Presion/ficha%20tecnica/AHT20%20%2B%20BMP280%20-%20Ficha%20Tecnica.pdf)
- [Guía de software](Productos/Modulo%20Sensor%20Ambiental%20Aht20%20Bmp280%20Temperatura%20Humedad%20Presion/software/AHT20%20%2B%20BMP280%20-%20Guia%20de%20Software.pdf)
- [Código de ejemplo](Productos/Modulo%20Sensor%20Ambiental%20Aht20%20Bmp280%20Temperatura%20Humedad%20Presion/software/aht20_bmp280_esp32.ino)

> ⚠️ **Sólo 3,3 V.** El BMP280 admite 3,6 V como máximo absoluto: con 5 V se daña, aunque el AHT20 por su cuenta aguante hasta 5,5 V. Son **dos dispositivos I²C** (0x38 y 0x76/0x77) y se inicializan por separado. Librerías **Adafruit AHTX0** y **Adafruit BMP280**.

### 🧵 Cables para protoboard macho-macho (jumpers)
Accesorio de conexión (juego de cables dupont macho-macho). No lleva ficha técnica ni código: son los cables con los que armás todas las conexiones de arriba.

---

## Cómo usar el código de ejemplo

1. Instalá el [IDE de Arduino](https://www.arduino.cc/en/software).
2. Agregá el soporte de placas ESP32: `Archivo → Preferencias → URLs adicionales` → pegá `https://espressif.github.io/arduino-esp32/package_esp32_index.json`, después `Herramientas → Placa → Gestor de tarjetas` → buscá **esp32** → instalar.
3. Abrí el `.ino` del producto, seguí la guía de software para el cableado y las librerías, y subilo.

Todos los ejemplos imprimen el resultado por el Monitor Serie a **115200 baudios**.

## Fuentes

Los datos técnicos salen de los documentos oficiales de cada fabricante:

| Componente | Documento |
|---|---|
| ESP32-WROOM-32 | Espressif, *ESP32-WROOM-32 Datasheet* v3.7 |
| ESP32-C3 | Espressif, *ESP32-C3 Family Datasheet* V1.0 |
| CH340C | WCH, *CH340 Datasheet* v3B |
| DS18B20 | Dallas / Maxim / Analog Devices, *DS18B20 Datasheet* |
| VL53L0X | STMicroelectronics, *VL53L0X Datasheet* DocID029104 Rev 2 |
| MPU-6050 | InvenSense / TDK, *MPU-6000/6050 Product Specification* Rev 3.4 y *Register Map* RM-MPU-6000A Rev 4.2 |
| ST7735S | Sitronix, *ST7735S Datasheet* |
| BH1750 | ROHM, *BH1750FVI Datasheet* |
| AHT20 | ASAIR / Aosong, *AHT20 Product manuals* v1.1 (y página de producto de ASAIR para rango y precisión típica) |
| BMP280 | Bosch Sensortec, *BMP280 Data sheet* BST-BMP280-DS001-26 Rev. 1.26 |
| Pines por defecto en Arduino | `arduino-esp32`, archivos `pins_arduino.h` y `boards.txt` |

Cada tabla de la ficha indica la tabla o sección exacta de donde sale cada valor.

---

## Identidad visual

Las fichas siguen el **Manual de marca Vasloth** (19/12/2026):

- **Tipografía:** Vasloth Tec, en `_fuentes/tipografia/`. Cuatro grosores: Extra Light 200 para los títulos grandes, Light 300 para títulos y subtítulos, Regular 400 para el texto, Medium 500 para lo destacado.
- **La «a»:** el CSS activa `font-feature-settings: "ss01" 1`, que pone la «a» común en todo el texto. La triangular queda sólo para la palabra *Vasloth*, con la clase `.vasloth`.
- **Color:** blanco, negro y grises. Nada más. La jerarquía la hacen el tono, el grosor y el tamaño, no el color. Las advertencias críticas van en un bloque negro pleno, no en rojo.
- **Dos excepciones, y son a propósito:** los cables de la sonda DS18B20 se dibujan en su color real (rojo, amarillo y negro) porque el texto los nombra por color y sin eso el diagrama no se entiende. Es el mismo criterio del manual cuando dice que las fotos de los equipos conservan su color real.

Si editás un `_fuentes/*.html`, usá sólo los tonos de `estilo.css` (`--negro`, `--grafito`, `--gris-osc`, `--gris-texto`, `--gris-500/400/300/200`, `--gris-claro`, `--gris-fondo`). Para regenerar los PDF:

```bash
bash _fuentes/generar-pdfs.sh
```

---

<sub>Los archivos en `_fuentes/` son el HTML, el CSS y la tipografía con los que se generan los PDF. No hace falta tocarlos para usar la documentación.</sub>
