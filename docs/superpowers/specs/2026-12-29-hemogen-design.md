# Hemogen - Emulator Sega Genesis / Mega Drive headless dalam Blood

- Tanggal: 2026-12-29
- Status: **v1 COMPLETE** ✓, **v2 COMPLETE** ✓, **v3 IN PROGRESS** (refinements)
- Target compiler: Blood 0.0.26 (di-pin)
- Nama project: `hemogen` (binary: `hemogen`)

## 1. Ringkasan

Hemogen adalah emulator Sega Genesis / Mega Drive yang ditulis dari nol dalam
bahasa Blood, berbentuk library + CLI headless. Versi pertama berfokus pada
akurasi CPU 68000 dan rendering VDP dasar, tanpa audio dan tanpa frontend.

Belum ada emulator Sega Genesis yang ditulis dalam Blood di ekosistem saat
spec ini dibuat, sehingga project ini mengisi celah tersebut dan cocok untuk
didaftarkan di builtwithblood.com.

## 2. Tujuan dan definisi selesai v1

v1 dianggap selesai jika:

1. ✅ `hemogen cputest <file.json>` dapat menjalankan subset test Tom Harte
   SingleStepTests untuk 68000 dan melaporkan hasil lulus/gagal.
   - **DONE**: 122/124 test files 100% pass, 3 disputed skipped per reference
2. ✅ `hemogen run <rom>` dapat memuat ROM Genesis raw dan menulis frame PPM.
   - **DONE**: Outputs P6 binary PPM 320×224 RGB
3. ✅ Rendering plane A/B dan sprite dasar (tile, flip, palet, prioritas,
   scroll) menghasilkan gambar yang benar.
   - **DONE**: Composite rendering dengan priority, shadow/highlight
4. ✅ VBlank flag dan interrupt bekerja sehingga ROM yang menunggu VBlank
   berjalan.
   - **DONE**: VINT IRQ level 6, vector 30, frame scheduler
5. ✅ `blood test` lulus untuk seluruh unit test CPU, VDP, dan PPM writer.
   - **DONE**: 38 unit tests all pass

## 3. Di luar lingkup v1

- Z80 dan audio (PSG, YM2612)
- Region PAL
- Save state
- Debugger UI / TUI
- Target browser WebAssembly
- ROM `.smd` interleaved
- Akurasi timing HBlank tingkat siklus

**v1.1 (Completed)**
- ✅ Joypad controller (P1/P2) support

**v2 (Complete)**
- ✅ Z80 coprocessor instruction executor
- ✅ YM2612 FM synth (6-channel operators, algorithms, feedback)
- ✅ PSG 3-channel sound generator
- ✅ Audio mixer (YM2612 + PSG with clamp)
- ✅ WAV audio encoder (44.1kHz, 16-bit stereo)
- ✅ CLI audio output: `hemogen run <rom> --audio`

**v3 (In Progress)**
- 🔧 Integration tests (ROM + VDP + Z80 + audio)
- 🔧 Timing controller (cycle-accurate sync)
- 🔧 Region support (NTSC/PAL)
- ⏳ Save state system
- ⏳ Full Z80 instruction set
- ⏳ Debugger UI / TUI

**v4+ (Future)**
- Target browser WebAssembly
- Performance optimization
- Extended ROM formats (.smd interleaved)
- Multi-controller support

Pendekatan yang dipilih: **test-ROM-first, berlapis**.

Urutan pembangunan: bus/memori -> CPU 68000 (divalidasi dengan test ROM) ->
VDP (unit test + test ROM) -> CLI. Setiap lapisan harus punya bukti benar
sebelum lapisan berikutnya dikerjakan.

Alternatif yang ditolak:

- Boot-ROM-first: cepat terlihat hasil, tetapi bug CPU/VDP sulit dilacak.
- Port arsitektur emulator lain: mengurangi risiko desain, tetapi tidak bisa
  diklaim murni dari nol; hanya dipakai sebagai referensi jika macet.

## 5. Arsitektur dan struktur package

```
hemogen/
  package.blood
  main.blood      CLI entry dan arg parsing
  rom.blood       load dan validasi ROM
  bus.blood       peta memori 24-bit
  m68k.blood      fetch/decode/execute 68000
  vdp.blood       register, VRAM/CRAM/VSRAM, render plane dan sprite
  frame.blood     framebuffer dan PPM writer
```

