#
#    def night_hours(h):
#        if NIGHT_OFF < 0 or NIGHT_OFF == NIGHT_ON:
#            return False
#        if NIGHT_OFF < NIGHT_ON:
#            return NIGHT_OFF <= h < NIGHT_ON
#        return h >= NIGHT_OFF or h < NIGHT_ON
#
#    def check_night():
#        # The board's own schedule: go dark at NIGHT_OFF, light up at NIGHT_ON.
#        # The program keeps running underneath, so the morning picks up where
#        # it left off. The sleep button still wakes it for a while at night.
#        if time.ticks_diff(time.ticks_ms(), st["night_check"]) < 20000 and st["night"] is not None:
#            return
#        st["night_check"] = time.ticks_ms()
#        if time.localtime()[0] < 2025:       # clock not set yet (no Wi-Fi since power-on)
#            return
#        now = night_hours(local_time()[3])
#        if now != st["night"]:
#            if now:
#                st["asleep"] = True
#                clear_display()
#                print("Night: display off")
#            elif st["night"] is not None:
#                st["asleep"] = False
#                print("Morning: display on")
#            st["night"] = now
#
#    async def render():
#        sleep_was = False
#        x = W
#        while True:
#            if _wd:
#                _wd.tick()
#            check_night()
#            pressed = su.is_pressed(Unicorn.SWITCH_SLEEP)
#            if pressed and not sleep_was:
#                st["asleep"] = not st["asleep"]
#                if st["asleep"]:
#                    clear_display()
#            sleep_was = pressed
#            if su.is_pressed(Unicorn.SWITCH_BRIGHTNESS_UP):
#                su.adjust_brightness(+0.01)
#            if su.is_pressed(Unicorn.SWITCH_BRIGHTNESS_DOWN):
#                su.adjust_brightness(-0.01)
#
#            if st["asleep"] or st["hold"]:
#                await asyncio.sleep(0.05)
#                continue
#
#            if st["loading"]:
#                if st["env"] is not None and time.ticks_diff(st["loading"], time.ticks_ms()) > 0:
#                    draw_loader()
#                    await asyncio.sleep(0.03)
#                    continue
#                done_loading()
#
#            env = st["env"]
#            if env is not None:
#                delay = 0.03
#                try:
#                    t = time.ticks_diff(time.ticks_ms(), st["start"]) / 1000
#                    d = env["frame"](su, g, t)
#                    low_flash_overlay()
#                    su.update(g)
#                    if isinstance(d, (int, float)) and d >= 0:
#                        delay = d
#                except Exception as e:
#                    if st["list"] and st["name"]:
#                        st["list"]["bad"].append(st["name"])
#                    fail(st["name"], e)
#                await asyncio.sleep(delay)
#            else:
#                g.set_font("bitmap8")
#                msg = st["msg"]
#                r, gr, b = st["colour"]
#                g.set_pen(g.create_pen(0, 0, 0))
#                g.clear()
#                g.set_pen(g.create_pen(r, gr, b))
#                g.text(msg, x, TEXT_Y, -1, 1)
#                su.update(g)
#                x -= 1
#                if x < -g.measure_text(msg, 1):
#                    x = W
#                await asyncio.sleep(0.07)
#
#    # ---------- web server ----------
#
#    REASONS = {200: "OK", 400: "Bad Request", 404: "Not Found",
#               411: "Length Required", 500: "Server Error"}
#
#    async def send(writer, status, body, ctype="text/plain"):
#        if isinstance(body, str):
#            body = body.encode()
#        head = ("HTTP/1.0 %d %s\r\nContent-Type: %s; charset=utf-8\r\n"
#                "Content-Length: %d\r\nAccess-Control-Allow-Origin: *\r\n"
#                "Connection: close\r\n\r\n") % (status, REASONS.get(status, "OK"), ctype, len(body))
#        writer.write(head.encode())
#        writer.write(body)
#        await writer.drain()
#
#    def brightness():
#        try:
#            return round(su.get_brightness(), 2)
#        except Exception:
#            return None
#
#    def status_dict():
#        s = os.statvfs("/")
#        return {
#            "version": VERSION,
#            "model": BOARD,
#            "size": [W, H],
#            "ip": st["ip"],
#            "running": st["name"] or st.get("sent_park"),   # paused only while a big file goes out
#            "asleep": st["asleep"],
#            "night": [NIGHT_OFF, NIGHT_ON],
#            "default": read(DEFAULT_FILE) or None,
