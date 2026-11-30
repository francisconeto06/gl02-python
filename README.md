# GL0.2 — modelo de céu claro e visualização em Python

Migração dos programas em GNU Octave fornecidos em `gl02model.zip`. O repositório separa o **cálculo da irradiância solar de céu claro** da **visualização e avaliação dos dados de radiação**, sem alterar deliberadamente a parametrização radiativa do modelo original.

## 1. Estrutura

```text
gl02-python/
├── calcular_ceu_claro.py       # Programa 1: cálculo, sem figuras
├── visualizar_radiacao.py      # Programa 2: análise e figuras
├── src/gl02/
│   ├── model.py               # Geometria solar e transmissividades GL0.2
│   ├── atmosphere.py          # CAMPOSBASE e interpolação bilinear
│   ├── stations.py            # Catálogos e estações
│   ├── observations.py        # Binários GxGL e estatística
│   ├── calculate.py           # Interface do programa 1
│   └── visualize.py           # Interface do programa 2
├── data/
│   ├── config/                # Cartões DvarGL02 e PicGL02 originais
│   ├── geography/             # Catálogos e mapas de contorno
│   ├── observations/          # GxGL 2019/2020 e lista INMET
│   └── CAMPOSBASE/            # Externo; não incluído nem versionado
├── docs/                      # Guia original e notas da migração
├── examples/                  # Execução demonstrativa
├── legacy/octave/             # Fontes originais, referência de auditoria
├── tests/                     # Testes unitários e integração
├── .github/workflows/         # Testes automáticos no GitHub
├── pyproject.toml
└── requirements.txt
```

## 2. Instalação

Python 3.10 ou superior. A partir da raiz do repositório:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

No Windows, a ativação é `.venv\Scripts\activate`. Alternativamente, em um ambiente Conda:

```bash
conda create -n gl02 python=3.11 pip -y
conda activate gl02
python -m pip install -e '.[dev]'
```

A instalação editável mantém os arquivos de dados da raiz disponíveis. Os comandos instalados `gl02-calcular` e `gl02-visualizar` são equivalentes aos dois scripts Python. Este projeto é destinado à execução a partir de um clone/ZIP extraído; não empacota as grandes bases no wheel.

## 3. Programa 1 — cálculo do GL0.2

O programa não usa dados observados e não gera gráficos. É possível escolher um local por ID ou coordenadas.

```bash
python calcular_ceu_claro.py --list-sites
```

### 3.1 Usando os campos climatológicos originais

Organize o caminho externo conforme `fatmosferab.m`:

```text
CAMPOSBASE/
├── Po/PoETA_clim_12.bin
├── O3/ozone_omi_clim_12.bin
├── W2/aguaPrecs.12.nc
└── PMEDIA/presMedia.12.nc
```

Os nomes mudam conforme o mês (01–12). Os quatro campos não estavam no material recebido. A interpolação usa o cartão `data/config/PicGL02.txt`, substituível com `--pic`. Para o dia 15/12/2024 e Cachoeira Paulista (ID 29968):

```bash
python calcular_ceu_claro.py \
  --date 2024-12-15 --station 29968 \
  --camposbase /caminho/para/CAMPOSBASE \
  --output outputs/clear_sky
```

### 3.2 Usando parâmetros explícitos — exemplo demonstrativo

Os valores abaixo são os valores de referência do cartão Dvar, não medições de Cachoeira Paulista nesse dia.

```bash
python calcular_ceu_claro.py \
  --date 2024-12-15 --station 29968 \
  --pressure 950 --water 2.5 --weighted-pressure 800 \
  --ozone 0.217 --reflectance 0.09 \
  --output outputs/clear_sky
```

Para coordenadas livres, substitua `--station 29968` por `--lat -22.66 --lon -45.0 --altitude 586`. O ID refere-se à primeira coluna do catálogo, não ao número da lista. Pressão em hPa, água precipitável em g/cm² (1 g/cm² = 10 kg/m²), ozônio em cm-atm, altitude em metros, refletância adimensional. Sem CAMPOSBASE, os três parâmetros de pressão, água e pressão ponderada são obrigatórios. Não há substituição automática por climatologia fictícia.

### 3.3 Saídas

`gl02_29968_20241215.csv` e `gl02_29968_20241215.json`.

| Coluna CSV | Significado | Unidade |
|---|---|---|
| utc_hour | Hora UTC decimal | h |
| mu0 | Cosseno do ângulo zenital solar, zero à noite | 1 |
| toa_wm2 | Irradiância horizontal no topo da atmosfera | W/m² |
| uvnir_wm2 | Componente espectral UV–VIS–NIR | W/m² |
| irs_wm2 | Componente espectral IRS | W/m² |
| global_wm2 | Soma UV–VIS–NIR e IRS | W/m² |

