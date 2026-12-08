import tkinter as tk
import time
import winsound
import os
from pynput import mouse
from pynput import mouse, keyboard

def on_key_press(key):
    global button_visible

    try:
        if key.char.lower() == "s":
            toggle_camera()

        elif key.char.lower() in ["q", "a", "e", "d"]:
            camera_switch()

    except AttributeError:
        pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

REFRESH_SOUND = os.path.join(
    BASE_DIR,
    "drakobloxxer_dealt.wav"
)

DEATH_SOUND = os.path.join(
    BASE_DIR,
    "drakobloxxer_death_sound.wav"
)

TIME_LIMIT = 3.5

CAMERA_X1 = 1261
CAMERA_Y1 = 251
CAMERA_X2 = 1816
CAMERA_Y2 = 867

REFRESH_X1 = 1754
REFRESH_Y1 = 937
REFRESH_X2 = 1851
REFRESH_Y2 = 1024

last_refresh = time.time()
expired = False
button_visible = False

root = tk.Tk()
root.title("Drakkobloxxer Practice")
root.attributes("-topmost", True)

main_frame = tk.Frame(root)
main_frame.pack()

game_frame = tk.Frame(main_frame)
game_frame.pack(side="left")

settings_frame = tk.Frame(main_frame)
settings_frame.pack(side="right", padx=10)

def toggle_camera(event=None):
    global button_visible

    button_visible = not button_visible

    if not button_visible:
        timer_label.config(text="")

def set_time_limit(new_time):
    global TIME_LIMIT
    TIME_LIMIT = new_time

def kill_player():
    winsound.PlaySound(
        DEATH_SOUND,
        winsound.SND_FILENAME | winsound.SND_ASYNC
    )

    timer_label.config(
        text="DEAD",
        fg="red"
    )

def refresh():
    global last_refresh

    elapsed = time.time() - last_refresh

    # Refreshing EARLY kills you
    if elapsed < TIME_LIMIT:
        kill_player()
        return

    last_refresh = time.time()

    timer_label.config(
        text=f"{TIME_LIMIT:.2f}",
        fg="black"
    )

    winsound.PlaySound(
        REFRESH_SOUND,
        winsound.SND_FILENAME | winsound.SND_ASYNC
    )


    

def check_timer():
    global expired

    elapsed = time.time() - last_refresh
    remaining = max(0, TIME_LIMIT - elapsed)

    expired = elapsed >= TIME_LIMIT

    if button_visible:
        timer_label.config(
            text=f"{remaining:.2f}"
        )
    else:
        timer_label.config(text="")

    root.after(20, check_timer)

def camera_switch(event=None):
    if button_visible and expired:
        kill_player()

def on_click(x, y, button, pressed):
    if not pressed:
        return

    if not button_visible:
        return

    inside_refresh_region = (
        REFRESH_X1 <= x <= REFRESH_X2 and
        REFRESH_Y1 <= y <= REFRESH_Y2
    )

    inside_camera_region = (
        CAMERA_X1 <= x <= CAMERA_X2 and
        CAMERA_Y1 <= y <= CAMERA_Y2
    )

    # Refresh clicked
    if inside_refresh_region:

        elapsed = time.time() - last_refresh

        if elapsed < TIME_LIMIT:
            kill_player()
            return

        refresh()
        return

    # Camera clicked
    if inside_camera_region and expired:
        kill_player()

timer_label = tk.Label(
    root,
    text="",
    font=("Arial", 30)
)
timer_label.pack(pady=10, in_=game_frame)

def on_key_press(key):
    try:
        if key.char is not None:

            if key.char.lower() in ["s", "\x13"]:
                toggle_camera()

            elif key.char.lower() in ["q", "a", "e", "d"]:
                camera_switch()

    except AttributeError:
        pass

keyboard_listener = keyboard.Listener(
    on_press=on_key_press
)
keyboard_listener.start()

tk.Label(
    settings_frame,
    text="Timer",
    font=("Arial", 12, "bold")
).pack(pady=5)

for t in [3.5, 3.0, 2.5, 2.0, 1.5]:
    tk.Button(
        settings_frame,
        text=f"{t:.1f}s",
        command=lambda x=t: set_time_limit(x)
    ).pack(fill="x", pady=1)

listener = mouse.Listener(on_click=on_click)
listener.start()

check_timer()
root.mainloop()