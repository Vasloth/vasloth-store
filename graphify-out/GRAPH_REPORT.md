# Graph Report - VASLOTH_STORE  (2026-11-08)

## Corpus Check
- 2 files · ~22,954 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: .ino 7, (none) 1, .css 1)

## Summary
- 15 nodes · 13 edges · 3 communities (2 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `86236090`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Productos
- Vasloth Store — Documentación de productos
- generar-pdfs.sh

## God Nodes (most connected - your core abstractions)
1. `Productos` - 9 edges
2. `Vasloth Store — Documentación de productos` - 4 edges
3. `generar-pdfs.sh script` - 1 edges
4. `🔵 Placa ESP32 USB-C · CH340C (30 pines)` - 1 edges
5. `🟢 Placa ESP32-C3 SuperMini` - 1 edges
6. `🌡️ Sensor de temperatura DS18B20 — sonda sumergible` - 1 edges
7. `📏 Sensor láser de distancia VL53L0X (módulo I²C de 4 pines)` - 1 edges
8. `🧭 Acelerómetro + giróscopo MPU-6050 (6 ejes, módulo GY-521)` - 1 edges
9. `🖥️ Pantalla TFT ST7735 0,96" · 80×160 IPS` - 1 edges
10. `💡 Sensor de luz ambiente BH1750 (lux, módulo GY-302)` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (3 total, 1 thin omitted)

### Community 0 - "Productos"
Cohesion: 0.22
Nodes (9): 🧭 Acelerómetro + giróscopo MPU-6050 (6 ejes, módulo GY-521), 🧵 Cables para protoboard macho-macho (jumpers), 🖥️ Pantalla TFT ST7735 0,96" · 80×160 IPS, 🟢 Placa ESP32-C3 SuperMini, 🔵 Placa ESP32 USB-C · CH340C (30 pines), Productos, 💡 Sensor de luz ambiente BH1750 (lux, módulo GY-302), 🌡️ Sensor de temperatura DS18B20 — sonda sumergible (+1 more)

### Community 1 - "Vasloth Store — Documentación de productos"
Cohesion: 0.50
Nodes (3): Cómo usar el código de ejemplo, Fuentes, Vasloth Store — Documentación de productos

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Productos` connect `Productos` to `Vasloth Store — Documentación de productos`?**
  _High betweenness centrality (0.659) - this node is a cross-community bridge._
- **Why does `Vasloth Store — Documentación de productos` connect `Vasloth Store — Documentación de productos` to `Productos`?**
  _High betweenness centrality (0.330) - this node is a cross-community bridge._