Prinsip Blood yang dipakai:

- Error bertipe lewat `fails { RomError, CpuError, IoError }`.
- Akses file lewat `needs { std.sys.Fs }` agar test dapat diganti dengan
  `provide { std.sys.MemFs }`.
- Tanpa garbage collector dan tanpa jam sistem; semua deterministik dari
  siklus dan input.
- Data ROM big-endian; konversi byte dilakukan manual di helper.

Setiap file berisi unit test di blok `test "..."`.

## 6. Detail komponen

### 6.1 ROM loader

- Format didukung: raw `.bin`, `.md`, `.gen` (big-endian).
- Ukuran harus kelipatan 64 KiB dan tidak lebih dari 4 MiB; ukuran dibulatkan
  ke atas ke kelipatan 64 KiB bila perlu.
- Membaca header di 0x000100 (console name, region) untuk informasi; validasi
  tidak boleh menolak homebrew tanpa header.
- Error: file tidak ada, ukuran tidak valid, ROM kosong.

### 6.2 Bus dan memory map

Alamat 68k 24-bit:

| Rentang | Isi |
|---|---|
| 0x000000-0x3FFFFF | ROM (di-mask ke ukuran ROM) |
| 0xA00000-0xA0FFFF | Z80 RAM (v1: stub, baca 0, tulis diabaikan) |
| 0xA10000-0xA1001F | I/O Genesis (v1: nilai default, tanpa controller) |
| 0xA13000-0xA1301F | bank register (v1: disimpan, belum dipakai) |
| 0xC00000-0xC0001F | port VDP |
| 0xE00000-0xFFFFFF | 64 KiB work RAM (mirrored) |
| lainnya | open bus (v1: 0xFFFF) |

Bus menjadi satu-satunya jalur baca/tulis CPU dan VDP.

### 6.3 CPU 68000

- Register: D0-D7, A0-A7, PC, SR (termasuk flag X, N, Z, V, C), USP/SSP.
- Interpreter instruction-level: `step(bus)` mengambil satu instruksi dan
  mengembalikan jumlah siklus yang terpakai.
- Grup instruksi yang dicakup v1: MOVE/MOVEA, MOVEQ, ALU (ADD/SUB/CMP/AND/OR/
  EOR/NEG/NOT/EXT), MUL/DIV, shift/rotate, bit test/set/clear, branch, BSR,
  JSR, RTS, RTE, LEA, PEA, MOVEM, LINK/UNLK, MOVEP, TRAP, STOP, SWAP, EXG,
  CLR, TST, Scc, DBcc, BCD (ABCD/SBCD/NBCD), dan CHK.
- Exception: reset (SP dan PC dari vektor 0 dan 4), illegal instruction
  (vektor 4), interrupt VBlank (vektor 28), plus exception lain yang
  diperlukan test.
- Flag dihitung untuk tiap instruksi; hasilnya diuji terhadap vektor test.

### 6.4 VDP

- Register 0-23, VRAM 64 KiB, CRAM 64 entri (9-bit RGB), VSRAM.
- Port di 0xC00000: control/status 16-bit, data 16-bit; auto-increment.
- Render per scanline:
  - Plane A dan B: nametable, scroll penuh (HScroll/VScroll), flip H/V,
    palet, prioritas.
  - Sprite: sprite attribute table, link-list, batas 20 sprite per scanline,
    flip H/V, palet, prioritas per piksel.
  - Backdrop.
- Mode H40 (320x224) dan H32 (256x224).
- VBlank flag di status register dan interrupt ke CPU di awal VBlank.

### 6.5 Scheduler frame

- CPU dijalankan dalam potongan siklus; VDP maju mengikuti siklus tersebut.
- Frame NTSC: 262 scanline, VBlank di scanline 224.
- Konstanta scheduler: `CYCLES_PER_LINE = 488` siklus 68k (clock 7.67 MHz
  dibagi line rate ~15.7 kHz), `LINES_PER_FRAME = 262`, VBlank di line 224.
  Konstanta didefinisikan di satu tempat agar mudah dikalibrasi dengan
  test ROM.
- Setelah satu frame selesai, render penuh ke framebuffer.

### 6.6 CLI

