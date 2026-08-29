# Clap Detector

**Clap twice. Your music starts and your app opens.**

It runs quietly in the background for 30 minutes after you turn your PC on, then shuts
itself off. Everything happens on your computer, nothing is recorded, nothing is uploaded.

Out of the box it plays a song on Spotify and opens Claude, but both are just lines in a
config file. Point them wherever you want.

---

## Try it in 2 minutes

You need Windows, Python, and a microphone.

```bash
git clone https://github.com/Cdio-vAR/TonyStank-Mic-Dtect.git
cd TonyStank-Mic-Dtect
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy config.example.json config.json
python detector_shp.py
```

Now clap twice. That's it.

If nothing happens, run `python calibrate.py`, clap a few times, and see what numbers
come up. Whatever your claps reach, put about half of it as `threshold` in
`config.json`. Every microphone is different, so this part is normal.

---

## Make it yours

Open `config.json`. The two things most people want to change:

**The song.** In Spotify, right click any track → Share → Copy Song Link. The long code
in that link is the track ID. Swap it into `uri` and `web_url`.

**The app.** Put the path to any program in `path`. If you leave it empty, it opens the
website in `web_url` instead.

Don't want one of them? Set its `enabled` to `false`.

<details>
<summary><b>All the other settings</b></summary>

<br>

| Setting | What it does |
|---|---|
| `microphone` | Part of your mic's name. Leave empty to use whatever Windows is already using. |
| `threshold` | How loud a clap has to be. Higher = you have to clap harder. |
| `min_ratio` | How "sharp" a sound has to be. Higher = better at ignoring your voice. |
| `cutoff_hz` | Where the line between low and high sounds is drawn. Rarely needs changing. |
| `max_gap` | How much time you get between the two claps. Raise it if you feel rushed. |
| `cooldown` | Seconds it ignores everything after triggering, so the music doesn't set it off. |
| `run_minutes` | How long it listens before shutting down. |
| `action_delay` | Seconds between opening the music and opening the app. |

A note on Windows paths: backslashes have to be doubled inside a config file.

```json
"path": "C:\\Users\\you\\AppData\\Local\\Programs\\app\\app.exe"
```

If the app came from the Microsoft Store, pointing at the `.exe` won't work, since
Windows locks that folder. Make a shortcut instead: press `Win + R`, type
`shell:AppsFolder`, right click the app, Create shortcut. Then use the path to that
shortcut file.

</details>

---

## Start it with your PC

Make a file called `start.bat` with these two lines, using your own paths:

```bat
@echo off
"C:\path\to\project\.venv\Scripts\pythonw.exe" "C:\path\to\project\detector_shp.py"
```

Double click it to test. You won't see a window, which is the point, so check `logs.txt`
to confirm it ran.

To launch it automatically, make a shortcut to that `.bat`, then press `Win + R`, type
`shell:startup`, and drop the shortcut in the folder that opens. Anything in there starts
with Windows.

---

## If something's off

<details>
<summary><b>It barely notices my claps</b></summary>

<br>

This is almost always Windows, not you. It runs noise cancelling and voice enhancement on
your microphone by default, and those filters flatten exactly the kind of sound a clap is.

Go to Settings → System → Sound → your microphone → Audio enhancements, and turn them off.

</details>

<details>
<summary><b>My voice sets it off</b></summary>

<br>

Raise `min_ratio` a little at a time.

To pick a good value instead of guessing, run `python analyze.py`. Make one sound, wait
for its line, make the next one. Clap a few times, then talk, then cough. You'll see
claps land in one range and everything else in another. Put `min_ratio` between them.

</details>

<details>
<summary><b>It's using the wrong microphone</b></summary>

<br>

Run `python calibrate.py`. It lists every microphone it can find. Take part of the name
you want and put it in `microphone`.

</details>

<details>
<summary><b>It says config.json is missing</b></summary>

<br>

You skipped the `copy config.example.json config.json` step. That file is where your
settings live, and it isn't included on purpose, so your paths don't end up in the repo.

</details>

---

## How it tells a clap from anything else

Two checks, and a sound has to pass both.

**Is it loud enough?** Straightforward, but not enough on its own, since a cough or a
door slam is loud too.

**Is it sharp?** This is the interesting part. A clap is two hands smacking together: a
short burst with lots of high frequencies. Your voice comes from your chest and throat,
so its energy sits down low. Both can be equally loud and still look completely different
once you split the sound up by frequency, which is what the code does.

On top of that, it wants two claps within about a second of each other. One loud noise
happens by accident all the time. Two, spaced like that, basically doesn't.

---

MIT licensed. Do whatever you want with it.
