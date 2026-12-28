# Over-the-air launcher upgrades

An upgrade is an ordinary program named `install_v*.py`. Upload and run it
(from Claude or the Unicorn Remote) and it patches `main.py` on the board,
keeps the old launcher as a backup, shows a green tick and restarts the
board. The launcher deletes `install_v*.py` files when it starts, so it
can't run twice. If `main.py` isn't exactly the version the upgrade was made
for, it changes nothing and shows a red cross.

| File | From → to | What it does |
|---|---|---|
| `install_v611.py` | 6.1 → 6.1.1 | One cloud connection per command instead of two, and a loading spinner while it connects, so newly started programs don't stutter. Backup: `main_v61.py`. |
| `install_v612.py` | 6.1.1 → 6.1.2 | Blinks an orange border every 45 seconds when free storage drops below 200 KB. Backup: `main_v611.py`. |
| `install_v613.py` | 6.1.2 → 6.1.3 | Starts the board at full brightness instead of half. Backup: `main_v612.py`. |
| `install_v631.py` | 6.3.0 → 6.3.1 | Sets the running program aside while a big cloud message (an uploaded program) is received, then resumes it; plain out-of-memory errors trigger the usual recovery. For the Galactic. Backup: `main_v630.py`. |
| `install_v632.py` | 6.3.1 → 6.3.2 | Reading a big program's source (the Remote's Settings does this) no longer runs the Galactic out of memory: the program pauses while the file is read and sent, then carries on. Backup: `main_v631.py`. |
| `install_v633.py` | 6.3.2 → 6.3.3 | The board keeps its own night schedule: dark from 8 pm to 7 am Pacific (`NIGHT_OFF` / `NIGHT_ON` in `main.py`), even with no internet; the sleep button wakes it for a while, and starting a program from the Remote shows it. If Wi-Fi isn't there at start-up it keeps trying every minute instead of giving up. For the Galactic. Backup: `main_v632.py`. |
| `install_v633s.py` + `install_v633s_1.py` … `_11.py` | 6.1.x → 6.3.3 | The same launcher for the Stellar, which was still on the older 6.1 line. The new launcher comes in 11 pieces (upload them with `run: false`), then run `install_v633s.py`: it joins them, checks the length and SHA-256, keeps the old launcher as `main_v61x.py` and restarts. |

To roll back, rename the backup to `main.py` in Thonny.
