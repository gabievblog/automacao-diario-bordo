#MODO SIMULAÇÃO SEM CHAVE DE ACESSO

import os
import json
import requests
from datetime import datetime

# Configurações do Azure DevOps
ORGANIZATION = "https://dev.azure.com/Loglab/"  # Ex: dev.azure.com/NomeDaEmpresa
PROJECT = "CMMI-HOSPITALAR"
WIKI_ID = "Wiki"           # Geralmente é o mesmo nome do projeto ou "wiki"
PAT = os.getenv("AZURE_DEVOPS_PAT") # Personal Access Token

# ==============================================================================
# 2. FUNÇÃO QUE CONVERSA COM A IA (MODIFICADA PARA TESTE SEM CHAVE)
# ==============================================================================
def analisar_transcricao(texto_transcricao):
    print("⚠️ MODO SIMULAÇÃO: Pulando conexão com IA e usando dados de teste...")
    
    # Em vez de conectar na Azure OpenAI, nós "fingimos" a resposta que ela daria.
    # Isso permite testar o resto do código (criação da Wiki) sem precisar da chave agora.
    
    resposta_simulada = {
        "participantes_nomes": ["Ana Paula", "Diego Lanes", "João Silva (Condutor)"],
        "percentual_aderencia": "100% (3/3 Desenvolvedores)",
        "resumo_discussao": "A reunião focou na resolução de impedimentos críticos no módulo Hospitalar. Ana Paula reportou sucesso nos testes de backend, enquanto Diego trouxe um alerta importante sobre bloqueios no banco de dados que afetam a homologação. O time definiu prioridade total para resolver esse bloqueio hoje.",
        "detalhamento": [
            {
                "nome": "Ana Paula",
                "projeto": "Hospitalar / Backend",
                "ontem": "Finalizou testes da Task #286728",
                "hoje": "Início da documentação da API",
                "impedimento": "Não"
            },
            {
                "nome": "Diego Lanes",
                "projeto": "Prontuário",
                "ontem": "Correção de fluxo de assinatura",
                "hoje": "Mitigação de acesso simultâneo",
                "impedimento": "Sim: Bloqueio de permissão no banco (Task #299100)"
            }
        ],
        "alertas_ia": "Nenhuma inconsistência detectada."
    }

    # Retorna os dados falsos imediatamente
    return resposta_simulada

# ==============================================================================
# 3. FUNÇÃO QUE CRIA O MARKDOWN (O visual da Wiki)
# ==============================================================================
def criar_conteudo_wiki(dados):
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    
    # Cabeçalho e Participantes
    conteudo = f"# Sprint 32 - Daily {data_hoje}\n\n"
    conteudo += f"**Data:** {data_hoje}\n"
    conteudo += f"**Aderência:** {dados['percentual_aderencia']}\n"
    conteudo += f"**Participantes:** {', '.join(dados['participantes_nomes'])}\n\n"
    
    # Discussão
    conteudo += "## Discussão\n"
    conteudo += f"{dados['resumo_discussao']}\n\n"
    
    # Detalhamento Técnico (A Tabela)
    conteudo += "## Detalhamento Técnico\n"
    conteudo += "| Participante | Projeto | Ontem (Realizado) | Hoje (Planejado) | Impedimentos |\n"
    conteudo += "| :--- | :--- | :--- | :--- | :--- |\n"
    
    for item in dados['detalhamento']:
        conteudo += f"| **{item['nome']}** | {item['projeto']} | {item['ontem']} | {item['hoje']} | {item['impedimento']} |\n"

    # Alertas da IA (Se houver)
    if dados.get('alertas_ia'):
        conteudo += f"\n> **Nota da IA:** {dados['alertas_ia']}"

    return conteudo

# ==============================================================================
# 4. FUNÇÃO QUE ENVIA PARA O AZURE DEVOPS
# ==============================================================================
def publicar_na_wiki(conteudo_markdown):
    print("🚀 Publicando na Wiki do Azure...")
    
    data_hoje = datetime.now().strftime("%Y-%m-%d")
    titulo_pagina = f"Diário de Bordo - {data_hoje}"
    
    # URL da API do Azure DevOps para criar página
    url = f"https://dev.azure.com/{ORGANIZATION}/{PROJECT}/_apis/wiki/wikis/{WIKI_ID}/pages?path=Diário de Bordo/{titulo_pagina}&api-version=7.1"
    
    # Autenticação
    auth = ('', PAT) # O usuário é vazio, a senha é o PAT
    
    # Dados para enviar
    payload = {
        "content": conteudo_markdown
    }
    
    headers = {'Content-Type': 'application/json'}
    
    # Envia a requisição (PUT cria ou atualiza)
    response = requests.put(url, json=payload, headers=headers, auth=auth)
    
    if response.status_code in [200, 201]:
        print("✅ Sucesso! Diário de bordo criado.")
    else:
        print(f"❌ Erro ao criar wiki: {response.status_code}")
        print(response.text)

# ==============================================================================
# 5. EXECUÇÃO PRINCIPAL (Simulação)
# ==============================================================================
if __name__ == "__main__":
    # Aqui simulamos o texto que viria da Task "Reunião de Daily"
    transcricao_exemplo = """
    Condutor: Bom dia pessoal, estamos com 5 desenvolvedores aqui, falta um.
    Ana: Bom dia. No projeto Hospitalar, ontem finalizei o backend da task 286728. Hoje vou fazer testes. Sem impedimentos.
    Diego: Eu estou no Prontuário. Ontem corrigi o fluxo de assinatura. Hoje vou ver a questão do acesso simultâneo. Estou com um impedimento critico no banco de dados.
    """
    
    # 1. IA analisa
    dados_estruturados = analisar_transcricao(transcricao_exemplo)
    
    # 2. Monta o visual
    markdown_final = criar_conteudo_wiki(dados_estruturados)
    
    # 3. Mostra como ficou (apenas para teste local)
    print("\n--- VISUALIZAÇÃO PRÉVIA ---")
    print(markdown_final)
    print("---------------------------\n")
    
    # 4. Envia para o Azure (Descomente a linha abaixo para funcionar de verdade)
    # publicar_na_wiki(markdown_final)