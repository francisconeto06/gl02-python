import numpy as np
import pytest
import xarray as xr
from gl02.atmosphere import sample_atmosphere,field_specs
from gl02.stations import DATA


def test_original_pic():
    specs=field_specs(DATA/'config/PicGL02.txt')
    assert [tuple(x[1:3]) for x in specs]==[(641,601),(180,360),(361,576),(361,576)]


def test_synthetic_fields(tmp_path):
    # Grades pequenas de 2x3 para testar Fortran, inversão de O3 e interpolação.
    for d in ['Po','O3','W2','PMEDIA']: (tmp_path/d).mkdir()
    pic=tmp_path/'pic.txt'
    np.savetxt(pic,np.array([[1,2,3,0,1,1,0,2,1,0],[.001,2,3,1,0,-1,0,2,1,0],[.01,2,3,0,1,1,0,2,1,0],[.01,2,3,0,1,1,0,2,1,0]]).ravel())
    np.array([[900,920,940],[940,960,980]],dtype='<i2').ravel(order='F').tofile(tmp_path/'Po/PoETA_clim_01.bin')
    np.array([[-300,-320,-340],[-200,-220,-240]],dtype='<i2').ravel(order='F').tofile(tmp_path/'O3/ozone_omi_clim_01.bin')
    xr.Dataset({'water':(('lat','lon'),[[1.,2.,3.],[3.,4.,5.]])},coords={'lat':[0,1],'lon':[0,1,2]}).to_netcdf(tmp_path/'W2/aguaPrecs.01.nc',engine='scipy')
    xr.Dataset({'pressure':(('lon','lat'),[[700.,800.],[800.,900.],[900.,1000.]])},coords={'lat':[0,1],'lon':[0,1,2]}).to_netcdf(tmp_path/'PMEDIA/presMedia.01.nc',engine='scipy')
    a=sample_atmosphere(tmp_path,1,.5,.5,pic)
    assert a.pressure_hpa==pytest.approx(930); assert a.ozone_cmatm==pytest.approx(.26)
    assert a.water_gcm2==pytest.approx(2.5); assert a.weighted_pressure_hpa==pytest.approx(800)


def test_missing(tmp_path):
    with pytest.raises(FileNotFoundError,match='PoETA_clim_01'):
        sample_atmosphere(tmp_path,1,0,0,DATA/'config/PicGL02.txt')
