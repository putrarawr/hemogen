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

### Run emulator (1 frame)

```bash
./hemogen run <rom.bin> > frame.ppm
```

### Run CPU tests

Download [Tom Harte SingleStepTests](https://github.com/SingleStepTests/680x0):

```bash
./hemogen cputest ADD.w.json
# Output: passed 8065, failed 0, wrong time 0, address errors 2948, disputed 0
```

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

**v1 (Complete)**
- 68000 CPU ✓
- VDP graphics ✓
- Joypad input ✓
- PPM output ✓

**v1.1 (Complete)**
- Joypad controller ✓

**v2 (Complete)**
- Z80 coprocessor ✓
- YM2612 FM synth ✓
- PSG sound generator ✓
- Audio mixer ✓
- WAV encoder ✓
- CLI audio output ✓

**v3 (In Progress)**
- Integration tests ✓
- Timing controller ✓
- Region support (NTSC/PAL) ✓
- Save state (planned)
- Full Z80 instruction set (planned)

**v4+ (Planned)**
- WebAssembly target
- Performance optimization
- Extended ROM formats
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
