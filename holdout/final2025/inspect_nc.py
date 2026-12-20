from nc_reader import lib,check,C
def metadata(path):
    fid=C.c_int()
    check(lib.nc_open(str(path).encode(),0,C.byref(fid)))
    try:
        count=C.c_int()
        check(lib.nc_inq_nvars(fid,C.byref(count)))
        result={}
        for vid in [-1,*range(count.value)]:
            if vid==-1:
                name='global'
                n=C.c_int();check(lib.nc_inq_natts(fid,C.byref(n)))
            else:
                tag=C.create_string_buffer(257);check(lib.nc_inq_varname(fid,vid,tag));name=tag.value.decode()
                n=C.c_int();check(lib.nc_inq_varnatts(fid,vid,C.byref(n)))
            attrs={}
            for j in range(n.value):
                tag=C.create_string_buffer(257); check(lib.nc_inq_attname(fid,vid,j,tag))
                k=tag.value; ty=C.c_int(); size=C.c_size_t(); check(lib.nc_inq_att(fid,vid,k,C.byref(ty),C.byref(size)))
                if ty.value==2:
                    val=C.create_string_buffer(size.value+1);check(lib.nc_get_att_text(fid,vid,k,val)); value=val.value.decode()
                elif ty.value==12:
                    val=(C.c_char_p*size.value)();check(lib.nc_get_att_string(fid,vid,k,val));value=', '.join(v.decode() for v in val);check(lib.nc_free_string(size.value,val))
                else:
                    val=(C.c_double*size.value)(); check(lib.nc_get_att_double(fid,vid,k,val));value=list(val)
                attrs[k.decode()]=value
            result[name]=attrs
        return result
    finally: check(lib.nc_close(fid))
