#!/usr/bin/env python3
"""Interactive SDL2 (with Tkinter fallback) frontend for the Hemogen Sega Genesis emulator."""

import ctypes
import os
import struct
import subprocess
import sys
import tempfile
import time
import zipfile

WIDTH = 320
HEIGHT = 224
PPM_HEADER = 15
RGB_SIZE = WIDTH * HEIGHT * 3
PPM_SIZE = PPM_HEADER + RGB_SIZE


def resolve_rom(path: str) -> tuple[str, str | None]:
    if not path.lower().endswith(".zip"):
        return path, None
    with zipfile.ZipFile(path, "r") as zf:
        candidates = [
            n for n in zf.namelist()
            if n.lower().endswith((".bin", ".md", ".gen", ".rom")) and not n.endswith("/")
        ]
        if not candidates:
            raise RuntimeError(f"Tidak ada file ROM (.bin/.md/.gen) di dalam {path}")
        target = candidates[0]
        fd, tmp_path = tempfile.mkstemp(suffix=os.path.splitext(target)[1])
        with os.fdopen(fd, "wb") as out, zf.open(target, "r") as src:
            out.write(src.read())
        return tmp_path, tmp_path


def read_exact(stream, size: int) -> bytes:
    buf = bytearray()
    while len(buf) < size:
        chunk = stream.read(size - len(buf))
        if not chunk:
            return bytes(buf)
        buf.extend(chunk)
    return bytes(buf)


