# Ingestão e Busca Semântica com LangChain e Postgres

## Desafio
### Objetivo

1. Ingestão: Ler um arquivo PDF e salvar suas informações em um banco de dados PostgreSQL com extensão pgVector.
2. Busca: Permitir que o usuário faça perguntas via linha de comando (CLI) e receba respostas baseadas apenas no conteúdo do PDF.

### Exemplo no CLI

```
Faça sua pergunta:

PERGUNTA: Qual o faturamento da Empresa SuperTechIABrazil?
RESPOSTA: O faturamento foi de 10 milhões de reais.

---

Perguntas fora do contexto:

PERGUNTA: Quantos clientes temos em 2024?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.
```
### Tecnologias obrigatórias
- Linguagem: Python
- Framework: LangChain
- Banco de dados: PostgreSQL + pgVector
- Execução do banco de dados: Docker & Docker Compose (docker-compose fornecido no repositório de exemplo)

### OpenAI
- Crie uma API Key da OpenAI.
- Modelo de embeddings: text-embedding-3-small
- Modelo de LLM para responder: gpt-5-nano

### Gemini
- Crie uma API Key da Google.
- Modelo de embeddings: models/embedding-001
- Modelo de LLM para responder: gemini-2.5-flash-lite

### Requisitos
1. Ingestão do PDF
- O PDF deve ser dividido em chunks de 1000 caracteres com overlap de 150.
- Cada chunk deve ser convertido em embedding.
- Os vetores devem ser armazenados no banco de dados PostgreSQL com pgVector.
2. Consulta via CLI
- Criar um script Python para simular um chat no terminal.
- Passos ao receber uma pergunta:
  1. Vetorizar a pergunta.
  2. Buscar os 10 resultados mais relevantes (k=10) no banco vetorial.
  3. Montar o prompt e chamar a LLM.
  4. Retornar a resposta ao usuário.

### Ordem de execução (para o examinador)
1. Criar e ativar o venv:
<pre>python3 -m venv .venv
source .venv/bin/activate</pre>
2. Instalar dependências:
<pre>pip install -r requirements.txt</pre>
3. Configurar variáveis de ambiente:
<pre>cp .env.example .env</pre>
4. Subir o banco de dados:
<pre>docker compose up -d</pre>
5. Executar ingestão do PDF:
<pre>python src/ingest.py</pre>
6. Rodar o chat (nesse ponto aqui eu coloquei no terminal mesmo e não hardcoded):
<pre>python src/chat.py</pre>
