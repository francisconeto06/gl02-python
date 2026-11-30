"""Programa 1: calcula e exporta o ciclo GL0.2, sem gerar figuras."""
import argparse
import csv
import json
from dataclasses import asdict
from datetime import date
from pathlib import Path
from .stations import DATA, lookup, name_for, CYCLE_IDS, CYCLE_NAMES
from .model import Atmosphere, COLUMNS, daily_cycle, astronomy
from .atmosphere import sample_atmosphere


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--list-sites',action='store_true')
    p.add_argument('--date',type=date.fromisoformat)
    p.add_argument('--station',type=int,help='ID do catálogo, não número da posição')
    p.add_argument('--lat',type=float); p.add_argument('--lon',type=float)
    p.add_argument('--altitude',type=float,help='metros; apenas metadado')
    p.add_argument('--catalog',type=Path,default=DATA/'geography/AListaUnicaCompleta_202506A.txt')
    p.add_argument('--pic',type=Path,default=DATA/'config/PicGL02.txt')
    p.add_argument('--camposbase',type=Path)
    p.add_argument('--pressure',type=float,help='hPa')
    p.add_argument('--water',type=float,help='g/cm²')
    p.add_argument('--weighted-pressure',type=float,help='hPa')
    p.add_argument('--ozone',type=float,help='cm-atm (manual; padrão 0.217)')
    p.add_argument('--reflectance',type=float,default=.09,help='refletância mínima VIS')
    p.add_argument('--output',type=Path,default=Path('outputs/clear_sky'))
    a=p.parse_args(argv)
    if a.list_sites:
        for i,(sid,name) in enumerate(zip(CYCLE_IDS,CYCLE_NAMES),1): print(f'{i:02d} {sid} {name}')
        return
    if a.date is None: p.error('--date é obrigatório')
    if a.station is not None:
        if a.lat is not None or a.lon is not None: p.error('Escolha --station ou --lat/--lon.')
        _,lat,lon,alt,_=lookup(a.catalog,a.station); name=name_for(a.station)
        if a.altitude is not None: alt=a.altitude
    else:
        if a.lat is None or a.lon is None: p.error('Informe --station ou --lat e --lon.')
        lat,lon,alt,name=a.lat,a.lon,a.altitude,'coordenadas'
    manual=(a.pressure,a.water,a.weighted_pressure)
    if a.camposbase:
        if any(v is not None for v in (*manual,a.ozone)): p.error('Não combine parâmetros manuais e CAMPOSBASE.')
        atm=sample_atmosphere(a.camposbase,a.date.month,lat,lon,a.pic,a.reflectance)
        source=str(a.camposbase)
    else:
        if any(v is None for v in manual): p.error('Informe --camposbase ou os três parâmetros --pressure, --water e --weighted-pressure.')
        atm=Atmosphere(*manual, .217 if a.ozone is None else a.ozone,a.reflectance)
        source='manual'
    cycle,events=daily_cycle(a.date,lat,lon,atm)
    a.output.mkdir(parents=True,exist_ok=True)
    loc=str(a.station) if a.station is not None else f'{lat:.5f}_{lon:.5f}'
    path=a.output/f'gl02_{loc}_{a.date:%Y%m%d}.csv'
    with path.open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f); wr.writerow(COLUMNS); wr.writerows(cycle)
    delta,dt,r=astronomy(a.date)
    meta={'date':a.date.isoformat(),'station_id':a.station,'name':name,'latitude':float(lat),
          'longitude':float(lon),'altitude_m':None if alt is None else float(alt),
          'legacy_altitude_km':None if alt is None else (.4 if alt<=0 else float(alt)/1000),
          'atmosphere':asdict(atm),'atmosphere_source':source,'declination_rad':delta,
          'equation_of_time_hours':dt,'distance_factor':r,'sunrise_sunset_utc':events,
          'negative_irs_rows':int((cycle[:,4]<0).sum()),'model':'GL0.2 legacy equations'}
    path.with_suffix('.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(path); print(path.with_suffix('.json'))
    if meta['negative_irs_rows']: print('Aviso: IRS negativo próximo ao horizonte; valor original preservado.')

if __name__=='__main__': main()
