#!/usr/bin/env python3
"""Draw what words cannot show: a picture for a page, or a short film, in the product's own look.

  import sys; sys.path.insert(0, '<this folder>')
  from draw import font, picture, Film, SAFE

  im, d = picture(1000, 700, '#fff')        # a Pillow image and its pen; draw, then im.save('pics/route.png')
  d.text((60, 40), 'Day 1', fill='#111', font=font(64))

  film = Film('images/A.mp4')               # 1080 x 1920, 30 a second
  for step in range(240):
      im, d = film.page('#101014')
      ...                                    # draw this moment
      film.add(im, 1 / 30)                   # how long it stays
  film.add(im, 2)                            # hold the last one
  film.save()                                # the mp4, its first picture, and eight moments on one sheet to look at

SAFE is the part of a 1080 x 1920 film no button or caption of the app covers: words, numbers, and above all what the
film builds up to stay inside it. The sheet of eight moments shows the rest in grey, as the app would cover it.
Needs Pillow; films also need ffmpeg or imageio-ffmpeg:
  uv run --with pillow --with imageio-ffmpeg python your_drawing.py
"""
import os, shutil, subprocess

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SAFE = (60, 150, 950, 1540)  # left, top, right, bottom


def font(size, weight=800):
    f = ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'inter.woff2'), size)
    f.set_variation_by_axes([min(max(size / 2, 14), 32), weight])
    return f


def picture(width, height, color='#ffffff'):
    im = Image.new('RGBA' if color is None else 'RGB', (width, height), color or (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def ffmpeg():
    found = shutil.which('ffmpeg')
    if found and subprocess.run([found, '-version'], capture_output=True).returncode == 0:
        return found
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


class Film:
    def __init__(self, path, size=(1080, 1920), fps=30):
        self.path, self.size, self.fps, self.frames, self.run = path, size, fps, 0, None
        self.kept = []

    def page(self, color='#ffffff'):
        return picture(*self.size, color)

    def add(self, im, seconds):
        if self.run is None:
            os.makedirs(os.path.dirname(self.path) or '.', exist_ok=True)
            self.run = subprocess.Popen([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % self.size, '-r', str(self.fps), '-i', '-',
                                         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-movflags', '+faststart', self.path], stdin=subprocess.PIPE)
        n = max(1, round(seconds * self.fps))
        self.kept.append((self.frames, im.convert('RGB').resize((self.size[0] // 3, self.size[1] // 3))))
        data = im.convert('RGB').tobytes()
        for _ in range(n):
            self.run.stdin.write(data)
        self.frames += n
        if len(self.kept) == 1:
            im.convert('RGB').save(os.path.splitext(self.path)[0] + '-first.jpg', quality=88)

    def save(self):
        self.run.stdin.close()
        if self.run.wait():
            raise RuntimeError('ffmpeg could not write ' + self.path)
        marks = [self.frames * k / 7 for k in range(7)] + [self.frames]
        shots = [max((f for f in self.kept if f[0] <= m), key=lambda f: f[0]) for m in marks]
        w, h = shots[0][1].size
        sheet = Image.new('RGB', (4 * (w + 10) + 10, 2 * (h + 44) + 10), 'white')
        pen = ImageDraw.Draw(sheet)
        for i, (at, im) in enumerate(shots):
            x, y = 10 + (i % 4) * (w + 10), 10 + (i // 4) * (h + 44)
            pen.text((x, y), '%.1f s' % (at / self.fps), fill='black', font=font(24, 600))
            if self.size == (1080, 1920):  # what the buttons and the caption lie over
                cover = Image.new('L', im.size, 150)
                cover.paste(0, tuple(v // 3 for v in SAFE))
                im = Image.composite(Image.new('RGB', im.size, '#8a8a8a'), im, cover)
            sheet.paste(im, (x, y + 34))
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(self.path))), 'raw', 'sheets')
        os.makedirs(folder, exist_ok=True)
        look = os.path.join(folder, 'film-' + os.path.splitext(os.path.basename(self.path))[0] + '.jpg')
        sheet.save(look, quality=85)
        import json
        log = os.path.join(folder, '..', 'films.json')
        kept = json.load(open(log)) if os.path.exists(log) else {}
        kept[os.path.basename(self.path)] = round(self.frames / self.fps, 1)
        json.dump(kept, open(log, 'w'))
        print('%s, %.1f seconds. Look at %s' % (self.path, self.frames / self.fps, look))


if __name__ == '__main__':
    print(__doc__)
