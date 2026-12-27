"""
Analise exploratoria das reviews de Genshin Impact.

Le o CSV de reviews, limpa, recorta por sentimento e gera as estatisticas e
os graficos. Rode com: python main.py
"""

import os

import pandas as pd

# matplotlib e seaborn sao opcionais: o script calcula tudo com pandas e so
# desenha se eles estiverem instalados. Antes o import era obrigatorio e o
# script morria na primeira linha numa maquina sem eles.
try:
    import matplotlib
    matplotlib.use("Agg")  # sem janela: so salva os arquivos
    import matplotlib.pyplot as plt
    import seaborn as sns
    TEM_GRAFICO = True
except ImportError:
    TEM_GRAFICO = False

# --- caminhos, num lugar so (antes cada to_csv repetia o nome) --------------
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_CSV = os.path.join(AQUI, "GenshinImpact_30Maret2024_MostRelevant_non995.csv")

SAIDA_SIMPLES = os.path.join(AQUI, "filtered_simple.csv")
SAIDA_COMPOSTO = os.path.join(AQUI, "filtered_compound.csv")

# --- constantes do dominio -------------------------------------------------
SENTIMENTO_POSITIVO = "POSITIVE"

# A coluna 'score' NAO e nota de estrelas: e a confianca do modelo de
# sentimento, de 0 a 1, o mesmo numero que aparece dentro da coluna 'result'.
# Por isso um corte de 0.8 nao separa review boa de ruim -- separa review
# com sentimento bem definido de review duvidosa. Ver README.
CORTE_CONFIANCA = 0.8


def carregar(caminho=ARQUIVO_CSV):
    """Le o CSV e devolve o DataFrame."""
    return pd.read_csv(caminho)


def limpar(data):
    """Converte as colunas numericas e remove as linhas sem elas."""
    data = data.copy()
    data["score"] = pd.to_numeric(data["score"], errors="coerce")
    data["thumbsUpCount"] = pd.to_numeric(data["thumbsUpCount"], errors="coerce")
    return data.dropna(subset=["score", "thumbsUpCount"])


def resumo(data):
    """Media, desvio e as contagens que o trabalho pedia."""
    resultado = {
        "linhas": len(data),
        "media_score": data["score"].mean(),
        "desvio_score": data["score"].std(),
        "media_thumbs": data["thumbsUpCount"].mean(),
        "desvio_thumbs": data["thumbsUpCount"].std(),
        "por_sentimento": data.groupby("sentiment").size().to_dict(),
        "media_por_sentimento": data.groupby("sentiment")["score"].mean().to_dict(),
    }
    return resultado


def filtrar(data):
    """Os dois recortes do trabalho."""
    positivas = data[data["sentiment"] == SENTIMENTO_POSITIVO]
    # corte por confianca, nao por nota (ver o comentario em CORTE_CONFIANCA)
    positivas_confiantes = positivas[positivas["score"] >= CORTE_CONFIANCA]
    return positivas, positivas_confiantes


def por_mes(data):
    """
    Reviews por mes.

    A coluna 'at' vem como texto dd/mm/aaaa. Comparar como texto da a ordem
    errada: '31/01/2024' fica DEPOIS de '01/02/2024' alfabeticamente. Por isso
    a conversao para data antes de qualquer conta de tempo.
    """
    datas = pd.to_datetime(data["at"], format="%d/%m/%Y %H:%M", errors="coerce")
    return datas.dt.to_period("M").value_counts().sort_index()


def engajamento(data):
    """
    Quantas pessoas marcaram cada review como util, por sentimento.

    Aqui esta o achado que os graficos originais nao mostravam: a media de
    thumbsUpCount engana, porque a distribuicao tem cauda longa. A mediana
    diz a verdade.
    """
    grupo = data.groupby("sentiment")["thumbsUpCount"]
    return pd.DataFrame({
        "media": grupo.mean(),
        "mediana": grupo.median(),
        "p90": grupo.quantile(0.9),
        "max": grupo.max(),
        "count": grupo.size(),
    })


