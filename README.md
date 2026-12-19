# spectrogram

Turns an MP3 into a grayscale PNG. Time runs left to right in seconds. Bass is at the bottom, higher frequencies are at the top.

![Example](example.png)

## Windows

Extract the release zip. Drop a song onto spectrogram.exe or run this in Command Prompt.

    spectrogram.exe "C:\Music\my song.mp3"

Double-clicking the exe also works. Paste the path when it asks for a file.

The image goes next to the song. If song.png already exists, you get song.1.png instead. You can pass several files at once.

## Source

Tested with Python 3.12 on Windows x64.

    python -m pip install -r requirements.txt
    python spectrogram.py "song.mp3"

Run build.bat in this folder to make dist\spectrogram.exe.

Images are 1080 pixels tall and about 40 pixels per second, between 1920 and 16000 pixels wide. The analysis uses a 2048-sample Hann window and keeps the stronger channel at each frequency.
