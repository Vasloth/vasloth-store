"""Genera los manuales de kit (4 paginas A4) y su programa .ino.
Uso: python generar-kits.py CARPETA_DE_SALIDA   (necesita Google Chrome)"""
import base64, html, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.abspath(sys.argv[1])
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
b64 = lambda f: base64.b64encode(open(os.path.join(AQUI, f), "rb").read()).decode()
QR = "data:image/png;base64," + b64("qr.png")
URL = "https://espressif.github.io/arduino-esp32/package_esp32_index.json"

# ------------------------------------------------------------------ PLACAS
# Orden de pines tomado de la serigrafia de las placas que se venden.
PLACAS = {
 "c3": dict(nombre="ESP32-C3 Supermini", corto="ESP32-C3", v="3V3", g="G", sda=5, scl=6,
   izq=["5","6","7","8","9","10","20","21"], der=["5V","G","3V3","4","3","2","1","0"], usb="arriba",
   menu=[("Placa","ESP32C3 Dev Module"),("USB CDC On Boot","Enabled"),("Flash Size","4MB (32Mb)"),("Puerto","El que aparece al enchufar la placa")],
   aviso=("Activá USB CDC On Boot","Viene en <i>Disabled</i>. Si lo dejás así, el programa corre pero el Monitor Serie queda vacío. Es el problema más común de esta placa."),
   driver="No necesita driver: usa el USB propio del chip.",
   nosube="Mantené apretado <b>BOOT</b>, apretá y soltá <b>RST</b>, y soltá <b>BOOT</b>. Subí el programa y después apretá <b>RST</b> para que corra.",
   datos=[("Chip","ESP32-C3, 1 núcleo, 160 MHz"),("Conexión","WiFi 2,4 GHz y Bluetooth 5 LE"),("Memoria","400 KB de RAM, 4 MB de flash"),("Pines","13 GPIO, todos de 3,3 V"),("LED","GPIO8. Prende con LOW")],
   cuidados=["No uses GPIO2, 8 ni 9 para sensores: deciden cómo arranca la placa.","Para leer analógicos usá GPIO0, 1, 3 o 4. GPIO5 no lee analógicos con el WiFi prendido."]),
 "nodemcu": dict(nombre="ESP32 Nodemcu", corto="ESP32", v="3V3", g="GND", sda=21, scl=22,
   izq=["EN","VP","VN","D34","D35","D32","D33","D25","D26","D27","D14","D12","D13","GND","VIN"],
   der=["D23","D22","TX0","RX0","D21","D19","D18","D5","D17","D16","D4","D2","D15","GND","3V3"], usb="abajo",
   menu=[("Placa","ESP32 Dev Module"),("Upload Speed","921600. Si falla, 115200"),("Flash Size","4MB (32Mb)"),("Puerto","El que aparece al enchufar la placa")],
   aviso=("Si no aparece el puerto, falta el driver CH340","En Windows 10 y 11 se suele instalar solo. Si no, y siempre en macOS, bajalo de <b>wch.cn</b>. En Linux ya viene."),
   driver="",
   nosube="Dale a <b>Subir</b> y, cuando diga «Connecting…», mantené apretado <b>BOOT</b>. Soltalo cuando diga «Writing at 0x…».",
   datos=[("Chip","ESP32-WROOM-32, 2 núcleos, 240 MHz"),("Conexión","WiFi 2,4 GHz, Bluetooth clásico y BLE"),("Memoria","520 KB de RAM, 4 MB de flash"),("Pines","Todos de 3,3 V"),("LED","GPIO2")],
   cuidados=["D34, D35, VP y VN son solo de entrada. No uses TX0 ni RX0: van al USB.","No conectes nada que ponga D12 en alto al arrancar: la placa no enciende."]),
}
# ----------------------------------------------------------------- SENSORES
def i2c(vcc, extra=""):
    return lambda p: [(vcc, p["v"], "Alimentación, 3,3 V"), ("GND", p["g"], "Masa"),
                      ("SCL", pin(p, p["scl"]), "Reloj"), ("SDA", pin(p, p["sda"]), "Datos")]
def pin(p, n): return str(n) if p["corto"] == "ESP32-C3" else f"D{n}"
def wire(p): return f"#define PIN_SDA {p['sda']}\n#define PIN_SCL {p['scl']}"

