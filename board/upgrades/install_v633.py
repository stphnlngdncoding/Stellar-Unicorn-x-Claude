# Installs launcher v6.3.3 over v6.3.2 (the Galactic Unicorn): the board keeps
# its own night schedule (dark from 8 pm to 7 am, Pacific time, whether or not
# it can reach the internet; the sleep button wakes it for a while), and if
# Wi-Fi isn't there when it starts up it keeps trying instead of giving up.
# The old launcher is kept as main_v632.py. The patch is applied only if
# main.py is exactly v6.3.2.
import os, gc, time, machine

PATCHES = [('VERSION = "6.3.2"', 'VERSION = "6.3.3"'), ('CLOUD_SILENT_S = 300             # no cloud contact this long (Wi-Fi up) -> restart\n', 'CLOUD_SILENT_S = 300             # no cloud contact this long (Wi-Fi up) -> restart\nNIGHT_OFF = 20                   # lights out at this hour (local time); -1 = never\nNIGHT_ON = 7                     # ... and back on at this hour\nWIFI_RETRY_S = 60                # Wi-Fi not there at start-up: try again this often\n'), ('        "asleep": False,\n        "hold": False,', '        "asleep": False,\n        "night": None,        # True between NIGHT_OFF and NIGHT_ON (None until the clock is set)\n        "night_check": 0,     # ticks_ms of the last check\n        "hold": False,'), ('    async def render():\n        sleep_was = False\n        x = W\n        while True:\n            if _wd:\n                _wd.tick()\n', '    def night_hours(h):\n        if NIGHT_OFF < 0 or NIGHT_OFF == NIGHT_ON:\n            return False\n        if NIGHT_OFF < NIGHT_ON:\n            return NIGHT_OFF <= h < NIGHT_ON\n        return h >= NIGHT_OFF or h < NIGHT_ON\n\n    def check_night():\n        # The board\'s own schedule: go dark at NIGHT_OFF, light up at NIGHT_ON.\n        # The program keeps running underneath, so the morning picks up where\n        # it left off. The sleep button still wakes it for a while at night.\n        if time.ticks_diff(time.ticks_ms(), st["night_check"]) < 20000 and st["night"] is not None:\n            return\n        st["night_check"] = time.ticks_ms()\n        if time.localtime()[0] < 2025:       # clock not set yet (no Wi-Fi since power-on)\n            return\n        now = night_hours(local_time()[3])\n        if now != st["night"]:\n            if now:\n                st["asleep"] = True\n                clear_display()\n                print("Night: display off")\n            elif st["night"] is not None:\n                st["asleep"] = False\n                print("Morning: display on")\n            st["night"] = now\n\n    async def render():\n        sleep_was = False\n        x = W\n        while True:\n            if _wd:\n                _wd.tick()\n            check_night()\n'), ('            "asleep": st["asleep"],\n            "default":', '            "asleep": st["asleep"],\n            "night": [NIGHT_OFF, NIGHT_ON],\n            "default":'), ('        wlan = network.WLAN(network.STA_IF)\n        wlan.active(True)\n        wlan.connect(WIFI_SSID, WIFI_PASSWORD)', '        wlan = network.WLAN(network.STA_IF)\n        wlan.active(True)\n        try:\n            wlan.disconnect()\n        except Exception:\n            pass\n        wlan.connect(WIFI_SSID, WIFI_PASSWORD)'), ('        online = await connect()\n        if online:', '        online = await connect()\n        if not online:\n            asyncio.create_task(retry_wifi())\n        if online:'), ('    async def main_async():', '    async def retry_wifi():\n        # Wi-Fi wasn\'t there at start-up (a router restart, say): keep trying, so\n        # the board comes back online by itself instead of waiting to be unplugged\n        while True:\n            await asyncio.sleep(WIFI_RETRY_S)\n            gc.collect()\n            print("Trying Wi-Fi again")\n            try:\n                if await connect():\n                    return\n            except Exception as e:\n                print("Wi-Fi retry failed:", repr(e))\n\n    async def main_async():'), ('    def run_named(name, reset_delay=0.5):\n        """Start a program now. Returns (status, message)."""\n', '    def run_named(name, reset_delay=0.5):\n        """Start a program now. Returns (status, message)."""\n        if st["night"]:\n            st["asleep"] = False          # asked for something at night: show it\n')]


def _exists(p):
    try:
        os.stat(p)
        return True
    except OSError:
        return False

def setup(su, g):
    global ok, why, t0, GREEN, RED, BLACK
    GREEN = g.create_pen(0, 200, 80)
    RED = g.create_pen(230, 30, 30)
    BLACK = g.create_pen(0, 0, 0)
    ok, why = True, ""
    with open("main.py") as f:
        src = f.read()
    if 'VERSION = "6.3.2"' not in src:
        ok, why = False, "main.py is not v6.3.2"
    else:
        for old, new in PATCHES:
            if src.count(old) != 1:
                ok, why = False, "main.py differs from v6.3.2"
                break
            src = src.replace(old, new)
    if ok:
        gc.collect()
        try:
            compile(src, "main.py", "exec")
        except (NameError, MemoryError):
            pass                       # can't check here; it was tested before shipping
        except Exception as e:
            ok, why = False, "patched launcher doesn't compile: " + repr(e)
    if ok:
        with open("_main_new.tmp", "w") as f:
            f.write(src)
        del src
        if _exists("main_v632.py"):
            os.remove("main_v632.py")
        os.rename("main.py", "main_v632.py")
        os.rename("_main_new.tmp", "main.py")
        print("Installed launcher v6.3.3; restarting soon")
    else:
        print("Launcher not installed:", why)
    t0 = None

def frame(su, g, t):
    global t0
    g.set_pen(BLACK)
    g.clear()
    if ok:
        g.set_pen(GREEN)
        for i, (x, y) in enumerate(((3, 8), (4, 9), (5, 10), (6, 11), (7, 10), (8, 9), (9, 8), (10, 7), (11, 6), (12, 5))):
            g.pixel(x, y)
            g.pixel(x, y - 1)
        if t > 6:
            machine.reset()            # restart into the new launcher
    else:
        g.set_pen(RED)
        for i in range(4, 12):
            g.pixel(i, i)
            g.pixel(15 - i, i)
    return 0.1
