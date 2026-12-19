# PC-98 game in a Muse Space — Toushin Toshi II example

How to play a PC-9801 game in the browser, inside a Muse Space
(a static page), using only official / free materials.
Worked example: 『闘神都市Ⅱ』 (Toushin Toshi II) by AliceSoft,
released as 配布フリー (free distribution) via AliceSoft Archives.

Verified 2026-12-18: kanji display, music, on-screen pad, and
save persistence all work on a real phone.

## What's here

- `scripts/make_diagram.py` — generates the one-page diagram of
  how the pieces fit together (Pillow; run it to get `diagram.png`)
  (Japanese).
- `HOWTO-ja.md` — full how-to in Japanese, including a copy-paste
  prompt you can send to your own Muse to build the same thing.
- `space/index.html` — the Space page itself: auto-boot, on-screen
  pad (D-pad + buttons), and save persistence (only changed 64KB
  HDD blocks are stored in IndexedDB and overlaid on next boot).
- `scripts/extract.py` — extract LZH archives from PC-98 floppy
  disk images (`.HDM`, 1.25MB / 1024-byte sectors).
- `scripts/inject.py` — inject installed game files into a
  FreeDOS(98) HDD image (`.hdi`, FAT16) and set up AUTOEXEC.

## What's NOT here (get them from the official sources)

- The game itself — AliceSoft Archives (retropc.net/alice),
  配布フリー section. Age verification applies.
- FreeDOS(98) HDD image — official lpproj/fdkernel release.
- NP2kai emulator — AZO234/NP2kai, build the Emscripten/WASM
  target yourself. No real-machine BIOS/ROM is needed;
  NP2kai's built-in clean-room BIOS boots it.
- `font.bmp` — PC-98 kanji font generated from Shinonome font
  (public domain). Without it, kanji render as white boxes.

## Layout of the finished Space (~20MB total)

```
index.html
assets/
  emnp21kai_sdl2.js / .wasm   NP2kai WASM build
  font.bmp                    Shinonome-derived PC-98 font
  work.hdi.gz                 FreeDOS(98) + game, gzip ~16MB,
                              inflated in-browser to 251MB
```

Boot takes 20–30 seconds (HDD image inflation).
Saves persist per device/browser via IndexedDB block diffs.

## Notes

- Only use this for works whose rights holder permits free
  distribution. Commercial ROM images are a different matter.
- The same recipe works for other 配布フリー titles in the
  AliceSoft Archives; change the game name and source.
