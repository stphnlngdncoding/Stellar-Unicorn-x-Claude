#        try:
#            cfg = json.loads(read(CLOUD_FILE) or "{}")
#        except ValueError:
#            cfg = {}
#        if not cfg.get("url") or not cfg.get("token"):
#            st["cloud"] = "not set up"
#            return
#        results = []
#        failures = 0
#        mem_failures = 0
#        mem_since = 0         # when the current run of out-of-memory failures started
#        parked = None         # program stopped to free memory, restarted once connected
#        use_blocking = False
#        while True:
#            gc.collect()
#            try:
#                payload = {"status": status_dict(), "results": results}
#                if use_blocking:
#                    reply = cloud_post_blocking(cfg, payload)
#                else:
#                    # results ride along on the next long poll: one connection, not two
#                    payload["wait"] = HOLD_SECONDS
#                    try:
#                        reply = await asyncio.wait_for(cloud_post(cfg, payload), HOLD_SECONDS + 20)
#                    except (TypeError, NotImplementedError, AttributeError) as e:
#                        print("Async TLS not available, using blocking requests:", repr(e))
#                        use_blocking = True
#                        payload.pop("wait", None)
#                        reply = cloud_post_blocking(cfg, payload)
#                results = []
#                failures = 0
#                mem_failures = 0
#                st["hold"] = False
#                st["last_ok"] = time.time()
#                if parked and st["name"] is None and exists(parked):
#                    start_program(parked, managed=True)
#                parked = None
#                back = st.pop("sent_park", None)          # a big file's been sent: carry on
#                if back and st["name"] is None and (st["what"] or st["list"]) and exists(back):
#                    start_program(back, managed=True)
#                st["cloud"] = "ok (blocking)" if use_blocking else "ok"
#                done_loading()
#                started = st["start"]
#                for cmd in reply.get("commands", []):
#                    results.append(execute(cmd))
#                    await asyncio.sleep(0)
#                back = st.pop("parked", None)
#                if back and st["name"] is None and (st["what"] or st["list"]) and exists(back):
#                    start_program(back, managed=True)
#                if st["env"] is not None and st["start"] != started and not use_blocking:
#                    st["loading"] = time.ticks_add(time.ticks_ms(), 6000)
#                if results:
#                    delay = 0
#                elif reply.get("long_poll") and not use_blocking:
#                    delay = 0
#                else:
#                    delay = reply.get("poll", 3)
#            except Exception as e:
#                st["cloud"] = "error: " + repr(e)
#                print("Cloud check-in failed:", repr(e))
#                back = st.pop("parked", None) or st.pop("sent_park", None)
#                if back and st["name"] is None and exists(back):
#                    start_program(back, managed=True)
#                if isinstance(e, MemoryError) or (isinstance(e, OSError) and e.args and e.args[0] == 12):
#                    # out of memory for the secure connection: pause the animation,
#                    # and if that isn't enough, stop the program until we're connected
#                    if mem_failures == 0:
#                        mem_since = time.ticks_ms()
#                    mem_failures += 1
#                    st["hold"] = True
#                    if mem_failures >= 3 and st["name"]:
#                        parked = st["name"]
#                        stop_program(keep_resume=True)
#                        print("Stopped", parked, "to free memory; will restart it")
#                    if time.ticks_diff(time.ticks_ms(), mem_since) > MEM_RESET_S * 1000:
#                        # failed connections leak memory that only a restart frees;
#                        # restart cleanly and resume whatever was playing
#                        print("Still out of memory; restarting")
#                        write(SELF_RESET, "1")
#                        await asyncio.sleep(0.1)
#                        machine.reset()
#                    delay = 0.3
#                else:
#                    failures += 1
#                    st["hold"] = False
#                    delay = min(60, 3 * failures)
