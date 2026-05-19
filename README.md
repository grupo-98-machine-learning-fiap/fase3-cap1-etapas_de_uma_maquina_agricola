# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="https://raw.githubusercontent.com/agodoi/template/main/assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Administração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# FarmTech Solutions - Fase 3: Banco de Dados Estruturado e Inteligência de Dados

## Nome do grupo: [Inserir Nome do Grupo]

## 👨‍🎓 Integrantes: 
- <a href="https://www.linkedin.com/in/eduardo-venancio/">Eduardo Venâncio Leite</a>
- <a href="#">Nome do integrante 2</a>
- <a href="#">Nome do integrante 3</a> 
- <a href="#">Nome do integrante 4</a> 
- <a href="#">Nome do integrante 5</a>

## 👩‍🏫 Professores:
### Tutor(a) 
- <a href="#">Nome do Tutor</a>
### Coordenador(a)
- <a href="#">Nome do Coordenador</a>


## 📜 Descrição

O **PBL (Project-Based Learning)** da startup **FarmTech Solutions** simula o desenvolvimento de uma consultoria em tecnologia para o agronegócio. Nesta **Fase 3**, o foco está na maturidade dos dados e na aplicação de Inteligência Artificial para otimização de máquinas agrícolas.

Este repositório documenta a transição dos dados de sensores (Fase 2) para um ambiente de **Banco de Dados Relacional Oracle**. Além da carga e consulta SQL, o projeto integra o programa **Ir Além** com:
1.  **Dashboard em Python (Streamlit):** Visualização interativa de umidade, pH e nutrientes.
2.  **Machine Learning:** Comparação de 5 algoritmos (Decision Tree, Random Forest, KNN, SVM e Naive Bayes) para classificação de culturas ideais baseadas em solo e clima.


## 📁 Estrutura de pastas

Dentre os arquivos e pastas presentes na raiz do projeto, definem-se:

- <b>.github</b>: Configurações de automação do repositório.
- <b>assets</b>: Imagens do projeto e os **prints de tela** obrigatórios das consultas no Oracle SQL Developer.
- <b>config</b>: Parâmetros de conexão e arquivos de ambiente.
- <b>document</b>: Relatórios técnicos e documentação complementar.
- <b>scripts</b>: Queries SQL utilizadas para criação de tabelas e consultas (`SELECT *`) no banco FIAP.
- <b>src</b>: Código fonte, incluindo o `app.py` (Dashboard) e o Jupyter Notebook (`ml_agronegocio.ipynb`) com os modelos de IA.
- <b>README.md</b>: Guia geral do projeto.


## 🔧 Como executar o código

### 1. API FastAPI / Oracle
*   **Ambiente:** ative a virtualenv do projeto antes de iniciar a aplicação.
*   **Local de execução:** rode o comando a partir da **raiz do repositório**, para que o pacote `src` seja encontrado corretamente.
*   **Comando para iniciar a API:**

```bash
uvicorn src.api.main:app --reload
```

*   **O que esse comando faz:** inicia a aplicação FastAPI definida em `src/api/main.py` com recarregamento automático durante o desenvolvimento.
*   **Acesso padrão:** após subir o servidor, a API fica disponível em `http://127.0.0.1:8000` e a documentação automática em `http://127.0.0.1:8000/docs`.

### 2. Banco de Dados (Obrigatório)
*   **Ferramenta:** Oracle SQL Developer.
*   **Conexão:** Host `oracle.fiap.com.br`, Porta `1521`, SID `ORCL`.
*   **Acesso:** Usuário (RM) e Senha (DDMMYY).
*   **Procedimento:** Importar o CSV dos sensores via assistente de dados e validar com o comando `SELECT * FROM [NOME_TABELA];`.

### 3. Dashboard Interativa (Ir Além)
*   Navegue até a pasta `src`.
*   Instale as bibliotecas: `pip install streamlit pandas matplotlib seaborn`.
*   Inicie a aplicação: `streamlit run app.py`.

### 4. Modelos de Machine Learning (Ir Além)
*   Execute o notebook `ml_agronegocio.ipynb` na pasta `src`.
*   O script realiza a análise exploratória (5 gráficos) e treina os modelos: **Decision Tree, Random Forest, KNN, SVM e Naive Bayes**.


## 🗃 Histórico de lançamentos

* 0.3.0 - 30/04/2026
    * Fase 3: Conexão Oracle, Dashboard e Modelagem Preditiva.
* 0.2.0 - XX/XX/202X
    * Fase 2: Implementação IoT e coleta de dados brutos.
* 0.1.0 - XX/XX/202X
    * Fase 1: Planejamento inicial e análise meteorológica.


## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
