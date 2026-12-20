"""Read numeric NetCDF variables with the system libnetcdf."""
import ctypes as C
from ctypes.util import find_library
import numpy as np
from contextlib import contextmanager

lib = C.CDLL(find_library('netcdf'))
lib.nc_strerror.restype = C.c_char_p

def check(status):
    if status:
        raise ValueError(lib.nc_strerror(status).decode())

@contextmanager
def open_arrays(path):
    fid = C.c_int()
    check(lib.nc_open(str(path).encode(), 0, C.byref(fid)))
    def read(name):
        var, rank = C.c_int(), C.c_int()
        check(lib.nc_inq_varid(fid, name.encode(), C.byref(var)))
        check(lib.nc_inq_varndims(fid, var, C.byref(rank)))
        ids = (C.c_int * rank.value)()
        check(lib.nc_inq_vardimid(fid, var, ids))
        shape = []
        for dim in ids:
            n = C.c_size_t()
            check(lib.nc_inq_dimlen(fid, dim, C.byref(n)))
            shape.append(n.value)
        arr = np.empty(shape, dtype=np.float64)
        check(lib.nc_get_var_double(fid, var, arr.ctypes.data_as(C.POINTER(C.c_double))))
        return arr
    try:
        yield read
    finally:
        check(lib.nc_close(fid))
