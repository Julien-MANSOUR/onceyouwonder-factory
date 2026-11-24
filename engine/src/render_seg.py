"""Film the page frame by frame, one encoded file per segment of the timeline.
usage: render_seg.py <index.html> <outdir> <worker> <nworkers> <frames_per_segment> [segment,segment,...]
Segments are numbered from 0; a worker takes every nworkers-th segment unless a list is given. Each file is written under a
temporary name and renamed only when the encoder exits 0 and the frame count is right."""
import asyncio, sys, os, subprocess, time, json
from playwright.async_api import async_playwright
page_path, outdir, worker, nworkers, per = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
only = [int(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
os.makedirs(outdir, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": __import__("os").environ["CHROME_PATH"]} if __import__("os").environ.get("CHROME_PATH") else {}), args=["--no-sandbox", "--allow-file-access-from-files", "--disable-gpu"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__RENDER__=true")
        await pg.goto("file://" + os.path.abspath(page_path))
        await pg.wait_for_function("window.READY===true", timeout=30000)
        total = await pg.evaluate("FRAMES"); nseg = (total + per - 1) // per
        segs = only if only is not None else [i for i in range(nseg) if i % nworkers == worker]
        for i in segs:
            f0, f1 = i * per, min(total, (i + 1) * per)
            final = os.path.join(outdir, f"seg_{i:02d}.mp4"); tmp = os.path.join(outdir, f"seg_{i:02d}.tmp.mp4")
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30", "-c:v", "mjpeg", "-i", "-",
                                   "-vf", "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
                                   "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
                                   "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "30", "-video_track_timescale", "30000", tmp], stdin=subprocess.PIPE)
            t0 = time.time()
            for f in range(f0, f1):
                await pg.evaluate(f"renderFrame({f}/30)")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close(); rc = ff.wait(); n = -1
            if rc == 0:
                pr = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "json", tmp], capture_output=True, text=True)
                n = int(json.loads(pr.stdout)["streams"][0]["nb_read_frames"])
                if n == f1 - f0 and not errs: os.rename(tmp, final)
            print(f"worker {worker} segment {i} frames {f0}-{f1} ({f1-f0}) encoder rc {rc} frames in file {n} {time.time()-t0:.0f}s page errors {len(errs)} {errs[:2]}", flush=True)
        await b.close()
asyncio.run(main())