SENSORES = {
 "temp": dict(titulo="Kit Sensor Temperatura <b>DS18B20</b>", chip="DS18B20", sku="TEMP", archivo="Temperatura DS18B20", ino="ds18b20_esp32.ino",
   que="Medí temperatura con una sonda de acero sumergible y leela en la compu.",
   trae=["Sonda DS18B20 con cable","2 resistencias de 4,7 kΩ (se usa una; la otra es de repuesto)"], cables=3,
   conex=lambda p: [("Rojo", p["v"], "Alimentación, 3,3 V"), ("Amarillo", pin(p, 4), "Datos"), ("Negro", p["g"], "Masa")],
   fila_extra=("Resistencia 4,7 kΩ","Entre amarillo y rojo","Obligatoria"),
   aviso=("La resistencia de 4,7 kΩ va sí o sí","Se conecta entre el cable <b>amarillo</b> y el <b>rojo</b>. Sin ella vas a leer −127 °C. No importa de qué lado la pongas."),
   ojo="Los colores pueden cambiar según el lote. Si tu sonda trae otros, escribinos antes de conectarla: invertir alimentación y masa puede quemarla.",
   libs=[("OneWire","Paul Stoffregen"),("DallasTemperature","Miles Burton")], libnota="Son dos. Instalá las dos.",
   code=lambda p: """#include <OneWire.h>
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
""", sale="Sensores encontrados: 1\n23.44 C\n23.50 C", prueba="Agarrá la punta de acero con la mano: la temperatura tiene que subir de a poco.",
   datos=[("Rango de la sonda","−55 a 100 °C (el chip llega a 125, el cable no)"),("Precisión","±0,5 °C entre −10 y 85 °C"),("Resolución","0,0625 °C"),("Tiempo por lectura","0,75 segundos"),("Líquidos","Agua, aceite y glicol. No usar en ácidos")],
   seguir=["<b>Más sondas en el mismo pin.</b> Uní los rojos, los amarillos y los negros. Alcanza con una sola resistencia para todas. Cada una se lee con <code>getTempCByIndex(0)</code>, <code>(1)</code>, <code>(2)</code>…",
           "<b>Lecturas más rápidas.</b> Con <code>sensor.setResolution(9)</code> en <code>setup()</code> tarda 0,09 segundos y mide de a 0,5 °C."]),
 "dist": dict(titulo="Kit Sensor Distancia <b>VL53L0X</b>", chip="VL53L0X", sku="DIST", archivo="Distancia VL53L0X", ino="vl53l0x_i2c_esp32.ino",
   que="Medí distancias de hasta 2 metros con un láser y leelas en la compu.",
   trae=["Sensor láser VL53L0X","Tira de pines"], cables=4, conex=i2c("VIN"), fila_extra=None,
   aviso=("Conectalo a 3,3 V, no a 5 V","Con 5 V podés dañar el sensor. Y si la ventanita negra trae una película protectora, sacala: con ella puesta no mide."),
   ojo="Si la tira de pines viene suelta, soldala. Apoyada, sin soldar, no hace buen contacto.",
   libs=[("VL53L0X","Pololu")], libnota="Tiene que ser la de Pololu. La de Adafruit no sirve con este programa.",
   code=lambda p: f"""#include <Wire.h>
#include <VL53L0X.h>

{wire(p)}

VL53L0X sensor;

void setup() {{
  Serial.begin(115200);
  delay(2000);
  Wire.begin(PIN_SDA, PIN_SCL);
  sensor.setTimeout(500);

  if (!sensor.init()) {{
    Serial.println("No se detecta el VL53L0X. Revisa los cables.");
    while (true) delay(1000);
  }}
  Serial.println("VL53L0X listo.");
  sensor.startContinuous();
}}

void loop() {{
  uint16_t mm = sensor.readRangeContinuousMillimeters();

  if (sensor.timeoutOccurred()) {{
    Serial.println("El sensor dejo de responder");
  }} else if (mm >= 8190) {{
    Serial.println("Fuera de rango");
  }} else {{
    Serial.print(mm);
    Serial.println(" mm");
  }}
  delay(200);
}}
""", sale="VL53L0X listo.\n243 mm\n244 mm\nFuera de rango", prueba="Poné una hoja blanca a 20 cm del sensor y acercala: el número tiene que bajar.",
   datos=[("Alcance","Hasta 2 m, con objeto claro y poca luz"),("Uso general","Hasta 1,2 m con este programa"),("Resolución","1 mm"),("Ángulo de visión","25°"),("Temperatura","−20 a 70 °C"),("Dirección I²C","0x29")],
   seguir=["<b>Más precisión.</b> Antes de <code>startContinuous()</code> agregá <code>sensor.setMeasurementTimingBudget(200000);</code>. Cada lectura tarda 0,2 segundos y es más estable.",
           "<b>Sumar otros sensores.</b> En los mismos dos cables, SDA y SCL, podés conectar otros módulos I²C que tengan otra dirección."]),
 "luz": dict(titulo="Kit Sensor de Luz <b>BH1750</b>", chip="BH1750", sku="LUZ", archivo="Luz BH1750", ino="bh1750_esp32.ino",
   que="Medí cuánta luz hay, directo en lux, y leela en la compu.",
   trae=["Sensor de luz BH1750 (GY-302)","Tira de pines"], cables=4, conex=i2c("VCC"), fila_extra=("ADDR","Sin conectar","No se usa"),
   aviso=("Conectalo a 3,3 V","Es la tensión de los pines de la placa. El quinto pin, <b>ADDR</b>, queda sin conectar."),
   ojo="Si la tira de pines viene suelta, soldala. Apoyada, sin soldar, no hace buen contacto.",
   libs=[("BH1750","Christopher Laws")], libnota="Hay varias con nombre parecido. Fijate en el autor.",
   code=lambda p: f"""#include <Wire.h>
#include <BH1750.h>

{wire(p)}

BH1750 sensor(0x23);

void setup() {{
  Serial.begin(115200);
  delay(2000);
  Wire.begin(PIN_SDA, PIN_SCL);

  if (!sensor.begin(BH1750::CONTINUOUS_HIGH_RES_MODE, 0x23, &Wire)) {{
    Serial.println("No se encontro el BH1750. Revisa los cables.");
    while (true) delay(1000);
  }}
  Serial.println("BH1750 listo.");
}}

void loop() {{
  if (sensor.measurementReady()) {{
    float lux = sensor.readLightLevel();

    if (lux < 0) {{
      Serial.println("Error al leer el sensor");
    }} else {{
      Serial.print(lux, 1);
      Serial.println(" lx");
    }}
  }}
  delay(500);
}}
""", sale="BH1750 listo.\n325.0 lx\n318.3 lx\n12.5 lx", prueba="Tapá el sensor con la mano y el número baja. Acercale la linterna del celular y sube.",
   datos=[("Rango","1 a 65.535 lux"),("Resolución","1 lux (0,5 en modo fino)"),("Precisión","±20 %"),("Tiempo por lectura","0,12 segundos"),("Dirección I²C","0x23, o 0x5C con ADDR a 3,3 V")],
   seguir=["<b>Para ubicarte con los números.</b> Luz tenue en casa: 50 lux. Oficina iluminada: 300 a 500. Al lado de una ventana, día nublado: 1.000. Afuera, a la sombra: 10.000.",
           "<b>Dos sensores a la vez.</b> En el segundo, conectá ADDR a 3,3 V y usá la dirección 0x5C. Van los dos en los mismos cables."]),
 "mov": dict(titulo="Kit Acelerómetro y Giroscopio <b>MPU6050</b>", chip="MPU6050", sku="MOV", archivo="Movimiento MPU6050", ino="mpu6050_esp32.ino",
   que="Medí inclinación, movimiento y giro en 3 ejes y leelos en la compu.",
   trae=["Módulo MPU6050 de 6 ejes (GY-521)","Tiras de pines"], cables=4, conex=i2c("VCC"), fila_extra=("XDA, XCL, AD0, INT","Sin conectar","No se usan"),
   aviso=("Conectalo a 3,3 V, no a 5 V","Las líneas de datos del chip no aguantan 5 V. Los otros cuatro pines quedan sin conectar."),
   ojo="Si la tira de pines viene suelta, soldala. Apoyada, sin soldar, no hace buen contacto.",
   libs=[("Adafruit MPU6050","Adafruit")], libnota="Cuando pregunte por las dependencias, elegí «Instalar todo».",
   code=lambda p: f"""#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

{wire(p)}

Adafruit_MPU6050 mpu;
sensors_event_t a, g, t;
float cx = 0, cy = 0, cz = 0;      // correccion del giroscopio

void setup() {{
  Serial.begin(115200);
  delay(2000);
  Wire.begin(PIN_SDA, PIN_SCL);

  if (!mpu.begin(0x68, &Wire)) {{
    Serial.println("No se encontro el MPU6050. Revisa los cables.");
    while (true) delay(1000);
  }}
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  Serial.println("Calibrando, dejalo quieto...");
  for (int i = 0; i < 300; i++) {{
    mpu.getEvent(&a, &g, &t);
    cx += g.gyro.x / 300;  cy += g.gyro.y / 300;  cz += g.gyro.z / 300;
    delay(5);
  }}
  Serial.println("MPU6050 listo.");
}}

void loop() {{
  mpu.getEvent(&a, &g, &t);
  Serial.printf("Acel m/s2  X:%.1f Y:%.1f Z:%.1f   ",
                a.acceleration.x, a.acceleration.y, a.acceleration.z);
  Serial.printf("Giro grados/s  X:%.0f Y:%.0f Z:%.0f\\n",
                (g.gyro.x - cx) * RAD_TO_DEG,
                (g.gyro.y - cy) * RAD_TO_DEG,
                (g.gyro.z - cz) * RAD_TO_DEG);
  delay(200);
}}
""", sale="Calibrando, dejalo quieto...\nMPU6050 listo.\nAcel m/s2  X:0.1 Y:-0.1 Z:9.8   Giro grados/s  X:0 Y:0 Z:0", prueba="Apoyado y quieto, Z marca cerca de 9,8: es la gravedad. Inclinalo y ese valor se reparte entre X e Y.",
   datos=[("Acelerómetro","3 ejes, de ±2 g a ±16 g"),("Giroscopio","3 ejes, de ±250 a ±2000 °/s"),("Resolución","16 bits por eje"),("Temperatura de uso","−40 a 85 °C"),("Dirección I²C","0x68, o 0x69 con AD0 a 3,3 V")],
   seguir=["<b>Ver la inclinación en grados.</b> <code>atan2(a.acceleration.y, a.acceleration.z) * RAD_TO_DEG</code> te da cuánto está girado hacia un costado.",
           "<b>Movimientos fuertes.</b> En <code>setup()</code> agregá <code>mpu.setAccelerometerRange(MPU6050_RANGE_8_G);</code> para golpes o vibración."]),
}
# ------------------------------------------------------------------ FALLAS
# (lo que ves, causa, solucion), igual que en las guias
M = lambda t: f'<span class="mono">{t}</span>'
NO_VE = lambda t, v: [(M(t), "SDA y SCL cruzados, o en otro pin", "Compará los cables con el dibujo de la página 1"),
                      ("", "No le llega corriente", f"Medí 3,3 V entre {v} y GND"),
                      ("", "Pines sin soldar", "Soldá la tira de pines: apoyada no hace buen contacto")]
