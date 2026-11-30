"""Catálogo e metadados dos locais dos programas Octave."""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
IDS = (30403,30414,30423,30427,30468,30204,30231,30544,30275,30334,
       30353,30312,30351,30229,30372,30223,30451,30396,30780,30456)
LOCAL_IDS = (801,802,803,804,809,826,840,879,807,821,835,823,820,705,716,725,713,726,744,728)
NAMES = ('PAlegre','RGrande','SMaria','Santana Liv.','Uruguaiana','Alegrete',
         'Bento Goncalves','Canela','Curitiba','J. Tavora','Maringa','I. Martins',
         'Marechal Rondon','Bauru','Ourinhos','Avare','Sorocaba','Piracicaba',
         'Braganca Paulista','Taubate')
CYCLE_IDS = (29000,29002,29005,29027,29004,33741,29023,33745,33748,33706,
29101,29100,29103,29104,29106,29254,29256,29252,29255,29251,29701,29703,
29707,29709,29711,30403,30288,29968,30234,30393,30290,29167,29907,29905,
30229,29055,29042,29279,29280,29292,29293,29291,29254,30332,33742,33748)
CYCLE_NAMES = ('Lujan','BAires','Salta','ElRosal','SMTucuman','Pilar','LaQuiaca','Neuquen',
'CRivadavia','Reconquista','Uyuni','Potosi','LaPaz','SCruzSierra','Coroico','Arica',
'Copiapo','Valparaiso','Valdivia','PMontt','Huancayo','Arequipa','Lima','Abancay',
'Ayaviri','PAlegre','Florianopolis','CPaulista','Brasilia','Petrolina','Fortaleza',
'Manacapuru','Cuiaba','RBranco','Bauru','ColalaodelValle','LasNubes','Camar',
'AltosLaPortada','LlutaBajo','LlutaMedio','LlutaAlto','Arica','JPessoa','Mendoza','CRivadavia')

def catalog(path):
    return np.loadtxt(path, comments='%', usecols=(0,1,2,3,4), encoding='latin1')

def lookup(path, station_id):
    rows = catalog(path)
    matches = rows[rows[:,0] == station_id]
    if len(matches) != 1:
        raise ValueError(f'ID {station_id}: {len(matches)} registros em {path}')
    return matches[0]

def name_for(station_id):
    if station_id in IDS:
        return NAMES[IDS.index(station_id)]
    if station_id in CYCLE_IDS:
        return CYCLE_NAMES[CYCLE_IDS.index(station_id)]
    return str(station_id)
