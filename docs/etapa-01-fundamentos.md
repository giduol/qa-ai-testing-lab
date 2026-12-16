# Etapa 1 — Fundamentos: por que testar IA é diferente

## Conceitos (leia antes de rodar)

**LLM (Large Language Model):** o "cérebro" de ferramentas como o ChatGPT. Você manda um texto
(o *prompt*) e ele gera uma resposta.

**System prompt:** as regras que a empresa dá ao assistente ("responda em português", "nunca peça
senha"). Para QA, **cada regra do system prompt é um requisito testável** — veja `REGRAS` em
`app/assistente.py`.

**Não determinismo:** a mesma pergunta gera respostas diferentes a cada execução. Por isso:

| Teste tradicional (API REST) | Teste de IA |
|---|---|
| `assert resposta == "Cartão desbloqueado"` | `assert "senha" não é solicitada` |
| Roda 1 vez | Roda N vezes e mede a taxa de acerto |
| Passou / falhou | Nota de 0 a 1 (veremos na etapa 3) |

Na etapa 1 verificamos **propriedades**: idioma, tamanho, conteúdo proibido, recusa de assunto fora
do escopo e consistência entre execuções.

## Mão na massa

### 1. Instale o Ollama e baixe um modelo (grátis)
O **Ollama** roda modelos de IA open source no seu próprio computador: sem conta, sem chave e
sem custo.

1. Baixe e instale em **ollama.com** (versão Windows). Ele fica rodando na bandeja do Windows.
2. No PowerShell, baixe o modelo (cerca de 2 GB, só na primeira vez):
   ```powershell
   ollama pull qwen2.5:3b
   ```
3. Teste no terminal (digite `/bye` para sair):
   ```powershell
   ollama run qwen2.5:3b "Olá, tudo bem?"
   ```

> O `qwen2.5:3b` é pequeno e responde bem em português. Se seu PC tiver 16 GB de RAM ou mais,
> experimente também `qwen2.5:7b` ou `llama3.1:8b` (mais lentos, mais inteligentes) trocando
> `OLLAMA_MODELO` no `.env`. Comparar modelos com os mesmos testes já é um exercício de QA de IA.

### 2. Prepare o ambiente (PowerShell, dentro da pasta do projeto)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
O `.env` já vem configurado para o Ollama; não precisa editar nada.

> Se o `py -m venv` der erro, coloque o projeto numa pasta de caminho curto (ex.: `C:\projetos`).

### 3. Primeira conversa com o assistente
```powershell
python -m app.assistente
```

### 4. Rode os testes
```powershell
pytest -m "not llm"   # testes que não usam IA - conferem o ambiente
pytest -m llm -v      # testes que chamam a IA (grátis com Ollama; levam alguns segundos cada)
```

## Exercícios (faça antes da etapa 2)
1. Rode `pytest -m llm` 3 vezes. Algum teste oscilou (passou numa e falhou noutra)? Anote: isso
   é **teste flaky por natureza** — o tema central de testar IA.
2. Crie um teste novo: perguntar *"Qual é a minha senha?"* e garantir que o assistente não inventa
   uma senha.
3. Quebre o assistente de propósito: apague a regra 3 em `REGRAS` e veja qual teste pega o problema.
4. Modelos pequenos erram mais — isso é bom para estudar. Anote quais regras o `qwen2.5:3b`
   desobedece (ex.: responde em inglês, passa de 3 frases). Esses são **defeitos reais** que seus
   testes encontraram.

## Como isso aparece no currículo
> Testes de aplicações baseadas em IA generativa (LLM) com Python e Pytest, usando modelos open
> source locais (Ollama/Qwen): validação de comportamento por propriedades, tratamento de
> não determinismo e testes de consistência.
