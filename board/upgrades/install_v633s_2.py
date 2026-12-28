#            and all(c in SAFE_CHARS for c in name))
#
#def programs():
#    return sorted(n for n in os.listdir() if valid_name(n))
#
#def kind(name):
#    """'contract', 'playlist' or 'legacy'."""
#    with open(name) as f:
#        src = f.read()
#    if "def frame" in src:
#        return "contract"
#    if "PLAYLIST" in src:
#        return "playlist"
#    return "legacy"
#
#def is_legacy(name):
#    return kind(name) == "legacy"
#
#def error_text(name, e):
#    import io
#    b = io.StringIO()
#    sys.print_exception(e, b)
#    return "Error in %s:\n%s" % (name, b.getvalue())
#
#
## ---------- time: US Pacific with daylight saving ----------
#
#def _nth_sunday(year, month, n):
#    wd = time.localtime(time.mktime((year, month, 1, 0, 0, 0, 0, 0)))[6]   # Monday = 0
#    return 1 + (6 - wd) % 7 + 7 * (n - 1)
#
#def local_time():
#    now = time.time()
#    y = time.localtime(now)[0]
#    start = time.mktime((y, 3, _nth_sunday(y, 3, 2), 10, 0, 0, 0, 0))    # 2am PST
#    end = time.mktime((y, 11, _nth_sunday(y, 11, 1), 9, 0, 0, 0, 0))    # 2am PDT
#    offset = -7 if start <= now < end else -8
#    return time.localtime(now + offset * 3600)
#
#
## ---------- legacy mode: old-style programs with their own loop ----------
#
#def unicorn_class():
#    if BOARD == "galactic":
#        from galactic import GalacticUnicorn
#        return GalacticUnicorn
#    from stellar import StellarUnicorn
#    return StellarUnicorn
#
#
#_timer = None
#
#def run_legacy(name):
#    global _timer
#    Unicorn = unicorn_class()
#    button = machine.Pin(Unicorn.SWITCH_SLEEP, machine.Pin.IN, machine.Pin.PULL_UP)
#    armed = [False]
#
#    def back(_):
#        write(NO_AUTOSTART, "1")
#        machine.reset()
#
#    def check(_):
#        if button.value():
#            armed[0] = True
#        elif armed[0]:
#            armed[0] = False
#            micropython.schedule(back, None)
#
#    _timer = machine.Timer(period=100, mode=machine.Timer.PERIODIC, callback=check)
#    remove(ERROR_FILE)
#    try:
#        with open(name) as f:
#            code = f.read()
#        exec(code, {"__name__": "__main__"})
#    except Exception as e:
#        write(ERROR_FILE, error_text(name, e))
#    back(None)
#
#
## ---------- the launcher ----------
#
#def launcher():
#    import asyncio, network
#    import picographics
#    from picographics import PicoGraphics
#    Unicorn = unicorn_class()
#    DISPLAY = picographics.DISPLAY_GALACTIC_UNICORN if BOARD == "galactic" else picographics.DISPLAY_STELLAR_UNICORN
#
#    su = Unicorn()
#    g = PicoGraphics(DISPLAY)
#    su.set_brightness(1.0)      # start at full brightness
#    W = Unicorn.WIDTH
#    H = Unicorn.HEIGHT
#    TEXT_Y = (H - 7) // 2          # bitmap8 text, centred: 4 on the Stellar, 2 on the Galactic
#
#    st = {
#        "env": None,          # the running program's globals
#        "name": None,
#        "start": 0,
#        "msg": "WiFi...",     # scrolled when no program is running
#        "colour": (255, 160, 0),
#        "ip": None,
#        "asleep": False,
#        "night": None,        # True between NIGHT_OFF and NIGHT_ON (None until the clock is set)
#        "night_check": 0,     # ticks_ms of the last check
#        "hold": False,        # pause frames so the cloud connection can get memory
#        "loading": 0,         # ticks_ms deadline: show the loader until the cloud connection is made
#        "low_flash": False,   # storage is nearly full
#        "flash_check": time.ticks_ms(),  # when to check storage next
#        "wlan": None,
#        "last_ok": time.time(),
#        "what": None,         # what the user chose: a program or a playlist
#        "list": None,         # the active playlist
#        "oneshot": None,      # {"name", "until", "back"} for a DURATION program
#    }
#
#    # ---------- watchdog ----------
#    # boot.py arms the hardware watchdog (_wd.py) and feeds it from a timer. While
#    # the launcher runs it switches to strict mode: the timer only feeds while the
#    # display loop keeps ticking, so a full freeze resets the chip and the program
#    # that was playing is resumed. When the launcher exits (Ctrl-C from Thonny)
#    # strict mode is switched off again so the REPL stays usable.
#    try:
#        import _wd
#    except ImportError:
#        _wd = None
#
#    def clear_display():
#        g.set_pen(g.create_pen(0, 0, 0))
#        g.clear()
#        su.update(g)
#
#    def fail(name, e):
#        text = error_text(name, e)
#        print(text)