As componentes são espectrais, **não** são as componentes direta e difusa. O JSON guarda a data, local, parâmetros atmosféricos, origem dos parâmetros, fatores astronômicos, nascer/pôr do Sol e contagem de IRS negativos. Por padrão conserva-se a grade UTC 1–24 h com passo 0,5 h e os dois horários solares adicionados, conforme Octave. Horários fora do dia UTC não são normalizados. Os arquivos de um mesmo local/data são sobrescritos; use diretórios distintos para comparar cenários.

## 4. Programa 2 — visualização independente

O visualizador lê os binários originais e/ou a saída CSV + JSON do programa 1. Não chama o núcleo numérico para gerar irradiância. Os gráficos são salvos em PNG, por padrão em `outputs/figures/`; use `--show` para exibir em uma sessão gráfica. Para execução no servidor, use `MPLBACKEND=Agg`.

### 4.1 GL0.2 isolado (não requer os binários GxGL)

```bash
python visualizar_radiacao.py --mode cycle \
  --clear-sky outputs/clear_sky/gl02_29968_20241215.csv
```

### 4.2 Observações e GL1.2 (2019 ou 2020)

```bash
python visualizar_radiacao.py --list-sites
python visualizar_radiacao.py --mode all --year 2020 --station 30403 \
  --gaussian-peaks 0 20 --output outputs/figures/30403_2020
```

Os centros de 0 e 20 W/m² são exemplos para o ajuste com duas gaussianas, não estimativas automáticas. O ajuste de duas gaussianas é opcional e tem os desvios-padrão fixados em 10 W/m², conforme fonte.

| Modo | Produtos |
|---|---|
| annual | Ciclo anual de Go, G e Kt; ranking CSV dos dez maiores Kt e dois painéis de quatro ciclos |
| compare | Dispersão diária, histograma de desvios, estatísticas JSON, ajuste de gaussianas (se solicitado) |
| cycle | Figura do GL0.2 lido de CSV/JSON, com sobreposição opcional |
| map | Mapa das 20 estações e do conjunto INMET 2019 |
| regional-map | Três mapas dos locais disponíveis para o GL0.2 |
| atmosphere | Mapas dos quatro campos climatológicos externos em torno de uma estação |
| all | annual, compare, map e, se CSV indicado, cycle com sobreposição |

```bash
python visualizar_radiacao.py --mode regional-map --station 29968
python visualizar_radiacao.py --mode atmosphere --station 29968 \
  --month 12 --camposbase /caminho/para/CAMPOSBASE
```

### 4.3 Comparação de céu claro GL0.2 x INMET x GL1.2

O maior Kt de Porto Alegre (30403) no binário de 2020 ocorre em 21/09/2020 (dia 265; Kt ≈ 0,7601). O ranking é um indicador de possíveis dias de céu claro, não uma classificação definitiva de ausência de nuvens.

```bash
python visualizar_radiacao.py --mode annual --year 2020 --station 30403
python calcular_ceu_claro.py --date 2020-09-21 --station 30403 \
  --pressure 950 --water 2.5 --weighted-pressure 800
python visualizar_radiacao.py --mode cycle --year 2020 --station 30403 \
  --date 2020-09-21 --overlay \
  --clear-sky outputs/clear_sky/gl02_30403_20200921.csv
```

Substitua os parâmetros demonstrativos pelos reais antes da avaliação científica. A sobreposição verifica a estação e o ano/data (se explicitada) do resultado GL0.2. Use `--binary` para indicar outro arquivo de mesmo formato e `--data-dir` para outra raiz de dados.

## 5. Testes e fidelidade científica

```bash
MPLBACKEND=Agg python -m pytest -q
```

Os testes verificam a geometria, equações escalares versus implementação vetorizada, binários enviados, interpolação em campos sintéticos, catálogo e comunicação entre os dois programas. Os testes não constituem uma validação contra a execução do Octave. Veja `docs/migracao.md` para diferenças, pressupostos e limitações.

## 6. Publicação no GitHub

Crie um repositório vazio chamado `gl02-python` em sua conta/organização GitHub. Na raiz do projeto:

```bash
git init -b main
git add .
git commit -m "Migra GL0.2 e visualizacao de Octave para Python"
git remote add origin https://github.com/SEU_USUARIO/gl02-python.git
git push -u origin main
```

Substitua `SEU_USUARIO` pelo usuário/organização. Recomenda-se criar inicialmente um repositório privado: o ZIP fornecido não continha licença de distribuição. Confirme autorização institucional e de terceiros para publicar fontes, catálogo, mapas, binários e guia original; defina a licença aprovada antes de tornar o repositório público. Não foi atribuída autoria ou licença nova. Não inclua os campos externos ou resultados operacionais no Git sem revisar permissões.

## 7. Referência de origem

A pasta `legacy/octave/` contém os scripts recebidos. `docs/GuiaGL12xGxGL02.pdf` é o guia fornecido pelo usuário, preservado sem edição. Esta migração não substitui a documentação científica original.
