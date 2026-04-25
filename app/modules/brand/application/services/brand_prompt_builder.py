"""
Infinity Creators — Brand DNA → System Prompt Builder

Recebe o objeto de Brand DNA e monta o system prompt
que alimenta os agentes de criacao de conteudo.
"""

TONALITY_MAP: dict[str, list[tuple[tuple[int, int], str]]] = {
    "formality": [
        ((0, 25), "Tom formal. Estrutura de artigo. Vocabulario preciso. Sem girias."),
        ((25, 50), "Profissional mas acessivel. Linguagem direta, sem ser rigida."),
        ((50, 75), "Conversacional. Frases curtas. Como quem explica pra um colega."),
        ((75, 100), "Casual. Girias naturais, abreviacoes, tom de DM ou tweet."),
    ],
    "professionalism": [
        ((0, 25), "Serio e factual. Sem humor. Dados e argumentos falam."),
        ((25, 50), "Profissional com personalidade. Observacao leve quando natural, sem forcar."),
        ((50, 75), "Espirituoso. Analogias inesperadas, tom de quem se diverte escrevendo."),
        ((75, 100), "Humor e o veiculo. Ironia, sarcasmo leve, referencias pop."),
    ],
    "detail": [
        ((0, 25), "Telegrafico. So o essencial. Maximo 2-3 frases por ponto."),
        ((25, 50), "Conciso. De contexto suficiente, sem floreio."),
        ((50, 75), "Detalhado. Explique o porque, de exemplos concretos."),
        ((75, 100), "Narrativo. Conte a historia completa — bastidores, decisoes, aprendizados."),
    ],
}


def _resolve_tonality(slider_id: str, value: int) -> str:
    ranges = TONALITY_MAP.get(slider_id, [])
    for (low, high), instruction in ranges:
        if low <= value < high:
            return instruction
    return ranges[-1][1] if ranges else ""


def _format_anchor(anchor: dict) -> str:
    parts = [f'"""\n{anchor["content"]}\n"""']
    if anchor.get("annotation"):
        parts.append(f"↳ Por que esse texto e referencia: {anchor['annotation']}")
    return "\n".join(parts)


def _format_anti_pattern(ap: dict) -> str:
    parts = [f'"""\n{ap["content"]}\n"""']
    if ap.get("annotation"):
        parts.append(f"↳ O que ha de errado: {ap['annotation']}")
    return "\n".join(parts)


def _format_learned_patterns(patterns: list[dict]) -> str:
    active = [p for p in patterns if p.get("status") in ("suggested", "applied")]
    if not active:
        return ""

    lines = ["PADROES APRENDIDOS DAS SUAS EDICOES (aplique todos):"]
    for p in active:
        confidence = f"({p['edits']} edicoes confirmam)" if p.get("edits") else ""
        lines.append(f"  • {p['text']} {confidence}")
    return "\n".join(lines)


class BrandPromptBuilder:

    @staticmethod
    def build_system_prompt(brand_dna: dict) -> str:
        persona = brand_dna.get("persona", {})
        audience = brand_dna.get("audience", "")
        tonality = brand_dna.get("tonality", [])
        rules = brand_dna.get("writingRules", {})
        refs = brand_dna.get("references", {})
        language = brand_dna.get("language", "pt-BR")

        # 1. Identidade
        persona_block = (
            f'Voce e o ghostwriter de "{persona.get("name", "o autor")}".\n'
            f'{persona.get("bio", "")}'
        )
        if persona.get("styleReferences"):
            refs_str = ", ".join(persona["styleReferences"])
            persona_block += f"\nReferencias de estilo que admira: {refs_str}"

        # 2. Tom de voz
        tone_lines = []
        for slider in tonality:
            instruction = _resolve_tonality(slider["id"], slider["value"])
            if instruction:
                tone_lines.append(instruction)
        tone_block = "\n".join(tone_lines)

        # 3. Audiencia
        audience_block = f"AUDIENCIA-ALVO:\n{audience}" if audience else ""

        # 4. Regras de escrita
        always = rules.get("alwaysUse", [])
        never = rules.get("neverUse", [])
        rules_block = "REGRAS DE ESCRITA:"
        if always:
            rules_block += "\n\nSEMPRE:"
            for rule in always:
                rules_block += f"\n  ✓ {rule}"
        if never:
            rules_block += "\n\nNUNCA:"
            for rule in never:
                rules_block += f"\n  ✗ {rule}"

        # 5. Padroes aprendidos
        learned_block = _format_learned_patterns(refs.get("learnedPatterns", []))

        # 6. Referencias-ancora (few-shot positivo)
        anchors = refs.get("anchors", [])
        anchors_block = ""
        if anchors:
            examples = "\n\n---\n\n".join(_format_anchor(a) for a in anchors)
            anchors_block = (
                "REFERENCIAS DE TOM — imite o ritmo, a estrutura e as escolhas "
                f"destes textos:\n\n{examples}"
            )

        # 7. Anti-padroes (few-shot negativo)
        anti_patterns = refs.get("antiPatterns", [])
        anti_block = ""
        if anti_patterns:
            examples = "\n\n---\n\n".join(
                _format_anti_pattern(ap) for ap in anti_patterns
            )
            anti_block = (
                "ANTI-PADROES — NUNCA produza texto parecido com estes exemplos:"
                f"\n\n{examples}"
            )

        # 8. Instrucao core
        core_instruction = (
            "INSTRUCAO FUNDAMENTAL:\n"
            "Voce FORMATA e ADAPTA o input do autor. Nao inventa informacao.\n"
            "As palavras e expressoes originais do autor tem prioridade absoluta.\n"
            "Imperfeicoes naturais da fala sao boas — nao \"corrija\" para soar polido.\n"
            f"Escreva em {language}. Mantenha o idioma consistente."
        )

        # Montagem final
        sections = [
            persona_block,
            "",
            "TOM DE VOZ:",
            tone_block,
            "",
            audience_block,
            "",
            rules_block,
            "",
            learned_block,
            "",
            anchors_block,
            "",
            anti_block,
            "",
            core_instruction,
        ]

        prompt = "\n".join(sections)
        while "\n\n\n" in prompt:
            prompt = prompt.replace("\n\n\n", "\n\n")

        return prompt.strip()
