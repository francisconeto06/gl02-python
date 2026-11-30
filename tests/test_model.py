from datetime import date
import math
import numpy as np
import pytest
from gl02.model import Atmosphere, astronomy, daily_cycle, uvnir_transmission, ir_transmission


def test_astronomy_reference():
    assert astronomy(date(2024,12,15)) == pytest.approx((-0.40530118015340044,.0817791870122021,1.0334046820453449),abs=1e-12)


def test_scalar_transmissions():
    # Avaliação escalar independente da implementação vetorizada.
    atm=Atmosphere(950,2.5,800)
    for mu in (.01,.3,.8):
        eta=.95; z=14.757-22.330*eta+7.7401*eta*eta
        absorb=.342/(1+21.7*mu-3.28*mu*mu)
        rp=(.353+.099*eta)/(1+5.369*eta**(-.860)*mu+(1.309*eta**3-3.530*eta**2+3.216*eta-.915)*mu*mu)
        ra=(.102-.008*z)/(1-.334*mu+.171*mu*mu)
        assert uvnir_transmission(mu,atm)==pytest.approx((1-rp-absorb)/(1-.06*ra))
        for w in (.1,2.5):
            atm2=Atmosphere(950,w,800); wef=w/mu
            ds=(5.32*math.sqrt(wef)*800**.265+30.6+50.5*math.log10(wef)+25.3*math.log10(800)) if wef<1 else (-2.48+91.6*math.log10(wef)+46.9*math.log10(800))
            assert ir_transmission(mu,atm2,568*1.03)==pytest.approx(1-(ds+2.5*w)/(568*1.03))


def test_daily_cycle():
    a,events=daily_cycle(date(2024,12,15),-22.66,-45,Atmosphere(950,2.5,800))
    assert a.shape==(49,6)
    assert events==pytest.approx((8.230296282392912,21.606145343582682))
    assert np.all(np.diff(a[:,0])>=0)
    np.testing.assert_allclose(a[:,5],a[:,3]+a[:,4])
    assert np.all(a[a[:,1]==0,2:]==0)
    assert a[:,5].max()>800


def test_polar_and_bad_inputs():
    atm=Atmosphere(950,2.5,800)
    a,e=daily_cycle(date(2024,12,21),89,0,atm)
    assert e is None and np.all(a[:,1:]==0)
    with pytest.raises(ValueError): Atmosphere(950,0,800)
    with pytest.raises(ValueError): daily_cycle(date(2024,1,1),100,0,atm)


def test_auxiliary_annual():
    from gl02.model import legacy_annual_toa
    a=legacy_annual_toa(2020,0)
    assert a.shape==(366,2)
    np.testing.assert_allclose(a[:,1],np.pi/2)
