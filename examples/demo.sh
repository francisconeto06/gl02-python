#!/usr/bin/env bash
# Executar da raiz após instalar o projeto. Parâmetros demonstrativos do Dvar.
set -euo pipefail
export MPLBACKEND=Agg
python visualizar_radiacao.py --mode all --year 2020 --station 30403 \
  --gaussian-peaks 0 20 --output outputs/demo/analysis
python calcular_ceu_claro.py --date 2020-09-21 --station 30403 \
  --pressure 950 --water 2.5 --weighted-pressure 800 --output outputs/demo/clear_sky
python visualizar_radiacao.py --mode cycle --overlay --year 2020 --station 30403 \
  --date 2020-09-21 --clear-sky outputs/demo/clear_sky/gl02_30403_20200921.csv \
  --output outputs/demo/overlay
