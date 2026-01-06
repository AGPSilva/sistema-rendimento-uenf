import streamlit as st
import pandas as pd
import plotly.express as px
import os # Necessário para verificar se os arquivos existem

# --- 1. Configuração da Página ---
st.set_page_config(
    page_title="Rendimento Acadêmico",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- 2. Funções de Carregamento de Dados (Cache) ---

@st.cache_data
def carregar_lista_disciplinas():
    # Base para o filtro da Página 1
    caminho = "dados/basicos/disciplinas_interesse.xlsx" 
    try:
        return pd.read_excel(caminho)
    except FileNotFoundError:
        st.error(f"Erro: O arquivo '{caminho}' não foi encontrado.")
        return pd.DataFrame()

@st.cache_data
def carregar_resumo_disciplinas():
    # Base para as informações detalhadas da Página 2
    caminho = "dados/basicos/dados_disciplinas.xlsx"
    try:
        return pd.read_excel(caminho)
    except FileNotFoundError:
        return pd.DataFrame()

# Carrega a base inicial
df_disciplinas = carregar_lista_disciplinas()

# --- 3. Controle de Estado (Navegação) ---
if 'pagina_atual' not in st.session_state:
    st.session_state['pagina_atual'] = 'busca'
if 'filtro_codigo' not in st.session_state:
    st.session_state['filtro_codigo'] = None
if 'filtro_nome' not in st.session_state:
    st.session_state['filtro_nome'] = None


# ==============================================================================
# PÁGINA 1: TELA DE BUSCA
# ==============================================================================
if st.session_state['pagina_atual'] == 'busca':

    st.title("Portal de Consulta ao Rendimento Acadêmico dos Alunos do Curso de Engenharia de Materiais da UENF")
    st.subheader("Rendimento Acadêmico de Alunos Entre 2009 e 2025.")
    st.write("---") 

    # Logo
    col_img1, col_img2, col_img3 = st.columns([1, 1, 1])
    with col_img2:
        if os.path.exists("logo.png"):
            st.image("logo.png", width=200)
        else:
            # Se não tiver logo, não quebra o código, apenas avisa (ou pode deixar vazio)
            pass

    st.write("") 
    st.write("") 

    # Filtros
    if not df_disciplinas.empty:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### Buscar por Código")
            lista_codigos = [''] + list(df_disciplinas['Código'].unique())
            escolha_codigo = st.selectbox("Selecione o código:", lista_codigos)

        with col2:
            st.markdown("##### Buscar por Nome da Disciplina")
            lista_nomes = [''] + list(df_disciplinas['Disciplina'].unique())
            escolha_nome = st.selectbox("Selecione o nome:", lista_nomes)
    else:
        st.error("Não foi possível carregar a lista de disciplinas.")

    st.write("") 
    st.write("") 

    # Botão de Busca
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    with col_btn2:
        if st.button("🔍 PESQUISAR DADOS", type="primary", use_container_width=True):
            st.session_state['filtro_codigo'] = escolha_codigo
            st.session_state['filtro_nome'] = escolha_nome
            st.session_state['pagina_atual'] = 'resultados'
            st.rerun()

    st.write("---")

    # Observações
    st.markdown("### Observações")
    texto_obs = """
    1. Somente as disciplinas consideradas obrigatórias pelo Projeto Pedagógico do Curso fazem parte deste estudo. 
    2. Apenas as diciplinas optativas com mais de 30 inscrições no período foram incluídas para consulta.
    3. São considerados neste levantamento de rendimento acadêmico de disciplinas apenas os alunos que se inscreveram nas disciplinas e concluíram o período letivo. Casos como aproveitamento de estudos, trancamento, exclusão etc não foram considerados
    4. Não há registros de rendimento no sistema acadêmico da UENF dos períodos 2020/1 a 2021/2, devido ao período especial promovido pela pandemia de COVID.
    5. Este portal foi desenvolvido como parte do Projeto PROUENF.
    6. Para dúvidas ou sugestões, entre em contato pelo email angelus@uenf.br.
    """
    st.caption(texto_obs)


# ==============================================================================
# PÁGINA 2: RESULTADOS (COMPLETA)
# ==============================================================================
elif st.session_state['pagina_atual'] == 'resultados':

    # Carrega base de detalhes
    df_info = carregar_resumo_disciplinas()
    
    # Lógica para encontrar a linha correta
    cod_selecionado = st.session_state['filtro_codigo']
    nom_selecionado = st.session_state['filtro_nome']
    
    linha_disciplina = pd.DataFrame()

    if cod_selecionado:
        linha_disciplina = df_info[df_info['Código'] == cod_selecionado]
    elif nom_selecionado:
        linha_disciplina = df_info[df_info['Disciplina'] == nom_selecionado]

    # Se encontrou a disciplina, monta a página
    if not linha_disciplina.empty:
        # Pega a primeira linha encontrada como Series
        dados_reais = linha_disciplina.iloc[0]
        codigo_atual = dados_reais['Código'] # Guardamos o código para usar nos arquivos
        
        # --- CABEÇALHO ---
        col_voltar, col_titulo = st.columns([1, 5])
        with col_voltar:
            if st.button("⬅️ Nova Pesquisa"):
                st.session_state['pagina_atual'] = 'busca'
                st.session_state['filtro_codigo'] = None
                st.session_state['filtro_nome'] = None
                st.rerun()
        with col_titulo:
             st.markdown(f"# {codigo_atual} - {dados_reais['Disciplina']}")
        
        st.divider()

        # --- 1. TABELA DE INFORMAÇÕES BÁSICAS ---
        st.subheader("Informações Básicas")
        
        tabela_basica = linha_disciplina[[
            'Categoria', 'C.H teórica', 'C.H prática', 
            'C.H extensão', 'C.H Total', 'Total de alunos', 
            'Aprovações percentuais', 'Reprovações percentuais'
        ]].copy()

        tabela_basica.columns = [
            'Tipo', 'C.H. Teórica', 'C.H. Prática', 
            'C.H. Extensão', 'C.H. Total', 'Total de Alunos', 
            'Aprovações (%)', 'Reprovações (%)'
        ]
        
        st.dataframe(tabela_basica, hide_index=True, use_container_width=True)
        st.divider()

        # --- 2. GRÁFICO SCATTER (NOTAS MÉDIAS) ---
        caminho_notas = f"dados/notas/{codigo_atual}.xlsx"
        
        if os.path.exists(caminho_notas):
            df_notas = pd.read_excel(caminho_notas)
            # Força conversão para número para evitar erro de gráfico
            df_notas['Média da Nota'] = pd.to_numeric(df_notas['Média da Nota'], errors='coerce')
            
            st.subheader("Notas Médias da Disciplina por Período Ofertado")
            
            fig_scatter = px.scatter(
                df_notas, 
                x='Oferecida em', 
                y='Média da Nota',
                # title=f"Evolução das Notas - {codigo_atual}",
                labels={'Oferecida em': 'Período', 'Média da Nota': 'Nota Média (0-10)'}
            )
            fig_scatter.update_traces(marker=dict(size=10, color='#1f77b4'))
            fig_scatter.update_yaxes(range=[0, 10.5])
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            st.warning(f"Arquivo de notas não encontrado: {caminho_notas}")

        st.divider()

        # --- 3. GRÁFICO EMPILHADO (APROVAÇÕES X REPROVAÇÕES) ---
        caminho_apr = f"dados/apr-rep/{codigo_atual}.xlsx"
        
        if os.path.exists(caminho_apr):
            df_apr_rep = pd.read_excel(caminho_apr)
            
            # Transforma colunas em linhas para o gráfico empilhado
            df_long = df_apr_rep.melt(
                id_vars=['Oferecida em'], 
                value_vars=['REP', 'APR'], 
                var_name='Situação', 
                value_name='Quantidade'
            )

            st.subheader("Distribuição de Aprovações e Reprovações por Período Ofertado")

            # Cores: REP (Vermelho em baixo), APR (Verde em cima)
            mapa_cores = {'REP': '#d32f2f', 'APR': '#388e3c'}

            fig_stack = px.bar(
                df_long, 
                x='Oferecida em', 
                y='Quantidade', 
                color='Situação',
                color_discrete_map=mapa_cores,
                labels={'Oferecida em': 'Período', 'Quantidade': 'Número de Alunos'},
                category_orders={'Situação': ['REP', 'APR']} # Garante ordem: REP embaixo
            )
            st.plotly_chart(fig_stack, use_container_width=True)
        else:
            st.warning(f"Arquivo de aprovações não encontrado: {caminho_apr}")

        st.divider()

        # --- 4. GRÁFICO BARRA SIMPLES (REPROVAÇÕES RECORRENTES) ---
        caminho_rec = f"dados/rep-recor/{codigo_atual}.xlsx"
        
        if os.path.exists(caminho_rec):
            df_recor = pd.read_excel(caminho_rec)
            
            st.subheader("Reprovações Recorrentes")
            
            # Garante que o eixo X seja tratado como categoria (texto) e não número contínuo
            # Isso faz aparecer "1", "2", "3" certinho embaixo de cada barra
            fig_bar_rec = px.bar(
                df_recor,
                x='Reprovações Recorrentes',
                y='Frequência',
                labels={'Reprovações Recorrentes': 'Qtd de Reprovações', 'Frequência': 'Nº de Alunos'},
                text_auto=True # Coloca o número em cima da barra
            )
            # Converte o eixo X para categoria para não criar decimais (1.5, 2.5)
            fig_bar_rec.update_xaxes(type='category')
            
            st.plotly_chart(fig_bar_rec, use_container_width=True)
        
        else:
            # Caso o arquivo não exista, exibe a mensagem solicitada
            st.info("Não há reprovações para esta disciplina no período.")

    else:
        # Caso o filtro não retorne nenhuma linha na tabela resumo
        st.error("Erro: Dados da disciplina não encontrados no arquivo de resumo.")
        if st.button("Voltar para Busca"):
            st.session_state['pagina_atual'] = 'busca'
            st.rerun()