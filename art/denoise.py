"""Open Image Denoise, borrowed from Blender's own libraries, for baked light."""
import ctypes
import os
import shutil

import numpy as np

_lib = None


def _load():
    global _lib
    if _lib is None:
        lib = os.path.join(os.path.dirname(os.path.realpath(shutil.which("blender"))), "lib")
        _lib = ctypes.CDLL(os.path.join(lib, "libOpenImageDenoise.so"))
        P, S = ctypes.c_void_p, ctypes.c_size_t
        _lib.oidnNewDevice.restype = P
        _lib.oidnNewDevice.argtypes = [ctypes.c_int]
        _lib.oidnNewFilter.restype = P
        _lib.oidnNewFilter.argtypes = [P, ctypes.c_char_p]
        _lib.oidnSetSharedFilterImage.argtypes = [P, ctypes.c_char_p, P, ctypes.c_int, S, S, S, S, S]
        _lib.oidnSetFilterBool.argtypes = [P, ctypes.c_char_p, ctypes.c_bool]
        _lib.oidnGetDeviceError.argtypes = [P, ctypes.POINTER(ctypes.c_char_p)]
        _lib.oidnGetDeviceError.restype = ctypes.c_int
        for f in ("oidnCommitDevice", "oidnCommitFilter", "oidnExecuteFilter", "oidnReleaseFilter", "oidnReleaseDevice"):
            getattr(_lib, f).argtypes = [P]
    return _lib


def denoise(px, guide=None, kind=b"RT"):
    """px: height x width x 3 light, linear. guide: same size, colours that say what belongs together."""
    L = _load()
    dev = L.oidnNewDevice(1)
    L.oidnCommitDevice(dev)
    src = np.ascontiguousarray(px, dtype=np.float32)
    out = np.zeros_like(src)
    h, w = src.shape[:2]
    f = L.oidnNewFilter(dev, kind)
    msg = ctypes.c_char_p()

    def check(what):
        if L.oidnGetDeviceError(dev, ctypes.byref(msg)):
            raise RuntimeError("%s: %s" % (what, msg.value))
    check("filter")
    L.oidnSetSharedFilterImage(f, b"color", src.ctypes.data, 3, w, h, 0, 0, 0)
    if guide is not None:
        g = np.ascontiguousarray(guide, dtype=np.float32)
        L.oidnSetSharedFilterImage(f, b"albedo", g.ctypes.data, 3, w, h, 0, 0, 0)
    L.oidnSetSharedFilterImage(f, b"output", out.ctypes.data, 3, w, h, 0, 0, 0)
    if kind == b"RT":
        L.oidnSetFilterBool(f, b"hdr", True)
    L.oidnCommitFilter(f)
    check("commit")
    L.oidnExecuteFilter(f)
    check("run")
    L.oidnReleaseFilter(f)
    L.oidnReleaseDevice(dev)
    return out