def run_sdl2(rom_path: str, orig_name: str, start_fullscreen: bool, with_audio: bool) -> bool:
    try:
        sdl = ctypes.CDLL("libSDL2-2.0.so.0")
    except OSError:
        return False

    SDL_INIT_VIDEO = 0x00000020
    SDL_INIT_AUDIO = 0x00000010
    SDL_WINDOW_RESIZABLE = 0x00000020
    SDL_WINDOW_FULLSCREEN_DESKTOP = 0x00001001
    SDL_WINDOWPOS_CENTERED = 0x2FFF0000
    SDL_RENDERER_ACCELERATED = 0x00000002
    SDL_RENDERER_PRESENTVSYNC = 0x00000004
    SDL_PIXELFORMAT_RGB24 = 0x17101803
    SDL_TEXTUREACCESS_STREAMING = 1
    SDL_QUIT = 0x100
    SDL_KEYDOWN = 0x300
    AUDIO_S16LSB = 0x8010

    SDLK_ESCAPE = 27
    SDLK_RETURN = 13
    SDLK_SPACE = 32
    SDLK_F11 = 0x40000044
    SDLK_UP = 0x40000052
    SDLK_DOWN = 0x40000051
    SDLK_LEFT = 0x40000050
    SDLK_RIGHT = 0x4000004F
    SDLK_a = ord("a")
    SDLK_c = ord("c")
    SDLK_d = ord("d")
    SDLK_j = ord("j")
    SDLK_k = ord("k")
    SDLK_l = ord("l")
    SDLK_m = ord("m")
    SDLK_p = ord("p")
    SDLK_s = ord("s")
    SDLK_w = ord("w")
    SDLK_x = ord("x")
    SDLK_z = ord("z")
    KMOD_ALT = 0x0300

    class SDL_Keysym(ctypes.Structure):
        _fields_ = [
            ("scancode", ctypes.c_int32),
            ("sym", ctypes.c_int32),
            ("mod", ctypes.c_uint16),
            ("unused", ctypes.c_uint32),
        ]

    class SDL_KeyboardEvent(ctypes.Structure):
        _fields_ = [
            ("type", ctypes.c_uint32),
            ("timestamp", ctypes.c_uint32),
            ("windowID", ctypes.c_uint32),
            ("state", ctypes.c_uint8),
            ("repeat", ctypes.c_uint8),
            ("padding2", ctypes.c_uint8),
            ("padding3", ctypes.c_uint8),
            ("keysym", SDL_Keysym),
        ]

    class SDL_Event(ctypes.Union):
        _fields_ = [
            ("type", ctypes.c_uint32),
            ("key", SDL_KeyboardEvent),
            ("padding", ctypes.c_uint8 * 56),
        ]

    class SDL_AudioSpec(ctypes.Structure):
        _fields_ = [
            ("freq", ctypes.c_int),
            ("format", ctypes.c_uint16),
            ("channels", ctypes.c_uint8),
            ("silence", ctypes.c_uint8),
            ("samples", ctypes.c_uint16),
            ("padding", ctypes.c_uint16),
            ("size", ctypes.c_uint32),
            ("callback", ctypes.c_void_p),
            ("userdata", ctypes.c_void_p),
        ]

    sdl.SDL_Init.argtypes = [ctypes.c_uint32]
    sdl.SDL_Init.restype = ctypes.c_int
    sdl.SDL_CreateWindow.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateWindow.restype = ctypes.c_void_p
    sdl.SDL_CreateRenderer.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateRenderer.restype = ctypes.c_void_p
    sdl.SDL_RenderSetLogicalSize.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    sdl.SDL_CreateTexture.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    sdl.SDL_CreateTexture.restype = ctypes.c_void_p
    sdl.SDL_SetWindowFullscreen.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    sdl.SDL_UpdateTexture.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_RenderClear.argtypes = [ctypes.c_void_p]
    sdl.SDL_RenderCopy.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    sdl.SDL_RenderPresent.argtypes = [ctypes.c_void_p]
    sdl.SDL_PollEvent.argtypes = [ctypes.POINTER(SDL_Event)]
    sdl.SDL_GetKeyboardState.argtypes = [ctypes.POINTER(ctypes.c_int)]
    sdl.SDL_GetKeyboardState.restype = ctypes.POINTER(ctypes.c_uint8)
    sdl.SDL_OpenAudioDevice.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(SDL_AudioSpec), ctypes.POINTER(SDL_AudioSpec), ctypes.c_int]
    sdl.SDL_OpenAudioDevice.restype = ctypes.c_uint32
    sdl.SDL_PauseAudioDevice.argtypes = [ctypes.c_uint32, ctypes.c_int]
    sdl.SDL_QueueAudio.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32]
    sdl.SDL_GetQueuedAudioSize.argtypes = [ctypes.c_uint32]
    sdl.SDL_GetQueuedAudioSize.restype = ctypes.c_uint32
    sdl.SDL_ClearQueuedAudio.argtypes = [ctypes.c_uint32]
    sdl.SDL_DestroyTexture.argtypes = [ctypes.c_void_p]
    sdl.SDL_DestroyRenderer.argtypes = [ctypes.c_void_p]
    sdl.SDL_DestroyWindow.argtypes = [ctypes.c_void_p]
    sdl.SDL_CloseAudioDevice.argtypes = [ctypes.c_uint32]
    sdl.SDL_Quit.argtypes = []

    init_flags = SDL_INIT_VIDEO | (SDL_INIT_AUDIO if with_audio else 0)
    if sdl.SDL_Init(init_flags) != 0:
        return False

    win_flags = SDL_WINDOW_RESIZABLE | (SDL_WINDOW_FULLSCREEN_DESKTOP if start_fullscreen else 0)
    title = f"Hemogen — {orig_name} | F11: Fullscreen | P: Pause | M: Mute | Esc: Quit".encode("utf-8")
    window = sdl.SDL_CreateWindow(title, SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, WIDTH * 3, HEIGHT * 3, win_flags)
    renderer = sdl.SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC)
    sdl.SDL_RenderSetLogicalSize(renderer, WIDTH, HEIGHT)
    texture = sdl.SDL_CreateTexture(renderer, SDL_PIXELFORMAT_RGB24, SDL_TEXTUREACCESS_STREAMING, WIDTH, HEIGHT)

    audio_dev = 0
    if with_audio:
        desired = SDL_AudioSpec(44100, AUDIO_S16LSB, 2, 0, 1024, 0, 0, None, None)
        obtained = SDL_AudioSpec()
        audio_dev = sdl.SDL_OpenAudioDevice(None, 0, ctypes.byref(desired), ctypes.byref(obtained), 0)
        if audio_dev:
            sdl.SDL_PauseAudioDevice(audio_dev, 0)

    hemogen_bin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hemogen")
    cmd = [hemogen_bin, "stream", rom_path] + (["--audio"] if with_audio else [])
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)

    fullscreen = start_fullscreen
    paused = False
    muted = False
    running = True
    ev = SDL_Event()
    num_keys = ctypes.c_int()

    # SDL scancodes
    SC_UP, SC_DOWN, SC_LEFT, SC_RIGHT = 82, 81, 80, 79
    SC_W, SC_S, SC_A, SC_D = 26, 22, 4, 7
    SC_Z, SC_X, SC_C = 29, 27, 6
    SC_J, SC_K, SC_L = 13, 14, 15
    SC_RETURN, SC_SPACE = 40, 44

    try:
        while running:
            t0 = time.monotonic()
            while sdl.SDL_PollEvent(ctypes.byref(ev)):
                if ev.type == SDL_QUIT:
                    running = False
                elif ev.type == SDL_KEYDOWN and ev.key.repeat == 0:
                    sym = ev.key.keysym.sym
                    mod = ev.key.keysym.mod
                    if sym == SDLK_ESCAPE:
                        running = False
                    elif sym == SDLK_F11 or (sym == SDLK_RETURN and (mod & KMOD_ALT)):
                        fullscreen = not fullscreen
                        sdl.SDL_SetWindowFullscreen(window, SDL_WINDOW_FULLSCREEN_DESKTOP if fullscreen else 0)
                    elif sym == SDLK_p:
                        paused = not paused
                    elif sym == SDLK_m:
                        muted = not muted
                        if audio_dev:
                            sdl.SDL_ClearQueuedAudio(audio_dev)

            if paused:
                time.sleep(0.016)
                continue

            keys = sdl.SDL_GetKeyboardState(ctypes.byref(num_keys))
            mask = 0
            if keys[SC_UP] or keys[SC_W]: mask |= 1
            if keys[SC_DOWN] or keys[SC_S]: mask |= 2
            if keys[SC_LEFT] or keys[SC_A]: mask |= 4
            if keys[SC_RIGHT] or keys[SC_D]: mask |= 8
            if keys[SC_Z] or keys[SC_J]: mask |= 16
            if keys[SC_X] or keys[SC_K]: mask |= 32
            if keys[SC_C] or keys[SC_L]: mask |= 64
            if keys[SC_RETURN] or keys[SC_SPACE]: mask |= 128

            assert proc.stdin is not None and proc.stdout is not None
            proc.stdin.write(f"{mask}\n".encode("ascii"))
            proc.stdin.flush()

            ppm = read_exact(proc.stdout, PPM_SIZE)
            if len(ppm) < PPM_SIZE:
                break

            if with_audio:
                hdr = read_exact(proc.stdout, 4)
                if len(hdr) < 4:
                    break
                pcm_len = struct.unpack("<I", hdr)[0]
                pcm = read_exact(proc.stdout, pcm_len) if pcm_len > 0 else b""
                if audio_dev and not muted and pcm:
                    if sdl.SDL_GetQueuedAudioSize(audio_dev) < 44100 * 4 // 4:
                        sdl.SDL_QueueAudio(audio_dev, pcm, len(pcm))

            rgb = ppm[PPM_HEADER:]
            sdl.SDL_UpdateTexture(texture, None, rgb, WIDTH * 3)
            sdl.SDL_RenderClear(renderer)
            sdl.SDL_RenderCopy(renderer, texture, None, None)
            sdl.SDL_RenderPresent(renderer)

            dt = time.monotonic() - t0
            if dt < 1.0 / 60.0:
                time.sleep((1.0 / 60.0) - dt)
    finally:
        proc.terminate()
        if audio_dev:
            sdl.SDL_CloseAudioDevice(audio_dev)
        sdl.SDL_DestroyTexture(texture)
        sdl.SDL_DestroyRenderer(renderer)
        sdl.SDL_DestroyWindow(window)
        sdl.SDL_Quit()

    return True


