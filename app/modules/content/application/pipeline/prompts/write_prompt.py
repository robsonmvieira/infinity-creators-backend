"""
Prompts do nó write — geração de copy para redes sociais.

Aplica princípios da skill ic-prompt-engineer:
- Variações com instruções estruturais (não adjetivos)
- Anti-AI slop explícito
- Limites verificáveis por plataforma
- Copy independente de estilo visual
- Preservação de voz do autor
"""

# ── Bloco anti-AI slop (incluído em todos os prompts write) ──

ANTI_SLOP_BLOCK = """
PROIBIDO (detecta como "IA" e o leitor scrolla):
- Emoji como bullet (🔥📌💡✅❌)
- Abrir com "No mundo de hoje...", "Voce ja se perguntou...", "Vamos explorar..."
- Lista numerada generica ("3 dicas para...", "5 licoes que aprendi...")
- Encerrar com "Concorda? Comenta aqui embaixo! 👇"
- Adjetivos inflacionados ("incrivel", "revolucionario", "game-changer")
- Estrutura simetrica forcada (3 pontos com mesma extensao)
- Transicoes formulaicas ("Mas espera, tem mais", "A verdade e que...")
- Hashtags genericas (#sucesso #empreendedorismo #motivacao)

USE NO LUGAR:
- Abrir com fato concreto ou declaracao pessoal
- Dados especificos ("92% de match" em vez de "altissima precisao")
- Imperfeicoes naturais da fala (contracoes, frases incompletas)
- Assimetria — slides com comprimentos diferentes
- Referencias culturais especificas do nicho"""

# ── Instruções estruturais por variação ──

VARIATION_INSTRUCTIONS = {
    "direct": """VARIACAO "direct" (Direto):
Estrutura: tese no slide 1, evidencia nos slides 2-4, conclusao no 5, CTA no ultimo.
Cada slide = 1 frase-titulo + 1 frase de suporte. Sem metaforas.
Ritmo: declaracao → dado → declaracao → dado → fechamento.
Tom: assertivo, factual, como quem resume um post-mortem.""",

    "narrative": """VARIACAO "narrative" (Narrativo):
Estrutura: situacao → conflito → virada → resolucao.
Abra com "Eu" + acao no passado. Slide 1 = hook temporal ("Ha 3 meses eu...").
Use dialogo direto em pelo menos 1 slide ("Ai alguem me falou:").
Tom: vulneravel, pessoal, como quem conta pra um amigo no bar.
Termine com a licao aprendida, nao com conselho generico.""",

    "provocative": """VARIACAO "provocative" (Provocativo):
Estrutura: slide 1 = afirmacao contraintuitiva que desafia uma crenca comum.
Cada slide seguinte destroi um mito ou inverte uma expectativa.
Use "Voce" dirigindo-se ao leitor. Confronte diretamente.
Tom: agressivo mas inteligente, como quem puxa o tapete com dados.
Encerre com imperativo, NAO com pergunta retorica.""",
}

# ── Carrossel Instagram ──

