"""
Step 1: calibration.
Listens to the microphone and prints the volume (RMS) of every block.
Runs no actions. Use it to pick the 'threshold' value for config.json.

Run:  python calibrate.py
Quit: Ctrl + C
"""

import sounddevice as sd
import numpy as np

# --- Settings ---
MIC_NAME = ""          # leave empty to use the system default microphone
FS = 44100             # samples per second
BLOCK = 1024           # about 23 ms of audio per block


def find_microphone(name):
    """Index of the first input device whose name contains 'name'."""
    if not name:
        return None
    for index, device in enumerate(sd.query_devices()):
        if device["max_input_channels"] > 0 and name.lower() in device["name"].lower():
            return index
    return None


print("Available input devices:\n")
for index, device in enumerate(sd.query_devices()):
    if device["max_input_channels"] > 0:
        print(f"  {index:3d}  {device['name']}")

device = find_microphone(MIC_NAME)
selected = sd.query_devices(device)["name"] if device is not None \
    else sd.query_devices(kind="input")["name"]
print(f"\nUsing: {selected}")

peak = 0.0


def callback(indata, frames, time_info, status):
    global peak

    # RMS is the average volume of the block. Samples range from -1 to 1.
    rms = float(np.sqrt(np.mean(indata ** 2)))
    if rms > peak:
        peak = rms

    # Visual bar: each '#' is 0.01 of volume
    bar = "#" * min(int(rms * 100), 60)
    print(f"{rms:6.4f} | peak {peak:6.4f} | {bar}")


print("\nListening. Stay quiet for a few seconds, then clap several times.")
print("Ctrl + C to quit.\n")

try:
    with sd.InputStream(
        device=device,
        channels=1,
        samplerate=FS,
        blocksize=BLOCK,
        callback=callback,
    ):
        while True:
            sd.sleep(1000)
except KeyboardInterrupt:
    print(f"\n\nPeak recorded: {peak:.4f}")
    print("Pick a threshold between your background noise and that peak, closer to the peak.")
