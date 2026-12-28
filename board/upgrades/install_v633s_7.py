#                if params.get("run") == "1":
#                    status, msg = run_named(name)
#                    await send(writer, status, msg)
#                else:
#                    refresh(name, was)
#                    await send(writer, 200, "Saved " + name)
#                return
#
#            if not exists(name):
#                await send(writer, 404, name + " isn't on the board.")
#                return
#
#            if path == "/api/source":
#                with open(name) as f:
#                    await send(writer, 200, f.read())
#            elif path == "/run":
#                status, msg = run_named(name)
#                await send(writer, status, msg)
#            elif path == "/default":
#                write(DEFAULT_FILE, name)
#                await send(writer, 200, name + " will run at power-on")
#            elif path == "/delete":
#                forget(name)
#                remove(name)
#                if read(DEFAULT_FILE) == name:
#                    remove(DEFAULT_FILE)
#                await send(writer, 200, "Deleted " + name)
#        except Exception as e:
#            sys.print_exception(e)
#            try:
#                await send(writer, 500, "Error: " + str(e))
#            except Exception:
#                pass
#        finally:
#            writer.close()
#            await writer.wait_closed()
#
#    # ---------- cloud check-in ----------
#
#    def save_program(name, code):
#        tmp = "_upload.tmp"
#        with open(tmp, "w") as f:
#            f.write(code)
#        return replace_file(tmp, name)
#
#    def execute(cmd):
#        """Run one command from the cloud. Returns a result dict."""
#        ctype = cmd.get("type")
#        name = cmd.get("name", "")
#        res = {"id": cmd.get("id"), "ok": True, "message": "Done"}
#        try:
#            if ctype in ("upload", "run", "default", "delete", "source") and not valid_name(name):
#                raise ValueError("Use a name like my_program.py")
#            if ctype in ("run", "default", "delete", "source") and not exists(name):
#                raise ValueError(name + " isn't on the board. Programs: " + ", ".join(programs()))
#            if ctype == "upload":
#                was = save_program(name, cmd.get("code", ""))
#                print("Cloud uploaded", name)
#                res["message"] = "Saved " + name
#                if cmd.get("default"):
#                    write(DEFAULT_FILE, name)
#                    res["message"] += " (plays at power-on)"
#                if not cmd.get("run"):
#                    refresh(name, was)
#                else:
#                    status, msg = run_named(name, 4)
#                    res["ok"] = status == 200
#                    res["message"] = msg
#            elif ctype == "run":
#                status, msg = run_named(name, 4)
#                res["ok"] = status == 200
#                res["message"] = msg
#            elif ctype == "stop":
#                stop_program()
#                res["message"] = "Stopped"
#            elif ctype == "default":
#                write(DEFAULT_FILE, name)
#                res["message"] = name + " will play at power-on"
#            elif ctype == "delete":
#                forget(name)
#                remove(name)
#                if read(DEFAULT_FILE) == name:
#                    remove(DEFAULT_FILE)
#                res["message"] = "Deleted " + name
#            elif ctype == "source":
#                if st["name"] and os.stat(name)[6] > BIG_BODY:
#                    # a big file: set the program aside to make room for reading
#                    # and sending it; it picks up again once it's been sent
#                    st["sent_park"] = st["name"]
#                    stop_program(keep_resume=True)
#                    gc.collect()
#                with open(name) as f:
#                    res["message"] = f.read()
#            elif ctype == "brightness":
#                su.set_brightness(max(0.0, min(1.0, float(cmd.get("value", 0.5)))))
#                res["message"] = "Brightness set"
#            else:
#                raise ValueError("unknown command " + str(ctype))
#        except Exception as e:
#            res["ok"] = False
#            res["message"] = "Error: " + str(e)
#        return res
#
#    def parse_url(url):
#        scheme, _, rest = url.partition("://")
#        hostport = rest.split("/")[0]
#        host, _, port = hostport.partition(":")
#        secure = scheme == "https"
