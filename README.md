# Rayline Content Filter

Local-first nudity/NSFW detection and video sanitization.

## What it does (v0.1)
- Samples frames from a video locally
- Scores each sampled frame for NSFW probability
- Converts hits into time ranges
- Outputs a new MP4 with flagged segments removed (keeps playback + audio sync)

> We remove time segments rather than “dropping frames” to avoid audio desync.

## Requirements
- Fedora (or Linux) with `ffmpeg` + `ffprobe`
- Python **3.12** (keeps ML dependencies compatible)

Install FFmpeg on Fedora:
```bash
sudo dnf install -y ffmpeg ffprobe
