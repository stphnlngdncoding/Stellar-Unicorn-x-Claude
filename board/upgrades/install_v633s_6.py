#            "programs": programs(),
#            "error": read(ERROR_FILE) or None,
#            "brightness": brightness(),
#            "free_kb": s[0] * s[3] // 1024,
#            "cloud": st.get("cloud"),
#            "playlist": st["list"]["name"] if st["list"] else None,
#            "oneshot": bool(st["oneshot"]),
#        }
#
#    def status_json():
#        return json.dumps(status_dict())
#
#    async def later_reset(delay=0.5):
#        await asyncio.sleep(delay)
#        machine.reset()
#
#    def run_named(name, reset_delay=0.5):
#        """Start a program now. Returns (status, message)."""
#        if st["night"]:
#            st["asleep"] = False          # asked for something at night: show it
#        k = kind(name)
#        if k == "playlist":
#            err = start_playlist(name)
#            if err:
#                return 500, err
#            return 200, "Playing playlist %s (now: %s)" % (name, st["name"])
#        if k == "legacy":
#            write(LEGACY_NEXT, name)
#            asyncio.create_task(later_reset(reset_delay))
#            return 200, "Restarting into old-style program " + name + " (press sleep to come back)"
#        err = start_program(name)
#        if err:
#            return 500, err
#        return 200, "Running " + name
#
#    async def handle(reader, writer):
#        try:
#            line = await reader.readline()
#            if not line:
#                return
#            method, target, _ = line.decode().split(" ", 2)
#            length = None
#            expect_continue = False
#            while True:
#                h = await reader.readline()
#                if h in (b"\r\n", b""):
#                    break
#                key, _, value = h.decode().partition(":")
#                key = key.strip().lower()
#                if key == "content-length":
#                    length = int(value.strip())
#                elif key == "expect" and "100" in value:
#                    expect_continue = True
#
#            path, _, query = target.partition("?")
#            params = {}
#            for part in query.split("&"):
#                k, _, v = part.partition("=")
#                params[k] = v
#            name = params.get("name", "")
#
#            if method == "GET" and path == "/":
#                await send(writer, 200, build_page(), "text/html")
#                return
#            if method == "GET" and path == "/api/status":
#                await send(writer, 200, status_json(), "application/json")
#                return
#            if method == "POST" and path == "/stop":
#                stop_program()
#                await send(writer, 200, "Stopped")
#                return
#            if method == "POST" and path == "/brightness":
#                try:
#                    su.set_brightness(max(0.0, min(1.0, float(params.get("value", "0.5")))))
#                except ValueError:
#                    await send(writer, 400, "value must be a number from 0 to 1")
#                    return
#                await send(writer, 200, "Brightness set")
#                return
#
#            known = {("GET", "/api/source"), ("POST", "/upload"), ("POST", "/run"),
#                     ("POST", "/default"), ("POST", "/delete")}
#            if (method, path) not in known:
#                await send(writer, 404, "Not found")
#                return
#            if not valid_name(name):
#                await send(writer, 400, "Use a name like my_program.py (letters, numbers, _ and - only).")
#                return
#
#            if path == "/upload":
#                if length is None:
#                    await send(writer, 411, "Missing Content-Length")
#                    return
#                if expect_continue:
#                    writer.write(b"HTTP/1.1 100 Continue\r\n\r\n")
#                    await writer.drain()
#                tmp = "_upload.tmp"
#                remaining = length
#                with open(tmp, "wb") as f:
#                    while remaining > 0:
#                        chunk = await reader.read(min(1024, remaining))
#                        if not chunk:
#                            break
#                        f.write(chunk)
#                        remaining -= len(chunk)
#                if remaining:
#                    remove(tmp)
#                    await send(writer, 400, "Upload was cut off, try again.")
#                    return
#                was = replace_file(tmp, name)
#                print("Uploaded", name, length, "bytes")
