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

means = ests.groupby('ano')[[
    'orcamento_total',
    'bilheteria_total',
    'quantidade_com_orcamento',
    'quantidade_com_bilheteria'
]].sum()

medias = {
    'orcamento_usd': (
        means['orcamento_total'] /
        means['quantidade_com_orcamento'].replace(0, np.nan)
    ).to_dict(),

    'bilheteria_usd': (
        means['bilheteria_total'] /
        means['quantidade_com_bilheteria'].replace(0, np.nan)
    ).to_dict()
}

rng = np.random.default_rng(42)

def heuristica(medias, col, ano):
    media = medias[col].get(ano, np.nan)

    if not np.isfinite(media) or media <= 0:
        return np.nan

    r = rng.normal(0, 1/3)

    while not -1 <= r <= 1:
        r = rng.normal(0, 1/3)

    return media * (1 + r)

for col in ['orcamento_usd', 'bilheteria_usd']:
    filmes[col] = filmes[col].astype(float)

    faltantes = filmes[col].isna() | (filmes[col] == 0)

    filmes[f'{col}_estimado'] = False

    for i, ano in filmes.loc[faltantes, 'ano'].items():
        valor = heuristica(medias, col, ano)

        filmes.loc[i, col] = valor
        filmes.loc[i, f'{col}_estimado'] = pd.notna(valor)

filmes.to_csv('filmes_completos.csv', index=False)