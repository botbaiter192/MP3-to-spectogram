import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont


def spectrogram(path):
    if not path.is_file():
        raise ValueError(f"File not found: {path}")
    if path.suffix.lower() != ".mp3":
        raise ValueError("Choose an MP3 file.")

    with sf.SoundFile(path) as song:
        if song.format != "MP3" or not song.frames:
            raise ValueError("Couldn't read that MP3.")

        seconds = song.frames / song.samplerate
        width = min(16000, max(1920, round(seconds * 40)))
        n = 2048
        window = np.hanning(n).astype('float32')
        hop = min(n // 4, max(1, song.frames // width))
        cols = min(width, song.frames)
        spectrum = np.zeros((cols, n // 2 + 1), 'float32')

        # Keep half a window on either side of the current time.
        buf = np.zeros((n // 2, song.channels), 'float32')
        pos = 0
        while pos < song.frames:
            count = min(256, (song.frames - pos + hop - 1) // hop)
            data = song.read(count * hop + n - len(buf), dtype='float32',
                             always_2d=True, fill_value=0)
            buf = np.concatenate((buf, data))
            chunks = np.lib.stride_tricks.sliding_window_view(buf, n, axis=0)
            fft = np.fft.rfft(chunks[:-1:hop] * window)
            peaks = np.abs(fft).max(axis=1)
            x = (pos + np.arange(count) * hop) * cols // song.frames
            np.maximum.at(spectrum, x, peaks)
            pos += count * hop
            buf = buf[count * hop:]

    spectrum /= window.sum() / 2
    np.maximum(spectrum, 1e-5, out=spectrum)
    np.log10(spectrum, out=spectrum)
    spectrum += 4
    spectrum /= 3.5
    spectrum.clip(0, 1, out=spectrum)
    gray = (spectrum ** 2 * 255).astype('uint8')
    img = Image.new("RGB", (width, 1080))
    img.paste(Image.fromarray(gray.T[::-1]).resize((width, 1000)))

    draw = ImageDraw.Draw(img, 'RGBA')
    font = ImageFont.load_default(size=20)
    step = 1 if seconds < 30 else 5
    while step * width / seconds < 85:
        step *= 2
    for t in range(0, int(seconds) + 1, step):
        x = round(t * width / seconds)
        if x + draw.textlength(str(t), font) + 5 > width:
            break
        color = (255, 0, 0, 190 if t % (step * 2) == 0 else 45)
        draw.line((x, 0, x, 1079), color, width=2)
        draw.text((x + 4, 1010), str(t), font=font, fill='white')
    return img


def convert(filename):
    path = Path(filename.strip().strip('"'))
    img = spectrogram(path)
    out = path.with_suffix('.png')
    i = 1
    while True:
        try:
            with out.open('xb') as f:
                img.save(f, 'PNG')
            print('Saved', out)
            return
        except FileExistsError:
            out = path.with_suffix('.' + str(i) + '.png')
            i += 1


if __name__ == '__main__':
    files = sys.argv[1:]
    if files in (['-h'], ['--help']):
        print('spectrogram.exe "song.mp3"')
        sys.exit()
    interactive = not files
    if interactive:
        try:
            files = [input('MP3 file: ')]
        except EOFError:
            sys.exit(1)
    failed = False
    for filename in files:
        try:
            convert(filename)
        except sf.SoundFileError:
            print('Could not decode:', filename, file=sys.stderr)
            failed = True
        except (OSError, ValueError) as err:
            print('Error:', err, file=sys.stderr)
            failed = True
    if interactive and sys.stdin.isatty():
        input('Press Enter to close.')
    sys.exit(int(failed))

