"""Genera los manuales de kit (4 paginas A4) y su programa .ino.
Uso: python generar-kits.py CARPETA_DE_SALIDA   (necesita Google Chrome)"""
import base64, html, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.abspath(sys.argv[1])
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
b64 = lambda f: base64.b64encode(open(os.path.join(AQUI, f), "rb").read()).decode()
FUENTES = "".join("@font-face{font-family:VT;font-weight:%d;src:url(data:font/woff2;base64,%s)}" % (w, b64(f"tipografia/VaslothTec-{n}.woff2"))
                  for w, n in ((200, "ExtraLight"), (300, "Light"), (400, "Regular"), (500, "Medium")))
LOGO = open(os.path.join(AQUI, "logo.svg"), encoding="utf8").read().replace('#000"', '#0A0A0A"')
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
   fallas=[("El Monitor Serie queda vacío","Poné <b>USB CDC On Boot</b> en <b>Enabled</b> y volvé a subir el programa."),
           ("No aparece el puerto","Probá otro cable USB-C: muchos solo cargan y no llevan datos. Si sigue igual, hacé el paso «Si no sube»."),
           ],
   datos=[("Chip","ESP32-C3, 1 núcleo, 160 MHz"),("Conexión","WiFi 2,4 GHz y Bluetooth 5 LE"),("Memoria","400 KB de RAM, 4 MB de flash"),("Pines","13 GPIO, todos de 3,3 V"),("LED","GPIO8. Prende con LOW")],
   cuidados=["No uses GPIO2, 8 ni 9 para sensores: deciden cómo arranca la placa.","Para leer analógicos usá GPIO0, 1, 3 o 4. GPIO5 no lee analógicos con el WiFi prendido."]),
 "nodemcu": dict(nombre="ESP32 Nodemcu", corto="ESP32", v="3V3", g="GND", sda=21, scl=22,
   izq=["EN","VP","VN","D34","D35","D32","D33","D25","D26","D27","D14","D12","D13","GND","VIN"],
   der=["D23","D22","TX0","RX0","D21","D19","D18","D5","D17","D16","D4","D2","D15","GND","3V3"], usb="abajo",
   menu=[("Placa","ESP32 Dev Module"),("Upload Speed","921600. Si falla, 115200"),("Flash Size","4MB (32Mb)"),("Puerto","El que aparece al enchufar la placa")],
   aviso=("Si no aparece el puerto, falta el driver CH340","En Windows 10 y 11 se suele instalar solo. Si no, y siempre en macOS, bajalo de <b>wch.cn</b>. En Linux ya viene."),
   driver="",
   nosube="Dale a <b>Subir</b> y, cuando diga «Connecting…», mantené apretado <b>BOOT</b>. Soltalo cuando diga «Writing at 0x…».",
   fallas=[("No aparece el puerto","Probá otro cable USB-C: muchos solo cargan y no llevan datos. Si sigue igual, instalá el driver CH340."),
           ("Failed to connect","Hacé el paso «Si no sube». Si se corta a la mitad, bajá <b>Upload Speed</b> a 115200."),
           ("Brownout detector was triggered","Le falta corriente. Conectala directo a la PC, sin hub.")],
   datos=[("Chip","ESP32-WROOM-32, 2 núcleos, 240 MHz"),("Conexión","WiFi 2,4 GHz, Bluetooth clásico y BLE"),("Memoria","520 KB de RAM, 4 MB de flash"),("Pines","Todos de 3,3 V"),("LED","GPIO2")],
   cuidados=["D34, D35, VP y VN son solo de entrada. No uses TX0 ni RX0: van al USB.","No conectes nada que ponga D12 en alto al arrancar: la placa no enciende."]),
}
# ----------------------------------------------------------------- SENSORES
def i2c(vcc, extra=""):
    return lambda p: [(vcc, p["v"], "Alimentación, 3,3 V"), ("GND", p["g"], "Masa"),
                      ("SCL", pin(p, p["scl"]), "Reloj"), ("SDA", pin(p, p["sda"]), "Datos")]
