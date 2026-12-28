#                    await ensure_wifi()
#            gc.collect()
#            await asyncio.sleep(delay)
#
#    async def ensure_wifi():
#        wlan = st["wlan"]
#        if wlan is None or wlan.isconnected():
#            return
#        print("Wi-Fi dropped, reconnecting")
#        try:
#            from secrets import WIFI_SSID, WIFI_PASSWORD
#            wlan.disconnect()
#            wlan.connect(WIFI_SSID, WIFI_PASSWORD)
#        except Exception as e:
#            print("Wi-Fi reconnect failed:", repr(e))
#            return
#        for _ in range(30):
#            if wlan.isconnected():
#                st["ip"] = wlan.ifconfig()[0]
#                print("Wi-Fi back at", st["ip"])
#                return
#            await asyncio.sleep(0.5)
#
#    async def self_heal():
#        # last resort: if the cloud has been unreachable for a long time even
#        # though we keep trying, restart cleanly and resume the current program
#        while True:
#            await asyncio.sleep(30)
#            if st.get("cloud") == "not set up":
#                continue
#            if time.time() - st["last_ok"] > CLOUD_SILENT_S:
#                print("No cloud contact for", CLOUD_SILENT_S, "s; restarting")
#                write(SELF_RESET, "1")
#                await asyncio.sleep(0.2)
#                machine.reset()
#
#    def set_clock():
#        try:
#            import ntptime
#            ntptime.settime()
#            print("Clock set:", local_time())
#        except Exception as e:
#            print("Couldn't set the clock:", repr(e))
#
#    # ---------- start-up ----------
#
#    async def connect():
#        try:
#            from secrets import WIFI_SSID, WIFI_PASSWORD
#        except ImportError:
#            st["msg"], st["colour"] = "No secrets.py", (255, 0, 0)
#            return False
#        try:
#            network.hostname(HOSTNAME)
#        except Exception:
#            pass
#        wlan = network.WLAN(network.STA_IF)
#        wlan.active(True)
#        try:
#            wlan.disconnect()
#        except Exception:
#            pass
#        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
#        for _ in range(40):
#            if wlan.isconnected():
#                break
#            await asyncio.sleep(0.5)
#        if not wlan.isconnected():
#            st["msg"], st["colour"] = "WiFi failed", (255, 0, 0)
#            return False
#        st["wlan"] = wlan
#        st["ip"] = wlan.ifconfig()[0]
#        st["msg"], st["colour"] = st["ip"], (0, 220, 255)
#        print("Unicorn ready at http://%s/" % st["ip"])
#        set_clock()
#        st["last_ok"] = time.time()   # clock may have jumped; restart the cloud timer
#        await asyncio.start_server(handle, "0.0.0.0", PORT)
#        asyncio.create_task(cloud_loop())
#        asyncio.create_task(self_heal())
#        return True
#
#    async def retry_wifi():
#        # Wi-Fi wasn't there at start-up (a router restart, say): keep trying, so
#        # the board comes back online by itself instead of waiting to be unplugged
#        while True:
#            await asyncio.sleep(WIFI_RETRY_S)
#            gc.collect()
#            print("Trying Wi-Fi again")
#            try:
#                if await connect():
#                    return
#            except Exception as e:
#                print("Wi-Fi retry failed:", repr(e))
#
#    async def main_async():
#        if _wd:
#            _wd.strict(True)
#        for n in os.listdir():
#            if n.startswith("install_v") and n.endswith(".py"):
#                remove(n)
#        asyncio.create_task(render())
#        asyncio.create_task(scheduler())
#        online = await connect()
#        if not online:
#            asyncio.create_task(retry_wifi())
#        if online:
#            # show the IP address once before the default program starts
#            await asyncio.sleep((W + g.measure_text(st["ip"], 1)) * 0.07)
#        skip_legacy = exists(NO_AUTOSTART)
#        remove(NO_AUTOSTART)
#        default = read(DEFAULT_FILE)
#        healed = exists(SELF_RESET) or machine.reset_cause() == getattr(machine, "WDT_RESET", -1)
#        remove(SELF_RESET)
#        resume = read(RESUME_FILE)
#        if healed and resume and exists(resume) and not is_legacy(resume):
#            print("Recovered from a freeze; resuming", resume)
#            default = resume
#        if default and exists(default):
#            k = kind(default)
#            if k == "playlist":
#                start_playlist(default)
