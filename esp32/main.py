import time, json, network
from machine import Pin, PWM
from umqtt.simple import MQTTClient

# Kredensial dibaca dari wifi_config.py (tidak di-commit, ada di .gitignore).
# Salin wifi_config.example.py menjadi wifi_config.py lalu isi nilai aslinya.
try:
    from wifi_config import (STUDENT_ID, WIFI_SSID, WIFI_PASS,
                             MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS)
except ImportError:
    raise RuntimeError("wifi_config.py tidak ditemukan: salin dari wifi_config.example.py")

CLIENT_ID = STUDENT_ID.encode()
TOPIC = (STUDENT_ID + "/aita/esp32/dht22").encode()

# Samakan dengan kode Thonny sebelumnya
CLOSED_THRESHOLD_CM = 10.0
INVERT_LOGIC = True
USE_PWM = False
BUZZER_FREQ_HZ = 2200
BUZZER_DUTY = 200
PULSE_DURATION_S = 0.04
PULSE_GAP_S = 0.25

trig, echo = Pin(18, Pin.OUT), Pin(19, Pin.IN)
buzzer = Pin(4, Pin.OUT)
buzzer_pwm = PWM(buzzer, freq=BUZZER_FREQ_HZ, duty=0) if USE_PWM else None
led_r = Pin(23, Pin.OUT)
trig.value(0); buzzer.value(0); led_r.value(0)

def buzzer_off():
    if USE_PWM and buzzer_pwm:
        buzzer_pwm.duty(0)
    else:
        buzzer.value(0)

def buzzer_pulse(duration_s=PULSE_DURATION_S):
    if USE_PWM and buzzer_pwm:
        buzzer_pwm.freq(BUZZER_FREQ_HZ)
        buzzer_pwm.duty(BUZZER_DUTY)
        time.sleep(duration_s)
        buzzer_pwm.duty(0)
    else:
        buzzer.value(1)
        time.sleep(duration_s)
        buzzer.value(0)

def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    if wlan.active():
        try:
            wlan.disconnect()
        except Exception:
            pass
        wlan.active(False)
        time.sleep(0.5)
    wlan.active(True)
    time.sleep(0.5)

    wlan.connect(WIFI_SSID, WIFI_PASS)
    for _ in range(20):
        if wlan.isconnected():
            break
        time.sleep(1)
    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi connect failed")
    print("IP:", wlan.ifconfig()[0])

def mqtt_connect():
    c = MQTTClient(CLIENT_ID, MQTT_HOST, port=MQTT_PORT, user=MQTT_USER, password=MQTT_PASS,
                   keepalive=60, ssl=True, ssl_params={"server_hostname": MQTT_HOST})
    c.connect()
    print("MQTT OK (PUB:", TOPIC.decode(), ")")
    return c

def read_cm():
    trig.value(0); time.sleep_us(2); trig.value(1); time.sleep_us(10); trig.value(0)
    t0 = time.ticks_us()
    while echo.value() == 0:
        if time.ticks_diff(time.ticks_us(), t0) > 30000: return None
    s = time.ticks_us()
    while echo.value() == 1:
        if time.ticks_diff(time.ticks_us(), s) > 30000: return None
    d = (time.ticks_diff(time.ticks_us(), s) * 0.0343) / 2
    return round(d, 1) if 2 <= d <= 400 else None

def classify_state(d):
    if d is None:
        return "ERROR"
    is_near = d <= CLOSED_THRESHOLD_CM
    if INVERT_LOGIC:
        return "OPEN" if is_near else "CLOSED"
    return "CLOSED" if is_near else "OPEN"

def main():
    wifi_connect()
    client = mqtt_connect()
    last_pub = 0
    last_beep = 0

    try:
        while True:
            d = read_cm()
            state = classify_state(d)
            is_open = (state == "OPEN")

            # LED menyala saat CLOSED, mati saat OPEN / ERROR
            led_r.value(1 if state == "CLOSED" else 0)

            now = time.ticks_ms()
            if is_open and time.ticks_diff(now, last_beep) >= int((PULSE_DURATION_S + PULSE_GAP_S) * 1000):
                buzzer_pulse(PULSE_DURATION_S)
                last_beep = time.ticks_ms()
            elif not is_open:
                buzzer_off()

            if time.time() - last_pub >= 3:
                payload = json.dumps({"distance_cm": d, "state": state})
                try:
                    client.publish(TOPIC, payload)
                    print("PUB:", payload)
                    last_pub = time.time()
                except Exception as e:
                    print("ERR:", e)
                    client = mqtt_connect()
            time.sleep(0.05)
    finally:
        buzzer_off()
        led_r.value(0)
        if buzzer_pwm:
            buzzer_pwm.deinit()

main()
