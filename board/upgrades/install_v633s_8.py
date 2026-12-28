#        return host, int(port) if port else (443 if secure else 80), secure
#
#    async def read_body(reader, length, chunked):
#        if chunked:
#            data = b""
#            while True:
#                size = int((await reader.readline()).strip().split(b";")[0], 16)
#                if size == 0:
#                    break
#                data += await reader.readexactly(size)
#                await reader.readline()
#            return data
#        if length is not None:
#            return await reader.readexactly(length)
#        data = b""
#        while True:
#            chunk = await reader.read(1024)
#            if not chunk:
#                return data
#            data += chunk
#
#    async def cloud_post(cfg, payload):
#        host, port, secure = parse_url(cfg["url"])
#        ctx = None
#        if secure:
#            import ssl
#            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
#            try:
#                ctx.check_hostname = False
#            except AttributeError:
#                pass
#            ctx.verify_mode = ssl.CERT_NONE
#        reader, writer = await asyncio.open_connection(host, port, ssl=ctx)
#        try:
#            body = json.dumps(payload)
#            for r in payload.get("results") or ():
#                # a big result (a program's source) is now in the body; let go of
#                # the original so there's room to encode it. If this send fails,
#                # the caller gets a note to ask again instead of a second copy.
#                m = r.get("message")
#                if m and len(m) > BIG_BODY:
#                    r["message"] = "That file was too big to send twice; please read it again."
#                    r["ok"] = False
#            m = None
#            gc.collect()
#            body = body.encode()
#            gc.collect()
#            head = ("POST %s HTTP/1.1\r\nHost: %s\r\nAuthorization: Bearer %s\r\n"
#                    "Content-Type: application/json\r\nContent-Length: %d\r\n"
#                    "Connection: close\r\n\r\n") % (SYNC_PATH, host, cfg["token"], len(body))
#            writer.write(head.encode())
#            writer.write(body)
#            await writer.drain()
#            body = None
#            back = st.pop("sent_park", None)              # a big file's gone: carry on now
#            if back and st["name"] is None and (st["what"] or st["list"]) and exists(back):
#                gc.collect()
#                start_program(back, managed=True)
#            done_loading()
#            code = int((await reader.readline()).split()[1])
#            length, chunked = None, False
#            while True:
#                h = await reader.readline()
#                if h in (b"\r\n", b""):
#                    break
#                k, _, v = h.decode().partition(":")
#                k, v = k.strip().lower(), v.strip()
#                if k == "content-length":
#                    length = int(v)
#                elif k == "transfer-encoding" and "chunked" in v.lower():
#                    chunked = True
#            if length is not None and length > BIG_BODY and st["name"]:
#                # a big message (an uploaded program): free the running program's
#                # memory so there's room to receive it, and pick it up again after
#                st["parked"] = st["name"]
#                stop_program(keep_resume=True)
#                gc.collect()
#            data = await read_body(reader, length, chunked)
#        finally:
#            writer.close()
#            await writer.wait_closed()
#        if code != 200:
#            raise OSError("cloud replied %d: %s" % (code, data[:80]))
#        return json.loads(data)
#
#    def cloud_post_blocking(cfg, payload):
#        # fallback for firmware whose asyncio can't open TLS connections:
#        # briefly pauses the animation while it talks to the cloud
#        try:
#            import requests
#        except ImportError:
#            import urequests as requests
#        r = requests.post(cfg["url"].rstrip("/") + SYNC_PATH,
#                          data=json.dumps(payload),
#                          headers={"Authorization": "Bearer " + cfg["token"],
#                                   "Content-Type": "application/json"})
#        try:
#            if r.status_code != 200:
#                raise OSError("cloud replied %d" % r.status_code)
#            return r.json()
#        finally:
#            r.close()
#
#    async def cloud_loop():
