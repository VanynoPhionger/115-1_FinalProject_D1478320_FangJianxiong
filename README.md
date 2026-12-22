# 115-1_FinalProject_D1478320_FangJianxiong

**ESP32 Ultrasonic Door Alarm with MQTT and Node-RED** adalah sistem pendeteksi pintu ultrasonik berbasis ESP32 (MicroPython). Sistem ini mendeteksi status buka/tutup pintu, membunyikan peringatan lokal, dan mengirim telemetri ke Node-RED.

## 1. Kenapa

**User story:** Sebagai penghuni kamar yang tinggal sendirian, saya sering merasa tidak nyaman saat meninggalkan rumah, apalagi tetangga saya cukup banyak. Saya juga sering lupa mengunci pintu ketika pergi ke kampus atau bepergian. Saya ingin menerima notifikasi di ponsel dan memantau status pintu dari jarak jauh saat pintu terbuka, demi keamanan dan privasi.

## 2. Bagaimana

**Alur kerja utama perangkat:**

```
HC-SR04 → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker → Node-RED Dashboard (/ui) & notifikasi ntfy.sh
```

- Broker: `mqtt.clearsky.idv.tw:8883` (TLS/SSL)
- Topik: `D1478320/aita/esp32/dht22`

**Tahapan pengerjaan:**

| Tahap | Kegiatan |
| :--- | :--- |
| M1 | Membangun desain awal, merancang alur data, ambang jarak, dan wiring perangkat. |
| M2 | Menentukan kebutuhan inti, komponen, dan format payload JSON. |
| M3 | Merakit rangkaian di breadboard dan menguji pembacaan sensor serta LED/buzzer di Thonny. |
| M4 | Membangun kode bersamaan dengan perangkat yang sudah terhubung, menyusun logika, lalu menyambungkannya ke MQTT dan flow Node-RED. |
| M5 | Melakukan uji coba, mengecek error/timeout sensor, dan debugging bila ada kesalahan. |

**MVP** mencakup pengukuran jarak dengan HC-SR04, indikator LED RGB dan buzzer lokal, serta publikasi berkala tiap 3 detik ke MQTT.

## 3. Apa

**Perangkat dan alat yang digunakan:**

- ESP32
- HC-SR04
- Buzzer
- LED RGB
- Breadboard
- Kabel jumper
- Kabel USB
- Thonny & MicroPython / VS Code
- Node-RED Dashboard
- Canva
- Aplikasi ntfy

**Gambar urai perangkat:**

![Exploded View](docs/exploded_view.png)

**Tabel pengawatan:**

![Wiring Table](docs/wiring_table.png)

| Komponen | Pin / Sinyal Komponen | Pin / GPIO ESP32 | Tegangan | Catatan |
| :--- | :--- | :--- | :--- | :--- |
| HC-SR04 | `VCC` | `VIN` | 5 V | Daya modul |
| HC-SR04 | `TRIG` | `GPIO 18` | 3.3 V | Trigger 10 µs |
| HC-SR04 | `ECHO` | `GPIO 19` | 3.3 V | Echo (timeout 30000 µs) |
| HC-SR04 | `GND` | `GND` | 0 V | Ground |
| Buzzer | `VCC` | `3V3` | 3.3 V | Daya buzzer |
| Buzzer | `I/O` | `GPIO 4` | 3.3 V | `USE_PWM=False`, pulsa 0.04 s / jeda 0.25 s |
| Buzzer | `GND` | `GND` | 0 V | Ground |
| LED RGB (1 warna) | `R` | `GPIO 23` | 3.3 V | Nyala = `CLOSED`, mati = `OPEN` (G/B tidak dipakai) |

## 4. Dimana

**Arsitektur sistem:**

![Architecture](docs/architecture.png)

**Topik MQTT:**

![MQTT Topics](docs/mqtt_topics.png)

- Broker: `mqtt.clearsky.idv.tw`
- Port: `8883` (`ssl=True`, `keepalive=60`)
- Autentikasi: `aita`
- `CLIENT_ID`: `D1478320`
- Topik aktif: `D1478320/aita/esp32/dht22`

| Topic | Arah | Contoh Payload | QoS | Retain | Keterangan |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `D1478320/aita/esp32/dht22` | ESP32 → Broker | `{"distance_cm": 12.4, "state": "CLOSED"}` | Default `umqtt` | Tidak | Publikasi tiap 3 detik via TLS |

**Penanganan error:**

