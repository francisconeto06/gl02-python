# Registro técnico da migração

## Correspondência dos programas

| Octave | Python |
|---|---|
| ACicloGL02.m | calcular_ceu_claro.py (cálculo) e visualizar_radiacao.py --mode cycle |
| AGLxGCClaro.m | visualizar_radiacao.py --mode annual e --mode cycle --overlay |
| AComparaGxGL.m | visualizar_radiacao.py --mode compare |
| fCicloGL02b.m, fastrododia.m | model.py |
| fDvar.m, fatmosferab.m, fsuperficieb.m | calculate.py, atmosphere.py, Atmosphere |
| fGauss2.m | observations.gaussian_mixture |
| MostraLocais.m, fMostraLocais.m | visualize.station_map |
| fEscolhaLocal.m, fGeo.m | stations.py, visualize.regional_maps |
| fatmosmapa.m | visualize.atmospheric_maps |
| fCicloAnualGo.m | model.legacy_annual_toa (auxiliar, não usada pelo CLI) |

## Convenções preservadas

- Constantes espectrais efetivamente utilizadas em fCicloGL02b: 757 W/m² (UVNIR) e 568 W/m² (IRS); TOA = 1325 × fator de distância × mu0. Não se substituiu por 1361 ou 1365 W/m² do cartão/rotina auxiliar.
- `Soirs` no denominador de Ktirs já recebe correção de distância em fDvar; preservado. Kt UVNIR e IRS são calculados somente para mu0 positivo. IRS pode ficar negativo perto do horizonte; não truncado silenciosamente.
- Rs = refletância mínima − 0,03; padrão 0,09 para refletância mínima. O valor de 0,1 declarado em ACicloGL02 e fDvar não era usado. Pressão de superfície usada diretamente; a estimativa por altitude em fCicloGL02b era calculada e não utilizada. O3 é carregado e registrado mas não participa explicitamente das transmissividades dessa versão; AOD/CO2 também não entram nessas expressões.
- Conversão de pressão binária por 1,3329; ozônio por 1e−5, valor absoluto e inversão da latitude. Para NetCDF, não se aplica manualmente 1e−2 de PicGL02, porque o ramo ncread original não o aplicava. xarray decodifica escala/offset CF quando existentes. A compatibilidade das unidades reais de water e pressure precisa ser verificada quando os arquivos estiverem disponíveis.
- DvarGL02.txt permanece como referência. Em Python, os parâmetros efetivamente usados são nomeados e as constantes da versão fornecida estão em model.py; editar DvarGL02.txt não altera automaticamente o cálculo. PicGL02.txt é lido efetivamente.
- GxGL: float32 little endian, reshape Fortran, 100 colunas e 20 estações, uma linha de cabeçalho mais 365/366 dias. Colunas Octave 1–4: G, GL12, GLcic, Go; 5–28: INMET 24 horas; 29–92: GL 64 horários. A seleção é pelo ID do cabeçalho.
- Para `compare`, valores negativos ou >400 são zerados em toda a matriz, inclusive nas colunas subdiárias. É a regra original, mas pode excluir irradiâncias subdiárias fisicamente válidas e afetar a contagem de imagens. Para `annual` e sobreposição, apenas negativos são zerados. Pares diários >0, média e desvio-padrão amostral arredondados para o critério ±2σ, ajuste pela origem com médias de classes de 50 W/m² com mais de dois pares. O histograma usa centros de −50 a 50 com extremos nas classes externas. Mistura de gaussianas: sigma 10 e pesos 0,10:0,05:0,95.
- Ranking Kt = G/Go, mostrado como adimensional (Octave mostrava Kt ×1000); painéis correspondem às posições 1,2,3,4 e 5,7,8,10 originais. Hora dos pontos INMET = tGh−0,5 e escada = tGh−1, exatamente como o código; o significado temporal desses deslocamentos merece conferência com a documentação/dados originais.

## Adaptações conscientes

1. Caminhos Windows substituídos por pathlib. CLI em vez de input interativo, PNG e tabelas exportados. O visualizador só usa resultados calculados previamente, mesmo no modo de comparação GL0.2.
2. Calendário gregoriano completo em vez de ano divisível por quatro; datas inválidas rejeitadas. Dia/noite polar sem eventos solares inseridos quando não existem. A grade original começa às 1 UTC e não representa uma integração completa de 24 horas para todas as longitudes. Não se calcula média diária de GL0.2 neste programa.
3. Divisão G/Go somente com Go>0, e ranking somente G>0 e Kt finito. Não se interpreta Kt máximo como céu claro comprovado. NaN/inf nos dados de observação são zerados junto aos inválidos, decisão explícita para robustez. Ajustes degenerados podem gerar null nas estatísticas.
4. Seleção de catálogo limitada à primeira coluna (ID); rejeita duplicatas/ausência. Mapas redesenhados com Matplotlib, sem replicar pixel a pixel as anotações e offsets originais. Contornos atmosféricos são aproximados visualmente, não alteram os campos.
5. `legacy_annual_toa` reproduz a expressão original de fCicloAnualGo, que não é a integral diária padrão da irradiância extraterrestre. Não é usada para gerar Go no ranking, que provém do arquivo fornecido. Uma eventual correção deve ser uma mudança científica separada.
6. Leitura NetCDF aceita as duas orientações dimensionais desde que compatíveis com Pic e rejeita coordenadas incompatíveis em vez de inverter silenciosamente. A suposição little endian foi confirmada para GxGL 2019/2020; para CAMPOSBASE é ainda uma hipótese a validar com os arquivos reais.

## O que foi e não foi verificado

- Leitura dos dois binários fornecidos, catálogo e mapas reais; ciclo calculado com parâmetros demonstrativos; gráficos de análise e sobreposição produzidos com sucesso.
- Testes sintéticos de leitura e interpolação dos quatro campos; não há arquivos CAMPOSBASE reais no ZIP. Não se validou o conteúdo ou a unidade desses campos reais.
- Não há executável GNU Octave no ambiente de teste. Não foi possível comparar Python e Octave lado a lado; não se afirma equivalência numérica bit a bit. Para homologação, executar os programas originais com os mesmos parâmetros atmosféricos e comparar as seis colunas e UTCx, inclusive perto do horizonte, em várias latitudes e épocas.
- O PDF original foi preservado como referência, não utilizado como fonte de novas equações.