FALLAS = {
 "temp": [(M("Sensores encontrados: 0"), "Falta la resistencia de 4,7 kΩ", "Ponela entre el amarillo y el rojo"),
          ("", "El amarillo está en otro pin", "Tiene que ir al pin <b>{dato}</b> de la placa"),
          (M("Sin respuesta"), "Cable flojo, o se soltó la resistencia", "Revisá los tres cables y la resistencia"),
          (M("85.00 C") + " clavado", "Es el valor con el que arranca: le llega mal la corriente", "Revisá el rojo y el negro"),
          ("Valores que saltan", "Cable muy largo, o cerca de motores", "Acortalo o alejalo de motores y fuentes")],
 "dist": NO_VE("No se detecta el VL53L0X", "VIN") + [
          (M("Fuera de rango") + " siempre", "Película protectora puesta, o nada enfrente", "Sacá la película y probá con una hoja blanca a 20 cm"),
          (M("Fuera de rango") + " al sol", "El sol tapa la luz del láser", "Usalo adentro o a la sombra"),
          ("Mide mal o de menos", "Objeto oscuro, vidrio, espejo o inclinado", "Probá con algo claro y de frente")],
 "luz": NO_VE("No se encontro el BH1750", "VCC") + [
          (M("0.0 lx") + " siempre", "El sensor está tapado o mira hacia abajo", "La ventanita blanca tiene que mirar a la luz"),
          (M("54612.5 lx") + " clavado", "Demasiada luz: llegó al máximo", "Alejalo del sol directo o de la lámpara")],
 "mov": NO_VE("No se encontro el MPU6050", "VCC") + [
          ("Quieto, el giro no marca cero", "Se movió mientras calibraba", "Reiniciá y dejalo quieto y apoyado 5 segundos"),
          ("El eje Z marca 9,8 quieto", "No es un error", "Es la gravedad. Está todo bien"),
          ("Falta " + M("Adafruit_Sensor.h"), "No se instalaron las dependencias", "Instalá <b>Adafruit Unified Sensor</b> y <b>Adafruit BusIO</b>")],
 "c3": [("Monitor Serie vacío", M("USB CDC On Boot") + " está en <i>Disabled</i>", "Ponelo en <b>Enabled</b> y volvé a subir"),
        ("No aparece el puerto", "El cable USB-C es de solo carga", "Probá otro cable. Si sigue igual, hacé el método del botón BOOT")],
 "nodemcu": [("No aparece el puerto", "Cable de solo carga, o falta el driver CH340", "Probá otro cable. Si sigue igual, instalá el driver"),
             (M("Failed to connect"), "La placa no entró en modo descarga", "Hacé el método del botón BOOT (página 2)"),
             (M("Brownout detector"), "Le falta corriente", "Conectala directo a la PC, sin hub")],
}
CHIPS = {"temp": ["−55 a 100 °C", "±0,5 °C", "Sonda sumergible"], "dist": ["Hasta 2 m", "Resolución 1 mm", "Láser · I²C"],
         "luz": ["1 a 65.535 lux", "Lux directo", "I²C"], "mov": ["6 ejes", "Aceleración y giro", "I²C"]}
