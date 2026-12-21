"""Reproduz a avaliação amostral do arquivo MapBiomas de 2015."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

NOMES = {3:'Formação florestal',4:'Formação savânica',5:'Mangue',9:'Silvicultura',
         11:'Área úmida',12:'Formação campestre',13:'Outra formação natural não florestal',
         15:'Pastagem',19:'Lavoura temporária',20:'Cana-de-açúcar',21:'Mosaico de usos',
         23:'Praia, duna e areal',24:'Infraestrutura urbana',25:'Outra área não vegetada',
         29:'Afloramento rochoso',30:'Mineração',31:'Aquicultura',32:'Apicum',33:'Rio, lago e oceano'}


def calcular(d):
    classes = sorted(set(d.reference) | set(d.classification))
    matriz = pd.crosstab(d.reference, d.classification).reindex(index=classes, columns=classes, fill_value=0)
    matriz.index.name = 'referencia'
    matriz.columns.name = 'mapa'
    linhas, colunas = matriz.sum(axis=1), matriz.sum(axis=0)
    tp = pd.Series(np.diag(matriz), index=classes)
    produtor = tp / linhas.replace(0, np.nan)
    usuario = tp / colunas.replace(0, np.nan)
    f1 = 2 * tp / (linhas + colunas).replace(0, np.nan)
    metricas = pd.DataFrame({'classe':classes, 'nome':[NOMES.get(c,str(c)) for c in classes],
        'n_referencia':linhas.values, 'n_mapa':colunas.values, 'acertos':tp.values,
        'acuracia_produtor':produtor.values, 'acuracia_usuario':usuario.values,
        'erro_omissao':1-produtor.values, 'erro_comissao':1-usuario.values, 'f1':f1.values})
    metricas['precision'] = metricas.acuracia_usuario
    metricas['recall'] = metricas.acuracia_produtor
    negativos = len(d) - linhas
    fpr = (colunas - tp) / negativos.replace(0, np.nan)
    metricas['fpr_rotulo'] = fpr.values
    metricas['auc_roc_rotulo'] = ((1 + produtor - fpr) / 2).values
    return matriz, metricas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entrada', required=True, type=Path, help='Arquivo XLSX original ou CSV equivalente')
    parser.add_argument('--saida', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    d = pd.read_excel(args.entrada) if args.entrada.suffix.lower() == '.xlsx' else pd.read_csv(args.entrada)
    obrigatorias = {'reference','classification','year','AMOSTRAS','BIOMA','COUNT'}
    if not obrigatorias.issubset(d.columns):
        raise ValueError(f'Colunas ausentes: {sorted(obrigatorias-set(d.columns))}')
    if d[['reference','classification','year']].isna().any().any() or set(d.year) != {2015}:
        raise ValueError('Esperadas classes completas e somente o ano de 2015.')
    for c in ['reference','classification']:
        if not (pd.to_numeric(d[c], errors='raise') % 1 == 0).all():
            raise ValueError('Classes devem ser códigos inteiros.')
        d[c] = d[c].astype(int)
    resultados, figuras = args.saida/'resultados', args.saida/'figuras'
    resultados.mkdir(parents=True, exist_ok=True)
    figuras.mkdir(parents=True, exist_ok=True)
    matriz, metricas = calcular(d)
    matriz.to_csv(resultados/'matriz_confusao.csv')
    metricas.to_csv(resultados/'metricas_classes.csv', index=False, float_format='%.8f')
    medias = []
    for metrica in ['precision','recall','f1']:
        valores = metricas[metrica]
        validos = valores.notna()
        medias.append({'metrica':metrica,'macro':valores[validos].mean(),
            'ponderada_referencia':np.average(valores[validos],weights=metricas.n_referencia[validos]),
            'micro':np.trace(matriz)/len(d),'classes_definidas':int(validos.sum())})
    pd.DataFrame(medias).to_csv(resultados/'medias_metricas.csv',index=False,float_format='%.8f')
    d = d.assign(acerto=d.reference.eq(d.classification))
    biomas = d.groupby('BIOMA', dropna=False).acerto.agg(n='size', acertos='sum', acuracia='mean')
    biomas.to_csv(resultados/'metricas_biomas.csv', float_format='%.8f')
    grupos = []
    for nome, mascara in [('todos',pd.Series(True,index=d.index)),
                           ('marcados_treinamento',d.AMOSTRAS.eq('treinamento')),
                           ('sem_marca_treinamento',~d.AMOSTRAS.eq('treinamento'))]:
        sub = d.loc[mascara]
        grupos.append({'grupo':nome,'n':len(sub),'acertos':int(sub.acerto.sum()),'acuracia':sub.acerto.mean()})
    pd.DataFrame(grupos).to_csv(resultados/'sensibilidade_treinamento.csv',index=False,float_format='%.8f')
    d.groupby('COUNT').acerto.agg(n='size',acertos='sum',acuracia='mean').to_csv(resultados/'metricas_concordancia.csv',float_format='%.8f')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig, ax = plt.subplots(figsize=(10,8))
    normal = matriz.div(matriz.sum(axis=1).replace(0,np.nan),axis=0).fillna(0)
    im = ax.imshow(normal, cmap='YlGnBu', vmin=0, vmax=1)
    ax.set_xticks(range(len(matriz)),matriz.columns,rotation=45)
    ax.set_yticks(range(len(matriz)),matriz.index)
    ax.set(xlabel='Classe no mapa',ylabel='Classe de referência',title='Matriz de confusão · proporção por referência (2015)')
    fig.colorbar(im,ax=ax,label='Fração da referência')
    fig.tight_layout(); fig.savefig(figuras/'matriz_normalizada.png',dpi=160); plt.close(fig)
    fig, ax = plt.subplots(figsize=(10,8))
    y = np.arange(len(metricas))
    ax.barh(y-.18,metricas.acuracia_produtor,height=.35,label='Produtor',color='#167a72')
    ax.barh(y+.18,metricas.acuracia_usuario,height=.35,label='Usuário',color='#df8c37')
    ax.set_yticks(y,[f'{r.classe} · {r.nome} (n={r.n_referencia})' for r in metricas.itertuples()])
    ax.invert_yaxis(); ax.set_xlim(0,1.03); ax.set_xlabel('Acurácia'); ax.set_title('Acurácia por classe · 2015',pad=34)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2)
    fig.tight_layout(); fig.savefig(figuras/'acuracia_classes.png',dpi=160); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8,5))
    for classe in [3,4,15,25,30]:
        r = metricas.loc[metricas.classe.eq(classe)].iloc[0]
        if pd.notna(r.auc_roc_rotulo):
            ax.plot([0,r.fpr_rotulo,1],[0,r.recall,1],marker='o',markersize=3,
                    label=f'{classe} · AUC {r.auc_roc_rotulo:.3f}')
    ax.plot([0,1],[0,1],'--',color='gray',label='Referência aleatória')
    ax.set(xlabel='Taxa de falsos positivos',ylabel='Taxa de verdadeiros positivos',
           title='ROC de rótulos binários · um contra os demais',xlim=(0,1),ylim=(0,1.02))
    ax.legend(loc='lower right'); fig.tight_layout()
    fig.savefig(figuras/'roc_rotulos.png',dpi=160); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8,4.5))
    b = biomas.sort_values('acuracia')
    ax.barh(b.index,b.acuracia,color='#167a72'); ax.set_xlim(0,1.1)
    for i,r in enumerate(b.itertuples()):
        ax.text(r.acuracia+.01,i,f'{r.acuracia:.1%} · n={r.n}',va='center',fontsize=9)
    ax.set(xlabel='Acurácia amostral',title='Concordância por bioma · 2015')
    fig.tight_layout(); fig.savefig(figuras/'acuracia_biomas.png',dpi=160); plt.close(fig)
    print(f'N={len(d)} | acurácia={d.acerto.mean():.4%}')


if __name__ == '__main__':
    main()
