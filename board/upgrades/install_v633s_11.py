#            elif k == "contract":
#                start_program(default)
#            elif not skip_legacy:
#                write(LEGACY_NEXT, default)
#                machine.reset()
#        while True:
#            await asyncio.sleep(3600)
#
#    def build_page():
#        default = read(DEFAULT_FILE)
#        running = st["name"]
#        rows = ""
#        for n in programs():
#            tags = ""
#            if n == running:
#                tags += " <i>playing</i>"
#            if n == default:
#                tags += " &#9733;"
#            rows += ("<li><b>" + n + "</b>" + tags + "<span>"
#                     "<button onclick=\"act('run','" + n + "')\">Run</button>"
#                     "<button onclick=\"act('default','" + n + "')\">Default</button>"
#                     "<button class=del onclick=\"if(confirm('Delete " + n + "?'))act('delete','" + n + "')\">Delete</button>"
#                     "</span></li>")
#        if not rows:
#            rows = "<li>No programs yet. Upload one below.</li>"
#        err = read(ERROR_FILE)
#        err_html = ("<div class=err>" + err.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") + "</div>") if err else ""
#        s = os.statvfs("/")
#        return (PAGE.replace("{{ROWS}}", rows)
#                    .replace("{{TITLE}}", "Galactic Unicorn" if BOARD == "galactic" else "Stellar Unicorn")
#                    .replace("{{ERROR}}", err_html)
#                    .replace("{{FREE}}", str(s[0] * s[3] // 1024)))
#
#    if exists(LEGACY_NEXT):
#        name = read(LEGACY_NEXT)
#        remove(LEGACY_NEXT)
#        if exists(name):
#            run_legacy(name)
#            return
#    try:
#        asyncio.run(main_async())
#    finally:
#        if _wd:
#            _wd.strict(False)
#
#
#PAGE = """<!doctype html><html><head><meta charset=utf-8>
#<meta name=viewport content="width=device-width,initial-scale=1"><title>Unicorn</title>
#<style>
#body{font-family:system-ui,sans-serif;background:#111;color:#eee;max-width:560px;margin:auto;padding:16px}
#h1{font-size:1.4em}ul{list-style:none;padding:0}
#li{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;padding:10px;background:#1d1d1d;border-radius:8px;margin:6px 0}
#i{color:#6cf;font-style:normal;font-size:.85em}
#button{background:#2d6cdf;color:#fff;border:0;border-radius:6px;padding:7px 11px;margin-left:4px;font-size:.95em}
#button.del{background:#a33}button.alt{background:#444}
#.err{background:#3a1212;padding:10px;border-radius:8px;white-space:pre-wrap;font-family:monospace;font-size:.85em}
#small{color:#999}
#</style></head><body>
#<h1>{{TITLE}}</h1>
#{{ERROR}}
#<h3>Programs</h3><ul>{{ROWS}}</ul>
#<button class=alt onclick="act('stop','')">Stop</button>
#<h3>Upload</h3>
#<input type=file id=f accept=".py" multiple> <button onclick="up()">Upload</button>
#<p id=msg></p>
#<p><small>{{FREE}} KB free &middot; &#9733; = runs at power-on &middot; sleep button turns the display off and on</small></p>
#<script>
#async function up(){
#  const fs=document.getElementById('f').files, m=document.getElementById('msg');
#  for(const x of fs){
#    m.textContent='Uploading '+x.name+'...';
#    const r=await fetch('/upload?name='+encodeURIComponent(x.name),{method:'POST',body:x});
#    if(!r.ok){m.textContent=x.name+': '+await r.text();return}
#  }
#  location.reload();
#}
#async function act(a,n){
#  const r=await fetch('/'+a+'?name='+encodeURIComponent(n),{method:'POST'});
#  if(!r.ok){alert(await r.text())}
#  location.reload();
#}
#</script></body></html>"""
#
#launcher()
