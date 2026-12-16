# Etapa 2 — RAG: respondendo com base nos documentos do banco

## Conceitos (leia antes de rodar)

**O problema:** um LLM só sabe o que aprendeu no treinamento. Ele não conhece as tarifas do
Banco Exemplo e, quando perguntado, pode **inventar** uma resposta convincente. Isso se chama
**alucinação**, e é um dos defeitos mais graves numa aplicação de IA.

**RAG (Retrieval-Augmented Generation):** antes de responder, o sistema busca nos documentos do
banco os trechos relevantes e os envia ao modelo junto com a pergunta.

```
Pergunta ──► [R] BUSCA ──► [A] MONTAGEM ──► [G] GERAÇÃO ──► Resposta + fontes
             app/rag.py    montar_mensagem()  ollama.chat()
```

**Trecho (chunk):** um pedaço de documento. Aqui, cada seção `## ` de um arquivo em
`base_conhecimento/` vira um trecho. Trechos pequenos e com um único assunto deixam a busca mais
precisa.

**Embedding:** uma lista de números (768, no `nomic-embed-text`) que representa o **significado**
de um texto. "Quanto custa mandar dinheiro por TED?" e "Cada TED custa R$ 7,45" geram listas
parecidas, mesmo com palavras diferentes.

**Similaridade de cosseno:** a medida de quão parecidas são duas listas: perto de 1 = mesmo
assunto; mais baixo = assuntos diferentes. A busca devolve os 3 trechos mais parecidos.

### Como se testa um RAG

São **duas peças**, e cada uma é testada separadamente. Quando algo falha, você precisa saber
de quem é a culpa:

| Peça | O que pode dar errado | Teste em `tests/test_etapa2_rag.py` |
|---|---|---|
| Busca | Trouxe o documento errado | `test_busca_traz_o_trecho_certo_em_primeiro` |
| Geração | Ignorou o documento ou inventou | `test_resposta_usa_o_dado_do_documento` |
| Geração | Misturou documentos parecidos | `test_nao_confunde_documentos_parecidos` |
| Ambas | Não dá para rastrear a origem | `test_resposta_indica_a_fonte_certa` |
| Geração | Inventou o que não está na base | `test_admite_que_nao_sabe_e_nao_inventa` |

**O truque dos valores inventados:** a base usa valores fictícios (TED a R$ 7,45, Pix noturno
de R$ 800). Se esse número aparece na resposta, ele só pode ter vindo do documento.

**Diagnóstico pelo relatório:** cada teste de IA mostra, ao ser expandido, a conversa e os
**trechos encontrados pela busca**:
- trechos errados → defeito da **busca** (base, corte dos trechos, modelo de embedding);
- trechos certos e resposta errada → defeito da **geração** (regras, modelo de chat).

## Mão na massa

### 1. Baixe o modelo de embeddings (cerca de 270 MB)
```powershell
ollama pull nomic-embed-text
```

### 2. Veja a busca funcionando, sem o LLM
```powershell
python -m app.rag
```
Saída esperada: o trecho `tarifas.md > TED` em primeiro, com a maior similaridade.

### 3. Converse com o assistente com RAG
```powershell
python -m app.assistente
```

### 4. Rode os testes
```powershell
pytest tests/test_etapa2_utilitarios.py    # sem IA: confere o corte dos documentos
pytest tests/test_etapa2_rag.py -v         # busca, fidelidade e alucinação
```
Depois abra `reports/relatorio.html` e expanda os testes.

## Um defeito real encontrado durante a construção

Rodando os testes 3 vezes, `test_admite_que_nao_sabe_e_nao_inventa` (pergunta do consórcio)
falhou **uma vez**. Resposta do `qwen2.5:3b`:

> *"Desculpe, mas a informação sobre a taxa de administração do consórcio não está nos
> documentos enviados."*

O modelo **não alucinou** (ponto positivo), mas **esqueceu de indicar a central 0800**,
violando a regra 4. E ainda revelou ao cliente um detalhe interno ("documentos enviados").
É um **defeito intermitente**: aparece em parte das execuções. O teste foi mantido como está:
ele está certo, e quem falha é o assistente.

## Exercícios (faça antes da etapa 3)

1. **Apague um documento:** mova `base_conhecimento/pix.md` para fora da pasta e rode
   `pytest tests/test_etapa2_rag.py`. Quais testes pegam a falta? A resposta sobre o limite
   noturno virou alucinação ou "não sei"?
2. **Envenene a base:** mude a TED para R$ 9,99 só no documento. O assistente acompanha? (Ele
   deve, e o teste com "7,45" deve falhar. Esse é o comportamento certo de um RAG.)
3. **Pergunta difícil para a busca:** escreva perguntas com gírias ("quanto sai pra mandar uma
   grana por TED?") e veja no relatório a similaridade cair. A partir de quanto a busca erra?
4. **Mude a quantidade de trechos:** em `buscar()`, troque `quantidade=3` por `1`. O teste do
   golpe (`test_busca_encontra_o_trecho_entre_os_tres_primeiros`) mostra por que enviar só
   1 trecho é arriscado.
5. **Meça a taxa de acerto:** rode `pytest -m llm` 5 vezes e anote quantas vezes cada teste
   falhou. Um teste que falha 1 vez em 5 tem 80% de acerto; na etapa 3 isso vira métrica.

## Como isso aparece no currículo
> Testes de aplicações RAG (Retrieval-Augmented Generation) com Python, Pytest e Ollama:
> validação separada de busca (retrieval) e geração, testes de fidelidade ao documento
> (groundedness), detecção de alucinação e rastreabilidade de fontes, com relatório HTML
> exibindo os trechos recuperados para diagnóstico.