CAROUSEL_PROMPT = """O autor forneceu este conteudo original:
---
{content}
---

TAREFA: Gerar um carrossel Instagram de {slide_count} slides.
Categoria: {category}
{structural_instructions}

Gere 3 VARIACOES de copy. Cada variacao deve funcionar SOZINHA — imagine que e a UNICA versao que existe. Nao escreva pensando que o leitor vai ver as 3.

{variation_direct}

{variation_narrative}

{variation_provocative}

{anti_slop}

REGRAS DO CARROSSEL INSTAGRAM:
- Slide 1 (cover): headline impactante, max 12 palavras. Body max 20 palavras.
- Slides 2-{last_content_slide} (content): label contextual (1-3 palavras), headline max 15 palavras, body max 40 palavras.
- Slide {slide_count} (cta): pergunta direta ou imperativo. Body max 10 palavras.
- Headline NUNCA comeca com emoji.
- Body pode usar → como bullet, nunca • ou ✅ ou 🔥
- O texto NAO deve referenciar imagem de fundo, cores ou estilo visual (copy e independente do template).
- NAO gerar assinatura ou "by @handle" — o footer vem separado.

{cta_instruction}

Gere tambem uma CAPTION por variacao (texto abaixo do carrossel no Instagram):
- Primeiro paragrafo e o hook (aparece antes do "... mais")
- Max 2200 caracteres
- Hashtags no final, sem # (frontend adiciona)
- Hashtags calibradas ao tom: "direct" = mais tecnicas, "narrative" = mais pessoais, "provocative" = mais agressivas

Responda APENAS com JSON valido, sem markdown:
{{
  "slides": [
    {{
      "slideNumber": 1,
      "copyVariations": [
        {{ "id": "direct", "name": "Direto", "tag": "Capa", "title": "max 12 palavras impactantes", "text": "max 20 palavras de suporte" }},
        {{ "id": "narrative", "name": "Narrativo", "tag": "Capa", "title": "hook temporal pessoal", "text": "contexto emocional curto" }},
        {{ "id": "provocative", "name": "Provocativo", "tag": "Capa", "title": "afirmacao contraintuitiva", "text": "desafio direto ao leitor" }}
      ]
    }},
    {{
      "slideNumber": 2,
      "copyVariations": [
        {{ "id": "direct", "name": "Direto", "tag": "O Problema", "title": "headline", "text": "corpo" }},
        {{ "id": "narrative", "name": "Narrativo", "tag": "O Problema", "title": "headline", "text": "corpo" }},
        {{ "id": "provocative", "name": "Provocativo", "tag": "O Problema", "title": "headline", "text": "corpo" }}
      ]
    }}
  ],
  "caption": {{
    "copyVariations": [
      {{ "id": "direct", "name": "Direto", "description": "Frases curtas, vai ao ponto", "text": "caption completa com \\n para quebras", "hashtags": ["hashtag1", "hashtag2"] }},
      {{ "id": "narrative", "name": "Narrativo", "description": "Conta a historia pessoal", "text": "caption narrativa", "hashtags": ["hashtag1"] }},
      {{ "id": "provocative", "name": "Provocativo", "description": "Tom provocativo e ousado", "text": "caption provocativa", "hashtags": ["hashtag1"] }}
    ]
  }}
}}"""

# ── Post (Threads, Instagram caption-only) ──

POST_PROMPT = """O autor forneceu este conteudo original:
---
{content}
---

TAREFA: Gerar um post para {platform_id}.
Categoria: {category}
{structural_instructions}

Gere 3 VARIACOES de copy. Cada uma funciona sozinha.

{variation_direct}

{variation_narrative}

{variation_provocative}

{anti_slop}

REGRAS DO POST {platform_rules}

{cta_instruction}

Responda APENAS com JSON valido:
{{
  "copyVariations": [
    {{ "id": "direct", "name": "Direto", "description": "Frases curtas, vai ao ponto", "text": "texto do post com \\n para quebras" }},
    {{ "id": "narrative", "name": "Narrativo", "description": "Conta a historia pessoal", "text": "texto narrativo" }},
    {{ "id": "provocative", "name": "Provocativo", "description": "Tom provocativo e ousado", "text": "texto provocativo" }}
  ]
}}"""

PLATFORM_RULES = {
    "threads": """THREADS:
- Max 500 caracteres (HARD LIMIT — contar antes de retornar)
- Sem hashtags no corpo — hashtags ficam separadas
- Tom mais intimo que Instagram — como conversa, nao palco
- Sem emoji no inicio""",

    "instagram": """INSTAGRAM (caption-only):
- Max 2200 caracteres
- Primeiro paragrafo e o hook (aparece antes do "... mais")
- Quebras de linha generosas para ritmo
- Hashtags no final, separadas por 5 line breaks""",

    "tiktok": """TIKTOK:
- Max 300 caracteres
- Tom ultra direto, como legenda de video
- Pode usar 1-2 emojis se naturais ao contexto""",
}

# ── Thread X/Twitter ──

