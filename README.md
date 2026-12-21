# 115-1_FinalProject_D1478320_FangJianxiong
ESP32 ultrasonic door alarm with MQTT and Node-RED adalah
Sistem penditeksi pada pintu ultrasonik berbasis ESP32 (MicroPython) yang mendeteksi status buka/tutup pintu, membunyikan peringatan lokal.

## 2. Situasi yang Diselesaikan (User Story)
Sebagai penghuni kamar sendiri, saya terkadang merasa tidak aman jika meninggalkan rumah apalagi dengan tentangga saya yang dapat dibilang lumayan banyak. Terkadang saya juga sering lupa untuk mengunci pintu pada saat pergi ke kampus/berpergian keluar.Saya ingin menerima peringatan dan memantau status pintu secara jarak jauh saat pintu dibiarkan terbuka, karena pintu yang lupa ditutup dapat mengganggu keamanan, privasi.

## 3. Daftar Komponen (BoM) dan Tabel Pengawatan
* **Daftar Komponen (BoM):**
  * 1x Papan mikrokontroler ESP32 (MicroPython)
  * 1x Sensor jarak ultrasonik HC-SR04
  * 1x Buzzer
  * 1x LED RGB
  * 1x Breadboard, kabel jumper, dan catu daya USB

| Komponen | Pin Komponen | Pin ESP32 | Tegangan | 
| :---     | :---         | :---      | :--- | 
| HC-SR04  | TRIG         | GPIO18    | 3v3 V| 
| HC-SR04  | ECHO         | GPIO19    | 3,3 V| 
| Buzzer   | I/O          | GPIO4     | 3,3 V | 
| LED RGB  | R / G / B    |D23/D22/D21| 3,3 V |

## 4. Diagram Arsitektur Sistem dan Gambar Urai
* Hardware exploded view:
  ![Hardware Exploded View](docs/exploded_view.png)
* System network architecture diagram: `docs/architecture.png` *(ESP32 -> Wi-Fi -> AP/Hotspot -> MQTT Broker TCP/1883 -> Node-RED 8883 -> Browser/Phone)*

## 5. Tabel Perencanaan Topic MQTT
| Topic | Arah | Contoh Payload | QoS | Retain | Keterangan |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `course/115-1/D1478320/door/state` | ESP32 -> Broker | `{"distance_cm": 3.4, "state": "OPEN", "muted": false}` | 1 | Tidak | Telemetri jarak & status pintu |
| `course/115-1/D1478320/door/status` | ESP32 -> Broker | `online` / `offline` | 1 | Ya | Status koneksi & LWT |
| `course/115-1/D1478320/door/cmd` | Dashboard -> ESP32 | `mute_on` / `mute_off` | 1 | Ya | Kendali *mute* jarak jauh |

* **Alasan QoS & Retain:** QoS 1 dipakai agar telemetri dan perintah *mute* tidak mudah hilang; `retain` aktif pada status LWT agar dasbor langsung tahu saat perangkat luring[cite: 3, 5].
* **Penanganan kegagalan:** Jika Wi-Fi atau broker terputus, ESP32 tetap menjalankan logika alarm lokal dan mencoba menyambung ulang; jika HC-SR04 *timeout* (`None`), *streak* dihitung dan status error dilaporkan tanpa membuat program macet.

## 5. Langkah Pemasangan dan Menjalankan
1. **Lingkungan Python (`uv`):**
   ```bash
   uv sync
   uv run src/main.py