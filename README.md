# Hemogen

A **Blood version of [genesis](https://github.com/mohrt/genesis)** — a Sega Genesis / Mega Drive emulator — rewritten in [Blood](https://blood-lang.org), a modern systems language. The 68000 CPU and VDP are ported from the original TypeScript implementation.

[![Built with Blood](https://img.shields.io/badge/built%20with-Blood%200.0.26-blue)](https://blood-lang.org)

## Features

- **68000 CPU** — Full instruction set interpreter, 122/124 Tom Harte SingleStepTests pass (3 disputed)
- **VDP video chip** — NTSC H32/H40 modes, plane A/B, sprite rendering, shadow/highlight effects
- **Sound** — Joypad controller (P1/P2) support via I/O ports
- **PPM output** — Frame-perfect rendering to PPM P6 binary format
- **Headless** — No GUI, designed for CI/testing and batch processing

## Build

Requires [Blood 0.0.26](https://blood-lang.org/install):

```bash
blood build --release
```

Binary: `./hemogen`

## Usage

### Run emulator with graphics (1 frame)

```bash
./hemogen run <rom.bin> > frame.ppm
```

### Run emulator with audio (WAV output)

```bash
./hemogen run <rom.bin> --audio > game.wav
```

### Run CPU tests

```bash
./hemogen cputest <test.json>
```

Output: `passed X, failed Y, wrong time Z, address errors A, disputed B`

## Architecture

- **rom.blood** — ROM loader, validates ≤4MB
- **vdp.blood** — Video display processor, rendering pipeline
- **bus.blood** — 24-bit memory map (ROM/RAM/VDP/I/O)
- **m68k.blood** — Motorola 68000 CPU interpreter
- **joypad.blood** — Controller input (P1/P2)
- **frame.blood** — PPM frame encoder, CRC32 hash
- **main.blood** — CLI entry points
- **cputest.blood** — Tom Harte test runner

## Status

**v1 (Complete)** ✅
- 68000 CPU (122/124 Tom Harte tests)
- VDP graphics rendering
- Joypad input
- PPM output

**v1.1 (Complete)** ✅
- Joypad controller (P1/P2)

**v2 (Complete)** ✅
- Z80 coprocessor skeleton
- YM2612 FM synth (real synthesis)
- PSG sound generator (real synthesis)
- Audio mixer
- WAV encoder (44.1kHz 16-bit stereo)

**v3 (Complete)** ✅
- Real YM2612/PSG audio output
- Bus audio sampling & accumulation
- CLI `--audio` flag for WAV export
- Integration tests
- Timing controller
- Region support (NTSC/PAL)

**v3+ (Planned)**
- Full Z80 instruction set
- Cycle-accurate timing
- Save state system
- Debugger UI

## Testing

Run all unit tests:

```bash
blood test
```

Currently: 38 tests pass (CPU, VDP, bus, joypad, frame)

## References

- Motorola 68000 reference implementation: [mohrt/genesis](https://github.com/mohrt/genesis)
- Tom Harte SingleStepTests: [680x0 tests](https://github.com/SingleStepTests/680x0)
- Sega Genesis technical specs: [Genesis Developer Wiki](https://wiki.megadrive.org)

## License

MIT

## Author

putrarawr ([@putrarawr18](https://github.com/putrarawr18))
