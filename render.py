"""Render the profile README panel (profile.html) into assets/profile-8bin.png.

Run: python3 -I render.py   (needs firefox and Pillow)
profile.html zooms itself so the 1400 px wide panel comes out 2000 px wide.
"""
import os, shutil, subprocess, tempfile
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "profile-8bin.png")
WIDTH = 2000
RADIUS = 32 * WIDTH / 1400  # .card border-radius, scaled


def main():
    tmp = tempfile.mkdtemp()
    raw = os.path.join(tmp, "shot.png")
    subprocess.run(["firefox", "--headless", "--profile", tmp, "--window-size=2100,3600",
                    "--screenshot", raw, f"file://{HERE}/profile.html"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    img = Image.open(raw).convert("RGB")
    # The page around the panel is pure black; the panel's last row is the last non-black pixel down the middle.
    x = WIDTH // 2
    bottom = max(y for y in range(img.height) if img.getpixel((x, y)) != (0, 0, 0))
    if bottom >= img.height - 1:
        raise SystemExit("panel is taller than the window; raise --window-size height")
    img = img.crop((0, 0, WIDTH, bottom + 1)).convert("RGBA")
    # Transparent rounded corners so it sits on light or dark GitHub. Drawn at 4x for a smooth edge.
    w, h = img.size
    big = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius=RADIUS * 4, fill=255)
    img.putalpha(big.resize(img.size, Image.LANCZOS))
    img.save(OUT, optimize=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("ok", os.path.relpath(OUT, HERE), img.size, f"{os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
