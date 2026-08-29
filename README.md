# Clap Detector

Clap twice and your computer opens an claude desktop and starts A song, if neither is detected it defaults to opening the browser versions.

It listens to the microphone, tells claps apart from speech and background noise (usually) using
both volume and frequency analysis, and runs actions when it detects a double clap. It
shuts itself down after a configurable time (default 30 min) so the microphone is not left listening all
session long.

All audio processing happens locally. Nothing is recorded and nothing leaves your machine.

## Requirements

- Windows
- Python 3.10 or newer
- A microphone

## Installation

```bash
git clone https://github.com/Cdio-vAR/clap-detector.git
cd clap-detector
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Then create your own config from the template:

```bash
copy config.example.json config.json
```

## Calibration

The right threshold depends on your microphone and how noisy your room is, so it has to
be measured rather than guessed (its set at 0.18, so thats the minimum noice needed, so if its detecting everything just crank it up):

```bash
python calibrate.py
```

Stay quiet for a few seconds, then clap several times, and quit with `Ctrl + C`. Note
your background noise level and the peak it reports. The `threshold` value in
`config.json` goes between those two numbers, closer to the peak.

If something keeps triggering it by mistake, `analyze.py` describes each sound by its
duration, attack and frequency content, which usually makes the culprit obvious.

## Configuration

Everything is set in `config.json`. You should never need to edit the code.

### Detection

| Key | What it does |
|---|---|
| `microphone` | Text the device name must contain. Empty uses the Windows default. |
| `threshold` | Minimum volume to count as a peak. Raise it if you get false positives. |
| `min_ratio` | Minimum share of energy in high frequencies (0 to 1). Filters out speech and coughing, which are low-pitched. |
| `cutoff_hz` | Where the line between low and high frequencies is drawn for that calculation. |
| `max_gap` | Maximum seconds between the two claps. Raise it if the timing feels rushed. |
| `cooldown` | Seconds to ignore audio after triggering, so the music does not retrigger it. |
| `run_minutes` | How long the program listens before shutting itself down. |

### Actions

Each action falls back gracefully. If the first option is unavailable, it moves to the
next one.

**Music** opens the Spotify app through `uri`. If Spotify is not installed, it opens
`web_url` in the browser instead. `fallback_url` covers people without a Spotify account.

**App** opens whatever program is at `path`. If that is empty or missing, it opens
`web_url` instead.

Either one can be turned off by setting its `enabled` to `false`.

### Windows paths

Backslashes must be doubled inside JSON:

```json
"path": "C:\\Users\\your-user\\AppData\\Local\\Programs\\app\\app.exe"
```

Apps installed through the Microsoft Store cannot be launched by pointing at their
`.exe`, since Windows protects that folder. Create a shortcut instead: `Win + R` →
`shell:AppsFolder` → right click the app → Create shortcut, then use the path to the
resulting `.lnk`.

## Usage

```bash
python detector_shp.py
```

Debug mode, which prints the numbers behind every loud sound without running actions:

```bash
python detector_shp.py --debug
```

Startups and detections are recorded in `logs.txt`.

## Running at startup

Create an `start.bat` file pointing at your virtual environment:

```bat
@echo off
"C:\path\to\project\.venv\Scripts\pythonw.exe" "C:\path\to\project\detector_shp.py"
```

`pythonw.exe` runs without a console window. To launch it with Windows, create a shortcut
to that `.bat` and drop it in the folder that opens with `Win + R` → `shell:startup`.

## Troubleshooting

**Claps are not detected, or register far too weakly.** Windows applies noise suppression
and voice enhancement to microphones, and those filters cut exactly the high frequencies
a clap lives in. Go to Settings → System → Sound → your microphone → Audio enhancements,
and turn them off. This is by far the most common cause.

**Speech triggers it.** Raise `min_ratio`. Run `analyze.py` first to see where each kind
of sound actually falls, so you pick the value from data instead of guessing.

**It uses the wrong microphone.** Put part of the correct device name in `microphone`.
`calibrate.py` prints the full list of available input devices when it starts.

## How it works

Audio arrives in blocks of roughly 23 milliseconds. Each block's volume (RMS) is measured
and, if it clears the threshold, an FFT breaks it down to see how much of its energy sits
in high frequencies.

A clap is two surfaces colliding: a sharp burst with plenty of treble. Speech and coughing
come from the chest and throat, with their energy concentrated in low frequencies. That
difference is what separates them even when both are equally loud.

Two claps are required, spaced between 0.15 and 1.2 seconds apart, because a single loud
peak happens by accident far too easily.

## License

MIT
