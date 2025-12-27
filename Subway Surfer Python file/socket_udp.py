import socket
import json
import time
from pynput.keyboard import Key, Controller

# =========================
# Keyboard Controller
# =========================
keyboard = Controller()

# =========================
# Gesture → Key mapping
# =========================
key_map = {
    "left": Key.left,
    "right": Key.right,
    "jump": Key.up,
    "slide": Key.down
}

# =========================
# Timing settings
# =========================
KEY_PRESS_TIME = 0.08      # how long a key is pressed
ACTION_COOLDOWN = 0.25     # minimum gap between actions

last_action_time = 0
last_action = None

# =========================
# UDP Config
# =========================
UDP_IP = "0.0.0.0"
UDP_PORT = 5005

print(f"Listening on UDP port {UDP_PORT}")
print("Subway Surfers mode (simple tap controls)")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))


# =========================
# Main Loop
# =========================
try:
    while True:
        data, _ = sock.recvfrom(1024)

        try:
            msg = json.loads(data.decode("utf-8"))
            action = msg.get("action")

            if action not in key_map:
                continue

            now = time.time()

            # Basic debounce
            if action == last_action and (now - last_action_time) < ACTION_COOLDOWN:
                continue

            key = key_map[action]

            # Press → short hold → release
            keyboard.press(key)
            time.sleep(KEY_PRESS_TIME)
            keyboard.release(key)

            last_action = action
            last_action_time = now

            print(f"Action: {action.upper()}")

        except json.JSONDecodeError:
            print("Invalid JSON")

except KeyboardInterrupt:
    print("\nStopped by user")

finally:
    sock.close()
    print("Socket closed")