def pin(p, n): return str(n) if p["corto"] == "ESP32-C3" else f"D{n}"
CRUZADOS = "Revisá que no estén cruzados <b>SDA</b> y <b>SCL</b>, y que haya 3,3 V entre {v} y GND. Si los pines están sin soldar, soldalos."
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
   fallas=[("Sensores encontrados: 0, o «Sin respuesta»","Revisá que la resistencia esté entre amarillo y rojo, y que el amarillo vaya al pin {dato}."),
           ("Marca 85 °C fijo","Es el valor con el que arranca el sensor. Le llega mal la alimentación: revisá el rojo y el negro."),
           ("Los valores saltan","Pasa con cables muy largos. Acortalos o alejalos de motores y fuentes.")],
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
   fallas=[("No se detecta el VL53L0X",CRUZADOS.format(v="VIN")),
           ("Siempre dice «Fuera de rango»","Sacá la película de la ventanita y probá con una hoja blanca a 20 cm."),
           ("Mide mal o menos de lo esperado","El sol directo, el vidrio, los espejos y los objetos negros le cuestan. Probá adentro y con algo claro.")],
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
   fallas=[("No se encontró el BH1750",CRUZADOS.format(v="VCC")),
           ("Marca 0 lx siempre","No le llega luz. Fijate que el sensor, el cuadradito chico, mire hacia arriba y no esté tapado."),
           ("Marca 54612 lx fijo","Hay demasiada luz directa y se pasó de rango. Alejalo del sol o de la lámpara.")],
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
   fallas=[("No se encontró el MPU6050",CRUZADOS.format(v="VCC")),
           ("Quieto, el giro no marca cero","Se movió mientras calibraba. Reiniciá la placa y dejalo apoyado unos 5 segundos."),
           ("No compila: falta Adafruit_Sensor.h","Instalá también <b>Adafruit Unified Sensor</b> y <b>Adafruit BusIO</b>.")],
   datos=[("Acelerómetro","3 ejes, de ±2 g a ±16 g"),("Giroscopio","3 ejes, de ±250 a ±2000 °/s"),("Resolución","16 bits por eje"),("Temperatura de uso","−40 a 85 °C"),("Dirección I²C","0x68, o 0x69 con AD0 a 3,3 V")],
   seguir=["<b>Ver la inclinación en grados.</b> <code>atan2(a.acceleration.y, a.acceleration.z) * RAD_TO_DEG</code> te da cuánto está girado hacia un costado.",
           "<b>Movimientos fuertes.</b> En <code>setup()</code> agregá <code>mpu.setAccelerometerRange(MPU6050_RANGE_8_G);</code> para golpes o vibración."]),
}
# ------------------------------------------------------------------ DIBUJO
def dibujo(p, s):
    con = [(a, b) for a, b, _ in s["conex"](p)]
    usados = {b for _, b in con}
    n = len(p["der"]); paso = 27 if n == 8 else 18.5
    y0 = 52 if p["usb"] == "arriba" else 30
    X, A = 118, 150                                   # placa: borde izquierdo y ancho
    alto = n * paso + (22 if n == 8 else 62)
    Y = lambda i: y0 + 20 + i * paso
    o = [f'<rect x="{X}" y="{y0}" width="{A}" height="{alto}" rx="6" fill="#fff" stroke="#0A0A0A" stroke-width="1.6"/>']
    cx = X + A / 2
    yu = y0 - 14 if p["usb"] == "arriba" else y0 + alto - 14
    o.append(f'<rect x="{cx-22}" y="{yu}" width="44" height="28" rx="6" fill="#E6E6E6" stroke="#0A0A0A" stroke-width="1.2"/><text x="{cx}" y="{yu+18}" font-size="10" text-anchor="middle">USB-C</text>')
    o.append(f'<text x="{cx}" y="{y0+alto/2+2}" font-size="13" font-weight="500" text-anchor="middle">{p["corto"]}</text>')
    pos = {}
    for lado, lista in (("i", p["izq"]), ("d", p["der"])):
        for i, nom in enumerate(lista):
            y = Y(i); x = X if lado == "i" else X + A
            # el GND de la izquierda no se usa: se cablea el de la derecha
            u = nom in usados and not (lado == "i" and nom in p["der"])
            if u: pos[nom] = (lado, x, y)
            o.append(f'<circle cx="{x}" cy="{y}" r="{5 if u else 3.2}" fill="{"#0A0A0A" if u else "#fff"}" stroke="{"#0A0A0A" if u else "#949494"}" stroke-width="1.2"/>')
            tx, an = (x + 10, "start") if lado == "i" else (x - 10, "end")
            o.append(f'<text x="{tx}" y="{y+4}" font-size="{12.5 if u else 9.5}" font-weight="{500 if u else 400}" fill="{"#0A0A0A" if u else "#767676"}" text-anchor="{an}">{nom}</text>')
    sx = 520; tot = y0 + alto; m = len(con)
    ps = 46; sy0 = y0 + alto / 2 - (m - 1) * ps / 2
    if s["chip"] == "DS18B20":                        # rojo derecho, sin escalon
        yv = Y(p["der"].index(p["v"]))
        if abs(yv - sy0) < 8: sy0 = yv
    est = {"V": ("#0A0A0A", 3, ""), "G": ("#0A0A0A", 2.2, "7 4"), "SCL": ("#767676", 3, ""), "SDA": ("#767676", 2.2, "2 3")}
    rcol = {"Rojo": ("#C62828", 3, ""), "Amarillo": ("#E0A800", 3, ""), "Negro": ("#0A0A0A", 3, "")}
    orden = sorted(range(m), key=lambda k: (pos[con[k][1]][0] == "i", pos[con[k][1]][2]))
    hilos = []
    # carriles: se separan para que ningun tramo vertical pise a otro
    baja = [k for k in orden if pos[con[k][1]][0] == "d"]
    for r, k in enumerate(orden):
        a, b = con[k]; lado, x, y = pos[b]; ys = sy0 + k * ps
        col, w, dash = rcol.get(a) or est["V" if a in ("VIN", "VCC") else "G" if a == "GND" else a]
        ch = 312 + 34 * r
        if lado == "d": d = f"M{x+5} {y}H{ch}V{ys}H{sx}"
        else:
            j = p["izq"].index(b); lx = X - 28 - 20 * (1 - j); by = tot + 16 + 14 * (1 - j)
            ch = 446 - 26 * (a != "SDA")
            d = f"M{x-5} {y}H{lx}V{by}H{ch}V{ys}H{sx}"
        hilos.append((d, col, w, dash))
    for d, col, w, dash in hilos:
        o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w+5}"/><path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
    if s["chip"] == "DS18B20":
        rx = 478; y1, y2 = sy0, sy0 + ps
        o.append(f'<path d="M{rx} {y1}V{y2}" stroke="#0A0A0A" stroke-width="1.8"/><rect x="{rx-7}" y="{y1+10}" width="14" height="{ps-20}" rx="2" fill="#fff" stroke="#0A0A0A" stroke-width="1.6"/><circle cx="{rx}" cy="{y1}" r="4"/><circle cx="{rx}" cy="{y2}" r="4"/>')
        o.append(f'<text x="{rx}" y="{y1-12}" font-size="12.5" font-weight="500" text-anchor="middle">4,7 kΩ</text>')
        yc = sy0 + ps
        o.append(f'<path d="M{sx} {sy0-14}h46v{2*ps+28}h-46z" fill="#fff" stroke="#0A0A0A" stroke-width="1.6"/><path d="M{sx+46} {yc}h30" stroke="#0A0A0A" stroke-width="8"/><rect x="{sx+76}" y="{yc-9}" width="92" height="18" rx="7" fill="#E6E6E6" stroke="#0A0A0A" stroke-width="1.4"/>')
        for k, (a, _) in enumerate(con): o.append(f'<text x="{sx+23}" y="{sy0+k*ps+4}" font-size="10" text-anchor="middle">{a}</text>')
        o.append(f'<text x="{sx+122}" y="{yc-20}" font-size="12.5" font-weight="500" text-anchor="middle">Sonda DS18B20</text>')
    else:
        o.append(f'<rect x="{sx}" y="{sy0-24}" width="150" height="{(m-1)*ps+48}" rx="6" fill="#fff" stroke="#0A0A0A" stroke-width="1.6"/>')
        for k, (a, _) in enumerate(con):
            y = sy0 + k * ps; o.append(f'<circle cx="{sx}" cy="{y}" r="5"/><text x="{sx+12}" y="{y+4.5}" font-size="12.5" font-weight="500">{a}</text>')
        o.append(f'<text x="{sx+100}" y="{sy0+(m-1)*ps/2+5}" font-size="13" font-weight="500" text-anchor="middle">{s["chip"]}</text>')
    H = tot + (42 if p["corto"] == "ESP32-C3" and m == 4 else 22)
    return f'<svg class="dib" viewBox="50 0 660 {H}" xmlns="http://www.w3.org/2000/svg" fill="#0A0A0A">{"".join(o)}</svg>'