def desenhar_graficos(data, positivas, positivas_confiantes, meses, engaj):
    """Salva os graficos. Só roda se matplotlib estiver instalado."""
    if not TEM_GRAFICO:
        print("\n[aviso] matplotlib/seaborn nao instalados: pulando os graficos.")
        print("        Instale com: pip install matplotlib seaborn")
        return

    sns.set_theme(style="whitegrid")

    # 1. contagem de reviews por sentimento
    plt.figure(figsize=(8, 4.5))
    sns.countplot(data=data, x="sentiment", hue="sentiment", legend=False)
    plt.title("Reviews por sentimento")
    plt.xlabel("Sentimento")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig(os.path.join(AQUI, "contagem_por_categoria.png"), dpi=130)
    plt.close()

    # 2. confianca media por sentimento -- deixando claro a escala real
    plt.figure(figsize=(8, 4.5))
    medias = data.groupby("sentiment")["score"].mean()
    sns.barplot(x=medias.index, y=medias.values, hue=medias.index, legend=False)
    # a escala real vai de 0.54 a 1.0: mostrar de 0 a 1 esconde a diferenca
    plt.ylim(0, 1)
    plt.title("Confianca media do modelo por sentimento")
    plt.xlabel("Sentimento")
    plt.ylabel("Confianca (0 a 1)")
    plt.tight_layout()
    plt.savefig(os.path.join(AQUI, "media_por_categoria.png"), dpi=130)
    plt.close()

    # 3. o grafico que faltava: dispersao (antes so fazia plt.show e nao salvava)
    plt.figure(figsize=(8, 4.5))
    sns.scatterplot(data=data, x="score", y="thumbsUpCount", hue="sentiment", alpha=0.55)
    plt.yscale("log")  # a cauda vai ate 3601: sem log fica tudo amontoado
    plt.title("Confianca x marcaram como util")
    plt.xlabel("Confianca do modelo (0 a 1)")
    plt.ylabel("Marcaram como util (escala log)")
    plt.tight_layout()
    plt.savefig(os.path.join(AQUI, "dispersao_por_categoria.png"), dpi=130)
    plt.close()

    # 4. novo: reviews ao longo do tempo
    plt.figure(figsize=(8, 4.5))
    meses.plot(kind="bar", color="#4f9d5d")
    plt.title("Reviews por mes")
    plt.xlabel("Mes")
    plt.ylabel("Quantidade")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(AQUI, "reviews_por_mes.png"), dpi=130)
    plt.close()

    # 5. novo: mediana de "util" por sentimento -- o achado principal
    plt.figure(figsize=(8, 4.5))
    engaj["mediana"].plot(kind="bar", color=["#c74b4b", "#4f9d5d"])
    plt.title("Mediana de 'marcaram como util' por sentimento")
    plt.xlabel("Sentimento")
    plt.ylabel("Mediana de marcaram como util")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(AQUI, "engajamento_mediana.png"), dpi=130)
    plt.close()

    print("\nGraficos salvos: contagem_por_categoria.png, media_por_categoria.png,")
    print("dispersao_por_categoria.png, reviews_por_mes.png, engajamento_mediana.png")


def main():
    data = carregar()
    print("Arquivo carregado:", os.path.basename(ARQUIVO_CSV))
    print("Linhas:", len(data), "| Colunas:", len(data.columns))

    limpo = limpar(data)
    print("\nPrimeiras linhas:")
    print(limpo.head())

    r = resumo(limpo)
    print(f"\nLinhas usaveis: {r['linhas']}")
    print(f"Confianca  - media {r['media_score']:.4f} | desvio {r['desvio_score']:.4f}")
    print(f"Marcacoes  - media {r['media_thumbs']:.2f} | desvio {r['desvio_thumbs']:.2f}")

    print("\nReviews por sentimento:")
    for s, n in r["por_sentimento"].items():
        print(f"  {s:<9} {n}")

    print("\nConfianca media por sentimento:")
    for s, v in r["media_por_sentimento"].items():
        print(f"  {s:<9} {v:.6f}")

    positivas, confiantes = filtrar(limpo)
    positivas.to_csv(SAIDA_SIMPLES, index=False)
    confiantes.to_csv(SAIDA_COMPOSTO, index=False)

    print(f"\nPositivas: {len(positivas)}")
    print(f"Positivas com confianca >= {CORTE_CONFIANCA}: {len(confiantes)} "
          f"({len(confiantes) / len(positivas) * 100:.1f}% das positivas)")

    # aviso honesto sobre o que esse corte significa
    negativas = limpo[limpo["sentiment"] != SENTIMENTO_POSITIVO]
    neg_conf = len(negativas[negativas["score"] >= CORTE_CONFIANCA])
    print(f"Negativas com confianca >= {CORTE_CONFIANCA}: {neg_conf} "
          f"({neg_conf / len(negativas) * 100:.1f}% das negativas)")
    print("  -> o corte separa CONFIANCA, nao qualidade: quase tudo passa.")

    # protecao: um filtro que nao casa nada estava passando silenciosamente
    assert len(positivas) > 0, "filtro de positivas nao encontrou nenhuma linha"
    assert len(confiantes) > 0, "filtro de confianca nao encontrou nenhuma linha"

    meses = por_mes(limpo)
    print("\nReviews por mes:")
    for p, n in meses.items():
        print(f"  {p}  {n}")

    print("\nMarcaram como util, por sentimento:")
    print(engajamento(limpo).round(1).to_string())

    desenhar_graficos(limpo, positivas, confiantes, meses, engajamento(limpo))

    print("\nSaidas:")
    for nome in ["filtered_simple.csv", "filtered_compound.csv"]:
        caminho = os.path.join(AQUI, nome)
        linhas = sum(1 for _ in open(caminho, encoding="utf-8")) - 1
        print(f"  {nome}  ({linhas} linhas)")


if __name__ == "__main__":
    main()
