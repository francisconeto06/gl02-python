"""Formato binário GxGL e estatísticas originais de AComparaGxGL.m."""
from dataclasses import dataclass
import calendar
import numpy as np

@dataclass
class Observations:
    header: np.ndarray
    values: np.ndarray

    @property
    def g(self): return self.values[:,0]
    @property
    def gl12(self): return self.values[:,1]
    @property
    def glcycle(self): return self.values[:,2]
    @property
    def go(self): return self.values[:,3]
    @property
    def hourly(self): return self.values[:,4:28]
    @property
    def gl_hourly(self): return self.values[:,28:92]
    @property
    def t_hourly(self): return self.header[4:28]
    @property
    def t_gl(self): return self.header[28:92]


def load_observations(path, year, station_id, endian='<'):
    rows=366+calendar.isleap(year)
    raw=np.fromfile(path,dtype=endian+'f4')
    if raw.size!=rows*100*20:
        raise ValueError(f'{path}: {raw.size} valores; esperado {rows*100*20}.')
    cube=raw.reshape((rows,100,20),order='F')
    idx=np.flatnonzero(cube[0,0,:]==station_id)
    if len(idx)!=1: raise ValueError(f'ID {station_id} não encontrado de forma única no binário.')
    a=cube[:,:,idx[0]].astype(float)
    return Observations(a[0],a[1:])


def clean(values, upper=None):
    a=values.copy()
    invalid=(a<0)|~np.isfinite(a)
    if upper is not None: invalid|=a>upper
    a[invalid]=0
    return a


def ranked_kt(obs):
    a=clean(obs.values)
    kt=np.divide(a[:,0],a[:,3],out=np.full(len(a),np.nan),where=a[:,3]>0)
    valid=np.flatnonzero(np.isfinite(kt)&(a[:,0]>0))
    return kt,valid[np.argsort(kt[valid],kind='stable')[::-1]]


def octave_round(x):
    return np.sign(x)*np.floor(np.abs(x)+.5)


def mean_std(x):
    if len(x)==0: return np.nan,np.nan
    return float(np.mean(x)),float(np.std(x,ddof=1) if len(x)>1 else 0.)


def paired(g,model):
    ok=(g>0)&(model>0)
    x,y=g[ok],model[ok]
    d=y-x
    m,s=octave_round(np.array(mean_std(d)))
    out=(d<m-2*s)|(d>m+2*s)
    return x,y,d,out,ok


def interval_fit(x,y):
    means=[(x[(x>lo)&(x<=lo+50)].mean(),y[(x>lo)&(x<=lo+50)].mean())
           for lo in range(0,400,50) if np.count_nonzero((x>lo)&(x<=lo+50))>2]
    if not means: return np.empty(0),np.empty(0),np.nan
    gx,gy=np.array(means).T
    slope=octave_round(1000*np.dot(gx,gy)/np.dot(gx,gx))/1000
    return gx,gy,float(slope)


def legacy_hist(d):
    centers=np.arange(-50,51,5)
    # Octave hist atribui os extremos às classes externas; empates vão à menor.
    idx=np.searchsorted((centers[1:]+centers[:-1])/2,d,side='left')
    return centers,np.bincount(idx,minlength=len(centers))


def gaussian_mixture(x,f,m1,m2):
    c=f.sum()*(x[1]-x[0])/(np.sqrt(2*np.pi)*10)
    g1=c*np.exp(-((x-m1)/10)**2/2); g2=c*np.exp(-((x-m2)/10)**2/2)
    weights=np.arange(10,96,5)/100
    err=np.mean((f[None,:]-weights[:,None]*g1-(1-weights[:,None])*g2)**2,axis=1)
    return float(weights[np.argmin(err)]),g1,g2
