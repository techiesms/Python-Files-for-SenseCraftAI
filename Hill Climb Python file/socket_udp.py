import socket
import json
from pynput.keyboard import Key, Controller

# =========================
# Keyboard Controller
# =========================
keyboard = Controller()

# =========================
# Keys
# =========================
LEFT_KEY = Key.left
RIGHT_KEY = Key.right

# =========================
# UDP Config
# =========================
UDP_IP = "0.0.0.0"
UDP_PORT = 5005

print(f"Listening on UDP port {UDP_PORT}")
print("Hill Climb Racing – Gesture Control")
print("Paper → RIGHT | Scissors → LEFT | Rock → RELEASE")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

# =========================
# State
# =========================
current_action = None  # "left", "right", or None

# =========================
# Helpers
# =========================
def release_all():
    keyboard.release(LEFT_KEY)
    keyboard.release(RIGHT_KEY)

# =========================
# Main Loop
# =========================
try:
    while True:
        data, _ = sock.recvfrom(1024)

        try:
            msg = json.loads(data.decode("utf-8"))
        except json.JSONDecodeError:
            continue

        action = msg.get("action")

        # ===== RELEASE (Rock / Neutral) =====
        if action == "release":
            release_all()
            current_action = None
            print("RELEASE")
            continue

        # ===== FORWARD (Paper) =====
        if action == "right":
            if current_action != "right":
                release_all()
                keyboard.press(RIGHT_KEY)
                current_action = "right"
                print("RIGHT")
            continue

        # ===== REVERSE (Scissors) =====
        if action == "left":
            if current_action != "left":
                release_all()
                keyboard.press(LEFT_KEY)
                current_action = "left"
                print("LEFT")
            continue

        # ===== Anything else =====
        release_all()
        current_action = None

except KeyboardInterrupt:
    print("\nStopped by user")

finally:
    release_all()
    sock.close()
    print("Socket closed")
