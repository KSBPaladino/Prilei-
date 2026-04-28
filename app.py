import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuração da página
st.set_page_config(page_title="Dashboard PRILEI", layout="wide")

# Cabeçalho
st.title("📊 Painel de Avaliação e Acompanhamento - PRILEI")
st.markdown("Monitoramento das Taxas de Conclusão por Curso e Município de Oferta")

# 2. Carregamento dos dados
# O cache evita que o arquivo seja lido repetidamente a cada interação no app
@st.cache_data
def carregar_dados():
    df = pd.read_csv('PRILEI_Taxas_de_Conclusao.csv')
    # Calculando a quantidade de alunos que não se formaram para análises visuais
    df['Não Formados'] = df['Matrículas Iniciais'] - df['Formados']
    return df

df = carregar_dados()

# 3. Barra lateral (Sidebar) para Filtros Interativos
st.sidebar.header("Filtros de Busca")

# Filtro de Curso
cursos_disponiveis = df['Nome do curso'].unique()
curso_selecionado = st.sidebar.multiselect(
    "Selecione o(s) Curso(s):",
    options=cursos_disponiveis,
    default=cursos_disponiveis
)

# Filtro de Município
municipios_disponiveis = df['Município do campus de oferta'].unique()
municipio_selecionado = st.sidebar.multiselect(
    "Selecione o(s) Polo(s):",
    options=municipios_disponiveis,
    default=municipios_disponiveis
)

# 4. Aplicação dos filtros no DataFrame
df_filtrado = df[
    (df['Nome do curso'].isin(curso_selecionado)) &
    (df['Município do campus de oferta'].isin(municipio_selecionado))
]

# 5. Seção de Métricas Gerais
st.subheader("Resumo Consolidado (Baseado nos filtros)")
col1, col2, col3 = st.columns(3)

total_matriculas = df_filtrado['Matrículas Iniciais'].sum()
total_formados = df_filtrado['Formados'].sum()
taxa_geral = (total_formados / total_matriculas) * 100 if total_matriculas > 0 else 0

col1.metric("Total de Matrículas Iniciais", int(total_matriculas))
col2.metric("Total de Formados", int(total_formados))
col3.metric("Taxa de Conclusão Média", f"{taxa_geral:.1f}%")

st.divider()

# 6. Seção de Gráficos
col_grafico1, col_grafico2 = st.columns(2)

with col_grafico1:
    st.markdown("**Taxa de Conclusão (%) por Curso e Município**")
    fig_taxa = px.bar(
        df_filtrado,
        x='Nome do curso',
        y='Taxa de Conclusão (%)',
        color='Município do campus de oferta',
        barmode='group',
        text_auto='.1f',
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_taxa.update_traces(textposition='outside')
    st.plotly_chart(fig_taxa, use_container_width=True)

with col_grafico2:
    st.markdown("**Proporção: Formados vs Evasão/Reprovação**")
    # Preparando dados para um gráfico de barras empilhadas
    df_melted = df_filtrado.melt(
        id_vars=['Nome do curso', 'Município do campus de oferta'],
        value_vars=['Formados', 'Não Formados'],
        var_name='Status',
        value_name='Quantidade de Alunos'
    )

    # Criando uma coluna combinada para facilitar a visualização no eixo X
    df_melted['Curso e Polo'] = df_melted['Nome do curso'] + " (" + df_melted['Município do campus de oferta'] + ")"

    fig_status = px.bar(
        df_melted,
        x='Curso e Polo',
        y='Quantidade de Alunos',
        color='Status',
        barmode='stack',
        color_discrete_map={'Formados': '#2ca02c', 'Não Formados': '#d62728'}
    )
    st.plotly_chart(fig_status, use_container_width=True)

# 7. Tabela de Dados Detalhados
st.subheader("Base de Dados Detalhada")
st.dataframe(
    df_filtrado.style.format({
        "Taxa de Conclusão (%)": "{:.2f}%",
        "Matrículas Iniciais": "{:.0f}",
        "Formados": "{:.0f}",
        "Não Formados": "{:.0f}"
    }),
    use_container_width=True,
    hide_index=True
)