"""BL1 Menu Music: plays the Borderlands 1 main menu music in the Borderlands 3 main menu.

The music is read from the player's own Borderlands (GOTY Enhanced) install; no audio is shipped.
"""
import ctypes
import os
import struct
import sys
import time
import wave
from pathlib import Path
from typing import Any

import unrealsdk
from mods_base import BoolOption, build_mod, hook
from unrealsdk.hooks import Type
from unrealsdk.unreal import WeakPointer

AQUI = Path(__file__).parent
CACHE = AQUI.parent / "settings" / "MenuMusicBL1"
WAV = CACHE / "bl1_menu.wav"
CARPETAS_BL1 = ("BorderlandsGOTYEnhanced", "Borderlands GOTY Enhanced")
PAQUETE = Path("WillowGame/CookedPC/Packages/Audio/Music_WAV.upk")
PISTA = "Main_Menu_Music_01"


def log(msg: str) -> None:
    print(f"[MenuMusicBL1] {msg}")


# ------------------------------------------------------------------ locate BL1
def _juego_bl3() -> Path:
    # sys.executable = <BL3>/OakGame/Binaries/Win64/Borderlands3.exe
    return Path(sys.executable).resolve().parents[3]


def _bibliotecas() -> list[Path]:
    comunes = _juego_bl3().parent  # .../steamapps/common
    libs = [comunes]
    vdf = comunes.parent / "libraryfolders.vdf"
    try:
        for linea in vdf.read_text(encoding="utf-8", errors="ignore").splitlines():
            linea = linea.strip()
            if linea.startswith('"path"'):
                ruta = linea.split('"')[3].replace("\\\\", "\\")
                if ruta.startswith("/"):  # Linux path seen from Proton
                    ruta = "Z:" + ruta.replace("/", "\\")
                libs.append(Path(ruta) / "steamapps" / "common")
    except OSError:
        pass
    return libs


def buscar_bl1() -> Path | None:
    for lib in _bibliotecas():
        for nombre in CARPETAS_BL1:
            if (lib / nombre / PAQUETE).is_file():
                return lib / nombre
    return None


# ------------------------------------------------------------------ extract the Ogg from the BL1 package
def extraer_ogg(upk: Path) -> bytes:
    d = upk.read_bytes()
    p = [0]

    def i32() -> int:
        v = struct.unpack_from("<i", d, p[0])[0]
        p[0] += 4
        return v

    def fstr() -> str:
        n = i32()
        if n < 0:
            s = d[p[0]:p[0] - 2 * n].decode("utf-16le")
            p[0] += -2 * n
        else:
            s = d[p[0]:p[0] + n].decode("latin1")
            p[0] += n
        return s.rstrip("\0")

    p[0] = 12
    fstr()
    i32()
    nc, no, ec, eo = i32(), i32(), i32(), i32()
    p[0] = no
    nombres = []
    for _ in range(nc):
        nombres.append(fstr())
        p[0] += 8
    p[0] = eo
    for _ in range(ec):
        p[0] += 12
        nm = i32()
        p[0] += 4 + 4 + 8
        size, off = i32(), i32()
        i32()
        nn = i32()
        p[0] += 4 * nn + 16 + 4
        if nombres[nm] == PISTA:
            blk = d[off:off + size]
            i = blk.find(b"OggS")
            j = i
            while blk[j:j + 4] == b"OggS":
                ns = blk[j + 26]
                j += 27 + ns + sum(blk[j + 27:j + 27 + ns])
            return blk[i:j]
    raise ValueError(f"{PISTA} not found in {upk}")


# ------------------------------------------------------------------ decode with BL3's own libvorbisfile
def _vorbisfile() -> Any:
    dll = _juego_bl3() / "Engine/Binaries/ThirdParty/Vorbis/Win64/VS2015/libvorbisfile_64.dll"
    ogg = _juego_bl3() / "Engine/Binaries/ThirdParty/Ogg/Win64/VS2015/libogg_64.dll"
    vor = dll.parent / "libvorbis_64.dll"
    ctypes.CDLL(str(ogg))
    ctypes.CDLL(str(vor))
    return ctypes.CDLL(str(dll))


class _Info(ctypes.Structure):
    _fields_ = [("version", ctypes.c_int), ("channels", ctypes.c_int), ("rate", ctypes.c_long)]


def decodificar(ruta_ogg: Path, ruta_wav: Path, vf_lib: Any) -> None:
    vf = ctypes.create_string_buffer(16384)  # OggVorbis_File (opaque, < 1 KB)
    vf_lib.ov_fopen.argtypes = [ctypes.c_char_p, ctypes.c_void_p]
    vf_lib.ov_info.restype = ctypes.POINTER(_Info)
    vf_lib.ov_info.argtypes = [ctypes.c_void_p, ctypes.c_int]
    vf_lib.ov_read.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_int,
                               ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    vf_lib.ov_read.restype = ctypes.c_long
    vf_lib.ov_clear.argtypes = [ctypes.c_void_p]
    if vf_lib.ov_fopen(str(ruta_ogg).encode("mbcs" if os.name == "nt" else "utf-8"), vf) != 0:
        raise OSError("ov_fopen failed")
    try:
        info = vf_lib.ov_info(vf, -1).contents
        canales, tasa = int(info.channels), int(info.rate)  # copy before ov_clear frees it
        buf = ctypes.create_string_buffer(65536)
        sec = ctypes.c_int(0)
        partes = []
        while True:
            n = vf_lib.ov_read(vf, buf, len(buf), 0, 2, 1, ctypes.byref(sec))
            if n <= 0:
                if n < 0:
                    continue
                break
            partes.append(buf.raw[:n])
    finally:
        vf_lib.ov_clear(vf)
    with wave.open(str(ruta_wav), "wb") as w:
        w.setnchannels(canales)
        w.setsampwidth(2)
        w.setframerate(tasa)
        w.writeframes(b"".join(partes))