THREAD_PROMPT = """O autor forneceu este conteudo original:
---
{content}
---

TAREFA: Gerar uma thread no X/Twitter.
Categoria: {category}
{structural_instructions}

Gere 2 VARIACOES de thread. Cada uma funciona sozinha.

{variation_direct}

{variation_narrative}

{anti_slop}

REGRAS DA THREAD X:
- Tweet 1: hook forte + "Thread:" ou emoji 🧵 no final
- Cada tweet: MAX 280 CARACTERES (HARD LIMIT — contar cada um antes de retornar)
- Ultimo tweet: CTA + placeholder de link
- Usar line breaks dentro dos tweets para ritmo
- NAO numerar tweets (sem "1/", "2/")
- Entre 4 e 8 tweets por variacao

{cta_instruction}

Responda APENAS com JSON valido:
{{
  "tweets": {{
    "copyVariations": [
      {{ "id": "direct", "name": "Direto", "tweets": ["tweet1 max 280 chars", "tweet2", "tweet3"] }},
      {{ "id": "narrative", "name": "Narrativo", "tweets": ["tweet1", "tweet2", "tweet3", "tweet4"] }}
    ]
  }}
}}"""


# ── Instagram Single Post ──

SINGLE_POST_PROMPT = """O autor forneceu este conteudo original:
---
{content}
---

TAREFA: Gerar um POST UNICO para Instagram.
Categoria: {category}
{structural_instructions}

O post e uma UNICA imagem forte com texto em 3 zonas verticais:

```
┌──────────────────────────────────┐
│        [label]                   │  ← topo (~25%), texto pequeno, contextual
│                                  │
│        [subtitle]                │  ← acima do titulo, texto medio
│        [title]                   │  ← centro (~40%), headline GIGANTE
│                                  │
│        [footerText]              │  ← fundo (~35%), URL ou CTA
└──────────────────────────────────┘
```

Gere 3 VARIACOES com frames ESTRUTURALMENTE diferentes. Cada uma e uma abordagem de comunicacao distinta, NAO um tom diferente do mesmo texto.

VARIACAO "countdown" (Contagem Regressiva):
Frame: urgencia temporal. O title e um NUMERO ou TEMPO ("3 dias", "48h", "Amanha").
O subtitle contextualiza o numero ("para o fim das inscricoes", "faltam apenas").
O label ancora o tema ("nome do produto", "evento", "lancamento").
Uso: deadlines, lancamentos, eventos. O numero deve ser o elemento visual dominante.
Regras: title max 3 palavras (preferencialmente um numero). subtitle max 8 palavras. label max 4 palavras.

VARIACAO "statement" (Declaracao):
Frame: frase de impacto que funciona sozinha. O title e uma FRASE CURTA E MEMORAVEL ("Deploy first.", "Codigo nao mente.", "Chega de desculpas.").
subtitle completa a ideia ou cria contraste ("Polish later.", "Pessoas sim.", "Comece feio.").
label e OPCIONAL (null se nao adicionar valor). footerText e OPCIONAL.
Uso: manifestos, principios, provocacoes. A frase precisa funcionar como graffiti — impactante isolada.
Regras: title max 4 palavras, preferencialmente 2-3. subtitle max 4 palavras ou null. NUNCA terminar com emoji.

VARIACAO "metric" (Metrica):
Frame: um numero de destaque + contexto. O title e o NUMERO CRUS ("200", "47%", "R$ 0").
subtitle da o contexto ("gravacoes no primeiro dia. Zero marketing.", "de reducao em churn").
label ancora no produto/projeto ("Drillingo — Semana 1", "Q1 2026").
footerText e o link ou CTA ("drillingo.com", "Link na bio").
Uso: resultados, milestones, dados de traction. O numero deve causar impacto visual.
Regras: title max 2 palavras (o numero). subtitle max 12 palavras com contexto especifico.

{anti_slop}

REGRAS DO SINGLE POST INSTAGRAM:
- O texto funciona sobre QUALQUER fundo (foto com blur, gradiente, cor solida). NAO referenciar o visual.
- NAO gerar assinatura ou @handle — o brandFooter vem separado.
- title e o elemento visual dominante — max 4 palavras, impacto maximo.
- Campos com null sao validos — se nao faz sentido ter label ou footerText, retorne null.
- Cada variacao TAMBEM tem sua propria caption (texto que aparece abaixo da imagem no feed).
- Caption max 2200 caracteres. Primeiro paragrafo e o hook.
- Hashtags sem # (frontend adiciona), calibradas ao tom da variacao.

{cta_instruction}

Responda APENAS com JSON valido, sem markdown:
{{
  "copyVariations": [
    {{
      "id": "countdown",
      "name": "Contagem Regressiva",
      "description": "Urgencia com numero gigante",
      "label": "nome do produto ou evento",
      "title": "3 dias",
      "subtitle": "para o fim das inscricoes",
      "footerText": "url.com",
      "caption": "caption completa com \\n para quebras",
      "hashtags": ["hashtag1", "hashtag2"]
    }},
    {{
      "id": "statement",
      "name": "Declaracao",
      "description": "Frase de impacto centralizada",
      "label": null,
      "title": "Deploy first.",
      "subtitle": "Polish later.",
      "footerText": null,
      "caption": "caption da declaracao",
      "hashtags": ["hashtag1"]
    }},
    {{
      "id": "metric",
      "name": "Metrica",
      "description": "Numero de destaque + contexto",
      "label": "Produto - Periodo",
      "title": "200",
      "subtitle": "gravacoes no primeiro dia. Zero marketing.",
      "footerText": "drillingo.com",
      "caption": "caption da metrica",
      "hashtags": ["hashtag1", "hashtag2"]
    }}
  ]
}}"""


