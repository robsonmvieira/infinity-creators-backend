import io
import json
import logging
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

logger = logging.getLogger("youtube.pdf")


class PdfGeneratorService:

    @staticmethod
    def generate(
        title: str,
        channel: str,
        duration: str,
        url: str,
        transcript: str,
        summary: str,
        comment_insights: dict | None,
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=18,
            spaceAfter=12,
            textColor=colors.HexColor("#1a1a2e"),
        )
        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading2"],
            fontSize=14,
            spaceBefore=16,
            spaceAfter=8,
            textColor=colors.HexColor("#16213e"),
        )
        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            spaceAfter=6,
        )

        elements: list = []

        # Header
        now = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
        elements.append(Paragraph(f"Extracao de Conteudo YouTube", title_style))
        elements.append(Paragraph(f"Gerado em: {now}", body_style))
        elements.append(Spacer(1, 12))

        # Video metadata table
        meta_data = [
            ["Titulo", title or "N/A"],
            ["Canal", channel or "N/A"],
            ["Duracao", duration or "N/A"],
            ["URL", url or "N/A"],
        ]
        meta_table = Table(meta_data, colWidths=[4 * cm, 12 * cm])
        meta_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e8e8e8")),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(meta_table)
        elements.append(Spacer(1, 16))

        # Summary
        if summary:
            elements.append(Paragraph("Resumo do Video", heading_style))
            for paragraph in summary.split("\n"):
                paragraph = paragraph.strip()
                if paragraph:
                    safe = (
                        paragraph.replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;")
                    )
                    elements.append(Paragraph(safe, body_style))
            elements.append(Spacer(1, 12))

        # Transcription
        if transcript:
            elements.append(Paragraph("Transcricao Completa", heading_style))
            for chunk in PdfGeneratorService._chunk_text(transcript, 2000):
                safe = (
                    chunk.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )
                elements.append(Paragraph(safe, body_style))
            elements.append(Spacer(1, 12))

        # Comment insights
        if comment_insights and comment_insights.get("message") is None:
            elements.append(
                Paragraph("Analise de Comentarios", heading_style)
            )
            insights_text = json.dumps(
                comment_insights, ensure_ascii=False, indent=2
            )
            for line in insights_text.split("\n"):
                safe = (
                    line.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )
                elements.append(Paragraph(safe, body_style))

        doc.build(elements)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

    @staticmethod
    def _chunk_text(text: str, max_chars: int = 2000) -> list[str]:
        if len(text) <= max_chars:
            return [text]

        chunks = []
        while text:
            if len(text) <= max_chars:
                chunks.append(text)
                break
            split_at = text.rfind(" ", 0, max_chars)
            if split_at == -1:
                split_at = max_chars
            chunks.append(text[:split_at])
            text = text[split_at:].lstrip()
        return chunks
