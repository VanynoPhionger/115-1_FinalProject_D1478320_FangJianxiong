WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 8883

STUDENT_ID = "D1478320"
CLIENT_ID = STUDENT_ID.encode()

TOPIC_STATE = (STUDENT_ID + "/aita/esp32/door/state").encode()
TOPIC_STATUS = (STUDENT_ID + "/aita/esp32/door/status").encode()
TOPIC_CMD = (STUDENT_ID + "/aita/esp32/door/cmd").encode()