# ------------------------------------------------------------------ PAGINA
CSS = """@page{size:A4;margin:0}*{margin:0;padding:0;box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:VT;font-feature-settings:"ss01" 1,"kern" 1;color:#0A0A0A;font-size:10.5pt;line-height:1.45}
.p{width:210mm;height:296.8mm;padding:15mm 17mm 0;position:relative;overflow:hidden;break-after:page}.p:last-child{break-after:auto}
.logo svg{display:block;width:52mm;height:auto}b,th{font-weight:500}
h1{font-weight:300;font-size:21pt;line-height:1.22;margin-top:7mm}.sub{font-size:12pt;font-weight:300;margin-top:2.5mm}
h2{font-weight:300;font-size:16pt;line-height:1.2;margin:7mm 0 2.5mm}.p>h2:first-child{margin-top:0}
h3{font-weight:500;font-size:10.5pt;margin:4mm 0 1mm}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:1.45mm 2mm 1.45mm 0;border-bottom:.2mm solid #B5B5B5;vertical-align:top}th{border-bottom:.35mm solid #0A0A0A}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:9mm}.dos h2{margin-top:5mm}
ul,ol{padding-left:5mm}li{margin-bottom:1mm}ol li{margin-bottom:1.8mm}
.av{border:.45mm solid #0A0A0A;border-radius:1mm;padding:3mm 4mm;margin-top:5mm}.av b:first-child{display:block;font-size:11.5pt}
.dib{display:block;width:100%;height:74mm;margin:0 0 2mm}.dib text{font-family:VT}
code,pre{font-family:Consolas,"Cascadia Mono",monospace;font-size:9pt}pre{line-height:1.33;border:.25mm solid #949494;border-radius:1mm;padding:3.5mm 4mm;white-space:pre}
.url{font-size:9pt;white-space:nowrap}.nota{margin-top:3mm}
.fin{position:absolute;left:17mm;right:17mm;bottom:17mm;display:flex;gap:7mm;align-items:center;border-top:.35mm solid #0A0A0A;padding-top:5mm}.fin img{width:31mm;margin:-1mm}
.pie{position:absolute;left:17mm;right:17mm;bottom:9mm;display:flex;justify-content:space-between;font-size:8.5pt;color:#5C5C5C}"""

