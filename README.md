# 115-1_FinalProject_D1478320_FangJianxiong

**ESP32 Ultrasonic Door Alarm with MQTT and Node-RED** is an ultrasonic door detection system based on an ESP32 (MicroPython). It detects whether a door is open or closed, sounds a local alert, and sends telemetry to Node-RED.

## 1. Why

**User story:** As a resident living alone in a room, I often feel uneasy when leaving home, especially since I have quite a few neighbors. I also often forget to lock the door when going to campus or going out. I want to receive a notification on my phone and monitor the door status remotely when the door is opened, for the sake of safety and privacy.

## 2. How

**Main device workflow:**

```
HC-SR04 → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker → Node-RED Dashboard (/ui) & ntfy.sh notifications
```

- Broker: `mqtt.clearsky.idv.tw:8883` (TLS/SSL)
- Topic: `D1478320/aita/esp32/dht22`

**Project stages:**

| Stage | Activity |
| :--- | :--- |
| M1 | Build the initial design, plan the data flow, distance threshold, and device wiring. |
| M2 | Define the core requirements, components, and JSON payload format. |
| M3 | Assemble the circuit on a breadboard and test the sensor readings and the LED/buzzer in Thonny. |
| M4 | Develop the code alongside the connected device, build the logic, then connect it to MQTT and the Node-RED flow. |
| M5 | Run tests, check sensor errors/timeouts, and debug when something goes wrong. |

The **MVP** covers distance measurement with the HC-SR04, a local LED and buzzer indicator, and periodic publishing to MQTT every 3 seconds.

## 3. What

**Devices and tools used:**

- ESP32
- HC-SR04
- Buzzer
- RGB LED
- Breadboard
- Jumper wires
- USB cable
- Thonny & MicroPython / VS Code
- Node-RED Dashboard
- Canva
- ntfy app

**Exploded view of the device:**

![Exploded View](docs/exploded_view.png)

**Wiring table:**

![Wiring Table](docs/wiring_table.png)

| Component | Component Pin / Signal | ESP32 Pin / GPIO | Voltage | Notes |
| :--- | :--- | :--- | :--- | :--- |
| HC-SR04 | `VCC` | `VIN` | 5 V | Module power |
| HC-SR04 | `TRIG` | `GPIO 18` | 3.3 V | 10 µs trigger |
| HC-SR04 | `ECHO` | `GPIO 19` | 3.3 V | Echo (timeout 30000 µs) |
| HC-SR04 | `GND` | `GND` | 0 V | Ground |
| Buzzer | `VCC` | `3V3` | 3.3 V | Buzzer power |
| Buzzer | `I/O` | `GPIO 4` | 3.3 V | `USE_PWM=False`, 0.04 s pulse / 0.25 s pause |
| Buzzer | `GND` | `GND` | 0 V | Ground |
| RGB LED (single color) | `R` | `GPIO 23` | 3.3 V | On = `CLOSED`, off = `OPEN` (G/B unused) |

## 4. Where

**System architecture:**

![Architecture](docs/architecture.png)

**MQTT topics:**

![MQTT Topics](docs/mqtt_topics.png)

- Broker: `mqtt.clearsky.idv.tw`
- Port: `8883` (`ssl=True`)
- Authentication: `aita`
- `CLIENT_ID`: `D1478320`
- Active topic: `D1478320/aita/esp32/dht22`

| Topic | Direction | Example Payload | QoS | Retain | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `D1478320/aita/esp32/dht22` | ESP32 → Broker | `{"distance_cm": 12.4, "state": "CLOSED"}` | `umqtt` default | No | Published every 3 seconds over TLS |

**Error handling:**

- If `publish()` fails, the code prints `ERR:` and calls `mqtt_connect()` again.
- If `read_cm()` times out or the reading is outside `2–400 cm`, the state becomes `ERROR` (`led_b` turns on) without stopping the loop.

## 5. Proof

- Demo video: [video/demo.mp4](video/demo.mp4)
- Case study:

**Test case table** (`CLOSED_THRESHOLD_CM = 10.0`, `INVERT_LOGIC = True`):

| Distance Condition | State | RGB LED | Buzzer |
| :--- | :--- | :--- | :--- |
| `<= 10.0 cm` | `OPEN` | No color (off) | Pulsing |
| `> 10.0 cm` | `CLOSED` | Red | Off |

## 6. Usage Guide

### A. Node-RED

1. **Upload the ESP32 code:** Copy `main.py` to the ESP32 using Thonny, adjust the Wi-Fi/MQTT configuration if needed, then run or reset the board.
2. **Import the Node-RED flow:** Open Node-RED (`Menu → Import`), choose `flows.json`, make sure the **MQTT In** node uses the topic `D1478320/aita/esp32/dht22` on `mqtt.clearsky.idv.tw:8883`, click **Deploy**, then open `/ui`.
3. **Verify:** Watch the serial output `IP:`, `MQTT OK`, and `PUB:`, as well as the `State` and `Distance` display on the dashboard.

### B. Python Backend

1. **Download the project and install dependencies:**

   ```bash
   git clone https://github.com/<your-username>/<repo-name>.git
   cd <repo-name>
   uv sync
   ```

2. **Assemble the device** according to the wiring table in section 3.

3. **Configure and upload the ESP32 program:**

   ```bash
   cp esp32/wifi_config.example.py esp32/wifi_config.py
   ```

   Edit `esp32/wifi_config.py` with your own Wi-Fi name and password (this file is in `.gitignore`, never commit it). Then upload `esp32/main.py` and `esp32/wifi_config.py` to the board using Thonny and run it. The Thonny console will show `WiFi OK` and `MQTT OK`.

4. **Run the Python backend:**

   ```bash
   uv run src/mqtt_backend.py
   ```

   The program asks for the safe distance threshold (press Enter for the default of 10 cm), reads every distance sent by the ESP32, determines the state, and sends LED and buzzer commands back. Logs are saved to `data/log.csv` and `data/log.json` every 10 readings and when the program is stopped with `Ctrl + C`.

   To try the logic without any hardware (simulated data):

   ```bash
   uv run src/main.py
   ```

## 7. Problems and Future Development

**Problems encountered:**

- The assignment specification is very long, so the slides had to be read carefully.
- The program code ran into problems at one point and needed to be fixed.
- Difficulty connecting the device to MQTT so that the topic with the project ID shows up in MQTT Explorer.

**Future development:**

- Make the system usable continuously at home.
- Add a feature to view and record the number of people who enter.
- Add a battery and charging system.

## 8. AI Usage

**Gemini:**

- Explained the requested project and helped me understand every detail.
- Helped draft a structured project plan.
- Translated the README into English.
- Explained the flow and functions of the code I wrote.
- Helped create multilingual subtitles for the video.
- Helped with debugging and fixing errors during development.

**Claude:**

- Wrote the device-related code.
- Created visual diagrams for the system architecture, the topics table, and the wiring table.

**My modifications and contributions:**

- Adjusted the detection range limit for the HC-SR04.
- Changed and adapted variables in the code.
- Tuned code parameters to fit the project's needs.
- Made additional modifications to the code based on my own technical understanding.