# Rannah reels studio

Free generator for vertical 9:16 Rannah (رنّة) reels: Python + Pillow (with libraqm for Arabic) + numpy + ffmpeg. No paid APIs.

- `lib.py`: drawing helpers (Arabic text, phone, notification, cup, QR stand, people), brand palette, synthesized music and sound effects.
- `reel1.py` … `reel5.py`: batch 1 (each one is a reel). Run from this folder: `python3 reel1.py` writes `out/reel1.mp4`. Pass times (e.g. `python3 reel1.py 2 8`) to save preview frames to /tmp.
- Fonts: Tajawal (SIL Open Font License), Arabic + Latin subsets merged.
