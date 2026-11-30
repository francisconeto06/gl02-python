import numpy as np
import pytest
from gl02.stations import DATA,lookup
from gl02.observations import load_observations,ranked_kt,paired,legacy_hist,gaussian_mixture,clean

@pytest.mark.parametrize('year,days',[(2019,365),(2020,366)])
def test_original_binary(year,days):
    obs=load_observations(DATA/'observations'/f'GxGL{year}sites01a20.bin',year,30403)
    assert obs.values.shape==(days,100)
    assert obs.header[0]==30403
    np.testing.assert_allclose(obs.t_hourly,np.arange(24))
    np.testing.assert_allclose(obs.t_gl,np.arange(8,24,.25))
    kt,rank=ranked_kt(obs)
    assert np.all(np.diff(kt[rank])<=0)
    if year==2020: assert rank[0]+1==265 and kt[rank[0]]==pytest.approx(.7600961983411424)


def test_filter_and_histogram():
    np.testing.assert_array_equal(clean(np.array([-999.,0,401,100]),400),[0,0,0,100])
    x,y,d,bad,ok=paired(np.array([0,100,120,200]),np.array([1,110,0,220]))
    np.testing.assert_array_equal(d,[10,20]); assert ok.sum()==2
    centers,f=legacy_hist(np.array([-100,-2.5,0,100])); assert f.sum()==4 and f[0]==1 and f[-1]==1
    w,g1,g2=gaussian_mixture(centers,f,0,20); assert .1<=w<=.95


def test_catalog():
    row=lookup(DATA/'geography/AListaUnicaCompleta_202506A.txt',29968)
    np.testing.assert_allclose(row[:4],[29968,-22.66,-45,586])
