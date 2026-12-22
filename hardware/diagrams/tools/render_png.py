#!/usr/bin/env python3
"""
Renders hardware/diagrams/*.svg to 3508 x 2480 px PNG (A4 landscape @ 300 DPI)
using a locally installed Chrome / Edge in headless mode, then stamps 300 DPI
(pHYs chunk) into each PNG.

    python hardware/diagrams/tools/render_png.py [--check]

--check  also runs a layout check (text/text overlap, wires through labels,
         labels crossing box borders, content outside the canvas) and prints
         any findings.
"""
import glob
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIAG = HERE.parent
W, H, SCALE, DPI = 1754, 1240, 2, 300

CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser", "microsoft-edge",
]


def find_browser():
    for c in CANDIDATES:
        if os.path.isfile(c) or shutil.which(c):
            return c
    sys.exit("No Chrome/Edge found - install one or edit CANDIDATES.")


def set_dpi(png_path, dpi):
    data = Path(png_path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    out, i = [data[:8]], 8
    ppm = round(dpi / 0.0254)
    phys = struct.pack(">IIB", ppm, ppm, 1)
    phys_chunk = struct.pack(">I", 9) + b"pHYs" + phys + struct.pack(">I", zlib.crc32(b"pHYs" + phys) & 0xFFFFFFFF)
    while i < len(data):
        ln = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        chunk = data[i:i + 12 + ln]
        i += 12 + ln
        if typ == b"pHYs":
            continue
        out.append(chunk)
        if typ == b"IHDR":
            out.append(phys_chunk)
    Path(png_path).write_bytes(b"".join(out))


def png_size(png_path):
    with open(png_path, "rb") as f:
        f.read(16)
        return struct.unpack(">II", f.read(8))


CHECK_JS = r"""
<script>
(function(){
  const out=[]; const svg=document.querySelector('svg');
  const R=e=>e.getBoundingClientRect();
  const texts=[...svg.querySelectorAll('text')].filter(t=>!t.closest('marker'));
  const tb=texts.map(t=>({t, r:R(t), s:t.textContent.slice(0,40)}));
  const inter=(a,b)=>Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
  // shrink text boxes slightly: glyph boxes include line-gap padding
  const sh=(r,p)=>({left:r.left+p,right:r.right-p,top:r.top+p+1,bottom:r.bottom-p-1});
  for(const a of tb){ if(a.r.left<14||a.r.top<14||a.r.right>%W%-14||a.r.bottom>%H%-14) out.push('OUT-OF-FRAME: '+a.s); }
  for(let i=0;i<tb.length;i++) for(let j=i+1;j<tb.length;j++){
    const v=inter(sh(tb[i].r,1),sh(tb[j].r,1)); if(v>2) out.push('TEXT/TEXT '+v.toFixed(0)+'px2: "'+tb[i].s+'" x "'+tb[j].s+'"');
  }
  const wires=[...svg.querySelectorAll('path.wire, path.leader')];
  for(const w of wires){ const L=w.getTotalLength(); const hit=new Set();
    for(let s=0;s<=L;s+=2){ const p=w.getPointAtLength(s);
      for(const a of tb){ const r=sh(a.r,2); if(p.x>r.left&&p.x<r.right&&p.y>r.top&&p.y<r.bottom) hit.add(a.s); } }
    hit.forEach(s=>out.push('WIRE/TEXT: '+(w.querySelector('title')||{}).textContent+' through "'+s+'"'));
  }
  const boxes=[...svg.querySelectorAll('rect.box')].map(b=>R(b));
  for(const a of tb){ const r=sh(a.r,1);
    for(const b of boxes){ const v=inter(r,b); if(v>0 && !(r.left>=b.left+2&&r.right<=b.right-2&&r.top>=b.top&&r.bottom<=b.bottom)
        && !(b.left>=r.left && b.right<=r.right && b.top>=r.top && b.bottom<=r.bottom)) {
        const contained = r.left<b.left||r.right>b.right; if(contained||r.top<b.top||r.bottom>b.bottom) out.push('TEXT/BOX-EDGE: "'+a.s+'"'); } } }
  const pre=document.createElement('pre'); pre.id='result'; pre.textContent=out.length?out.join('\n'):'OK'; document.body.appendChild(pre);
})();
</script>"""


def main():
    browser = find_browser()
    check = "--check" in sys.argv
    tmp = Path(tempfile.mkdtemp(prefix="diag_"))
    svgs = sorted(glob.glob(str(DIAG / "*.svg")))
    problems = 0
    for svg in svgs:
        svg = Path(svg)
        png = svg.with_suffix(".png")
        page = tmp / (svg.stem + ".html")
        page.write_text(
            f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#fff}}'
            f'img{{display:block;width:{W}px;height:{H}px}}</style></head><body>'
            f'<img src="{svg.as_uri()}"></body></html>', encoding="utf-8")
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={W},{H}", f"--force-device-scale-factor={SCALE}",
                        "--default-background-color=FFFFFFFF", f"--screenshot={png}", page.as_uri()],
                       check=True, capture_output=True)
        set_dpi(png, DPI)
        print(f"{png.name}: {png_size(png)} px @ {DPI} DPI")
        if check:
            body = svg.read_text(encoding="utf-8").split("?>", 1)[-1]
            cpage = tmp / (svg.stem + "_check.html")
            cpage.write_text('<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0}svg{display:block}'
                             '</style></head><body>' + body + CHECK_JS.replace("%W%", str(W)).replace("%H%", str(H))
                             + "</body></html>", encoding="utf-8")
            r = subprocess.run([browser, "--headless=new", "--disable-gpu", f"--window-size={W},{H}",
                                "--virtual-time-budget=3000", "--dump-dom", cpage.as_uri()],
                               capture_output=True, text=True, encoding="utf-8")
            res = r.stdout.split('<pre id="result">')[-1].split("</pre>")[0]
            res = res.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
            if res.strip() != "OK":
                problems += 1
            print("  check:", res.strip().replace("\n", "\n         "))
    shutil.rmtree(tmp, ignore_errors=True)
    if check and problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
