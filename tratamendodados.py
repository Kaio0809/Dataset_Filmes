import pandas as pd
import numpy as np

filmes = pd.read_csv('dados/filmes.csv', index_col=False)
ests = pd.read_csv('dados/estatisticas_completas.csv')

categoricas = [
    'generos',
    'paises_producao',
    'codigos_paises',
    'idioma_original',
    'diretores',
    'elenco_principal',
    'sinopse',
    'poster_url'
]

numericas = [
    'ano',
    'nota',
    'popularidade',
    'orcamento_usd',
    'bilheteria_usd',
    'duracao_min'
]

for col in filmes.select_dtypes(include=['object', 'string', 'bool']):
    filmes[col] = filmes[col].replace(
        r'(?i)^\s*(false)?\s*$',
        np.nan,
        regex=True
    )

    if pd.api.types.is_bool_dtype(filmes[col]):
        filmes[col] = filmes[col].astype('boolean').replace(False, pd.NA)

print(f'Shape: {filmes.shape}')
filmes.info()
print(f'Describe:\n{filmes.describe()}')

means = ests.groupby('ano')[[
    'orcamento_total',
    'bilheteria_total',
    'quantidade_com_orcamento',
    'quantidade_com_bilheteria'
]].sum()

anos = range(1900, 2027)

medias = {
    'orcamento_usd': (
        means['orcamento_total'] /
        means['quantidade_com_orcamento'].replace(0, np.nan)
    ).reindex(anos),

    'bilheteria_usd': (
        means['bilheteria_total'] /
        means['quantidade_com_bilheteria'].replace(0, np.nan)
    ).reindex(anos)
}
for a in range(1900, 1905):
    medias['bilheteria_usd'][a] = 100000.00

for col in medias:
    medias[col] = medias[col].replace(
        [0, np.inf, -np.inf], np.nan
    )

    medias[col] = medias[col].where(medias[col] > 0)

    anos_faltantes = medias[col].isna()

    medias[col] = (
        medias[col]
        .interpolate(method='linear')
        .ffill()
        .bfill()
    )

    if medias[col].isna().any():
        raise ValueError(f'Não existem médias válidas para {col}')

    print(f'\nMédias interpoladas ou preenchidas para {col}:')

    for ano, media in medias[col][anos_faltantes].items():
        print(f'{ano}: US$ {media:,.2f}')

    medias[col] = medias[col].to_dict()

rng = np.random.default_rng(42)


def heuristica(medias, col, ano):
    media = medias[col][ano]

    r = rng.normal(0, 1/3)

    while not -1 <= r <= 1:
        r = rng.normal(0, 1/3)

    return media * (1 + r)


for col in ['orcamento_usd', 'bilheteria_usd']:
    filmes[col] = pd.to_numeric(
        filmes[col], errors='coerce'
    ).astype(float)

    faltantes = filmes[col].isna() | (filmes[col] == 0)

    filmes[f'{col}_estimado'] = faltantes

    for i in filmes.index[faltantes]:
        ano = filmes.loc[i, 'ano']

        filmes.loc[i, col] = round(
            heuristica(medias, col, ano), 2
        )

    print(f'\n{col}:')
    print(f'Valores estimados: {faltantes.sum()}')
    print(f'Valores nulos restantes: {filmes[col].isna().sum()}')
    print(f'Valores iguais a zero: {(filmes[col] == 0).sum()}')

filmes['lucro'] = filmes['bilheteria_usd'] - filmes['orcamento_usd']
def separar(df, colunas):
    dados = df.copy()

    for col in colunas:
        dados[col] = dados[col].apply(
            lambda x: [v.strip() for v in x.split(',')]
            if isinstance(x, str) else x
        )

    return (dados.explode(colunas).dropna(subset=colunas).drop_duplicates().reset_index(drop=True))


generos = separar(filmes[['id_tmdb', 'generos']],['generos'])

paises = separar(filmes[['id_tmdb', 'paises_producao', 'codigos_paises']],['paises_producao', 'codigos_paises'])

filmes_todos = filmes[[
    'id_tmdb',
    'titulo',
    'data_lancamento',
    'ano',
    'generos',
    'nota',
    'popularidade',
    'orcamento_usd',
    'bilheteria_usd',
    'lucro',
    'duracao_min',
    'codigos_paises',
    'diretores',
    'elenco_principal',
    'sinopse',
    'poster_url'
]]

filmes_todos.to_csv('dados/filmes_completos.csv',index=False, na_rep='')

generos.to_csv('dados/generos.csv', index=False, na_rep='')

paises.to_csv('dados/paises.csv', index=False, na_rep='')

print('\nDATASETS GERADOS')

for nome, df in [
    ('filmes_completos', filmes_todos),
    ('generos', generos),
    ('paises', paises)
]:
    print(f'\n{nome}: {df.shape}')
    print(f'Valores nulos: {df.isna().sum().sum()}')
    print(f'Linhas duplicadas: {df.duplicated().sum()}')

print('\nVALORES NULOS POR COLUNA')
print(filmes_todos.isna().sum())