def tabla(filas, cab=None, anchos=()):
    w = lambda i: f' style="width:{anchos[i]}%"' if i < len(anchos) else ""
    t = "<table>" + ("<tr>" + "".join(f"<th{w(i)}>{c}</th>" for i, c in enumerate(cab)) + "</tr>" if cab else "")
    return t + "".join("<tr>" + "".join(f"<td{w(i)}>{'<b>%s</b>' % c if i == 0 else c}</td>" for i, c in enumerate(f)) + "</tr>" for f in filas) + "</table>"

def manual(ks, kp):
    s, p = SENSORES[ks], PLACAS[kp]
    plano = re.sub("<.*?>", "", s["titulo"]) + " + " + p["nombre"]
    nombre = f"Manual Kit {s['archivo']} + {p['nombre']}"
    dato = pin(p, 4)
    pie = lambda n: f'<div class="pie"><span>{plano}</span><span>{n} de 4</span></div>'
    filas = [(a, f"<b>{b}</b>", c) for a, b, c in s["conex"](p)] + ([s["fila_extra"]] if s["fila_extra"] else [])
    code = s["code"](p)
    trae = [f"Placa {p['nombre']}"] + s["trae"]
    pasos = [f"Conectá la placa a la compu por USB-C. {p['driver']}", "En Arduino IDE, abrí un programa nuevo y borrá lo que trae.",
             "Copiá el programa de la página 3.", "En <b>Herramientas</b>, elegí los valores de la tabla.", "Tocá <b>Subir</b> y esperá a que termine.",
             "Abrí <b>Herramientas → Monitor Serie</b> y elegí <b>115200 baudios</b>."]
    pines_c3 = " Ahí, activá los pines 5 y 6 del C3 como indica el archivo." if kp == "c3" and ks != "temp" else ""
    fallas = [(a, b.replace("{dato}", dato)) for a, b in s["fallas"]] + p["fallas"] + [("Aparecen símbolos raros", "Poné el Monitor Serie en 115200 baudios.")]
    fin = f"""<div class="fin"><img src="{QR}"><div><p><b>Manuales completos y programas, gratis</b></p><p>Escaneá el código o entrá a github.com/Vasloth/vasloth-store. El programa ampliado de este sensor es <code>{s['ino']}</code>.{pines_c3}</p><p style="margin-top:2mm"><b>¿Te trabaste? Escribinos.</b> WhatsApp +54 9 11 3396-4352 · vasloth.com</p></div></div>"""
    h = f"""<!doctype html><html lang="es"><meta charset="utf-8"><title>{nombre}</title><style>{FUENTES}{CSS}</style>
<div class="p"><div class="logo">{LOGO}</div><h1>{s['titulo']}<br>+ <b>{p['corto']}</b>{p['nombre'][len(p['corto']):]}</h1><p class="sub">{s['que']}</p>
<div class="dos"><div><h2>Qué trae</h2><ul>{''.join(f'<li>{x}</li>' for x in trae)}</ul></div><div><h2>Qué más necesitás</h2><ul><li>Cable USB-C que lleve datos</li><li>Protoboard y {s['cables']} cables para conectar</li><li>Una compu con Arduino IDE</li></ul></div></div>
<h2>1. Conectá el sensor</h2>{dibujo(p, s)}
<p style="margin-bottom:1mm">Conectá todo con la placa desenchufada. El dibujo muestra la placa vista de arriba.</p>{tabla(filas, ("Sensor" if ks!="temp" else "Cable de la sonda", "Pin de la placa", "Para qué"), (36,34))}
<div class="av"><b>{s['aviso'][0]}</b>{s['aviso'][1]}</div><p class="nota">{s['ojo']}</p>{pie(1)}</div>
<div class="p"><h2>2. Prepará Arduino IDE</h2><p>Se hace una sola vez. Arduino IDE es gratis y se baja de <b>arduino.cc</b>.</p>
<ol style="margin-top:2mm"><li>En <b>Archivo → Preferencias → URLs adicionales de gestor de placas</b>, pegá:<br><code class="url">{URL}</code></li>
<li>En <b>Herramientas → Placa → Gestor de placas</b>, buscá <b>esp32</b>, de Espressif Systems, e instalalo.</li>
<li>En <b>Herramientas → Administrar bibliotecas</b>, buscá e instalá {' y '.join(f'<b>{a}</b>, de {b}' for a, b in s['libs'])}. {s['libnota']}</li></ol>
<h2>3. Subí el programa</h2><ol>{''.join(f'<li>{x}</li>' for x in pasos)}</ol>
<h3>Valores del menú Herramientas</h3>{tabla(p['menu'], None, (36,))}
<div class="av"><b>{p['aviso'][0]}</b>{p['aviso'][1]}</div>
<h2>Si no sube</h2><p>{p['nosube']}</p><h2>Cuidá la placa</h2><ul>{''.join(f'<li>{x}</li>' for x in p['cuidados'])}<li>Los pines trabajan a 3,3 V. Con 5 V se queman.</li></ul>{pie(2)}</div>
<div class="p"><h2>El programa</h2><pre{' style="font-size:8.2pt"' if ks == 'mov' else ''}>{html.escape(code.strip())}</pre>
<h2>4. Probalo</h2><p style="margin-bottom:2mm">En el Monitor Serie tenés que ver algo así:</p><pre>{html.escape(s['sale'])}</pre><p class="nota">{s['prueba']}</p>{pie(3)}</div>
<div class="p"><h2>Si algo no anda</h2>{tabla(fallas, None, (36,))}
<h2>Para seguir</h2><ul>{''.join(f'<li>{x}</li>' for x in s['seguir'])}</ul>
<div class="dos"><div><h2>El sensor</h2>{tabla(s['datos'], None, (42,))}</div><div><h2>La placa</h2>{tabla(p['datos'], None, (28,))}</div></div>
{fin}{pie(4)}</div></html>"""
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
    js = """<script>document.fonts.ready.then(()=>{let k=96/25.4;document.title='LIBRE '+[...document.querySelectorAll('.p')].map(p=>{let f=p.querySelector('.fin')||p.querySelector('.pie');let m=Math.max(...[...p.children].filter(e=>e!=f&&e.className!='pie').map(e=>e.getBoundingClientRect().bottom));return ((f.getBoundingClientRect().top-m)/k).toFixed(0)}).join(' ')})</script>"""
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
