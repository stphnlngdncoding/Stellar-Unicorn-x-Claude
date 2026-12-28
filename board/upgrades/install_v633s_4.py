#        if not items:
#            raise ValueError("PLAYLIST needs at least one program name")
#        night = env.get("NIGHT")
#        if night and not valid_name(night.get("program", "")):
#            night = None
#        return {"name": name, "items": items, "secs": max(10, int(env.get("SECONDS", 3600))),
#                "night": night, "bad": []}
#
#    def usable(pl, n):
#        if n in pl["bad"] or not exists(n):
#            return False
#        try:
#            return kind(n) == "contract"
#        except OSError:
#            return False
#
#    def playlist_pick(pl):
#        night = pl["night"]
#        if night:
#            h = local_time()[3]
#            a, b = night.get("from", 22), night.get("to", 23)
#            if (a <= h < b) if a < b else (h >= a or h < b):
#                if usable(pl, night["program"]):
#                    return night["program"]
#        items = pl["items"]
#        i = int(time.time() // pl["secs"]) % len(items)
#        for k in range(len(items)):
#            n = items[(i + k) % len(items)]
#            if usable(pl, n):
#                return n
#        return None
#
#    def start_playlist(name):
#        try:
#            pl = load_playlist(name)
#        except Exception as e:
#            return fail(name, e)
#        st["oneshot"] = None
#        st["list"] = pl
#        st["what"] = name
#        if read(RESUME_FILE) != name:
#            write(RESUME_FILE, name)
#        print("Playlist", name)
#        return playlist_step()
#
#    def playlist_step():
#        """Make sure the playlist's current pick is playing."""
#        pl = st["list"]
#        want = playlist_pick(pl)
#        if want is None:
#            st["env"], st["name"] = None, None
#            st["msg"], st["colour"] = "Playlist is empty", (255, 160, 0)
#            return None
#        if want == st["name"]:
#            return None
#        err = start_program(want, managed=True)
#        if err:
#            pl["bad"].append(want)
#        return err
#
#    def resume_what(w):
#        if w and exists(w):
#            k = kind(w)
#            if k == "playlist":
#                start_playlist(w)
#                return
#            if k == "contract":
#                start_program(w)
#                return
#        stop_program()
#
#    async def scheduler():
#        while True:
#            await asyncio.sleep(1)
#            if st["hold"]:
#                continue
#            try:
#                o = st["oneshot"]
#                if o:
#                    done = time.ticks_diff(time.ticks_ms(), o["until"]) >= 0
#                    if done or st["name"] != o["name"]:
#                        st["oneshot"] = None
#                        if st["name"] in (o["name"], None):
#                            resume_what(o["back"])
#                    continue
#                if st["list"]:
#                    playlist_step()
#            except Exception as e:
#                print("Scheduler:", repr(e))
#
#    def stop_program(keep_resume=False):
#        st["env"] = None
#        st["name"] = None
#        if not keep_resume:
#            remove(RESUME_FILE)
#            st["list"] = None
#            st["oneshot"] = None
#            st["what"] = None
#        st["msg"], st["colour"] = (st["ip"] or "No WiFi"), (0, 220, 255)
#
#    def replace_file(tmp, name):
#        """Swap in an uploaded file. Returns True if it was playing."""
#        was = st["name"] == name
#        if was:
#            st["env"], st["name"] = None, None
#        remove(name)
#        os.rename(tmp, name)
#        if st["list"] and name in st["list"]["bad"]:
#            st["list"]["bad"].remove(name)
#        return was
#
#    def forget(name):
#        """A file is being deleted: stop it, but keep a playlist going."""
#        if st["name"] == name:
#            if st["list"] or st["oneshot"]:
#                st["env"], st["name"] = None, None
#            else:
#                stop_program()
#        if st["list"] and st["list"]["name"] == name:
#            stop_program()
#
#    def refresh(name, was):
#        """After a save without run: restart it if it was playing, reload a playing playlist."""
#        if st["list"] and st["list"]["name"] == name:
#            start_playlist(name)
#        elif was:
#            if st["list"] or st["oneshot"]:
#                start_program(name, managed=True)
#            else:
#                start_program(name)
#
#    # ---------- display loop ----------
