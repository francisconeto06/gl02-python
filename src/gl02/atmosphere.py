"""Leitura dos CAMPOSBASE conforme fatmosferab.m e PicGL02.txt."""
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from .model import Atmosphere


def field_specs(path):
    pic = np.loadtxt(path,comments='%')
    return [pic[i:i+9] for i in (0,10,20,30)]


def read_fields(base, month, config):
    """Gera (nome, latitudes, longitudes, matriz) para os quatro campos.

    Binários int16 little endian (ordem Fortran). NetCDF: valores decodificados,
    sem fator Pic adicional, tal como ncread no código Octave.
    """
    import xarray as xr
    base = Path(base)
    mm = f'{month:02d}'
    paths = (f'Po/PoETA_clim_{mm}.bin',f'O3/ozone_omi_clim_{mm}.bin',
             f'W2/aguaPrecs.{mm}.nc',f'PMEDIA/presMedia.{mm}.nc')
    names = ('pressure_hpa','ozone_cmatm','water_gcm2','weighted_pressure_hpa')
    missing = [str(base/p) for p in paths if not (base/p).is_file()]
    if missing:
        raise FileNotFoundError('Campos climatológicos ausentes:\n'+'\n'.join(missing))
    for i,(name,rel,spec) in enumerate(zip(names,paths,field_specs(config))):
        factor,nl,nc,lat0,lat1,dlat,lon0,lon1,dlon = spec
        nl,nc=int(nl),int(nc)
        lat=lat0+np.arange(nl)*dlat; lon=lon0+np.arange(nc)*dlon
        if not np.isclose(lat[-1],lat1) or not np.isclose(lon[-1],lon1):
            raise ValueError(f'Grade inconsistente em Pic: {rel}')
        if i<2:
            z=np.fromfile(base/rel,dtype='<i2').reshape((nl,nc),order='F')*factor
            if i==1:
                lat=lat[::-1]; z=np.abs(z[::-1,:])
        else:
            var='water' if i==2 else 'pressure'
            with xr.open_dataset(base/rel) as ds:
                da=ds[var].squeeze(drop=True)
                if da.ndim!=2:
                    raise ValueError(f'{rel}: variável {var} deve ter duas dimensões.')
                # xarray lê a ordem em disco; ncread do Octave a inverte.
                if da.shape==(nl,nc): z=da.values
                elif da.shape==(nc,nl): z=da.values.T
                else: raise ValueError(f'{rel}: shape {da.shape}, esperado {(nl,nc)}.')
                # Pic é a referência do Octave. Coordenadas explícitas incompatíveis
                # são rejeitadas para evitar inversão silenciosa da latitude.
                for dim,expected in zip(da.dims,(lat,lon) if da.shape==(nl,nc) else (lon,lat)):
                    if dim in da.coords and not np.allclose(da[dim].values,expected):
                        raise ValueError(f'{rel}: coordenada {dim} não coincide com PicGL02.')
        yield name,lat,lon,np.asarray(z,dtype=float)


def sample_atmosphere(base, month, latitude, longitude, config, min_reflectance=.09):
    values={}
    for name,lat,lon,z in read_fields(base,month,config):
        interp=RegularGridInterpolator((lat,lon),z,bounds_error=True)
        values[name]=float(interp([[latitude,longitude]])[0])
    return Atmosphere(**values,min_reflectance=min_reflectance)
