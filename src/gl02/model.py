"""Núcleo numérico: tradução de fastrododia, fCicloGL02b e transmissividades.

Mantém as convenções espectrais e temporais do Octave, inclusive o fator
Sol–Terra aplicado a Soirs em Dvar e ausência de truncamento de Ktirs.
"""
from dataclasses import dataclass
from datetime import date
import calendar
import numpy as np

COLUMNS = ('utc_hour','mu0','toa_wm2','uvnir_wm2','irs_wm2','global_wm2')

@dataclass(frozen=True)
class Atmosphere:
    pressure_hpa: float
    water_gcm2: float
    weighted_pressure_hpa: float
    ozone_cmatm: float = 0.217
    min_reflectance: float = 0.09

    def __post_init__(self):
        vals = (self.pressure_hpa,self.water_gcm2,self.weighted_pressure_hpa)
        if not np.all(np.isfinite(vals)) or min(vals) <= 0:
            raise ValueError('Pressões e água precipitável devem ser finitas e positivas.')
        if not np.isfinite(self.ozone_cmatm) or self.ozone_cmatm < 0:
            raise ValueError('Ozônio deve ser finito e não negativo.')
        if not 0 <= self.min_reflectance <= 1:
            raise ValueError('Refletância mínima deve estar em [0,1].')


def astronomy(day: date):
    """Declinação (rad), equação do tempo (h) e (D0/D)^2."""
    t = 2*np.pi*(day.timetuple().tm_yday-1)/(365+calendar.isleap(day.year))
    delta = (.006918-.399912*np.cos(t)+.070257*np.sin(t)-.006758*np.cos(2*t)
             +.000907*np.sin(2*t)-.002697*np.cos(3*t)+.00148*np.sin(3*t))
    dt = (.000075+.001868*np.cos(t)-.032077*np.sin(t)-.014615*np.cos(2*t)
          -.040849*np.sin(2*t))*180/(np.pi*15)
    r = 1.00011+.034221*np.cos(t)+.000128*np.sin(t)+.000719*np.cos(2*t)+.000077*np.sin(2*t)
    return float(delta),float(dt),float(r)


def uvnir_transmission(mu, atm):
    eta = atm.pressure_hpa/1000
    z = 14.757-22.330*eta+7.7401*eta**2
    absorb = .342/(1+21.7*mu-3.28*mu**2)
    ar = .353+.099*eta
    br = 5.369*eta**(-.860)
    cr = 1.309*eta**3-3.530*eta**2+3.216*eta-.915
    reflect = ar/(1+br*mu+cr*mu**2)
    ra = (.102-.008*z)/(1-.334*mu+.171*mu**2)
    return (1-reflect-absorb)/(1-(atm.min_reflectance-.03)*ra)


def ir_transmission(mu, atm, soirs):
    w = atm.water_gcm2
    p = atm.weighted_pressure_hpa
    wef = w/mu
    ds1 = 5.32*np.sqrt(wef)*p**.265+30.6+50.5*np.log10(wef)+25.3*np.log10(p)
    ds2 = -2.48+91.6*np.log10(wef)+46.9*np.log10(p)
    return 1-(np.where(wef<1,ds1,ds2)+2.5*w)/soirs


def daily_cycle(day, latitude, longitude, atm):
    """Retorna matriz de seis colunas e horários de nascer/pôr (UTC decimal).

    Grade original 1, 1.5, ..., 24 UTC, acrescida dos dois eventos solares.
    Para dia/noite polar, não insere eventos inexistentes. Não faz módulo 24.
    """
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError('Latitude/longitude fora dos limites geográficos.')
    delta, dt, r = astronomy(day)
    omega = 2*np.pi/24
    lat = np.deg2rad(latitude)
    utc = np.arange(1.,24.01,.5)
    mu = np.maximum(np.cos(delta)*np.cos(lat)*np.cos(omega*(12-utc-longitude/15-dt))
                    +np.sin(delta)*np.sin(lat),0.)
    u = np.zeros_like(mu); ir = np.zeros_like(mu)
    mask = mu>0
    u[mask] = 757*r*mu[mask]*uvnir_transmission(mu[mask],atm)
    ir[mask] = 568*r*mu[mask]*ir_transmission(mu[mask],atm,568*r)
    cosha = -np.tan(delta)*np.tan(lat)
    events = None
    if -1 <= cosha <= 1:
        half = np.arccos(cosha)/omega
        noon = 12-longitude/15-dt
        events = (float(noon-half),float(noon+half))
        utc = np.r_[utc,events]; mu = np.r_[mu,0.,0.]
        u = np.r_[u,0.,0.]; ir = np.r_[ir,0.,0.]
    order = np.argsort(utc,kind='stable')
    return np.column_stack((utc,mu,1325*r*mu,u,ir,u+ir))[order],events


def legacy_annual_toa(year, latitude):
    """Tradução literal de fCicloAnualGo.m (rotina auxiliar não usada nos CLI).

    Retorna Go e H. A expressão original de Go NÃO é apresentada como
    integração diária fisicamente validada; o visualizador usa Go do binário.
    """
    from datetime import timedelta
    lat=np.deg2rad(latitude)
    cl,sl=np.cos(lat),np.sin(lat)
    out=[]
    for i in range(365+calendar.isleap(year)):
        delta,_,r=astronomy(date(year,1,1)+timedelta(days=i))
        cd,sd=np.cos(delta),np.sin(delta)
        h=np.pi/2-np.arctan(-sl*sd/(cl*cd+np.finfo(float).eps))
        go=1361*r/np.pi*(cd*cl+sd*sl*h)
        out.append((go,h))
    return np.asarray(out)