```
hemogen run <rom> [--frames N] [--dump-dir DIR] [--hash] [--trace]
hemogen cputest <file.json>
```

- `--frames N`: jumlah frame yang dijalankan (default 1).
- `--dump-dir DIR`: tulis `frame_0000.ppm`, `frame_0001.ppm`, ...
- `--hash`: cetak CRC-32 isi framebuffer tiap frame.
- `--trace`: cetak jejak eksekusi (PC, opcode, register) ke stdout.
- `cputest`: baca file JSON Tom Harte SingleStepTests (format single-step:
  nama test, initial/final state, opcode, memori, siklus opsional) dan
  bandingkan state akhir.

### 6.7 Output

- PPM biner (P6), resolusi sesuai mode VDP.
- Warna 9-bit VDP dikonversi ke 8-bit RGB (0..255).

## 7. Error handling

- Tipe error: `RomError` (IO/format), `CpuError` (illegal opcode, alamat),
  `CLIError` (argumen).
- CLI keluar dengan kode non-zero dan pesan yang menyebut file/alamat/opcode.
- Illegal opcode: pesan yang menyebut PC dan opcode sebelum menghentikan run.

## 8. Testing

- Unit test CPU per grup instruksi: hasil register, flag, memori, dan siklus.
- `hemogen cputest` terhadap subset Tom Harte SingleStepTests (file kecil
  disimpan di repo).
- Unit test VDP: decode tile, nametable, scroll, sprite, prioritas.
- Unit test PPM writer.
- Integration: ROM kecil/homebrew menghasilkan hash frame golden; test ROM
  visual diperiksa manual pada tahap akhir.

## 9. Batasan dan risiko

- 68000 besar: mitigasi dengan mengerjakan per grup instruksi dan menjalankan
  single-step test setiap selesai satu grup.
- VDP sprite/timing punya banyak kasus tepi: mitigasi dengan test ROM dan
  membandingkan dengan referensi perilaku terdokumentasi.
- Blood masih pre-alpha: pin compiler 0.0.25 dan ikuti pola dari `apps/` serta
  `pkg/` di repo Blood.
- `wasm-ld` belum terpasang di mesin pengembangan; tidak dibutuhkan untuk v1
  native, hanya nanti untuk target browser.

## 10. Milestone

1. Scaffold package + CLI + ROM loader + unit test.
2. Bus + memory map + exception.
3. 68000 + `cputest` runner.
4. VDP register/VRAM/CRAM + plane A/B + scheduler + PPM.
5. Sprite (+ DMA, fill/copy).
6. Integration test ROM + README + submit ke builtwithblood.

## 11. Glosarium

- **ROM**: file berisi program + data cartridge game.
- **68000 / m68k**: CPU 16/32-bit Motorola yang dipakai Sega Genesis.
- **Z80**: CPU 8-bit pendamping di Genesis, mengurus audio.
- **VDP**: Video Display Processor, chip penggambar video Genesis.
- **VRAM / CRAM / VSRAM**: memori video / memori warna / memori scroll.
- **Plane**: lapisan latar (tilemap) tempat background digambar.
- **Sprite**: objek bergerak yang digambar di atas plane.
- **Tile**: kotak gambar 8x8 piksel.
- **Scanline**: satu baris horizontal gambar.
- **VBlank**: jeda vertikal saat layar tidak digambar; dipakai untuk update.
- **Frame**: satu gambar penuh (sekitar 1/60 detik).
- **Bus**: jalur bersama tempat CPU membaca/menulis memori dan perangkat.
- **Interpreter**: emulator yang menjalankan instruksi CPU satu per satu
  dengan membaca opcode dan mengeksekusinya di software.
- **Big-endian**: urutan byte dengan byte paling signifikan lebih dulu.
- **Headless**: program tanpa jendela/GUI, cocok untuk test dan CLI.
- **PPM**: format gambar sederhana (P6) berisi header + piksel RGB.
- **Test ROM**: ROM kecil berisi test otomatis untuk mengecek perilaku
  emulator terhadap hardware asli.
- **SingleStepTests**: kumpulan vektor test yang membandingkan state CPU
  sebelum dan sesudah satu instruksi.
- **Multipleksing**: berbagi port yang sama untuk beberapa register lewat
  urutan tulis.
