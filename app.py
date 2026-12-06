from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats
from scipy.stats import linregress


st.set_page_config(
    page_title="Estatística | Santa Casa",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_BASE = BASE_DIR / "base_dados.csv"
QUANTITATIVAS = [
    "Idade",
    "IMC",
    "Pressao_Sistolica",
    "Glicemia_Jejum",
    "Colesterol_Total",
    "Atividade_Fisica_h_sem",
]
QUALITATIVAS = ["Sexo", "Fumante", "Consumo_Alcool", "Hipertenso"]
ROTULOS = {
    "Idade": "Idade (anos)",
    "IMC": "IMC (kg/m²)",
    "Pressao_Sistolica": "Pressão sistólica (mmHg)",
    "Glicemia_Jejum": "Glicemia de jejum (mg/dL)",
    "Colesterol_Total": "Colesterol total (mg/dL)",
    "Atividade_Fisica_h_sem": "Atividade física (h/semana)",
    "Sexo": "Sexo",
    "Fumante": "Fumante",
    "Consumo_Alcool": "Consumo de álcool",
    "Hipertenso": "Hipertenso",
}
COLORS = {
    # Primary identity
    "teal_deep": "#176B65",
    "turquoise": "#238B80",
    "seafoam": "#54B6A5",
    "mint": "#A8D8C8",
    # Strawberry accents
    "strawberry": "#E65365",
    "coral": "#F17D83",
    "blush": "#F2B6A9",
    # Supporting colors
    "honey": "#F0C875",
    "dusty_blue": "#7189A6",
    "lavender": "#9A83AD",
    "sage": "#78A58B",
    "terracotta": "#D88970",
    # Neutrals
    "white": "#FFFFFF",
    "light_bg": "#F5F8F6",
    "light_surface": "#EAF1ED",
    "dark_bg": "#101E20",
    "dark_surface": "#1B3030",
    "text_light": "#193B39",
    "text_dark": "#E5F0EC",
}
CORES = [
    COLORS["turquoise"],
    COLORS["strawberry"],
    COLORS["honey"],
    COLORS["dusty_blue"],
    COLORS["sage"],
    COLORS["lavender"],
    COLORS["coral"],
    COLORS["teal_deep"],
]


@st.cache_data
def carregar_base():
    if not ARQUIVO_BASE.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {ARQUIVO_BASE}")
    df = pd.read_csv(ARQUIVO_BASE, sep=";", decimal=",", encoding="utf-8-sig")
    for col in QUALITATIVAS:
        if col in df:
            df[col] = df[col].astype("string").str.strip()
    return df


def moeda_numero(valor, casas=1):
    if pd.isna(valor):
        return "—"
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def layout_fig(fig, altura=360):
    fig.update_layout(
        height=altura,
        margin=dict(l=16, r=16, t=44, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Quicksand, sans-serif", color=COLORS["text_light"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False, linecolor=COLORS["light_surface"])
    fig.update_yaxes(gridcolor=COLORS["light_surface"], zerolinecolor=COLORS["light_surface"])
    return fig


try:
    df_original = carregar_base()
except Exception as exc:
    st.error(f"Não foi possível carregar a base de dados. {exc}")
    st.stop()

with st.sidebar:
    st.markdown("### 📊 Estatística clínica")
    st.caption("Exploração da base de participantes")
    st.markdown("---")
    st.markdown("#### Filtros da amostra")
    idade_min = int(df_original["Idade"].min())
    idade_max = int(df_original["Idade"].max())
    faixa_idade = st.slider("Idade", idade_min, idade_max, (idade_min, idade_max), format="%d anos")
    selecoes = {}
    for col in QUALITATIVAS:
        opcoes = sorted(df_original[col].dropna().unique().tolist())
        selecoes[col] = st.multiselect(ROTULOS[col], opcoes, default=opcoes)
    st.markdown("---")
    st.caption("Base de dados sintética · base_dados.csv")

df = df_original[df_original["Idade"].between(*faixa_idade)].copy()
for col, values in selecoes.items():
    if values:
        df = df[df[col].isin(values)]

st.title("Perfil e fatores associados à pressão sistólica")
st.markdown(
    "Explore o perfil dos participantes, compare grupos e investigue relações entre variáveis clínicas."
)
st.warning(
    "**Base de dados sintética:** os registros são fictícios e servem apenas para demonstração e exploração estatística.",
    icon="⚠️",
)

if df.empty:
    st.warning("Nenhum participante corresponde aos filtros selecionados. Ajuste os filtros na barra lateral.")
    st.stop()

pressao = df["Pressao_Sistolica"].dropna()
st.caption(f"{len(df):,} participantes no recorte · {len(df) / len(df_original):.0%} da base original")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Participantes", f"{len(df):,}")
c2.metric("Pressão sistólica média", f"{moeda_numero(pressao.mean())} mmHg", f"mediana {moeda_numero(pressao.median())} mmHg")
c3.metric("Idade média", f"{moeda_numero(df['Idade'].mean())} anos")
c4.metric("IMC médio", f"{moeda_numero(df['IMC'].mean())} kg/m²")

tab_perfil, tab_pressao, tab_associacoes, tab_modelos, tab_dados = st.tabs(
    ["Visão geral", "Pressão sistólica", "Associações", "Modelos", "Dados"]
)

with tab_perfil:
    st.subheader("Perfil da amostra")
    col_a, col_b = st.columns([1, 1.15], gap="large")
    with col_a:
        st.markdown("**Distribuição das variáveis categóricas**")
        var_cat = st.selectbox("Variável categórica", QUALITATIVAS, format_func=lambda x: ROTULOS[x], key="perfil_cat")
        freq = df[var_cat].value_counts(dropna=False).rename_axis("Categoria").reset_index(name="Participantes")
        freq["Percentual"] = freq["Participantes"] / freq["Participantes"].sum() * 100
        fig = px.bar(freq, x="Categoria", y="Participantes", color="Categoria", text=freq["Percentual"].map(lambda x: f"{x:.1f}%"), color_discrete_sequence=CORES)
        fig.update_traces(textposition="outside", showlegend=False)
        fig.update_layout(yaxis_title="Participantes", xaxis_title="")
        st.plotly_chart(layout_fig(fig), use_container_width=True)
        st.dataframe(freq.rename(columns={"Categoria": "Categoria", "Participantes": "n", "Percentual": "%"}).style.format({"%": "{:.1f}"}), hide_index=True, use_container_width=True)
    with col_b:
        st.markdown("**Resumo das variáveis quantitativas**")
        resumo = df[QUANTITATIVAS].describe().T[["count", "mean", "std", "min", "50%", "max"]]
        resumo.columns = ["n", "Média", "DP", "Mínimo", "Mediana", "Máximo"]
        resumo.index = [ROTULOS[x] for x in resumo.index]
        st.dataframe(resumo.style.format({c: "{:,.2f}" for c in resumo.columns}), use_container_width=True)
        st.markdown("**Distribuição de uma variável**")
        variavel_dist = st.selectbox("Variável quantitativa", QUANTITATIVAS, format_func=lambda x: ROTULOS[x], key="perfil_quant")
        fig = px.histogram(df, x=variavel_dist, nbins=25, color_discrete_sequence=[CORES[0]], labels={variavel_dist: ROTULOS[variavel_dist]})
        fig.add_vline(x=df[variavel_dist].mean(), line_dash="dash", line_color=CORES[1], annotation_text="Média")
        st.plotly_chart(layout_fig(fig, 300), use_container_width=True)

with tab_pressao:
    st.subheader("Distribuição da pressão sistólica")
    col_a, col_b = st.columns([1.2, 1], gap="large")
    with col_a:
        fig = px.histogram(df, x="Pressao_Sistolica", nbins=22, color_discrete_sequence=[CORES[0]], labels={"Pressao_Sistolica": ROTULOS["Pressao_Sistolica"]})
        fig.add_vline(x=pressao.mean(), line_dash="dash", line_color=CORES[1], annotation_text=f"Média {pressao.mean():.1f}")
        fig.add_vline(x=pressao.median(), line_dash="dot", line_color=CORES[2], annotation_text=f"Mediana {pressao.median():.1f}")
        st.plotly_chart(layout_fig(fig, 400), use_container_width=True)
    with col_b:
        st.markdown("**Pressão por grupo**")
        grupo_pressao = st.selectbox("Comparar por", QUALITATIVAS, format_func=lambda x: ROTULOS[x], key="grupo_pressao")
        fig = px.box(df, x=grupo_pressao, y="Pressao_Sistolica", color=grupo_pressao, points="outliers", color_discrete_sequence=CORES, labels={grupo_pressao: ROTULOS[grupo_pressao], "Pressao_Sistolica": ROTULOS["Pressao_Sistolica"]})
        fig.update_layout(showlegend=False)
        st.plotly_chart(layout_fig(fig, 400), use_container_width=True)
    stats_pressao = pd.DataFrame({"Medida": ["Média", "Mediana", "Desvio padrão", "Mínimo", "Máximo", "Assimetria"], "Valor": [pressao.mean(), pressao.median(), pressao.std(), pressao.min(), pressao.max(), pressao.skew()]})
    st.dataframe(stats_pressao.style.format({"Valor": "{:,.2f}"}), hide_index=True, use_container_width=True)
    st.caption("A visualização descreve a distribuição observada; não representa diagnóstico individual.")

with tab_associacoes:
    st.subheader("Relações com a pressão sistólica")
    corr_vars = [x for x in QUANTITATIVAS if x != "Pressao_Sistolica"]
    corr = df[corr_vars + ["Pressao_Sistolica"]].corr(numeric_only=True)
    col_a, col_b = st.columns([1.05, 1], gap="large")
    with col_a:
        st.markdown("**Correlação de Pearson**")
        escala_corr = [[0, COLORS["strawberry"]], [0.5, COLORS["white"]], [1, COLORS["turquoise"]]]
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale=escala_corr, zmin=-1, zmax=1, aspect="auto", labels=dict(color="r"), x=[ROTULOS[x] for x in corr.columns], y=[ROTULOS[x] for x in corr.index])
        st.plotly_chart(layout_fig(fig, 480), use_container_width=True)
    with col_b:
        st.markdown("**Dispersão e tendência linear**")
        xvar = st.selectbox("Variável explicativa", corr_vars, index=corr_vars.index("Colesterol_Total"), format_func=lambda x: ROTULOS[x])
        fig = px.scatter(df, x=xvar, y="Pressao_Sistolica", color="Sexo", trendline="ols", opacity=.62, color_discrete_map={"F": CORES[1], "M": CORES[0]}, labels={xvar: ROTULOS[xvar], "Pressao_Sistolica": ROTULOS["Pressao_Sistolica"], "Sexo": "Sexo"})
        st.plotly_chart(layout_fig(fig, 430), use_container_width=True)
        r = df[[xvar, "Pressao_Sistolica"]].corr().iloc[0, 1]
        st.info(f"Correlação de Pearson r = {r:.3f} · r² = {r**2:.1%} de variação compartilhada no ajuste linear simples.")
    st.caption("Correlação descreve associação linear e não demonstra causalidade.")

with tab_modelos:
    st.subheader("Modelos para pressão sistólica")
    st.markdown("Os coeficientes são recalculados para o recorte atual. Use como exploração estatística, não como ferramenta diagnóstica.")
    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown("**Regressão linear simples**")
        pred = st.selectbox("Preditor", corr_vars, index=corr_vars.index("Colesterol_Total"), format_func=lambda x: ROTULOS[x], key="pred_simples")
        pares = df[[pred, "Pressao_Sistolica"]].dropna()
        if len(pares) >= 3 and pares[pred].nunique() > 1:
            reg = linregress(pares[pred], pares["Pressao_Sistolica"])
            xline = np.linspace(pares[pred].min(), pares[pred].max(), 100)
            fig = px.scatter(pares, x=pred, y="Pressao_Sistolica", opacity=.55, color_discrete_sequence=[CORES[0]], labels={pred: ROTULOS[pred], "Pressao_Sistolica": ROTULOS["Pressao_Sistolica"]})
            fig.add_trace(go.Scatter(x=xline, y=reg.intercept + reg.slope * xline, mode="lines", name="Ajuste", line=dict(color=CORES[1], width=3)))
            st.plotly_chart(layout_fig(fig, 340), use_container_width=True)
            m1, m2, m3 = st.columns(3)
            m1.metric("R²", f"{reg.rvalue**2:.3f}")
            m2.metric("Inclinação", moeda_numero(reg.slope, 3))
            m3.metric("p-valor", f"{reg.pvalue:.3g}")
            st.caption(f"Equação estimada: pressão = {reg.intercept:.2f} + {reg.slope:.3f} × {ROTULOS[pred]}.")
        else:
            st.warning("São necessários ao menos três registros e variação no preditor para ajustar o modelo.")
    with col_b:
        st.markdown("**Regressão múltipla exploratória**")
        inclui_categoricas = st.checkbox("Incluir sexo, tabagismo e álcool", value=True)
        pred_cols = ["Idade", "IMC", "Glicemia_Jejum", "Colesterol_Total", "Atividade_Fisica_h_sem"]
        model_df = df[pred_cols + ["Pressao_Sistolica"] + (["Sexo", "Fumante", "Consumo_Alcool"] if inclui_categoricas else [])].dropna()
        if inclui_categoricas:
            X = pd.get_dummies(model_df[pred_cols + ["Sexo", "Fumante", "Consumo_Alcool"]], drop_first=True, dtype=float)
        else:
            X = model_df[pred_cols].astype(float)
        y = model_df["Pressao_Sistolica"].astype(float)
        if len(model_df) > X.shape[1] + 2:
            Xc = np.column_stack([np.ones(len(X)), X.to_numpy()])
            beta, _, _, _ = np.linalg.lstsq(Xc, y.to_numpy(), rcond=None)
            yhat = Xc @ beta
            r2 = 1 - np.sum((y.to_numpy() - yhat) ** 2) / np.sum((y.to_numpy() - y.mean()) ** 2)
            n, k = X.shape
            r2_adj = 1 - (1 - r2) * (n - 1) / (n - k - 1)
            coefs = pd.DataFrame({"Variável": X.columns, "Coeficiente": beta[1:]})
            coefs = coefs.sort_values("Coeficiente")
            escala_coef = [[0, COLORS["strawberry"]], [0.5, COLORS["white"]], [1, COLORS["turquoise"]]]
            fig = px.bar(coefs, x="Coeficiente", y="Variável", orientation="h", color="Coeficiente", color_continuous_scale=escala_coef, color_continuous_midpoint=0)
            st.plotly_chart(layout_fig(fig, 340), use_container_width=True)
            m1, m2 = st.columns(2)
            m1.metric("R²", f"{r2:.3f}")
            m2.metric("R² ajustado", f"{r2_adj:.3f}")
            st.dataframe(coefs.rename(columns={"Variável": "Preditor", "Coeficiente": "β"}).style.format({"β": "{:+.3f}"}), hide_index=True, use_container_width=True)
        else:
            st.warning("O recorte tem poucos registros para ajustar a regressão múltipla.")
    st.caption("Modelos observacionais e exploratórios. Resultados dependem da composição do recorte e não implicam efeito causal.")

with tab_dados:
    st.subheader("Dados do recorte")
    st.caption("A tabela reflete os filtros atuais. O identificador do participante foi mantido para rastreabilidade na base original.")
    st.dataframe(df, hide_index=True, use_container_width=True, height=430)
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Baixar recorte em CSV", csv, file_name="recorte_estatistica.csv", mime="text/csv")

st.markdown("---")
st.caption("Base de dados sintética. Análise transversal: os resultados descrevem associações nesta base e não permitem concluir causalidade.")
