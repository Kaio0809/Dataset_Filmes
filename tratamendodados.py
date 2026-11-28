import pandas as pd
import numpy as np

url = 'https://raw.githubusercontent.com/Kaio0809/Dataset_Filmes/refs/heads/main/dados/filmes.csv'
filmes = pd.read_csv(url, index_col=False)
ests = pd.read_csv('estatisticas_completas.csv')

print(f'Shape: {filmes.shape}')
print(f'Info: \n{filmes.info()}')
print(f'Describe: \n{filmes.describe()}')

categoricas = ['generos','paises_producao','codigos_paises','idioma_original','diretores','elenco_principal']
numericas = ['ano','nota','numero_votos','popularidade','orcamento_usd','bilheteria_usd','duracao_min']

medias = {'orcamento_usd': {}, 'bilheteria_usd': {}}
means = ests.groupby('ano')['orcamento_total','bilheteria_total','quantidade_com_orcamento','quantidade_com_bilheteria'].agg('sum')

def heuristica(medias, col, ano):
    dados = medias[col]
    media = dados[ano]
    r = np.random.normal(0, 1/3)

    while not -1 <= r <= 1:
        r = np.random.normal(0, 1/3)

    return media * (1 + r)

medias['orcamento_usd'] = {str(ano): means.loc[ano, 'orcamento_total'] / means.loc[ano, 'quantidade_com_orcamento'] for ano in range(1900, 2027)}
medias['bilheteria_usd'] = {str(ano): means.loc[ano, 'bilheteria_total'] / means.loc[ano, 'quantidade_com_bilheteria'] for ano in range(1900, 2027)}

for i in range(filmes.shape[0]):
    fo = filmes.loc[i, 'orcamento_usd']
    fb = filmes.loc[i, 'bilheteria_usd']
    y = filmes.loc[i, 'ano']

    filmes.loc[i, 'orcamento_usd'] = fo if fo != 0.0 else heuristica(medias, 'orcamento_usd',y)
    filmes.loc[i, 'bilheteria_usd'] = fb if fb != 0.0 else heuristica(medias, 'orcamento_usd',y)


