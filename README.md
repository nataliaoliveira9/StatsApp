# Painel estatístico — Santa Casa

Aplicação interativa em Streamlit para explorar o perfil da amostra e as associações com a pressão arterial sistólica.

> **A base de dados é sintética.** Os registros são fictícios e servem apenas para demonstração e exploração estatística. Os resultados não devem ser usados para diagnóstico nem para inferir causalidade.

## Executar localmente

Requisitos: Python 3.10 ou superior.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

O app lê `base_dados.csv`, localizado na mesma pasta de `app.py`. O arquivo deve estar codificado em UTF-8, usar ponto e vírgula como delimitador e vírgula como separador decimal. A configuração visual e os temas claro/escuro ficam em `.streamlit/config.toml`; a alternância de tema é feita pelo menu do Streamlit.

## Estrutura esperada do CSV

Use uma linha por participante e mantenha os nomes de coluna abaixo. Categorias devem ser consistentes e valores ausentes devem ficar em branco, sem usar zero como substituto.

| Coluna | Descrição | Tipo / unidade |
|---|---|---|
| `ID` | Identificador único do participante | Inteiro; identificador, não usar como medida |
| `Sexo` | Sexo informado | Categórica nominal: `F` ou `M` |
| `Idade` | Idade do participante | Inteiro, em anos completos |
| `IMC` | Índice de massa corporal | Numérica, kg/m² |
| `Pressao_Sistolica` | Pressão arterial sistólica | Numérica, mmHg; variável resposta principal |
| `Glicemia_Jejum` | Glicemia em jejum | Numérica, mg/dL |
| `Colesterol_Total` | Colesterol total | Numérica, mg/dL |
| `Atividade_Fisica_h_sem` | Atividade física semanal | Numérica, horas por semana |
| `Fumante` | Indicador de tabagismo | Categórica: `Sim` ou `Não` |
| `Consumo_Alcool` | Indicador de consumo de álcool | Categórica: `Sim` ou `Não` |
| `Hipertenso` | Indicador de hipertensão | Categórica: `Sim` ou `Não` |

## Seções do aplicativo

- **Visão geral:** perfil, frequências e estatísticas descritivas.
- **Pressão sistólica:** distribuição e comparação entre grupos.
- **Associações:** matriz de correlação de Pearson e diagramas de dispersão.
- **Modelos:** regressões linear simples e múltipla, recalculadas no recorte filtrado.
- **Dados:** tabela filtrada e exportação em CSV.

Os filtros de idade e variáveis categóricas ficam na barra lateral. As análises são exploratórias e observacionais: associação não implica causalidade.
