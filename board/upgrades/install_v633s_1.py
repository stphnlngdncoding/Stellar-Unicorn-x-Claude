## Unicorn launcher v6.3 for the Stellar Unicorn (16x16) and the Galactic Unicorn
## (53x11): playlists, one-shot programs, long-polling cloud, self-healing.
## The same file runs on both; it checks which board's firmware it's on.
##
## Keeps a small web server running on your Wi-Fi *while* programs play, so a
## new program can be sent and started at any time, no button presses needed.
## If _cloud.json holds a cloud URL and token, the board also checks in with
## the Unicorn cloud service every few seconds, so Claude can send programs
## from anywhere.
##
##   http://<board IP>/   web page: upload, run, stop, set default, delete
##   Sleep button         turns the display off / on
##   Brightness +/-       work for every program
##
## Programs follow a simple contract (the launcher owns the main loop):
##
##     def setup(su, g):        # optional, runs once when the program starts
##         ...
##     def frame(su, g, t):     # draw one frame; t = seconds since start
##         ...
##         return 0.03          # optional: seconds to wait before next frame
##
## su is the StellarUnicorn or GalacticUnicorn, g the PicoGraphics. Don't create your own, don't
## call su.update() (the launcher does), and don't write a `while True` loop.
## Old-style programs with their own loop still run, but the board restarts
## into them and the web server is off until you press the sleep button.
##
## One-shot programs set DURATION = <seconds> at the top. They play that long,
## then the board goes back to whatever was playing before (great for
## celebrations and alerts).
##
## Playlists are .py files with no frame() that set:
##
##     PLAYLIST = ["plasma.py", "goo.py", "life.py"]
##     SECONDS = 3600                       # how long each one plays
##     NIGHT = {"from": 22, "to": 23, "program": "lava_lamp.py"}    # optional
##
## Items change on the clock (every SECONDS), so a restart picks up where it was.
#
#import os, sys, time, gc, json, math, machine, micropython
#
#VERSION = "6.3.3"
#MEM_RESET_S = 20                # still out of memory this long -> clean restart
#BIG_BODY = 6000                 # a cloud message bigger than this: set the program aside to receive it
#LOW_FLASH_KB = 200              # blink a warning border when free storage drops below this
#RESUME_FILE = "_resume"          # program to resume after a self-heal restart
#SELF_RESET = "_self_reset"       # set just before a deliberate self-heal restart
#CLOUD_SILENT_S = 300             # no cloud contact this long (Wi-Fi up) -> restart
#NIGHT_OFF = 20                   # lights out at this hour (local time); -1 = never
#NIGHT_ON = 7                     # ... and back on at this hour
#WIFI_RETRY_S = 60                # Wi-Fi not there at start-up: try again this often
#HOLD_SECONDS = 50                # ask the cloud to keep each check-in open this long
#CLOUD_FILE = "_cloud.json"       # {"url": "https://...", "token": "..."}
#PORT = 80
#
#
#def _which_board():
#    """'stellar' or 'galactic', from the Pimoroni firmware that's installed."""
#    try:
#        import stellar
#        return "stellar"
#    except ImportError:
#        pass
#    try:
#        import galactic
#        return "galactic"
#    except ImportError:
#        return "stellar"
#
#
#BOARD = _which_board()
#SYNC_PATH = "/board/sync" if BOARD == "stellar" else "/board/sync?board=" + BOARD
#HOSTNAME = "galactic" if BOARD == "galactic" else "unicorn"   # http://<hostname>.local on your Wi-Fi
#DEFAULT_FILE = "_default"          # program that runs at power-on
#LEGACY_NEXT = "_legacy_next"       # old-style program to run after a restart
#NO_AUTOSTART = "_no_autostart"     # skip a legacy default on the next boot
#ERROR_FILE = "_last_error.txt"
#PROTECTED = ("main.py", "secrets.py", "boot.py")
#SAFE_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-."
#
#
## ---------- small helpers ----------
#
#def exists(path):
#    try:
#        os.stat(path)
#        return True
#    except OSError:
#        return False
#
#def read(path, default=""):
#    try:
#        with open(path) as f:
#            return f.read().strip()
#    except OSError:
#        return default
#
#def write(path, text):
#    with open(path, "w") as f:
#        f.write(text)
#
#def remove(path):
#    try:
#        os.remove(path)
#    except OSError:
#        pass
#
#def valid_name(name):
#    return (name.endswith(".py") and name not in PROTECTED
#            and not name.startswith("_") and 3 < len(name) <= 40
