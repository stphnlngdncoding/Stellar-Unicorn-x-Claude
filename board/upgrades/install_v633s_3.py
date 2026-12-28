#        write(ERROR_FILE, text)
#        st["env"] = None
#        st["name"] = None
#        st["msg"], st["colour"] = "Error :(", (255, 0, 0)
#        return text
#
#    # ---------- loading animation ----------
#    # After a program is started from the cloud, the board reports back over a
#    # new secure connection, and setting that up pauses everything for about
#    # half a second. Rather than let the new program stutter, a small spinner
#    # plays until the connection is made, then the program starts from t = 0.
#    CX, CY = W // 2 - 1, H // 2 - 1
#    RING = [(CX + round(3.4 * math.cos(i * math.pi / 6)), CY + round(3.4 * math.sin(i * math.pi / 6)))
#            for i in range(12)]
#    LOADPENS = []
#
#    def draw_loader():
#        if not LOADPENS:
#            for k in range(6):
#                v = (6 - k) * 42
#                LOADPENS.append(g.create_pen(v * 7 // 10, v * 8 // 10, v))
#            LOADPENS.append(g.create_pen(0, 0, 0))
#        g.set_pen(LOADPENS[6])
#        g.clear()
#        head = (time.ticks_ms() // 70) % 12
#        for k in range(5, -1, -1):
#            x, y = RING[(head - k) % 12]
#            g.set_pen(LOADPENS[k])
#            g.pixel(x, y)
#            g.pixel(x + 1, y)
#            g.pixel(x, y + 1)
#            g.pixel(x + 1, y + 1)
#        su.update(g)
#
#    def done_loading():
#        if st["loading"]:
#            st["loading"] = 0
#            st["start"] = time.ticks_ms()     # the program starts fresh, without the stutter
#
#    # ---------- low storage warning ----------
#    # Once a minute the launcher checks how much storage is free. If it's
#    # below LOW_FLASH_KB, an orange border blinks four times every 45 seconds
#    # over whatever is playing, until programs are deleted.
#    def flash_free_kb():
#        try:
#            s = os.statvfs("/")
#            return s[0] * s[3] // 1024
#        except Exception:
#            return 99999
#
#    def low_flash_overlay():
#        now = time.ticks_ms()
#        if time.ticks_diff(now, st["flash_check"]) >= 0:
#            st["flash_check"] = time.ticks_add(now, 60000)
#            st["low_flash"] = flash_free_kb() < LOW_FLASH_KB
#        if not st["low_flash"]:
#            return
#        phase = (now // 200) % 225
#        if phase < 8 and phase % 2 == 0:
#            g.set_pen(g.create_pen(255, 80, 0))
#            for i in range(W):
#                g.pixel(i, 0)
#                g.pixel(i, H - 1)
#            for i in range(H):
#                g.pixel(0, i)
#                g.pixel(W - 1, i)
#
#    def start_program(name, managed=False):
#        """Load and start a contract program. Returns None or an error string.
#
#        managed=True: started by the playlist or to resume; leaves the
#        playlist, one-shot and resume state alone."""
#        st["env"] = None
#        st["name"] = None
#        gc.collect()
#        try:
#            with open(name) as f:
#                code = f.read()
#            env = {"__name__": name[:-3], "local_time": local_time}
#            exec(code, env)
#            if "frame" not in env:
#                raise ValueError("program has no frame(su, g, t) function")
#            g.set_font("bitmap8")
#            g.set_pen(g.create_pen(0, 0, 0))
#            g.clear()
#            if "setup" in env:
#                env["setup"](su, g)
#            env["frame"](su, g, 0.0)   # draw one test frame so errors show up right away
#            su.update(g)
#        except Exception as e:
#            if not managed:
#                st["list"], st["oneshot"], st["what"] = None, None, None
#            return fail(name, e)
#        remove(ERROR_FILE)
#        st["env"] = env
#        st["name"] = name
#        st["start"] = time.ticks_ms()
#        dur = env.get("DURATION")
#        if managed:
#            pass
#        elif isinstance(dur, (int, float)) and dur > 0:
#            back = st["oneshot"]["back"] if st["oneshot"] else st["what"]
#            st["oneshot"] = {"name": name, "until": time.ticks_add(time.ticks_ms(), int(dur * 1000)), "back": back}
#        else:
#            st["oneshot"] = None
#            st["list"] = None
#            st["what"] = name
#            if read(RESUME_FILE) != name:
#                write(RESUME_FILE, name)
#        print("Running", name)
#        return None
#
#    # ---------- playlists ----------
#
#    def load_playlist(name):
#        env = {}
#        with open(name) as f:
#            exec(f.read(), env)
#        items = [n for n in env.get("PLAYLIST", ()) if valid_name(n)]