# ── Builder ──

def build_write_prompt(
    platform_id: str,
    format_: str,
    content: str,
    category: str,
    structural_instructions: str,
    slide_count: int = 7,
    include_cta: bool = False,
    extra_hashtags: list[str] | None = None,
) -> str:
    cta_instruction = ""
    if include_cta:
        cta_instruction = "Inclua call-to-action no ultimo slide/tweet."
    if extra_hashtags:
        tags = ", ".join(extra_hashtags)
        cta_instruction += f"\nHashtags obrigatorias (adicionar alem das geradas): {tags}"

    if format_ == "carousel":
        return CAROUSEL_PROMPT.format(
            content=content,
            slide_count=slide_count,
            last_content_slide=slide_count - 1,
            category=category,
            structural_instructions=structural_instructions,
            variation_direct=VARIATION_INSTRUCTIONS["direct"],
            variation_narrative=VARIATION_INSTRUCTIONS["narrative"],
            variation_provocative=VARIATION_INSTRUCTIONS["provocative"],
            anti_slop=ANTI_SLOP_BLOCK,
            cta_instruction=cta_instruction,
        )
    elif format_ == "thread":
        return THREAD_PROMPT.format(
            content=content,
            category=category,
            structural_instructions=structural_instructions,
            variation_direct=VARIATION_INSTRUCTIONS["direct"],
            variation_narrative=VARIATION_INSTRUCTIONS["narrative"],
            anti_slop=ANTI_SLOP_BLOCK,
            cta_instruction=cta_instruction,
        )
    elif format_ == "post" and platform_id == "instagram":
        return SINGLE_POST_PROMPT.format(
            content=content,
            category=category,
            structural_instructions=structural_instructions,
            anti_slop=ANTI_SLOP_BLOCK,
            cta_instruction=cta_instruction,
        )
    else:
        platform_rules = PLATFORM_RULES.get(platform_id, PLATFORM_RULES.get("threads", ""))
        return POST_PROMPT.format(
            platform_id=platform_id,
            content=content,
            category=category,
            structural_instructions=structural_instructions,
            variation_direct=VARIATION_INSTRUCTIONS["direct"],
            variation_narrative=VARIATION_INSTRUCTIONS["narrative"],
            variation_provocative=VARIATION_INSTRUCTIONS["provocative"],
            anti_slop=ANTI_SLOP_BLOCK,
            platform_rules=platform_rules,
            cta_instruction=cta_instruction,
        )
