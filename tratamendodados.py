import pandas as pd
import numpy as np

url = 'dados/filmes.csv'

filmes = pd.read_csv(url, index_col=False)
ests = pd.read_csv('dados/estatisticas_completas.csv')

print(f'Shape: {filmes.shape}')
filmes.info()
print(f'Describe:\n{filmes.describe()}')

categoricas = [
    'generos', 'paises_producao', 'codigos_paises',
    'idioma_original', 'diretores', 'elenco_principal'
]

numericas = [
    'ano', 'nota', 'numero_votos', 'popularidade',
    'orcamento_usd', 'bilheteria_usd', 'duracao_min'
]

means = pd.DataFrame(ests.groupby('ano')[[
    'orcamento_total',
    'bilheteria_total',
    'quantidade_com_orcamento',
    'quantidade_com_bilheteria'
]].sum())

medias = {
    'orcamento_usd': {ano: means.loc[ano, 'orcamento_total'] / means.loc[ano, 'quantidade_com_orcamento'] for ano in range(1900, 2027)},
    'bilheteria_usd': {ano: means.loc[ano, 'bilheteria_total'] / means.loc[ano, 'quantidade_com_bilheteria'] for ano in range(1900, 2027)}}

rng = np.random.default_rng(42)

def heuristica(medias, col, ano):
    media = medias[col][ano]
    r = rng.normal(0, 1/3)

    while not -1 <= r <= 1:
        r = rng.normal(0, 1/3)

    return media * (1 + r)

for col in ['orcamento_usd', 'bilheteria_usd']:
    for i in range(filmes.shape[0]):
        y = filmes.loc[i, 'ano']
        if filmes.loc[i, col] == 0.0:
            filmes.loc[i, col] = heuristica(medias, col, y)


filmes.to_csv('filmes_completos.csv', index=False)