def preparar() -> bool:
    if WAV.is_file():
        return True
    bl1 = buscar_bl1()
    if bl1 is None:
        log("Borderlands GOTY Enhanced not found in any Steam library.")
        return False
    CACHE.mkdir(parents=True, exist_ok=True)
    ogg = CACHE / "bl1_menu.ogg"
    ogg.write_bytes(extraer_ogg(bl1 / PAQUETE))
    decodificar(ogg, WAV, _vorbisfile())
    ogg.unlink()
    log(f"Music prepared from {bl1}")
    return True


# ------------------------------------------------------------------ playback (winmm, works on Windows and Proton)
SND_ASYNC, SND_NODEFAULT, SND_LOOP, SND_FILENAME = 0x1, 0x2, 0x8, 0x20000
_estado = {"sonando": False, "listo": None}


EVENTO_BL3 = "/Game/Audio/Events/Music/Mus_Menu/_TEMP/WE_Mus_Menu_Map_Start.WE_Mus_Menu_Map_Start"


_cache: list[Any] = [None]  # WeakPointer to the menu's music component


def _componente_bl3() -> Any:
    c = _cache[0]() if _cache[0] is not None else None
    if c is not None:
        return c
    for m in unrealsdk.find_all("OakMusicProvider", exact=False):
        if "BP_Mus_MainMenu" in m.Class.Name and not m.Name.startswith("Default__"):
            _cache[0] = WeakPointer(m.MusicAudioComponent)
            return m.MusicAudioComponent
    return None


def callar_bl3() -> None:
    try:
        c = _componente_bl3()
        if c is not None and c.IsPlaying():
            c.StopAll()
    except Exception as e:  # noqa: BLE001
        log(f"ERROR stopping BL3 music: {e!r}")


def devolver_bl3() -> None:
    try:
        c = _componente_bl3()
        if c is not None and not c.IsPlaying():
            c.PostWwiseEvent(unrealsdk.find_object("WwiseEvent", EVENTO_BL3), 0)
    except Exception as e:  # noqa: BLE001
        log(f"ERROR restoring BL3 music: {e!r}")


def tocar(forzar: bool = False) -> None:
    if _estado["sonando"] or not (forzar or op_activo.value):
        return
    if _estado["listo"] is None:
        try:
            _estado["listo"] = preparar()
        except Exception as e:  # noqa: BLE001
            log(f"ERROR preparing music: {e!r}")
            _estado["listo"] = False
    if not _estado["listo"]:
        return
    callar_bl3()
    ctypes.windll.winmm.PlaySoundW(str(WAV), None, SND_FILENAME | SND_ASYNC | SND_LOOP | SND_NODEFAULT)
    _estado["sonando"] = True


def parar(volver: bool = False) -> None:
    if _estado["sonando"]:
        ctypes.windll.winmm.PlaySoundW(None, None, 0)
        _estado["sonando"] = False
        if volver:
            devolver_bl3()


# The menu can restart its own music (e.g. after the options screen): keep it quiet.
_vigia = {"t": 0.0}


@hook("/Script/Engine.Actor:ReceiveTick", Type.POST)
def _tick(*_: Any) -> None:
    if not _estado["sonando"]:
        return
    ahora = time.monotonic()
    if ahora - _vigia["t"] < 1.0:
        return
    _vigia["t"] = ahora
    callar_bl3()


def _en_menu(pc: Any) -> bool:
    try:
        ruta = pc._path_name()
    except Exception:  # noqa: BLE001
        return False
    return "menumap" in ruta.lower() or "mainmenu" in ruta.lower()


@hook("/Script/Engine.PlayerController:ClientRestart", Type.POST)
def _cambio_de_mapa(obj: Any, *_: Any) -> None:
    _cache[0] = None
    if _en_menu(obj):
        tocar()
    else:
        parar()


def _al_cambiar(_op: Any, valor: bool) -> None:
    if not mod.is_enabled:
        return
    if not valor:
        parar(volver=True)
    else:
        _al_activar(forzar=True)


op_activo = BoolOption("Play BL1 menu music", True, "Yes", "No", on_change=_al_cambiar,
                       description="Plays the Borderlands 1 main menu music in the main menu.")


def _al_activar(forzar: bool = False) -> None:
    for pc in unrealsdk.find_all("OakPlayerController", exact=False):
        if not pc.Name.startswith("Default"):
            if _en_menu(pc):
                tocar(forzar)
            return


mod = build_mod(options=[op_activo], hooks=[_cambio_de_mapa, _tick], on_enable=_al_activar, auto_enable=True,
                on_disable=lambda: parar(volver=True))