PINES_I2C = ("PIN_SDA y PIN_SCL", "Los pines donde van los cables SDA y SCL del sensor")
CAMBIAR = {
 "temp": [("PIN_DATOS 4", "El pin donde va el cable amarillo"), ("delay(2000)", "Cada cuánto mide, en milisegundos. El de <b>loop()</b>: 2000 son 2 segundos"), ("Serial.print(t, 2)", "Cuántos decimales muestra. Con 1 vas a leer 23.4")],
 "dist": [PINES_I2C, ("delay(200)", "Cada cuánto muestra la distancia, en milisegundos"), ("Serial.print(mm)", "Muestra milímetros. Con " + "<b>mm / 10.0</b>" + " muestra centímetros")],
 "luz": [PINES_I2C, ("delay(500)", "Cada cuánto muestra la luz, en milisegundos"), ("Serial.print(lux, 1)", "Cuántos decimales muestra. Con 0 no muestra ninguno")],
 "mov": [PINES_I2C, ("delay(200)", "Cada cuánto muestra los datos, en milisegundos"), ("MPU6050_BAND_21_HZ", "Filtra la vibración. Con <b>MPU6050_BAND_5_HZ</b> es más estable y más lento")],
}
TITULO = {"temp": "Kit Temperatura DS18B20", "dist": "Kit Distancia VL53L0X", "luz": "Kit Luz BH1750", "mov": "Kit Movimiento MPU6050"}
POR_QUE = {"Placa": "Es la opción que corresponde a esta placa", "USB CDC On Boot": "<b>Crítico.</b> Sin esto no hay Monitor Serie", "Upload Speed": "Más lento, pero más seguro si el cable es malo",
           "Flash Size": "La memoria que trae la placa", "Puerto": "Si no aparece, mirá la página 4"}

# ------------------------------------------------------------------ DIBUJO
N, G1, G2, GD, G3, FONDO = "#0A0A0A", "#1C1C1C", "#3A3A3A", "#5C5C5C", "#767676", "#F6F6F8"
def ficha_pin(x, y, t, f, w=46, h=17, fs=9):
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="3" fill="{f}" stroke="{FONDO}" stroke-width=".8"/><text x="{x}" y="{y+fs*.36}" font-size="{fs}" font-weight="700" fill="#fff" text-anchor="middle">{t}</text>'

