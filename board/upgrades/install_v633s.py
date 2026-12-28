# Installs launcher v6.3.3 on the Stellar Unicorn, moving it from the older
# 6.1 launcher to the same one the Galactic runs. New: the board keeps its own
# night schedule (dark from 8 pm to 7 am, Pacific time, even with no internet;
# the sleep button wakes it for a while), and if Wi-Fi isn't there when it
# starts up it keeps trying instead of giving up.
#
# The new launcher is too big to send in one go, so it comes in 11 pieces,
# install_v633s_1.py to install_v633s_11.py (each line starts with "#" so
# the pieces are harmless on their own). Upload those first without running
# them, then run this. It joins them, checks the result byte for byte
# (length and SHA-256), keeps the old launcher as main_v61x.py, and restarts.
# If anything doesn't match it changes nothing and shows a red cross.
import os, gc, machine

PIECES = 11
LENGTH = 47585
SHA256 = "84fb6da898bd4a228f035d4fa64d46590888327d0869cc3d9b06774b9b171aa8"

def _exists(p):
    try:
        os.stat(p)
        return True
    except OSError:
        return False

def _build():
    with open("main.py") as f:
        head = f.read(4000)
    if 'VERSION = "6.1' not in head:
        return "main.py is not a 6.1 launcher"
    del head
    import hashlib, binascii
    h = hashlib.sha256()
    total = 0
    with open("_main_new.tmp", "wb") as out:
        for k in range(1, PIECES + 1):
            name = "install_v633s_%d.py" % k
            if not _exists(name):
                return "piece %d of %d is missing" % (k, PIECES)
            with open(name) as f:
                for line in f:
                    if not line.startswith("#"):
                        return "piece %d is damaged" % k
                    b = line[1:].encode()
                    h.update(b)
                    out.write(b)
                    total += len(b)
            gc.collect()
    if total != LENGTH:
        return "wrong size: %d, not %d" % (total, LENGTH)
    if binascii.hexlify(h.digest()).decode() != SHA256:
        return "the pieces don't match (checksum)"
    return None

def setup(su, g):
    global ok, why, GREEN, RED, BLACK
    GREEN = g.create_pen(0, 200, 80)
    RED = g.create_pen(230, 30, 30)
    BLACK = g.create_pen(0, 0, 0)
    gc.collect()
    why = _build()
    ok = why is None
    if ok:
        with open("main.py") as f:
            head = f.read(4000)
        v = head.split('VERSION = "', 1)[1].split('"', 1)[0]      # e.g. 6.1.3
        del head
        backup = "main_v" + v.replace(".", "") + ".py"
        if _exists(backup):
            os.remove(backup)
        os.rename("main.py", backup)
        os.rename("_main_new.tmp", "main.py")
        print("Installed launcher v6.3.3 (old one kept as %s); restarting soon" % backup)
    else:
        if _exists("_main_new.tmp"):
            os.remove("_main_new.tmp")
        print("Launcher not installed:", why)

def frame(su, g, t):
    g.set_pen(BLACK)
    g.clear()
    if ok:
        g.set_pen(GREEN)
        for x, y in ((3, 8), (4, 9), (5, 10), (6, 11), (7, 10), (8, 9), (9, 8), (10, 7), (11, 6), (12, 5)):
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
