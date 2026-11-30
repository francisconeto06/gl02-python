import json
import matplotlib
matplotlib.use('Agg')
from gl02.calculate import main as calculate
from gl02.visualize import main as visualize


def test_independent_programs(tmp_path):
    c=tmp_path/'calcs'; v=tmp_path/'figs'
    calculate(['--date','2020-09-21','--station','30403','--pressure','950','--water','2.5','--weighted-pressure','800','--output',str(c)])
    file=c/'gl02_30403_20200921.csv'
    assert file.exists() and not list(c.glob('*.png'))
    assert json.loads(file.with_suffix('.json').read_text())['atmosphere_source']=='manual'
    visualize(['--mode','cycle','--clear-sky',str(file),'--overlay','--year','2020','--station','30403','--output',str(v)])
    assert (v/'ciclo_gl02.png').stat().st_size>0 and not list(v.glob('*.csv'))