def dibujo(p, s):
    con = [(a, b) for a, b, _ in s["conex"](p)]; m = len(con)
    c3 = p["corto"] == "ESP32-C3"; temp = s["chip"] == "DS18B20"
    n = len(p["der"]); paso = 24 if c3 else 17.6
    X, A, y0 = 92, 150, 26 if c3 else 12
    y1 = y0 + (30 if c3 else 18); alto = n * paso + (34 if c3 else 46)
    Y = lambda i: y1 + i * paso
    cx, tot = X + A / 2, y0 + alto
    T = lambda x, y, t, fs=8.6, f=G2, w=400, an="middle": f'<text x="{x}" y="{y}" font-size="{fs}" font-weight="{w}" fill="{f}" text-anchor="{an}">{t}</text>'
    tono = lambda a: {"Rojo": N, "VIN": N, "VCC": N, "GND": G2, "Negro": G2}.get(a, GD)
    cable = lambda a: {"Rojo": "#C0392B", "Amarillo": "#D4A017", "Negro": G1, "VIN": N, "VCC": N, "GND": "#949494", "SCL": GD, "SDA": GD}[a]
    # --- placa
    o = [f'<rect x="{X}" y="{y0}" width="{A}" height="{alto}" rx="9" fill="{G1}"/>']
    yu = y0 - 14 if c3 else tot - 14
    o.append(f'<rect x="{cx-26}" y="{yu}" width="52" height="24" rx="6" fill="#949494"/><rect x="{cx-20}" y="{yu+6}" width="40" height="12" rx="5" fill="{G2}"/>')
    o.append(T(cx, yu + 15.5, "USB-C", 7.6, "#fff", 700))
    if c3:
        o.append(T(cx, y0 + 100, "ESP32-C3", 12, "#fff", 700) + T(cx, y0 + 115, "Supermini", 8.6, "#B5B5B5"))
        o.append(f'<rect x="{cx-26}" y="{tot-32}" width="52" height="20" rx="3" fill="{G2}"/>' + T(cx, tot - 19, "ANTENA", 7.6, "#fff"))
        for d, t in ((-23, "BOOT"), (23, "RST")): o.append(f'<rect x="{cx+d-9}" y="{y0+24}" width="18" height="13" rx="3" fill="{G2}"/>' + T(cx + d, y0 + 47, t, 6.8, "#B5B5B5"))
    else:
        o.append(f'<rect x="{cx-38}" y="{y0+10}" width="76" height="92" rx="5" fill="#B5B5B5"/>' + T(cx, y0 + 26, "ANTENA", 7.6, G1, 700) + T(cx, y0 + 60, "ESP32", 12, N, 700) + T(cx, y0 + 74, "Nodemcu", 8.6, G2))
        for d, t in ((-22, "EN"), (22, "BOOT")): o.append(f'<rect x="{cx+d-14}" y="{tot-50}" width="28" height="16" rx="3" fill="{G2}"/>' + T(cx + d, tot - 39, t, 7, "#D2D2D2"))
    # --- pines
    usados = {b: a for a, b in con}; pos = {}; pines = []
    for lado, lista in (("i", p["izq"]), ("d", p["der"])):
        for i, nom in enumerate(lista):
            y, x = Y(i), X if lado == "i" else X + A
            if nom in usados and not (lado == "i" and nom in p["der"]):
                pos[nom] = (lado, x, y); pines.append(ficha_pin(x, y, nom, tono(usados[nom])))
            else:
                o.append(f'<rect x="{x-6}" y="{y-5}" width="12" height="10" rx="2" fill="#949494"/>')
                o.append(T(x + (11 if lado == "i" else -11), y + 3, nom, 8, "#B5B5B5", 400, "start" if lado == "i" else "end"))
    # --- sensor: posicion de cada contacto
    ps = 38 if temp else 34; sx = 540
    sy = max(y0 + alto / 2 - (m - 1) * ps / 2, 50)
    if temp and abs(pos[p["v"]][2] - sy) < 14: sy = pos[p["v"]][2]
    ys = [sy + k * ps for k in range(m)]
    # --- cables, cada uno por su carril para que no se pisen
    orden = sorted(range(m), key=lambda k: (pos[con[k][1]][0] == "i", pos[con[k][1]][2])); hilos = []
    for r, k in enumerate(orden):
        a, b = con[k]; lado, x, y = pos[b]
        if lado == "d": d = f"M{x+20} {y}H{306+30*r}V{ys[k]}H{sx}"
        else:
            j = p["izq"].index(b); lx = X - 40 - 16 * (1 - j); by = tot + 14 + 14 * (1 - j); ch = 424 - 26 * (a != "SDA")
            d = f"M{x-20} {y}H{lx}V{by}H{ch}V{ys[k]}H{sx}"
        hilos.append((d, cable(a)))
    for d, c in hilos: o.append(f'<path d="{d}" fill="none" stroke="{FONDO}" stroke-width="8.5"/><path d="{d}" fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round"/>')
    o += pines
    # --- sensor
    if temp:
        rx = 446; a, b = ys[0], ys[1]; q = (a + b) / 2
        o.append(f'<path d="M{rx} {a}V{b}" stroke="{N}" stroke-width="2"/><rect x="{rx-11}" y="{q-10}" width="22" height="20" rx="3" fill="#fff" stroke="{N}" stroke-width="2"/><circle cx="{rx}" cy="{a}" r="4.5" fill="#C0392B"/><circle cx="{rx}" cy="{b}" r="4.5" fill="#D4A017"/>')
        o.append(T(rx + 17, q + 1, "4,7 kΩ", 11, N, 700, "start") + T(rx + 17, q + 11, "obligatoria", 7.8, G2, 400, "start"))
        yc = ys[1]
        for k, c in enumerate(("#C0392B", "#D4A017", G1)): o.append(f'<path d="M{sx} {ys[k]}C{sx+34} {ys[k]} {sx+20} {yc} {sx+52} {yc}" fill="none" stroke="{c}" stroke-width="3.5"/>')
        for k, (nom, _) in enumerate(con): o.append(ficha_pin(sx - 6, ys[k], nom.lower(), cable(nom), 50))
        o.append(f'<path d="M{sx+50} {yc}h20" stroke="{G1}" stroke-width="10"/><rect x="{sx+66}" y="{yc-10}" width="13" height="20" rx="3" fill="{G2}"/><path d="M{sx+77} {yc-13}h62a13 13 0 0 1 0 26h-62z" fill="#949494"/><rect x="{sx+79}" y="{yc-9}" width="62" height="6" rx="3" fill="#E6E6E6"/>')
        o.append(T(sx + 104, yc + 30, "sonda DS18B20", 9.6, N, 700))
    else:
        extra = {"VL53L0X": [], "BH1750": ["ADDR"], "MPU6050": ["XDA", "XCL", "AD0", "INT"]}[s["chip"]]
        pe = 17; h = (m - 1) * ps + len(extra) * pe + (44 if not extra else 40); W = 116
        o.append(f'<rect x="{sx+4}" y="{ys[0]-22}" width="{W}" height="{h}" rx="9" fill="{G1}"/>')
        for k, (nom, _) in enumerate(con): o.append(ficha_pin(sx + 4, ys[k], nom, tono(nom)))
        for k, nom in enumerate(extra):
            y = ys[-1] + 22 + k * pe - (0 if k == 0 else 0)
            o.append(f'<rect x="{sx-2}" y="{y-5}" width="12" height="10" rx="2" fill="#949494"/>' + T(sx + 15, y + 3, nom, 8, "#B5B5B5", 400, "start"))
        qx, qy = sx + 80, ys[0] - 22 + h / 2 - 6
        if s["chip"] == "VL53L0X": o.append(f'<rect x="{qx-25}" y="{qy-22}" width="50" height="36" rx="5" fill="{N}"/><rect x="{qx-18}" y="{qy-12}" width="15" height="15" rx="2" fill="{G1}" stroke="{GD}"/><rect x="{qx+3}" y="{qy-12}" width="15" height="15" rx="2" fill="{G1}" stroke="{GD}"/>')
        elif s["chip"] == "BH1750": o.append(f'<rect x="{qx-18}" y="{qy-22}" width="36" height="36" rx="5" fill="#E6E6E6" stroke="#B5B5B5" stroke-width="1.5"/>')
        else: o.append(f'<rect x="{qx-19}" y="{qy-24}" width="38" height="38" rx="4" fill="{N}"/><circle cx="{qx-12}" cy="{qy-17}" r="2" fill="{G3}"/>')
        o.append(T(qx, qy + 30, s["chip"], 10.5, "#fff", 700))
        for k, t in enumerate(("3,3 V", "masa", "reloj", "datos")): o.append(T(sx - 26, ys[k] - 6, t, 8.4, N, 500, "end"))
    H = tot + (34 if any(v[0] == "i" for v in pos.values()) else 12 if c3 else 14)
    return f'<svg viewBox="0 0 700 {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Conexión de {s["chip"]} con {p["nombre"]}">{"".join(o)}</svg>'

