import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def calcular_distribuicao_e_moda(df, variavel, var_isg, ordem_categorias=None):
  sub = df[[variavel, var_isg]].dropna()
  categorias_isg = ["Insatisfeito", "Neutro", "Satisfeito"]

  abs_tab = pd.crosstab(sub[variavel], sub[var_isg]).reindex(
      columns=categorias_isg, fill_value=0
  )
  pct_tab = (
      pd.crosstab(sub[variavel], sub[var_isg], normalize="index").reindex(
          columns=categorias_isg, fill_value=0.0
      )
      * 100
  )

  if ordem_categorias is not None:
    abs_tab = abs_tab.reindex(ordem_categorias).fillna(0).astype(int)
    pct_tab = pct_tab.reindex(ordem_categorias).fillna(0.0)

  modas = {}
  for cat in abs_tab.index:
    contagens = abs_tab.loc[cat]
    max_val = contagens.max()
    if max_val == 0:
      modas[cat] = "-"
    else:
      vencedores = contagens[contagens == max_val].index.tolist()
      modas[cat] = " / ".join(vencedores)

  return pd.Series(modas), pct_tab, abs_tab


def exportar_tabela_slide(df_tabela, titulo, prefixo_arquivo):
  n_linhas = len(df_tabela)
  fig_altura = 1.1 + 0.48 * n_linhas
  fig, ax = plt.subplots(figsize=(9.5, fig_altura))
  ax.axis("off")

  ax.set_title(titulo, fontweight="bold", fontsize=12, pad=12, color="#1f3a52")

  tabela = ax.table(
      cellText=df_tabela.values,
      colLabels=df_tabela.columns,
      loc="center",
      cellLoc="center",
      colWidths=[0.46, 0.27, 0.27],
  )
  tabela.auto_set_font_size(False)
  tabela.set_fontsize(10)
  tabela.scale(1, 1.65)

  for (row, col), cell in tabela.get_celld().items():
    cell.set_edgecolor("#d0d7de")
    cell.set_linewidth(0.8)
    if row == 0:
      cell.set_facecolor("#1f3a52")
      cell.get_text().set_color("white")
      cell.get_text().set_weight("bold")
    else:
      cell.set_facecolor("#ffffff" if row % 2 == 1 else "#f4f6f8")
      if col == 0:
        cell.get_text().set_ha("left")
        cell.PAD = 0.03

  plt.savefig(
      f"tables/{prefixo_arquivo}.png", dpi=300, bbox_inches="tight", facecolor="white"
  )
  plt.savefig(f"tables/{prefixo_arquivo}.pdf", bbox_inches="tight", facecolor="white")
  plt.show()
  plt.close(fig)


def gerar_grafico(pct_tab, abs_tab, titulo, prefixo_arquivo):
  cores = {
      "Insatisfeito": plt.cm.Set2(1),
      "Neutro": plt.cm.Set2(2),
      "Satisfeito": plt.cm.Set2(0),
  }
  categorias_isg = ["Insatisfeito", "Neutro", "Satisfeito"]

  totais = abs_tab.sum(axis=1)
  y_labels = [f"{cat}\n(n={n})" for cat, n in zip(pct_tab.index, totais)]
  y_pos = np.arange(len(y_labels))

  fig, ax = plt.subplots(figsize=(10, 6))
  acumulado = np.zeros(len(pct_tab))

  for cat in categorias_isg:
    valores = pct_tab[cat].values
    ax.barh(
        y_pos,
        valores,
        left=acumulado,
        color=cores[cat],
        edgecolor="white",
        height=0.58,
        label=cat,
        zorder=2
    )

    for idx, val in enumerate(valores):
      if val >= 7.0:
        ax.text(
            acumulado[idx] + val / 2,
            y_pos[idx],
            f"{val:.1f}%",
            va="center",
            ha="center",
            color="black",
            fontweight="bold",
        )
    acumulado += valores

    ax.axvline(
      x=50,
      color="black",
      linestyle="--",
      linewidth=1.4,
      zorder=1,
  )

  ax.set_yticks(y_pos)
  ax.set_yticklabels(y_labels)
  ax.invert_yaxis()
  ax.set_xlim(0, 100)
  ax.set_xlabel("Proporção de Respondentes (%)", labelpad=20)
  ax.set_title(titulo, fontweight="bold", pad=35)

  ax.legend(
      loc="upper right",
      #ncol=3,
      fontsize=10,
  )
  ax.spines["top"].set_visible(False)
  ax.spines["right"].set_visible(False)

  plt.tight_layout()
  plt.savefig(f"figures/{prefixo_arquivo}.png", dpi=300, bbox_inches="tight")
  plt.show()
  plt.close(fig)