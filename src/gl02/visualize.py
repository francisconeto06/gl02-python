"""Programa 2: visualização independente de observações e resultados CSV GL0.2."""
import argparse
import csv
import json
from datetime import date,timedelta
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from .stations import DATA, IDS, NAMES, LOCAL_IDS, CYCLE_IDS,CYCLE_NAMES, catalog, lookup,name_for
from .observations import (load_observations,clean,ranked_kt,paired,interval_fit,
                           mean_std,octave_round,legacy_hist,gaussian_mixture)


def save(fig, out, name):
    path=out/(name+'.png'); fig.tight_layout(); fig.savefig(path,dpi=160)
    print(path)


def format_stats(d):
    m,s=octave_round(np.array(mean_std(d)))
    return f'{m:.0f} ± {s:.0f}'


def compare(obs,year,label,out,peaks):
    a=clean(obs.values,400) # inclusive colunas subdiárias: comportamento legado
    g,gl,glc=a[:,0],a[:,1],a[:,2]
    x,y,d,bad,_=paired(g,gl)
    xc,yc,dc,bc,ok=paired(g,glc)
    gx,gy,slope=interval_fit(x[~bad],y[~bad])
    n=(a[:,28:92]>0).sum(axis=1)[ok]
    fig,ax=plt.subplots(2,1,figsize=(7,10))
    ax[0].scatter(x,y,s=9,c='k',marker='s',label='Dados')
    ax[0].scatter(x[bad],y[bad],s=15,c='m',marker='s',label='Outlier')
    ax[0].scatter(gx,gy,s=20,c='r',marker='s',label='Classes de 50 W/m²')
    if np.isfinite(slope): ax[0].plot([0,400],[0,400*slope],'r-',label=f'GL = {slope:.3f} G')
    ax[0].text(.03,.96,f'{label}\nTodos: {format_stats(d)}\nFiltrados: {format_stats(d[~bad])}',transform=ax[0].transAxes,va='top')
    if np.isfinite(slope) and slope!=0:
        ax[0].text(.03,.76,f'GL/a − G: {format_stats(y[~bad]/slope-x[~bad])}',transform=ax[0].transAxes)
    for lo,hi,col in [(0,20,'k'),(20,30,'c'),(30,40,'b'),(40,65,'y')]:
        mask=(n>=lo)&(n<hi)
        ax[1].scatter(xc[mask],yc[mask],s=12,c=col,marker='s',edgecolors='k',linewidths=.3,label=f'{lo}–{hi-1} imagens' if lo else '<20 imagens')
    ax[1].scatter(xc[bc],yc[bc],s=15,c='m',marker='s',label='Outlier')
    ax[1].text(.03,.96,f'Todos: {format_stats(dc)}\nFiltrados: {format_stats(dc[~bc])}',transform=ax[1].transAxes,va='top')
    for axis,title,ylabel in zip(ax,[f'Médias diárias — {year}','Ciclo diário integrado'],['GL1.2 (W/m²)','GL ciclo (W/m²)']):
        axis.plot([0,400],[0,400],'k--',lw=.8); axis.set(xlim=(0,400),ylim=(0,400),xlabel='G observado (W/m²)',ylabel=ylabel,title=title); axis.grid(alpha=.25); axis.legend(loc='lower right',fontsize=8)
    save(fig,out,'comparacao_diaria')
    centers,freq=legacy_hist(d)
    fig,ax=plt.subplots(figsize=(8,5)); ax.bar(centers,freq,width=4.7,color='c',label='Frequência')
    m,s=mean_std(d)
    subset=d[np.abs(d-m)<=2*s]
    for sample,col,legend in [(d,'gray','Todos'),(subset,'b','±2σ (não arredondado)')]:
        mm,ss=mean_std(sample)
        if np.isfinite(ss) and ss>0:
            ax.plot(centers,len(sample)*5*np.exp(-((centers-mm)/ss)**2/2)/(ss*np.sqrt(2*np.pi)),color=col,marker='s',label=f'{legend}: {format_stats(sample)}')
    ax.set(title=f'Distribuição de GL − G — {label}, {year}',xlabel='Desvio (W/m²)',ylabel='Frequência'); ax.legend(); ax.grid(alpha=.2); save(fig,out,'histograma_desvios')
    if peaks is not None:
        f=(np.r_[0,freq]+np.r_[freq,0])[1:]/2
        w,g1,g2=gaussian_mixture(centers,f,*peaks)
        fig,ax=plt.subplots(figsize=(8,5)); ax.bar(centers,f,width=4.7,color='c',label='Frequência suavizada'); ax.plot(centers,w*g1,'r--'); ax.plot(centers,(1-w)*g2,'r--'); ax.plot(centers,w*g1+(1-w)*g2,'b-',label=f'Mistura: fi={w:.2f}'); ax.set(title=f'Duas gaussianas — {label}, {year}',xlabel='Desvio (W/m²)',ylabel='Frequência'); ax.legend(); ax.grid(alpha=.2); save(fig,out,'duas_gaussianas')
    stats={'gl12':{'n':len(d),'mean_std':mean_std(d),'filtered_mean_std':mean_std(d[~bad]),'outliers':int(bad.sum()),'slope':slope},'glcycle':{'n':len(dc),'mean_std':mean_std(dc),'filtered_mean_std':mean_std(dc[~bc]),'outliers':int(bc.sum())}}
    def safe(v):
        if isinstance(v,dict): return {k:safe(x) for k,x in v.items()}
        if isinstance(v,(tuple,list)): return [safe(x) for x in v]
        if isinstance(v,float) and not np.isfinite(v): return None
        return v
    (out/'estatisticas.json').write_text(json.dumps(safe(stats),indent=2),encoding='utf-8')


