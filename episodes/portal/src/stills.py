"""Still frames of the film page at given times, a contact sheet, an error sweep over a time range, and the cue/event lists.
usage: stills.py <index.html> <outdir> <sheet.jpg> <guides 0|1> <sweep_from> <sweep_to> [t1 t2 ...]"""
import asyncio, sys, os, json, time
from playwright.async_api import async_playwright
from PIL import Image
page_path, outdir, sheet, guides, sw0, sw1 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), float(sys.argv[6]); times = [float(x) for x in sys.argv[7:]]
os.makedirs(outdir, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": __import__("os").environ["CHROME_PATH"]} if __import__("os").environ.get("CHROME_PATH") else {}), args=["--no-sandbox", "--allow-file-access-from-files", "--disable-gpu"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}); logs = []
        pg.on("console", lambda m: logs.append(m.text)); pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)))
        await pg.add_init_script("window.__RENDER__=true; window.GUIDES=%s" % ('true' if guides == '1' else 'false'))
        await pg.goto("file://" + os.path.abspath(page_path))
        try:
            await pg.wait_for_function("window.READY===true", timeout=20000)
        except Exception as e:
            print("not ready", str(e)[:200]); [print("LOG", l[:500]) for l in logs[:12]]; await b.close(); return
        info = await pg.evaluate("({dur: DUR, frames: FRAMES, cues: CUES, events: EVENTS, shots: SHOTS, checks: CHECKS})")
        json.dump(info, open(os.path.join(outdir, "info.json"), "w"), indent=1)
        if sw1 > sw0:
            t0 = time.time()
            res = await pg.evaluate("((a, b) => { const errs = []; let n = 0; for (let f = Math.round(a * 30); f < Math.round(b * 30); f++) { try { renderFrame(f / 30); n++; } catch (e) { errs.push((f / 30).toFixed(2) + ': ' + e.message); if (errs.length > 5) break; } } return { n, errs }; })(%f, %f)" % (sw0, sw1))
            print("sweep", res, "%.0f ms per frame" % ((time.time() - t0) * 1000 / max(1, res["n"])))
        paths = []
        for t in times:
            await pg.evaluate(f"renderFrame({t})")
            path = os.path.join(outdir, f"f_{t:07.2f}.jpg"); await pg.screenshot(path=path, type="jpeg", quality=90); paths.append(path)
        for l in sorted(set(logs))[:8]: print("LOG", l[:400])
        await b.close()
        if paths:
            n = len(paths); cols = min(4, n); rows = (n + cols - 1) // cols; tw, th = 405, 720
            im = Image.new("RGB", (cols * tw, rows * th), "black")
            for i, pth in enumerate(paths):
                im.paste(Image.open(pth).resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
            im.save(sheet, quality=88)
asyncio.run(main())
