"""
Clap detector.
Clap twice and it opens an app and plays a song.

All settings live in config.json, not in this file.

Normal run:  python detector_shp.py
Tuning mode: python detector_shp.py --debug   (prints numbers, runs no actions)
Quit: Ctrl + C
"""

import os
import sys
import json
import time
import datetime
import webbrowser
import winreg

import sounddevice as sd
import numpy as np

# ------------------------- CONFIG LOADING -------------------------

FOLDER = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(FOLDER, "config.json")
LOG_PATH = os.path.join(FOLDER, "logs.txt")

if not os.path.exists(CONFIG_PATH):
    print("config.json is missing.")
    print("Copy config.example.json to config.json and adjust the values.")
    sys.exit(1)

try:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        CFG = json.load(f)
except json.JSONDecodeError as e:
    print(f"config.json is malformed: {e}")
    print("Check for missing commas or quotes.")
    sys.exit(1)

MIC_NAME = CFG.get("microphone", "")
THRESHOLD = CFG["threshold"]
MIN_RATIO = CFG["min_ratio"]
CUTOFF_HZ = CFG["cutoff_hz"]

DEBOUNCE = CFG["debounce"]
MIN_GAP = CFG["min_gap"]
MAX_GAP = CFG["max_gap"]
COOLDOWN = CFG["cooldown"]
RUN_MINUTES = CFG["run_minutes"]
ACTION_DELAY = CFG["action_delay"]

FS = 44100
BLOCK = 1024
DEBUG = "--debug" in sys.argv

# Which frequency each FFT bin represents, and which ones count as treble.
FREQUENCIES = np.fft.rfftfreq(BLOCK, 1 / FS)
IS_TREBLE = FREQUENCIES >= CUTOFF_HZ

# ------------------------------------------------------------------


def log(message):
    """Print and append to logs.txt. The log matters because this usually runs windowless."""
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} | {message}"
    print(line)
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def find_microphone(name):
    """
    Index of the first input device whose name contains 'name'.
    An empty name or no match returns None, which sounddevice reads
    as the system default device.
    """
    if not name:
        return None

    for index, device in enumerate(sd.query_devices()):
        if device["max_input_channels"] > 0 and name.lower() in device["name"].lower():
            return index

    print(f"Warning: no microphone matching '{name}'. Falling back to the default one.")
    return None


def treble_ratio(block):
    """
    Share of the sound's energy sitting above CUTOFF_HZ.
    Clap -> high (sharp, percussive burst).
    Speech or coughing -> low (energy concentrated in low frequencies).
    """
    spectrum = np.abs(np.fft.rfft(block))
    total = spectrum.sum()
    return float(spectrum[IS_TREBLE].sum() / total) if total > 0 else 0.0


# ----------------------------- ACTIONS -----------------------------


def protocol_exists(name):
    """
    Ask the Windows registry whether anything is registered to open 'name:'.
    Needed because os.startfile("spotify:...") does NOT raise when Spotify
    is not installed. It simply does nothing.
    """
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, name):
            return True
    except OSError:
        return False


def open_music():
    """Installed app -> web player -> alternative link."""
    cfg = CFG.get("music", {})
    if not cfg.get("enabled", True):
        return

    try:
        if cfg.get("uri") and protocol_exists("spotify"):
            os.startfile(cfg["uri"])
            log("Music: desktop app")
        elif cfg.get("web_url"):
            webbrowser.open(cfg["web_url"])
            log("Music: web player")
        elif cfg.get("fallback_url"):
            webbrowser.open(cfg["fallback_url"])
            log("Music: fallback link")
        else:
            log("Music: nothing configured")
    except Exception as e:
        log(f"Could not open music: {e}")


def open_app():
    """Installed program -> web version."""
    cfg = CFG.get("app", {})
    if not cfg.get("enabled", True):
        return

    try:
        path = cfg.get("path", "")
        if path and os.path.exists(path):
            os.startfile(path)
            log("App: desktop version")
        elif cfg.get("web_url"):
            webbrowser.open(cfg["web_url"])
            log("App: web version")
        else:
            log("App: nothing configured")
    except Exception as e:
        log(f"Could not open app: {e}")


def run_actions():
    """
    Music first, app second, with a delay in between,
    so the app ends up in front and ready to work in.
    """
    open_music()
    time.sleep(ACTION_DELAY)
    open_app()


# ----------------------------- MAIN LOOP -----------------------------


def main():
    device = find_microphone(MIC_NAME)
    device_name = sd.query_devices(device)["name"] if device is not None \
        else sd.query_devices(kind="input")["name"]

    if DEBUG:
        print(f"DEBUG MODE | microphone: {device_name}")
        print("Make different sounds and compare. No actions will run.\n")
        print(f"{'rms':>8} {'ratio':>8}   verdict")
    else:
        log(f"--- Start | mic: {device_name} | threshold {THRESHOLD} | ratio {MIN_RATIO} ---")

    start = time.time()
    time_limit = RUN_MINUTES * 60

    first_clap = None
    last_peak = 0.0
    cooldown_until = 0.0

    with sd.InputStream(device=device, channels=1, samplerate=FS, blocksize=BLOCK) as stream:

        while time.time() - start < time_limit:
            data, _ = stream.read(BLOCK)
            samples = data[:, 0]
            now = time.time()

            if now < cooldown_until:
                continue

            rms = float(np.sqrt(np.mean(samples ** 2)))
            if rms < THRESHOLD:
                continue

            ratio = treble_ratio(samples)

            if DEBUG:
                verdict = "CLAP" if ratio >= MIN_RATIO else "rejected (too low-pitched)"
                print(f"{rms:8.4f} {ratio:8.3f}   {verdict}")

            # Loud but low-pitched: speech, coughing, a door slamming.
            if ratio < MIN_RATIO:
                continue

            # A single clap spans several blocks; only the first one counts.
            if (now - last_peak) < DEBOUNCE:
                continue

            last_peak = now

            if first_clap is not None and MIN_GAP <= (now - first_clap) <= MAX_GAP:
                if not DEBUG:
                    log(f"DOUBLE CLAP (rms {rms:.4f}, ratio {ratio:.2f})")
                    run_actions()
                    cooldown_until = time.time() + COOLDOWN
                first_clap = None
            else:
                first_clap = now

    if not DEBUG:
        log(f"--- Stopped after {RUN_MINUTES} min ---")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        if DEBUG:
            print("\nDebug mode ended.")
        else:
            log("--- Stopped manually (Ctrl+C) ---")
    except Exception as e:
        log(f"Unexpected error: {e}")
        raise
