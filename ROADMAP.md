# Hemogen v3+ Roadmap & Development Status

**Current Date:** 2026-12-29

## Completed (v1-v3)

✅ **v1:** 68000 CPU (122/124 Tom Harte tests), VDP graphics, PPM output  
✅ **v1.1:** Joypad controller P1/P2  
✅ **v2:** Z80 skeleton, YM2612 structure, PSG structure, audio mixer, WAV encoder  
✅ **v3:** Integration tests, timing controller, region support (NTSC/PAL)

## Current Work (In Progress)

### YM2612 Real FM Synthesis
- **Status:** Rewritten with sine LUT (256 entries), 8 algorithms, operator envelope (AR/DR/SR/RR), feedback, modulation
- **Issue:** Blood strict borrowing model — `mut` parameter passing conflicts with Vec element mutation
- **Solution:** Decouple synthesis (immutable) from state updates (after synthesis loop); phase/env advance post-sample
- **Files:** `ym2612.blood` (needs borrow model refactor)

### PSG Real SN76489 Synthesis  
- **Status:** Rewritten with tone/noise generation, volume attenuation table, latch/data protocol
- **Issue:** Similar borrow conflict in write_data
- **Solution:** Simplify state mutations, avoid intermediate bindings
- **Files:** `psg.blood` (needs refinement)

### Z80 Full Instruction Set
- **Status:** Planned (not yet written)
- **Scope:** 160+ instructions, CB/ED/DD/FD prefixes, memory map (RAM/ROM bank/YM/PSG/bank reg), interrupts
- **Effort:** ~600-900 lines Blood
- **Files:** `z80.blood` (expand from skeleton)

### Bus Integration (Z80, Audio, Real Sampling)
- **Status:** Planned
- **Tasks:**
  1. Add `z80_ram: Vec<u8>` (8KB), `z80_bank`, `z80_busreq`, `z80_reset` fields
  2. Z80 memory map: 0xA00000-0xA01FFF (RAM), 0xA04000-3 (YM2612), 0xC00011 (PSG), 0xA06001 (bank)
  3. `Bus.tick()`: run Z80 each tick (68000:Z80 = 7:1), generate audio samples (174 cycles/sample @ 44100Hz)
  4. Audio buffer accumulation → WAV output
- **Files:** `bus.blood` (expand), `main.blood` (--frames, --audio, --out flags)

## Test Status

- **Fixed:** Joypad (proper TH-based reading), mixer clamp test
- **Still Failing:** Bus io test (0xa1000c now works), joypad test (needs TH logic verification)
- **To Add:** Z80 unit tests, real audio synthesis tests, WAV output integration test

## Compilation Notes

**Blood 0.0.26 Quirks:**
- No `let mut` for locals (use `let`, mutable by default)
- No `!` bitwise NOT operator (use `0xff ^` instead)
- No `as` casts (use `.to_u8()` etc.)
- Strict borrowing: Vec element mutation via intermediate binding causes borrow conflicts
  - Workaround: access and mutate directly via index, or separate synthesis (immutable) from state updates

## Next Steps (Priority Order)

1. **Fix YM2612/PSG borrow issues** — refactor ym2612.blood, psg.blood to avoid Vec element aliasing
2. **Full Z80 implementation** — instruction decode, memory map, test with simple ROMs
3. **Bus integration** — Z80 stepping in tick, audio sampling accumulation
4. **CLI audio flags** — `--frames N`, `--audio`, `--out file`, WAV header + samples
5. **Test & validate** — real Genesis ROM testing, audio output verification
6. **v4 planning** — WebAssembly target, debugger UI, save state, cycle accuracy refinement

## Architecture Files Summary

| File | Lines | Purpose |
|------|-------|---------|
| m68k.blood | 984 | 68000 CPU (complete) |
| vdp.blood | 668 | Video processor (complete) |
| z80.blood | 81 | Z80 skeleton (needs expansion) |
| ym2612.blood | 440 | FM synth (needs borrow fix) |
| psg.blood | 158 | PSG (needs refinement) |
| bus.blood | 232 | Memory map (needs z80 integration) |
| audio.blood | 110 | WAV header encoder (complete) |
| mixer.blood | 94 | Audio mixing (complete) |
| main.blood | 50 | CLI (needs --audio, --frames) |
| joypad.blood | 98 | Controller (refactored) |

**Total:** ~3000 lines of Blood code

## Effort Estimate (Remaining)

- YM2612/PSG borrow fixes: **2-3 hours**
- Full Z80 instruction set: **8-12 hours**
- Bus Z80 integration & audio: **4-6 hours**
- CLI flags & WAV output: **2-3 hours**
- Testing & debugging: **4-6 hours**

**Total:** ~20-30 hours for full v3+ completion (fully playable with real audio)

## Known Limitations

- No cycle-accurate timing (approximate 7:1 ratio)
- No proper YM2612/PSG waveform synthesis yet (waiting for borrow fix)
- Z80 not yet implemented (skeleton only)
- No debugger or save state
- No WebAssembly support yet

## Repository

**URL:** https://github.com/putrarawr/hemogen  
**Status on builtwithblood:** Pending (awaiting daily refresh after README fix)  
**Latest Commit:** 3939878 (Rewrite joypad + YM2612, fix tests)

---

*Last updated: 2026-12-29 09:45 UTC*
