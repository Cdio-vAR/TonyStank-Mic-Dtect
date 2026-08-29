"""
Diagnostics: groups each loud sound into an EVENT and describes it.
Runs no actions. Use it to see which trait best separates claps from speech.

Run:  python analyze.py
Quit: Ctrl + C

Columns:
  peak      loudest RMS reached
  blocks    how many ~23 ms blocks the loud sound lasted (a clap = very few)
  dur_ms    the same, in milliseconds
  attack    how many times louder the sound was than the silence before it
  ratio     share of energy above CUTOFF_HZ
"""

import sounddevice as sd
import numpy as np

MIC_NAME = ""          # leave empty to use the system default microphone
THRESHOLD = 0.10
CUTOFF_HZ = 1200
FS = 44100
BLOCK = 1024

MS_PER_BLOCK = BLOCK / FS * 1000

FREQUENCIES = np.fft.rfftfreq(BLOCK, 1 / FS)
IS_TREBLE = FREQUENCIES >= CUTOFF_HZ


def find_microphone(name):
    if not name:
        return None
    for index, device in enumerate(sd.query_devices()):
        if device["max_input_channels"] > 0 and name.lower() in device["name"].lower():
            return index
    return None


def treble_ratio(block):
    spectrum = np.abs(np.fft.rfft(block))
    total = spectrum.sum()
    return float(spectrum[IS_TREBLE].sum() / total) if total > 0 else 0.0


device = find_microphone(MIC_NAME)
device_name = sd.query_devices(device)["name"] if device is not None \
    else sd.query_devices(kind="input")["name"]

print(f"Microphone: {device_name}\n")
print("Make ONE sound, wait for its line to appear, then make the next one.")
print("Try: claps, speech, coughing, mouth clicks.\n")
print(f"{'peak':>7} {'blocks':>8} {'dur_ms':>7} {'attack':>7} {'ratio':>7}")
print("-" * 42)

# Rolling background level, used to measure how abruptly a sound starts
background = 0.001

in_event = False
peaks = []
ratios = []
background_before = 0.001

with sd.InputStream(device=device, channels=1, samplerate=FS, blocksize=BLOCK) as stream:
    try:
        while True:
            data, _ = stream.read(BLOCK)
            samples = data[:, 0]
            rms = float(np.sqrt(np.mean(samples ** 2)))

            if rms >= THRESHOLD:
                if not in_event:
                    # A new event starts: remember how quiet it was just before
                    in_event = True
                    peaks = []
                    ratios = []
                    background_before = max(background, 0.0005)

                peaks.append(rms)
                ratios.append(treble_ratio(samples))

            else:
                # Update the background level only during silence
                background = 0.9 * background + 0.1 * rms

                if in_event:
                    # Event finished: describe it
                    in_event = False
                    peak = max(peaks)
                    n = len(peaks)
                    attack = peak / background_before
                    ratio = max(ratios)
                    print(f"{peak:7.3f} {n:8d} {n * MS_PER_BLOCK:7.0f} {attack:7.0f} {ratio:7.3f}")

    except KeyboardInterrupt:
        print("\nDone.")
