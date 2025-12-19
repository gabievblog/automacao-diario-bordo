# Automação: Diário de Bordo Azure DevOps 🚀

> Integração inteligente entre **Azure Boards**, **Azure OpenAI (GPT-4o)** e **Azure DevOps Wiki**.

Este projeto automatiza a criação de Diários de Bordo (Dailies) utilizando Inteligência Artificial para processar transcrições, analisar sentimentos, extrair entidades técnicas e publicar o resultado formatado diretamente na Wiki do projeto.

---

## 📋 Visão Geral

O fluxo serve como uma "ponte" entre o cadastro de uma Task e a documentação na Wiki.

* **Gatilho (Trigger):** Criação/Atualização de um Work Item (Task) com a tag `Reunião de Daily`.
* **Processamento (AI Core):** Envio da transcrição para o **Azure OpenAI (GPT-4o)**.
* **Saída (Action):** Criação da página na Wiki via API do Azure DevOps.

---

## ⚙️ Fluxo Funcional

A automação segue as seguintes etapas lógicas:

1.  **Azure Function:** Envia o texto da transcrição para o modelo GPT-4o.
2.  **Processamento da IA:** O Prompt do sistema realiza tarefas simultâneas:
    * **Sanitização:** Correção gramatical da transcrição.
    * **Análise de Sentimento/Objetividade:** Identificação de discursos prolixos (alerta de "enrolação").
    * **Extração de Entidades:** Identificação de IDs de Tasks (ex: `#12345`), Projetos e Linguagens.
    * **Cálculo de Aderência:** Cruzamento entre total de devs esperado vs. presentes.
    * **Verificação de Contexto:** Validação técnica (ex: Dev .NET falando de C#).
3.  **Criação do Diário:** A automação recebe um JSON estruturado e converte para Markdown compatível com a Azure DevOps Wiki.

---

## 🤖 Engenharia de Prompt

O sistema atua como um **"Scrum Master AI"**.

**Instruções de Análise:**
* **Participantes:** Listagem via chamada nominal ou reconhecimento de voz.
* **Métricas:** Cálculo de % de presença.
* **Impedimentos:** Extração de bloqueios ("travado", "não consigo").
* **Qualidade da Fala:** Marcação de "Discurso não objetivo" se houver muitas palavras e pouco conteúdo técnico.
* **Contexto Técnico:** Validação cruzada (ex: O usuário João (Contexto: .NET) não deve falar de Java sem um alerta).

### Modelo de Saída (Layout da Wiki)

A IA gera automaticamente o seguinte formato na Wiki:

> **Daily: [Data Atual] - [Horário]**
>
> **Percentual de Aderência:** 85% (17/20 Desenvolvedores)
> **Condutor:** [Nome]
>
> ### 1. Participantes
> * **Presentes:** [Lista...]
> * **Ausentes (Justificado):** [Nome] (Motivo...)
>
> ### 2. Discussão (Resumo Executivo)
> *[Parágrafo formal e resumido gerado pela IA]*
>
> ### 3. Detalhamento Técnico
>
> | Participante | Projeto / Tech | Ontem (Realizado) | Hoje (Planejado) | Impedimentos |
> | :--- | :--- | :--- | :--- | :--- |
> | **Anderson** | Hospitalar (C#) | Finalizou Back (#286728) | Testes unitários (#289001) | **Não** |
> | **Diego** | Prontuário | Correção fluxo | Mitigação acesso | **Sim:** Bloqueio DB (#299100) |
>
> ### 4. Análise da IA
> * **Alertas:** *O participante João mencionou trabalhar em Java, mas seu contexto é .NET.*

---

## 🛠️ Implementação Técnica

### Arquitetura Azure

1.  **Azure OpenAI Service:**
    * Deploy do modelo `gpt-4o`.
2.  **Azure Function (Python ou C#):**
    * Endpoint HTTP (Recebe JSON do Azure Boards).
    * Lógica de chamada à OpenAI.
    * Lógica de POST na API da Wiki (`https://dev.azure.com/{org}/{project}/_apis/wiki/...`).
3.  **Permissões:**
    * Uso de **PAT (Personal Access Token)** com permissão de escrita na Wiki.
    * Criação de páginas como `[DRAFT]` para revisão humana.

---

## 💻 Guia de Instalação e Configuração (Windows)
### Parte 1: Instalação do Python
Acesse python.org/downloads.

Baixe a versão 3.x.x.

IMPORTANTE: No instalador, marque a opção "Add Python to PATH".

Verifique a instalação no CMD:

```
python --version
```
### Parte 2: Preparação do Ambiente
Navegue até a pasta do projeto e instale as dependências necessárias para conexão com Azure e OpenAI:

```
python -m pip install requests openai
```
### Parte 3: Variáveis de Ambiente

Configure as variáveis de sistema no Windows (busque por **"Editar as variáveis de ambiente do sistema"**) para garantir a segurança das suas chaves e não deixá-las expostas no código.

| Nome da Variável | Valor / Descrição |
| :--- | :--- |
| `AZURE_OPENAI_KEY` | Sua chave de API (geralmente inicia com `sk-...`) |
| `AZURE_OPENAI_ENDPOINT` | Seu endpoint do serviço (ex: `https://seuservico.openai.azure.com/`) |
| `AZURE_DEVOPS_PAT` | Seu Token de Acesso Pessoal (PAT) do Azure DevOps |

---

## 🧩 Estrutura do Código (Explicação)
O script Python opera em 4 blocos principais:

1. **Configuração:** Importa os, requests e configura o cliente AzureOpenAI lendo as variáveis de ambiente.

2. **analisar_transcricao:** Envia o prompt complexo para o GPT-4o e força a resposta em formato JSON para dados estruturados.

3. **criar_conteudo_wiki:** O "Formatador". Converte o JSON da IA em Markdown visual (Tabelas, Negritos, Cabeçalhos).

4. **publicar_na_wiki:** O "Carteiro". Usa a biblioteca requests para enviar o PUT request autenticado para a API do Azure DevOps.

---

## 🔗 Links Úteis
Protótipo de Alta Fidelidade: [Acessar Protótipo](https://id-preview--313f5f36-c714-4112-98f9-ccf522d73f6a.lovable.app/?__lovable_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiTzA2bG5xcENLaFhQSlUxZWtZRjVObHdkWWw2MyIsInByb2plY3RfaWQiOiIzMTNmNWYzNi1jNzE0LTQxMTItOThmOS1jY2Y1MjJkNzNmNmEiLCJub25jZSI6IjdmMGFkYmYxZTY0OGVlZGQwYTg3ZDM4NzliZWZkNzZjIiwiaXNzIjoibG92YWJsZS1hcGkiLCJzdWIiOiIzMTNmNWYzNi1jNzE0LTQxMTItOThmOS1jY2Y1MjJkNzNmNmEiLCJhdWQiOlsibG92YWJsZS1hcHAiXSwiZXhwIjoxNzY2Nzc3MTE0LCJuYmYiOjE3NjYxNzIzMTQsImlhdCI6MTc2NjE3MjMxNH0.H_uq520U3cNcJ1Q0GH5QdIuB1LKxx2B4-YDoSFkr-TU)

---

## 🚀 Como Executar o Código

Siga os passos abaixo para baixar e rodar a simulação da automação no seu ambiente local.

### 1. Clonar o Repositório
Primeiro, faça o download do projeto para sua máquina utilizando o Git:

```
git clone https://github.com/gabievblog/automacao-diario-bordo.git
```

### 2. Estrutura de Pastas
Após clonar, certifique-se de que a estrutura de arquivos esteja organizada da seguinte forma:

automacao-diario-bordo/          <-- (Pasta Raiz)
└── automacao_daily_simulacao.py <-- (Script Simulação)
└── automacao_daily.py <-- (Script Principal)

### 3. Entre na pasta do projeto
cd automacao-diario-bordo

### 4. Instale as dependências (caso ainda não tenha feito)
python -m pip install requests openai

### 5. Execute o script de simulação
python automacao_daily_simulacao.py