def plot_observed(ax,obs,index):
    a=clean(obs.values)
    ax.plot(obs.t_hourly-.5,a[index,4:28],'ks',ms=3,label='INMET')
    ax.step(obs.t_hourly-1,a[index,4:28],where='post',c='gray',lw=.8)
    ax.plot(obs.t_gl,a[index,28:92],'rs',ms=3,label='GL1.2')
    ax.set(xlim=(0,24),xlabel='UTC (h)',ylabel='Irradiância (W/m²)'); ax.grid(alpha=.25)


def annual(obs,year,label,out):
    kt,rank=ranked_kt(obs); top=rank[:10]; a=clean(obs.values); days=np.arange(1,len(a)+1)
    with (out/'ranking_kt.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['rank','day_of_year','date','kt']); w.writerows((j,i+1,(date(year,1,1)+timedelta(days=int(i))).isoformat(),kt[i]) for j,i in enumerate(top,1))
    fig,ax=plt.subplots(figsize=(11,5)); ax.plot(days,a[:,3],'m-',label='Go TOA'); ax.plot(days,a[:,0],'k-',label='G superfície'); ax.set(xlabel='Dia do ano',ylabel='Irradiância média diária (W/m²)',title=f'Ciclo anual — {label}, {year}'); ax.grid(alpha=.25)
    other=ax.twinx(); other.plot(days,kt,'b-',lw=.9,label='Kt'); other.scatter(top+1,kt[top],marker='s',c='c',edgecolors='k',s=18,label='10 maiores Kt'); other.set_ylabel('Kt (adimensional)'); lines=ax.get_lines()+other.get_lines(); ax.legend(lines+[other.collections[0]],[l.get_label() for l in lines]+['10 maiores Kt'],loc='best'); save(fig,out,'ciclo_anual')
    for group,positions in enumerate(((0,1,2,3),(4,6,7,9)),1):
        fig,axes=plt.subplots(2,2,figsize=(11,7)); fig.suptitle(f'Candidatos a céu claro — {label}, {year}')
        for ax,j in zip(axes.flat,positions):
            if j>=len(top): ax.set_visible(False); continue
            i=top[j]; plot_observed(ax,obs,i); ax.set_title(f'Rank {j+1} | dia {i+1} | Kt={kt[i]:.3f}'); ax.legend(fontsize=8)
        save(fig,out,f'ciclos_diarios_rank_{group}')
    return rank


def clear_sky(csvpath,out,obs=None,year=None,station_id=None,selected_date=None):
    meta_path=csvpath.with_suffix('.json')
    meta=json.loads(meta_path.read_text(encoding='utf-8'))
    day=date.fromisoformat(meta['date'])
    a=np.genfromtxt(csvpath,delimiter=',',names=True,encoding='utf-8')
    if obs is not None:
        if day.year!=year or (selected_date is not None and day!=selected_date): raise ValueError('Data do CSV GL0.2 não coincide com a seleção.')
        if meta['station_id']!=station_id: raise ValueError('ID do CSV GL0.2 não coincide com a estação selecionada.')
    fig,ax=plt.subplots(figsize=(10,6))
    for col,label,color in [('toa_wm2','TOA','m'),('global_wm2','GL0.2 global','k'),('uvnir_wm2','UVNIR','c'),('irs_wm2','IRS','g')]:
        ax.plot(a['utc_hour'],a[col],color=color,marker='s',ms=2.5,label=label)
    if meta['sunrise_sunset_utc'] is not None: ax.scatter(meta['sunrise_sunset_utc'],[0,0],c='r',marker='s',label='Nascer/pôr')
    if obs is not None: plot_observed(ax,obs,(day-date(year,1,1)).days)
    atm=meta['atmosphere']; note=(f"Lat {meta['latitude']:.3f}° | Lon {meta['longitude']:.3f}°\n"
        f"Psup {atm['pressure_hpa']:.2f} hPa | Pmed {atm['weighted_pressure_hpa']:.2f} hPa\n"
        f"w {atm['water_gcm2']:.3f} g/cm² | Rs {atm['min_reflectance']-.03:.3f}\n"
        f"Origem: {'parâmetros manuais' if meta['atmosphere_source']=='manual' else 'CAMPOSBASE'}")
    ax.text(.02,.98,note,transform=ax.transAxes,va='top',fontsize=9,bbox={'facecolor':'white','alpha':.85,'edgecolor':'none'})
    ax.set(title=f"GL0.2 — {meta['name']} — {day}",xlabel='UTC decimal (h)',ylabel='Irradiância (W/m²)',xlim=(min(0,float(a['utc_hour'].min())),max(24,float(a['utc_hour'].max())))); ax.grid(alpha=.25); ax.legend(loc='upper right',fontsize=8); save(fig,out,'ciclo_gl02')


def station_map(geography,observations,out,selected):
    coast=np.loadtxt(geography/'Americas0.txt'); rows=catalog(geography/'AListaUnicaCompleta_202506.txt'); ids=np.loadtxt(observations/'GL2019INMET.txt',max_rows=1)[4:]
    fig,ax=plt.subplots(figsize=(8,8)); ax.plot(coast[:,0],coast[:,1],c='gray',lw=.6)
    subset=rows[np.isin(rows[:,0],ids)]; ax.scatter(subset[:,2],subset[:,1],s=9,c='k',label='INMET 2019')
    for i,sid in enumerate(IDS,1):
        _,lat,lon,*_=lookup(geography/'AListaUnicaCompleta_202506.txt',sid); ax.scatter(lon,lat,c='g' if sid==selected else 'r',marker='s',s=18,label='20 estações' if i==1 else None); ax.annotate(str(i),(lon,lat),xytext=(3,3),textcoords='offset points',fontsize=7)
    ax.set(xlim=(-60,-44),ylim=(-35,-15),xlabel='Longitude (°)',ylabel='Latitude (°)',title='Estações INMET — grupo Sul/Sudeste'); ax.set_aspect('equal'); ax.legend(); ax.grid(alpha=.2); save(fig,out,'mapa_inmet')


def regional_maps(geography,out,selected):
    coast=np.vstack([np.loadtxt(geography/'Americas0.txt'),[[np.nan,np.nan]],np.loadtxt(geography/'Argentina00.txt')]); path=geography/'AListaUnicaCompleta_202506A.txt'
    rows=catalog(path); locations={int(row[0]):row for row in rows}
    for j,(xmin,xmax,ymin,ymax) in enumerate([(-80,-60,-30,-10),(-75,-50,-46,-30),(-70,-32,-32,0)],1):
        fig,ax=plt.subplots(figsize=(9,7)); ax.plot(coast[:,0],coast[:,1],c='gray',lw=.6)
        for i,(sid,name) in enumerate(zip(CYCLE_IDS,CYCLE_NAMES),1):
            if sid not in locations: continue
            _,lat,lon,*_=locations[sid]
            if xmin<lon<xmax and ymin<lat<ymax:
                ax.scatter(lon,lat,c='g' if sid==selected else 'r',s=14); ax.annotate(f'{i:02d} {name}',(lon,lat),xytext=(3,3),textcoords='offset points',fontsize=7)
        ax.set(xlim=(xmin,xmax),ylim=(ymin,ymax),xlabel='Longitude (°)',ylabel='Latitude (°)',title=f'Locais GL0.2 — região {j}'); ax.set_aspect('equal'); ax.grid(alpha=.2); save(fig,out,f'mapa_regiao_{j}')


def atmospheric_maps(base,month,pic,geography,station_id,out):
    from .atmosphere import read_fields
    from scipy.interpolate import RegularGridInterpolator
    _,lat,lon,*_=lookup(geography/'AListaUnicaCompleta_202506A.txt',station_id)
    coast=np.loadtxt(geography/'Americas0.txt'); limits=[(400,1100),(.20,.40),(0,6),(400,1100)]
    for (name,yy,xx,z),(vmin,vmax) in zip(read_fields(base,month,pic),limits):
        fig,ax=plt.subplots(figsize=(8,7)); val=float(RegularGridInterpolator((yy,xx),z)([[lat,lon]])[0]); mesh=ax.pcolormesh(xx,yy,z,shading='auto',cmap='jet',vmin=vmin,vmax=vmax); fig.colorbar(mesh,ax=ax,label=name); ax.contour(xx,yy,z,levels=7,colors='white',linewidths=.6); ax.plot(coast[:,0],coast[:,1],color='gray',lw=.6); ax.scatter(lon,lat,c='white',edgecolors='k',marker='s'); ax.annotate(f'{station_id}: {val:.3f}',(lon,lat),xytext=(5,5),textcoords='offset points'); ax.set(xlim=(lon-5,lon+5),ylim=(lat-5,lat+5),title=f'{name} — mês {month:02d}',xlabel='Longitude (°)',ylabel='Latitude (°)'); save(fig,out,f'campo_{name}')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode',choices=['annual','compare','cycle','map','regional-map','atmosphere','all'],default='all')
    p.add_argument('--year',type=int,default=2020)
    p.add_argument('--station',type=int,help='ID do catálogo; padrão 30403 para análises INMET')
    p.add_argument('--date',type=date.fromisoformat,help='Valida a data do CSV, se informado')
    p.add_argument('--list-sites',action='store_true')
    p.add_argument('--binary',type=Path)
    p.add_argument('--data-dir',type=Path,default=DATA)
    p.add_argument('--clear-sky',type=Path,help='CSV previamente produzido pelo programa de cálculo (requer JSON correspondente)')
    p.add_argument('--overlay',action='store_true',help='Em modo cycle, sobrepõe INMET/GL1.2')
    p.add_argument('--gaussian-peaks',nargs=2,type=float,metavar=('M1','M2'))
    p.add_argument('--camposbase',type=Path); p.add_argument('--month',type=int,choices=range(1,13)); p.add_argument('--pic',type=Path)
    p.add_argument('--output',type=Path,default=Path('outputs/figures')); p.add_argument('--show',action='store_true')
    a=p.parse_args(argv)
    if a.list_sites:
        for i,(sid,lid,name) in enumerate(zip(IDS,LOCAL_IDS,NAMES),1): print(f'{i:02d} {sid} {lid} {name}')
        return
    station=a.station if a.station is not None else 30403
    out=a.output; out.mkdir(parents=True,exist_ok=True)
    obsdir=a.data_dir/'observations'; geo=a.data_dir/'geography'
    obs=None
    if a.mode in ('annual','compare','all') or (a.mode=='cycle' and a.overlay):
        obs=load_observations(a.binary or obsdir/f'GxGL{a.year}sites01a20.bin',a.year,station)
    label=f'{station} — {name_for(station)}'
    if a.mode in ('annual','all'): annual(obs,a.year,label,out)
    if a.mode in ('compare','all'): compare(obs,a.year,label,out,a.gaussian_peaks)
    if a.mode in ('map','all'): station_map(geo,obsdir,out,station)
    if a.mode=='regional-map': regional_maps(geo,out,station)
    if a.mode=='atmosphere':
        if a.camposbase is None or a.month is None: p.error('Modo atmosphere requer --camposbase e --month.')
        atmospheric_maps(a.camposbase,a.month,a.pic or a.data_dir/'config/PicGL02.txt',geo,station,out)
    if a.mode=='cycle' and a.clear_sky is None: p.error('Modo cycle requer --clear-sky.')
    if a.mode in ('cycle','all') and a.clear_sky is not None: clear_sky(a.clear_sky,out,obs,a.year,station,a.date)
    if a.show: plt.show()
    plt.close('all')

if __name__=='__main__': main()