# ------------------------------------------------------------------ PAGINA
# Mismo estilo.css que las fichas y guias; aca solo van las paginas fijas.
CSS = re.sub(r'url\("tipografia/([^"]+)"\)', lambda m: "url(data:font/woff2;base64," + b64("tipografia/" + m[1]) + ")", open(os.path.join(AQUI, "estilo.css"), encoding="utf8").read())
CSS = re.sub(r"@page\s*{[^}]*}", "@page{size:A4;margin:0}", CSS) + """
.p{width:210mm;height:296.8mm;padding:14mm 13mm 0;position:relative;overflow:hidden;break-after:page}.p:last-child{break-after:auto}
.p>h2:first-child{margin-top:0}
.pie{position:absolute;left:13mm;right:13mm;bottom:8mm}
body{font-size:11.2px}table{font-size:10.4px}.card p{font-size:10px}.card .k,th{font-size:8.8px}figcaption{font-size:9.6px}.box .titulo{font-size:11px}
.hero .sub{font-size:11.6px}h2{margin-top:18px}
.card ul{margin:2px 0 0}.card li{margin-bottom:2px}.g4{grid-template-columns:repeat(4,1fr)}
.card .v{line-height:1.3}.g4 .v,.g3 .v{font-size:13px}
pre{font-family:"Cascadia Mono",Consolas,monospace;margin:6px 0;white-space:pre}
.cod{background:var(--plane);padding:11px 13px;border-radius:7px;border:1px solid var(--hairline);font-size:10.6px;line-height:1.45}
.sal{background:#1C1C1C;color:#E6E6E6;padding:11px 13px;border-radius:8px;font-size:10.6px;line-height:1.55}
.col{display:inline-block;width:9px;height:9px;margin-right:4px}
.ayuda{display:flex;gap:16px;align-items:center;background:var(--negro);color:#fff;border-radius:2px;padding:13px 16px;position:absolute;left:13mm;right:13mm;bottom:17mm}
.ayuda img{width:27mm;background:#fff;border-radius:2px;flex:none}.ayuda p{margin:0 0 5px}.ayuda .g{font-size:15px;font-weight:300}
.ayuda .mono{background:var(--grafito);color:#fff;border-color:rgba(255,255,255,.2)}"""

