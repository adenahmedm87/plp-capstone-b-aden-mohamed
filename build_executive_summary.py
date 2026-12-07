"""Render the published Markdown executive summary as a searchable PDF."""
from pathlib import Path
import re
from html import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak

ROOT = Path(__file__).resolve().parent


def inline(text):
    """Keep emphasis while escaping document text safely."""
    text = text.replace('\u2013', '-').replace('\u2014', '-').replace('\u2011', '-')
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escape(text))


def build():
    """Create a two-page executive PDF from the canonical written summary."""
    output = ROOT / 'reports/executive_summary.pdf'
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='PesaTitle', fontName='Helvetica-Bold', fontSize=19,
                              leading=23, textColor=colors.HexColor('#142D3C'), spaceAfter=12))
    styles.add(ParagraphStyle(name='PesaHeading', fontName='Helvetica-Bold', fontSize=12,
                              leading=15, textColor=colors.HexColor('#087F8C'),
                              spaceBefore=12, spaceAfter=5, keepWithNext=True))
    styles.add(ParagraphStyle(name='PesaBody', fontName='Helvetica', fontSize=10.5,
                              leading=14.2, alignment=TA_LEFT, spaceAfter=8,
                              textColor=colors.HexColor('#142D3C')))
    story = []
    source = (ROOT / 'reports/executive_summary.md').read_text()
    for block in re.split(r'\n\s*\n', source.strip()):
        text = ' '.join(block.splitlines())
        if text.startswith('# '):
            story.append(Paragraph(inline(text[2:]), styles['PesaTitle']))
        elif text.startswith('## '):
            if text == '## Recommendations':
                story.append(PageBreak())
            story.append(Paragraph(inline(text[3:]), styles['PesaHeading']))
        else:
            story.append(Paragraph(inline(text), styles['PesaBody']))
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor('#536675'))
        canvas.drawString(44, 27, 'PesaPulse | ADEN AHMED MOHAMED | PLP 1M DEVIS')
        canvas.drawRightString(A4[0] - 44, 27, str(doc.page))
        canvas.restoreState()
    SimpleDocTemplate(str(output), pagesize=A4, leftMargin=44, rightMargin=44,
                      topMargin=40, bottomMargin=44,
                      title='PesaPulse: Executive Summary',
                      author='ADEN AHMED MOHAMED').build(story, onFirstPage=footer, onLaterPages=footer)
    print('Saved reports/executive_summary.pdf')


if __name__ == '__main__':
    build()
