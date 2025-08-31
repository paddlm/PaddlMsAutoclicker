import threading, time, json, tkinter as tk
from pynput.keyboard import Controller, Key, Listener

kbd = Controller()
running = threading.Event()
profiles_file = "clicker_profiles.json"

SPECIAL = {
    "space": Key.space,
    "enter": Key.enter,
    "tab": Key.tab,
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
}

def resolve_key(s):
    s = s.strip().lower()
    return SPECIAL.get(s, s if len(s) == 1 else None)

def spam_worker(keys, hold_time, delay_time):
    while running.is_set():
        for k in keys:
            if not running.is_set():
                break
            t = resolve_key(k)
            if t:
                kbd.press(t)
                time.sleep(hold_time)   # wie lange Taste gedrückt wird
                kbd.release(t)
                time.sleep(delay_time)  # Pause zwischen den Klicks

def start():
    if running.is_set():
        return
    keys = entry_keys.get().split(",")
    try: hold_time = float(entry_hold.get())
    except: hold_time = 0.05
    try: delay_time = float(entry_delay.get())
    except: delay_time = 0.2
    running.set()
    threading.Thread(target=spam_worker, args=(keys, hold_time, delay_time), daemon=True).start()

def stop():
    running.clear()

def save_profile():
    profile_name = entry_profile.get().strip()
    if not profile_name:
        return
    try:
        with open(profiles_file, "r") as f:
            profiles = json.load(f)
    except:
        profiles = {}
    profiles[profile_name] = {
        "keys": entry_keys.get(),
        "hold": entry_hold.get(),
        "delay": entry_delay.get()
    }
    with open(profiles_file, "w") as f:
        json.dump(profiles, f, indent=2)
    refresh_profiles()

def load_profile(event=None):
    name = listbox_profiles.get(tk.ACTIVE)
    try:
        with open(profiles_file, "r") as f:
            profiles = json.load(f)
        if name in profiles:
            entry_keys.delete(0, tk.END)
            entry_keys.insert(0, profiles[name]["keys"])
            entry_hold.delete(0, tk.END)
            entry_hold.insert(0, profiles[name]["hold"])
            entry_delay.delete(0, tk.END)
            entry_delay.insert(0, profiles[name]["delay"])
    except:
        pass

def refresh_profiles():
    listbox_profiles.delete(0, tk.END)
    try:
        with open(profiles_file, "r") as f:
            profiles = json.load(f)
        for name in profiles.keys():
            listbox_profiles.insert(tk.END, name)
    except:
        pass

def on_press(key):
    if key == Key.f8:
        start()
    elif key == Key.f9:
        stop()

Listener(on_press=on_press, daemon=True).start()

root = tk.Tk()
root.title("Auto Key Clicker")

tk.Label(root, text="Tasten (z.B. a,space,enter):").pack()
entry_keys = tk.Entry(root); entry_keys.pack()
entry_keys.insert(0, "e")

tk.Label(root, text="Wie lange Taste gedrückt wird (Sek.):").pack()
entry_hold = tk.Entry(root); entry_hold.pack()
entry_hold.insert(0, "0.05")

tk.Label(root, text="Pause zwischen Klicks (Sek.):").pack()
entry_delay = tk.Entry(root); entry_delay.pack()
entry_delay.insert(0, "0.2")

tk.Button(root, text="Start (oder F8)", command=start).pack(pady=3)
tk.Button(root, text="Stop (oder F9)", command=stop).pack(pady=3)

tk.Label(root, text="Profilname:").pack()
entry_profile = tk.Entry(root); entry_profile.pack()
tk.Button(root, text="Profil speichern", command=save_profile).pack(pady=3)

tk.Label(root, text="Gespeicherte Profile:").pack()
listbox_profiles = tk.Listbox(root, height=5)
listbox_profiles.pack()
listbox_profiles.bind("<<ListboxSelect>>", load_profile)

refresh_profiles()
root.mainloop()