def caja(tipo, ico, tit, txt): return f'<div class="box {tipo}"><div class="titulo"><span class="ico {tipo}">{ico}</span> {tit}</div><p>{txt}</p></div>'
def tabla(cab, filas, anchos, compacta=True, marca=()):
    t = f'<table{" class=t-compacta" if compacta else ""}><thead><tr>' + "".join(f'<th style="width:{w}%">{c}</th>' for c, w in zip(cab, anchos)) + "</tr></thead><tbody>"
    for i, f in enumerate(filas):
        t += '<tr style="background:#E6E6E6">' if i in marca else "<tr>"
        for j, c in enumerate(f):
            if j == 0 and c == "": continue
            n = 1
            while j == 0 and i + n < len(filas) and filas[i + n][0] == "": n += 1
            t += f'<td{f" rowspan={n} style=background:#fff" if n > 1 else ""}>{c}</td>'
        t += "</tr>"
    return t + "</tbody></table>"
def pasos(l): return tabla(("#", "Qué hacer"), [(f"<b>{i}</b>", x) for i, x in enumerate(l, 1)], (6, 94))
def datos(tit, filas, w): return f'<table class="t-compacta"><thead><tr><th colspan="2">{tit}</th></tr></thead><tbody>' + "".join(f'<tr><td style="width:{w}%">{a}</td><td>{b}</td></tr>' for a, b in filas) + "</tbody></table>"
def h2(n, t): return f'<h2><span class="n">{n}</span> {t}</h2>'
def carta(k, v, x=""): return f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div>{"<p>%s</p>" % x if x else ""}</div>'

def manual(ks, kp):
    s, p = SENSORES[ks], PLACAS[kp]; c3 = kp == "c3"; temp = ks == "temp"
    nombre = f"Manual Kit {s['archivo']} + {p['nombre']}"; plano = f"{TITULO[ks]} + {p['nombre']}"
    ino = f"kit_{ks}_{kp}.ino"; code = s["code"](p)
    pie = lambda n: f'<div class="pie"><span><b>VASLOTH STORE</b> · Manual del kit</span><span>{plano} · {n} de 4</span></div>'
    tag = lambda a, b: f'<span class="tag {"pwr" if a in ("Rojo","VIN","VCC") else "gnd" if a in ("Negro","GND") else "i2c"}">{b}</span>'
    color = {"Rojo": "#C0392B", "Amarillo": "#D4A017", "Negro": "#1C1C1C"}
    filas = [((f'<span class="col" style="background:{color[a]}"></span>' if temp else "") + f"<b>{a}</b>", tag(a, b), c) for a, b, c in s["conex"](p)]
    if temp: filas[1] = (filas[1][0], filas[1][1], "Datos. <b>Lleva la resistencia de 4,7 kΩ entre este cable y el rojo</b>")
    elif s["fila_extra"]: filas.append((f"<b>{s['fila_extra'][0]}</b>", s["fila_extra"][1], s["fila_extra"][2]))
    lista = lambda l: "<ul class=limpia>" + "".join(f"<li>{x}</li>" for x in l) + "</ul>"
    cap = "Placa vista de arriba, con el <b>USB-C hacia " + p["usb"] + "</b>. Conectá todo <b>con la placa desenchufada</b> y guiate siempre por lo que está impreso en cada una."
    fallas = [tuple(x.replace("{dato}", pin(p, 4)) for x in f) for f in FALLAS[ks] + FALLAS[kp]] + [("Símbolos raros en el monitor", "Velocidad equivocada", "Poné <b>115200</b> en el Monitor Serie")]
    libs = [carta(f"Librería{' %d' % i if len(s['libs']) > 1 else ''} · {b}", a) for i, (a, b) in enumerate(s["libs"], 1)]
    libs.append(carta("Driver USB", "Ninguno" if c3 else "CH340", "La compu la reconoce sola." if c3 else "Windows 10 y 11 suelen instalarlo solos. Si no, está en wch.cn."))
    if len(libs) == 2: libs[0] = libs[0].replace("</div></div>", f"</div><p>{s['libnota']}</p></div>")
    seguir = [re.match(r"<b>(.*?)\.</b> (.*)", x, re.S).groups() for x in s["seguir"]]
    h = f"""<!doctype html><html lang="es"><meta charset="utf-8"><title>{nombre}</title><style>{CSS}</style><body>
<div class="p"><div class="hero"><div class="marca"><span class="vasloth">Vasloth</span> Store · Manual del kit</div><h1>{TITULO[ks]}<br>+ {p['nombre']}</h1><div class="sub">{s['que']}</div>
<div class="chips">{''.join(f'<span class="chip {c}">{x}</span>' for x, c in zip(CHIPS[ks] + ["WiFi + Bluetooth"], ("azul", "aqua", "naranja", "")))}</div></div>
<div class="grid g2"><div class="card"><div class="k">Qué trae el kit</div>{lista([f"Placa {p['nombre']}"] + s['trae'])}</div><div class="card"><div class="k">Qué más necesitás</div>{lista(["Cable USB-C que lleve datos", f"Protoboard y {s['cables']} cables", "Una compu con Arduino IDE (gratis)"])}</div></div>
{caja("peligro", "!", s['aviso'][0], s['aviso'][1] + '</p><p>' + s['ojo'])}
{h2(1, "Conexión")}<figure>{dibujo(p, s)}<figcaption>{cap}</figcaption></figure>
{tabla(("Cable de la sonda" if temp else "Sensor", "Pin de la placa", "Para qué"), filas, (28, 20, 52))}
{pie(1)}</div>
<div class="p">{h2(2, "Preparar Arduino")}<p>Se hace una sola vez. Arduino IDE es gratis y se baja de <b>arduino.cc</b>.</p>
{pasos([f'{M("Archivo → Preferencias → URLs adicionales de gestor de placas")}, pegá:<br>{M(URL)}', f'{M("Herramientas → Placa → Gestor de placas")}, buscá <b>esp32</b> (de Espressif Systems) e instalá.', f'{M("Herramientas → Administrar bibliotecas")}, buscá e instalá ' + ("las dos librerías" if len(s["libs"]) > 1 else "la librería") + ' de acá abajo.'])}
<div class="grid g{len(libs)}">{''.join(libs)}</div>
{h2(3, "Subir el programa")}{pasos(["Enchufá la placa por USB-C.", f"Abrí un programa nuevo en Arduino, borrá lo que trae y copiá el de la página 3. También lo podés bajar: {M(ino)}.", f"Configurá el menú {M('Herramientas')} con la tabla de acá abajo.", "Tocá <b>Subir</b> y esperá a que termine.", f"Abrí {M('Herramientas → Monitor Serie')} y elegí <b>115200 baudios</b>."])}
{tabla(("Opción en Herramientas", "Valor", "Por qué"), [(a, f"<b>{b}</b>", POR_QUE[a]) for a, b in p['menu']], (28, 34, 38), marca=(1,) if c3 else ())}
{caja("peligro", "!", p['aviso'][0], p['aviso'][1])}
{caja("ok", "✓", "Si no sube: el método del botón BOOT", p['nosube'])}
{caja("ojo", "!", "Cuidá la placa", "<b>Los pines son de 3,3 V: con 5 V se queman.</b> " + " ".join(p['cuidados']))}
{pie(2)}</div>
<div class="p">{h2(4, "El programa")}<pre class="cod"{' style="font-size:10px;line-height:1.38"' if ks == 'mov' else ''}>{html.escape(code.strip())}</pre>
<h3>Salida esperada</h3><pre class="sal">{html.escape(s['sale'])}</pre>
{caja("ok", "✓", "Probalo", s['prueba'])}
<h3>Qué podés cambiar</h3>{tabla(("En el programa", "Qué hace"), [(M(a), b) for a, b in CAMBIAR[ks]], (34, 66))}{pie(3)}</div>
<div class="p">{h2(5, "Errores comunes")}{tabla(("Lo que ves", "Qué está pasando", "Cómo se arregla"), fallas, (28, 35, 37))}
{h2(6, "Para seguir")}<div class="grid g2">{''.join(f'<div class="card"><div class="k">{a}</div><p>{b}</p></div>' for a, b in seguir)}</div>
{h2(7, "Datos técnicos")}<div class="grid g2">{datos(s['chip'], s['datos'], 42)}{datos(p['nombre'], p['datos'], 28)}</div>
<div class="ayuda"><img src="{QR}"><div><p class="g">¿Te trabaste? Escribinos.</p><p>WhatsApp <b>+54 9 11 3396-4352</b> · vasloth.com</p><p>Con el código entrás a los manuales completos y programas, gratis: github.com/Vasloth/vasloth-store. Este programa es {M(ino)}, en la carpeta Kits.</p></div></div>
{pie(4)}</div></body></html>"""
    h = re.sub(r"(\d) (°C|cm|V|kΩ|m|mm|segundos|lux|baudios)\b", "\\1\u00a0\\2", h)
    return nombre, h, code

