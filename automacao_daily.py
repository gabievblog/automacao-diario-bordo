import os
import json
import requests
from openai import AzureOpenAI
from datetime import datetime

# 1. CONFIGURAÇÕES (O Python pega as senhas do seu Windows aqui)

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),  
    api_version="2024-02-15-preview",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

ORGANIZATION = "https://dev.azure.com/Loglab/"  
PROJECT = "CMMI-HOSPITALAR"
WIKI_ID = "Wiki"         
PAT = os.getenv("AZURE_DEVOPS_PAT") 

# 2. FUNÇÃO QUE CONVERSA COM A IA

def analisar_transcricao(texto_transcricao):
    print("Analisando transcrição com IA...")
    
    prompt_sistema = """
    Você é um Scrum Master AI da empresa LogLab. 
    Analise a transcrição da Daily, corrija o texto e extraia informações para um Diário de Bordo.
    
    REGRAS:
    1. Identifique TODOS os participantes presentes.
    2. Identifique Tasks (números de 4-6 dígitos).
    3. Calcule % de aderência baseado na fala do condutor sobre total de devs.
    4. Analise se a fala é objetiva. Se enrolar muito, marque "Discurso não objetivo".
    5. Estruture o resumo da discussão de forma formal.
    
    SAÍDA ESPERADA (Formato JSON):
    {
        "participantes_nomes": ["Nome 1", "Nome 2"],
        "percentual_aderencia": "XX% (X/Y Desenvolvedores)",
        "resumo_discussao": "Texto corrido formal resumindo a reunião...",
        "detalhamento": [
            {
                "nome": "Participante",
                "projeto": "Nome do Projeto/Linguagem",
                "ontem": "O que fez (com ID da Task)",
                "hoje": "O que vai fazer",
                "impedimento": "Sim/Não e qual"
            }
        ],
        "alertas_ia": "Algum alerta sobre contexto errado ou falta de objetividade."
    }
    """

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": texto_transcricao}
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)

# 3. FUNÇÃO QUE CRIA O MARKDOWN (O visual da Wiki)

def criar_conteudo_wiki(dados):
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    
    conteudo = f"# Sprint 32 - Daily {data_hoje}\n\n"
    conteudo += f"**Data:** {data_hoje}\n"
    conteudo += f"**Aderência:** {dados['percentual_aderencia']}\n"
    conteudo += f"**Participantes:** {', '.join(dados['participantes_nomes'])}\n\n"
    
    conteudo += "## Discussão\n"
    conteudo += f"{dados['resumo_discussao']}\n\n"
    
    conteudo += "## Detalhamento Técnico\n"
    conteudo += "| Participante | Projeto | Ontem (Realizado) | Hoje (Planejado) | Impedimentos |\n"
    conteudo += "| :--- | :--- | :--- | :--- | :--- |\n"
    
    for item in dados['detalhamento']:
        conteudo += f"| **{item['nome']}** | {item['projeto']} | {item['ontem']} | {item['hoje']} | {item['impedimento']} |\n"

    if dados.get('alertas_ia'):
        conteudo += f"\n> **Nota da IA:** {dados['alertas_ia']}"

    return conteudo

# 4. FUNÇÃO QUE ENVIA PARA O AZURE DEVOPS

def publicar_na_wiki(conteudo_markdown):
    print("Publicando na Wiki do Azure...")
    
    data_hoje = datetime.now().strftime("%Y-%m-%d")
    titulo_pagina = f"Diário de Bordo - {data_hoje}"
    
    url = f"https://dev.azure.com/{ORGANIZATION}/{PROJECT}/_apis/wiki/wikis/{WIKI_ID}/pages?path=Diário de Bordo/{titulo_pagina}&api-version=7.1"
    
    auth = ('', PAT)
    
    payload = {
        "content": conteudo_markdown
    }
    
    headers = {'Content-Type': 'application/json'}
    
    response = requests.put(url, json=payload, headers=headers, auth=auth)
    
    if response.status_code in [200, 201]:
        print("✅ Sucesso! Diário de bordo criado.")
    else:
        print(f"❌ Erro ao criar wiki: {response.status_code}")
        print(response.text)

# 5. EXECUÇÃO PRINCIPAL

if __name__ == "__main__":
    transcricao_exemplo = """
    Condutor: Bom dia pessoal, estamos com 5 desenvolvedores aqui, falta um.
    Ana: Bom dia. No projeto Hospitalar, ontem finalizei o backend da task 286728. Hoje vou fazer testes. Sem impedimentos.
    Diego: Eu estou no Prontuário. Ontem corrigi o fluxo de assinatura. Hoje vou ver a questão do acesso simultâneo. Estou com um impedimento critico no banco de dados.
    """
    
    dados_estruturados = analisar_transcricao(transcricao_exemplo)
    
    markdown_final = criar_conteudo_wiki(dados_estruturados)
    
    print("\n--- VISUALIZAÇÃO PRÉVIA ---")
    print(markdown_final)
    print("---------------------------\n")
    
    publicar_na_wiki(markdown_final)