- Jika `publish()` gagal, kode mencetak `ERR:` lalu memanggil ulang `mqtt_connect()`.
- Jika `read_cm()` timeout atau berada di luar `2–400 cm`, status menjadi `ERROR` (`led_b` menyala) tanpa menghentikan loop.

## 5. Pembuktian

- Video demo: [video/demo.mp4](video/demo.mp4)
- Studi kasus:

**Tabel uji kasus** (`CLOSED_THRESHOLD_CM = 10.0`, `INVERT_LOGIC = True`):

| Kondisi Jarak | State | LED RGB | Buzzer |
| :--- | :--- | :--- | :--- |
| `<= 10.0 cm` | `OPEN` | Tidakadawarna | Berdenyut |
| `> 10.0 cm` | `CLOSED` | Merah | Mati |

## 6. Panduan Penggunaan

### A. Node-RED

1. **Unggah kode ESP32:** Salin `main.py` ke ESP32 lewat Thonny, sesuaikan konfigurasi Wi-Fi/MQTT bila perlu, lalu jalankan atau reset board.
2. **Impor flow Node-RED:** Buka Node-RED (`Menu → Import`), pilih `flows.json`, pastikan node **MQTT In** memakai topik `D1478320/aita/esp32/dht22` ke `mqtt.clearsky.idv.tw:8883`, klik **Deploy**, lalu buka `/ui`.
3. **Verifikasi:** Pantau output serial `IP:`, `MQTT OK`, dan `PUB:`, serta tampilan `State` dan `Distance` di dashboard.

### B. Backend Python

1. **Unduh proyek dan pasang dependensi:**

   ```bash
   git clone https://github.com/<username-kamu>/<nama-repo>.git
   cd <nama-repo>
   uv sync
   ```

2. **Rakit perangkat** sesuai tabel pengawatan di bagian 3.

3. **Atur dan unggah program ESP32:**

   ```bash
   cp esp32/wifi_config.example.py esp32/wifi_config.py   # Windows: copy
   ```

   Edit `esp32/wifi_config.py` dengan nama dan sandi Wi-Fi milikmu (file ini masuk `.gitignore`, jangan pernah di-commit). Lalu unggah `esp32/main.py` dan `esp32/wifi_config.py` ke papan lewat Thonny dan jalankan. Konsol Thonny akan menampilkan `WiFi OK` dan `MQTT OK`.

4. **Jalankan backend Python:**

   ```bash
   uv run src/mqtt_backend.py
   ```

   Program menanyakan batas jarak aman (tekan Enter untuk default 10 cm), membaca setiap jarak yang dikirim ESP32, menentukan statusnya, lalu mengirim perintah LED dan buzzer kembali. Log disimpan ke `data/log.csv` dan `data/log.json` tiap 10 pembacaan dan saat program dihentikan dengan `Ctrl + C`.

   Untuk mencoba logikanya tanpa perangkat (data simulasi):

   ```bash
   uv run src/main.py
   ```

## 7. Masalah dan Pengembangan Lanjutan

**Masalah yang dihadapi:**

- Spesifikasi tugas sangat banyak, sehingga slide perlu dibaca dengan teliti.
- Kode program sempat mengalami kendala dan perlu diperbaiki.
- Kesulitan menghubungkan perangkat ke MQTT agar topik dengan ID proyek muncul di MQTT Explorer.

**Pengembangan di masa mendatang:**

- Membuat sistem agar dapat dipakai terus-menerus di rumah.
- Menambahkan fitur untuk melihat dan mencatat jumlah orang yang masuk.
- Menambahkan sistem baterai dan pengisian daya.

## 8. Penggunaan AI

**Gemini:**

- Menjelaskan proyek yang diminta serta membantu saya memahami setiap detailnya.
- Membantu menyusun rencana proyek yang terstruktur.
- Menerjemahkan file README ke dalam bahasa Inggris.
- Menjelaskan alur dan fungsi dari kode yang dibuat.
- Membantu membuat takarir (subtitle) multibahasa untuk video.
- Membantu debugging dan memperbaiki error selama pengembangan.

**Claude:**

- Membuat kode yang berkaitan dengan perangkat (device).
- Membuat diagram visual untuk arsitektur sistem, tabel topik (topics table), dan tabel pengawatan (wiring table).

**Modifikasi dan kontribusi saya:**

- Menyesuaikan batas jangkauan deteksi pada HC-SR04.
- Mengubah dan menyesuaikan variabel pada kode.
- Menyesuaikan parameter kode agar sesuai dengan kebutuhan proyek.
- Melakukan modifikasi tambahan pada kode berdasarkan pemahaman teknis saya sendiri.