def generar(k):
    ks, kp = k; nombre, h, code = manual(ks, kp)
    carpeta = os.path.join(SALIDA, nombre.replace("Manual ", "")); os.makedirs(carpeta, exist_ok=True)
    tmp = tempfile.mkdtemp(); fh = os.path.join(tmp, "m.html"); fp = os.path.join(tmp, "m.pdf")
    open(fh, "w", encoding="utf8").write(h)
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/perfil", "--no-first-run", "--no-pdf-header-footer", f"--print-to-pdf={fp}", "file:///" + fh.replace("\\", "/")], timeout=50, capture_output=True)
    pdf = open(fp, "rb").read()
    # control: lugar libre (mm) entre el contenido y el pie de cada pagina
    js = """<script>document.fonts.ready.then(()=>{let k=96/25.4;document.title='LIBRE '+[...document.querySelectorAll('.p')].map(p=>{let f=p.querySelector('.ayuda')||p.querySelector('.pie');let m=Math.max(...[...p.children].filter(e=>e!=f&&e.className!='pie').map(e=>e.getBoundingClientRect().bottom));return ((f.getBoundingClientRect().top-m)/k).toFixed(0)}).join(' ')})</script>"""
    open(fh, "w", encoding="utf8").write(h + js)
    dom = subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/perfil", "--virtual-time-budget=3000", "--dump-dom", "file:///" + fh.replace("\\", "/")], timeout=50, capture_output=True).stdout.decode("utf8")
    libre = re.search(r"LIBRE ([-\d ]+)", dom).group(1)
    open(os.path.join(carpeta, nombre + ".pdf"), "wb").write(pdf)
    ino = f"kit_{ks}_{kp}"; os.makedirs(os.path.join(carpeta, ino), exist_ok=True)
    open(os.path.join(carpeta, ino, ino + ".ino"), "w", encoding="utf8", newline="\n").write(f"// {nombre.replace('Manual ', '')} - Vasloth Store\n" + code)
    return nombre, len(re.findall(rb"/Type\s*/Page\b", pdf)), 'libre mm:', libre

if __name__ == "__main__":
    with ThreadPoolExecutor(3) as e:
        for r in e.map(generar, [(s, p) for s in SENSORES for p in PLACAS]): print(*r)