def run_tkinter(rom_path: str, orig_name: str, start_fullscreen: bool) -> None:
    import tkinter as tk

    KEY_BITS = {
        "up": 1, "w": 1, "down": 2, "s": 2, "left": 4, "a": 4, "right": 8, "d": 8,
        "z": 16, "j": 16, "x": 32, "k": 32, "c": 64, "l": 64, "return": 128, "space": 128,
    }
    hemogen_bin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hemogen")
    proc = subprocess.Popen([hemogen_bin, "stream", rom_path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)

    root = tk.Tk()
    root.title(f"Hemogen — {orig_name} | F11: Fullscreen | Esc: Quit")
    root.configure(bg="black")
    fullscreen = start_fullscreen
    if fullscreen:
        root.attributes("-fullscreen", True)

    pressed: set[str] = set()

    def on_key_press(event: tk.Event) -> None:
        nonlocal fullscreen
        k = event.keysym.lower()
        if k in KEY_BITS:
            pressed.add(k)
        elif k == "f11":
            fullscreen = not fullscreen
            root.attributes("-fullscreen", fullscreen)
        elif k == "escape":
            root.destroy()

    def on_key_release(event: tk.Event) -> None:
        pressed.discard(event.keysym.lower())

    root.bind("<KeyPress>", on_key_press)
    root.bind("<KeyRelease>", on_key_release)
    label = tk.Label(root, bg="black", bd=0)
    label.pack(expand=True)
    photo_ref: list[tk.PhotoImage] = []

    def step_frame() -> None:
        if proc.poll() is not None:
            root.destroy()
            return
        t0 = time.monotonic()
        mask = 0
        for k in pressed:
            mask |= KEY_BITS.get(k, 0)
        try:
            assert proc.stdin is not None and proc.stdout is not None
            proc.stdin.write(f"{mask}\n".encode("ascii"))
            proc.stdin.flush()
            ppm = read_exact(proc.stdout, PPM_SIZE)
            if len(ppm) < PPM_SIZE:
                root.destroy()
                return
            img = tk.PhotoImage(data=ppm, format="PPM").zoom(2, 2)
            photo_ref.clear()
            photo_ref.append(img)
            label.configure(image=img)
        except Exception:
            root.destroy()
            return
        delay = max(1, 16 - int((time.monotonic() - t0) * 1000))
        root.after(delay, step_frame)

    root.protocol("WM_DELETE_WINDOW", lambda: (proc.terminate(), root.destroy()))
    root.after(1, step_frame)
    root.mainloop()
    proc.terminate()


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("Usage: python3 play.py <rom.bin|rom.zip> [--fullscreen] [--no-audio]")
        sys.exit(1)

    orig_path = args[0]
    if not os.path.isfile(orig_path):
        print(f"File tidak ditemukan: {orig_path}")
        sys.exit(1)
    start_fullscreen = "--fullscreen" in args
    with_audio = "--no-audio" not in args

    rom_path, tmp_rom = resolve_rom(orig_path)
    orig_name = os.path.basename(orig_path)
    try:
        if not run_sdl2(rom_path, orig_name, start_fullscreen, with_audio):
            run_tkinter(rom_path, orig_name, start_fullscreen)
    finally:
        if tmp_rom and os.path.exists(tmp_rom):
            os.unlink(tmp_rom)


if __name__ == "__main__":
    main()
