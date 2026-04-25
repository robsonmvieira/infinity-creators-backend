ROUTE_PROMPT = """Voce e um classificador de conteudo para redes sociais.

Dado o conteudo abaixo e as plataformas habilitadas, decida:
1. A CATEGORIA do conteudo (se category == "auto")
2. O FORMATO ideal para cada plataforma (se format == "auto")
3. Um RESUMO curto (max 50 palavras) do conteudo para guiar busca de imagens
4. Instrucoes estruturais para o redator

REGRAS DE DECISAO DE FORMATO:
- Input > 200 palavras OU input narrativo com arco temporal → carousel (Instagram), thread (X)
- Input < 50 palavras E factual → post (todas as plataformas)
- Input com lista de itens → carousel (Instagram), thread (X)
- Input com milestone/numero → post (Instagram single post com destaque do numero)
- Input curto + statement/frase de impacto → post (Instagram single post)
- formatOverride sempre tem prioridade sobre auto-detect
- Threads e SEMPRE post (nao suporta outros formatos)
- TikTok e SEMPRE reel

INSTAGRAM — CAROUSEL vs POST:
- Instagram retorna carousel OU post, NUNCA ambos
- carousel: conteudo longo, educativo, narrativo, com multiplos pontos
- post: statement curto, metrica de destaque, contagem regressiva, frase de impacto
- Na duvida entre carousel e post para Instagram, prefira carousel (mais engajamento)

REGRAS DE DECISAO DE CATEGORIA:
Categorias: feature-launch, builder-in-public, tip, milestone, behind-the-scenes, engagement
- Lancamento de algo novo → feature-launch
- Processo pessoal de construcao → builder-in-public
- Ensinamento pratico → tip
- Numero/resultado alcancado → milestone
- Rotina, bastidores, decisao → behind-the-scenes
- Pergunta, provocacao, debate → engagement

SLIDE COUNT (para carousel):
- Input curto (< 100 palavras): 5 slides
- Input medio (100-300 palavras): 6 slides
- Input longo (> 300 palavras): 7 slides

CONTEUDO:
{content}

PLATAFORMAS:
{platforms_json}

CATEGORIA SOLICITADA: {category}

Responda APENAS com JSON valido, sem markdown:
{{
  "category": "string",
  "categorySource": "user" ou "auto",
  "inputSummary": "resumo max 50 palavras, especifico, descreve cenas nao conceitos",
  "decisions": [
    {{
      "platformId": "string",
      "format": "carousel" | "post" | "thread" | "reel" | "story",
      "formatSource": "auto" | "user" | "override",
      "slideCount": numero ou null,
      "structuralInstructions": "instrucoes especificas para o redator"
    }}
  ]
}}"""
