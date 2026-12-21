"""Gera a versão PDF do relatório revisado a partir do Markdown."""
from pathlib import Path
from xml.sax.saxutils import escape
import re

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path(reportlab.__file__).parent / 'fonts'
pdfmetrics.registerFont(TTFont('Vera', str(FONT_DIR/'Vera.ttf')))
pdfmetrics.registerFont(TTFont('VeraBold', str(FONT_DIR/'VeraBd.ttf')))
pdfmetrics.registerFontFamily('Vera', normal='Vera', bold='VeraBold', italic='Vera', boldItalic='VeraBold')
styles = getSampleStyleSheet()
for style in styles.byName.values():
    style.fontName = 'Vera'
styles.add(ParagraphStyle(name='Corpo',fontName='Vera',fontSize=9.5,leading=15,spaceAfter=8))
styles.add(ParagraphStyle(name='TituloProjeto',fontName='VeraBold',fontSize=19,leading=25,
                          textColor=colors.HexColor('#145c57'),spaceAfter=13))
styles.add(ParagraphStyle(name='SecaoProjeto',fontName='VeraBold',fontSize=13,leading=18,
                          textColor=colors.HexColor('#145c57'),spaceBefore=13,spaceAfter=7,keepWithNext=True))
styles.add(ParagraphStyle(name='SubProjeto',parent=styles['SecaoProjeto'],fontSize=11,leading=15))
styles.add(ParagraphStyle(name='Celula',fontName='Vera',fontSize=7.5,leading=11))


def inline(text):
    text = escape(text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#167a72">\1</link>',text)
    text = re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
    text = re.sub(r'\*([^*]+)\*',r'<i>\1</i>',text)
    text = re.sub(r'\x60([^\x60]+)\x60',r'\1',text)
    return text


def rodape(canvas, doc):
    canvas.setFont('Vera',8)
    canvas.setFillColor(colors.HexColor('#526563'))
    canvas.drawString(2*cm,1.2*cm,'MapBiomas 2015 · Relatório revisado')
    canvas.drawRightString(A4[0]-2*cm,1.2*cm,str(doc.page))


def main():
    doc = SimpleDocTemplate(str(ROOT/'relatorio_revisado.pdf'),pagesize=A4,
                            rightMargin=2*cm,leftMargin=2*cm,topMargin=2*cm,bottomMargin=2*cm,
                            title='Análise de acurácia do MapBiomas 2015',author='Pedro Caio Morais Borges')
    lines = (ROOT/'relatorio_revisado.md').read_text(encoding='utf-8').splitlines()
    story, i = [], 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line.startswith('!['):
            path = re.search(r'\]\(([^)]+)\)',line).group(1)
            img = Image(str(ROOT/path))
            ratio = min(16*cm/img.imageWidth, 15*cm/img.imageHeight)
            img.drawWidth, img.drawHeight = img.imageWidth*ratio, img.imageHeight*ratio
            story.extend([img,Spacer(1,8)])
        elif line.startswith('|'):
            rows = [line]
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip()); i += 1
            cells = [[Paragraph(inline(c.strip()),styles['Celula']) for c in r.strip('|').split('|')]
                     for r in rows if not re.fullmatch(r'[| :\-]+',r)]
            widths = ([3.6*cm,3.5*cm,9.7*cm] if len(cells[0]) == 3 else
                      [16.8*cm/len(cells[0])]*len(cells[0]))
            table = Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcece9')),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#167a72')),
                ('BOTTOMPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5)]))
            story.append(KeepTogether([table,Spacer(1,9)]))
        elif line.startswith('#'):
            level = len(line)-len(line.lstrip('#'))
            style = 'TituloProjeto' if level == 1 else 'SecaoProjeto' if level == 2 else 'SubProjeto'
            story.append(Paragraph(inline(line[level:].strip()),styles[style]))
        else:
            if line.startswith('- '):
                line = '• ' + line[2:]
            story.append(Paragraph(inline(line),styles['Corpo']))
    doc.build(story,onFirstPage=rodape,onLaterPages=rodape)


if __name__ == '__main__':
    main()
