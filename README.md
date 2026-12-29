# Hemogen

A lightweight **Sega Genesis / Mega Drive emulator** written in [Blood](https://blood-lang.org), with an interactive SDL2 frontend for real-time gameplay, fullscreen display, and live audio.

[![Built with Blood](https://img.shields.io/badge/built%20with-Blood%200.0.26-blue)](https://blood-lang.org)
[![Tests](https://img.shields.io/badge/tests-70%2F70%20passing-brightgreen)](#testing)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](#license)

---

## Features

- **Motorola 68000 CPU** — Full instruction set interpreter (122/124 Tom Harte SingleStepTests passing)
- **Z80 Sound Coprocessor** — Practical Z80 instruction set (`IX`/`IY`, `ED`, `CB`, VBlank `0x0038` IRQ, bank switching) capable of running SGDK XGM and commercial sound drivers
- **VDP Video Chip** — NTSC H32/H40 modes, Plane A/B, Window, Sprites, H/V-Scroll, DMA (68k/fill/copy), Shadow/Highlight, scanline-accurate HBlank/VBlank timing
- **Audio Synthesis** — YM2612 FM synthesizer (with Timer A/B) + SN76489 PSG, 44.1 kHz 16-bit stereo output
- **Memory & Cartridges** — ROMs up to 16 MB, SSF2 bank mapper (`0xA130F3–0xA130FF`), SRAM (`0xA130F1`), Z80 BUSREQ/RESET (`0xA11100`/`0xA11200`)
- **Interactive SDL2 Frontend (`play.py`)** — 60 fps hardware-scaled video, fullscreen toggle, real-time audio, `.zip` ROM auto-extraction, keyboard-to-joypad controls

---

## Build

Requires [Blood 0.0.26](https://blood-lang.org/install):

```bash
blood build --release
```

Binary output: `./hemogen`

---

## Quick Start (Play Games)

Run any `.bin`, `.md`, `.gen`, or `.zip` Genesis ROM with the interactive SDL2 frontend (requires Python 3 and `libSDL2-2.0.so.0`, with automatic Tkinter fallback):

```bash
# Windowed mode (with real-time audio)
python3 play.py /path/to/game.bin

# Start directly in fullscreen
python3 play.py /path/to/game.zip --fullscreen

# Disable audio
python3 play.py /path/to/game.bin --no-audio
```

### Controls

| Action | Keys |
|---|---|
| **D-Pad** | Arrow keys or `W` `A` `S` `D` |
| **A / B / C** | `Z` / `X` / `C` (or `J` / `K` / `L`) |
| **Start** | `Enter` or `Space` |
| **Fullscreen** | `F11` or `Alt+Enter` |
| **Pause** | `P` |
| **Mute Audio** | `M` |
| **Quit** | `Esc` |

---

## Headless CLI Usage

```bash
# Render frame N to a PPM image
./hemogen run <rom.bin> --frames 300 > frame300.ppm

# Export N frames of audio to WAV (44.1kHz 16-bit stereo)
./hemogen run <rom.bin> --frames 300 --audio > game.wav

# Print CPU/VDP/Z80 debug state while running
./hemogen run <rom.bin> --frames 300 --debug > frame300.ppm

# Run Tom Harte 68000 single-step CPU tests
./hemogen cputest <test.json>
```

---

## Architecture

| File | Responsibility |
|---|---|
| `m68k.blood` | Motorola 68000 CPU interpreter |
| `z80.blood` | Z80 coprocessor interpreter (`IX`/`IY`, `ED`, `CB`, VBlank IRQ) |
| `vdp.blood` | Video Display Processor & scanline renderer |
| `bus.blood` | 24-bit memory map, DMA, HBlank/VBlank & Z80 bus integration |
| `ym2612.blood` | YM2612 FM synthesizer & Timer A/B |
| `psg.blood` | SN76489 PSG sound generator |
| `joypad.blood` | 3-button Genesis controller (`TH` multiplexer & `0xA10003`/`0xA10009`) |
| `rom.blood` | ROM loader (up to 16 MB) |
| `frame.blood` | PPM P6 frame encoder & CRC32 |
| `audio.blood` / `mixer.blood` | WAV encoder & audio mixing |
| `timing.blood` / `region.blood` | Cycle timing & NTSC/PAL configs |
| `main.blood` | CLI (`run`, `stream`, `cputest`) |
| `play.py` | Interactive SDL2 / Tkinter frontend with `.zip` & fullscreen support |

---

## Testing

```bash
blood test
```

Currently **70/70 tests pass** (68000, VDP, Bus, Joypad, Z80, YM2612, PSG, Timing, Region, Frame, Integration).

---

## References

- Original TypeScript reference: [mohrt/genesis](https://github.com/mohrt/genesis)
- CPU test suite: [SingleStepTests/680x0](https://github.com/SingleStepTests/680x0)
- Hardware documentation: [Genesis Developer Wiki](https://wiki.megadrive.org)

---

## License

MIT — [@putrarawr18](https://github.com/putrarawr18)
