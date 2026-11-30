"""Runtime wrapper for pdf2zh/babeldoc adding NumPy 2.x fromstring compatibility."""
import sys
import numpy as np

_orig_fromstring = np.fromstring


def _compat_fromstring(string, dtype=float, count=-1, *, sep="", like=None):
    if sep == "" and isinstance(string, (bytes, bytearray, memoryview)):
        return np.frombuffer(string, dtype=dtype, count=count)
    if like is not None:
        return _orig_fromstring(string, dtype=dtype, count=count, sep=sep, like=like)
    return _orig_fromstring(string, dtype=dtype, count=count, sep=sep)


np.fromstring = _compat_fromstring

if __name__ == "__main__":
    from pdf2zh.pdf2zh import main
    sys.exit(main())
