# Rannah reels studio

Free generator for vertical 9:16 Rannah (رنّة) reels: Python + Pillow (with libraqm for Arabic) + numpy + ffmpeg. No paid APIs.

- `lib.py`: drawing helpers (Arabic text, phone, notification, cup, QR stand, people), brand palette, synthesized music and sound effects.
- `reel1.py` … `reel5.py`: batch 1 (each one is a reel). Run from this folder: `python3 reel1.py` writes `out/reel1.mp4`. Pass times (e.g. `python3 reel1.py 2 8`) to save preview frames to /tmp.
- Fonts: Tajawal (SIL Open Font License), Arabic + Latin subsets merged.

## Motion style samples (`styles/`)
Short 7-8 s tests of five looks, sharing `styles/common.py` (text sprites, stickers, glow, glitch, grain). Run e.g. `python3 styles/style2_neon.py` → `out/style2_neon.mp4`.
1. `style1_kinetic.py` kinetic typography on the beat
2. `style2_neon.py` neon glow text + waveform + glitch cuts
3. `style3_ascii.py` ASCII / code rain, الكاسة built from characters
4. `style4_mockup.py` tablet + phone mockups with a magnifying lens
5. `style5_collage.py` paper cut-out collage, 12 fps stop-motion
