from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc=Document()
section=doc.sections[0]
section.top_margin=section.bottom_margin=Inches(.85)
section.left_margin=section.right_margin=Inches(1)
for name in ['Normal','Title','Heading 1','Heading 2','Caption']:
    doc.styles[name].font.name='Times New Roman'
for name,size in [('Normal',12),('Title',20),('Heading 1',15),('Heading 2',13),('Caption',10)]:
    doc.styles[name].font.size=Pt(size)
doc.styles['Normal'].paragraph_format.space_after=Pt(6)
doc.styles['Normal'].paragraph_format.line_spacing=1.1
footer=section.footer.paragraphs[0]
footer.add_run('TransitGap Bengaluru   /   ')
field=OxmlElement('w:fldSimple')
field.set(qn('w:instr'),'PAGE')
footer._p.append(field)
lines=Path('docs/FINAL_REPORT.md').read_text().splitlines()
images={'### Walking and integration':('04','Figure 1. Straight-line and network bus walking access.'),
        '### Pilot and feeder optimization':('07','Figure 2. Ward gap shares and the Kundalahalli pilot.'),
        '### Accuracy and sensitivity':('11','Figure 3. Baseline and optimized pilot scenarios.')}
i=0
while i<len(lines):
    line=lines[i]
    if line in images:
        prefix,caption=images[line]
        doc.add_picture(str(next(Path('maps/final').glob(prefix+'_*.png'))),width=Inches(6.45))
        doc.paragraphs[-1].paragraph_format.keep_with_next=True
        doc.add_paragraph(caption,'Caption')
    if line.startswith('|'):
        table_rows=[]
        while i<len(lines) and lines[i].startswith('|'):
            if '---' not in lines[i]:table_rows.append([v.strip() for v in lines[i].strip('|').split('|')])
            i+=1
        table=doc.add_table(rows=0,cols=len(table_rows[0]))
        table.style='Light Shading Accent 1'
        for idx,row in enumerate(table_rows):
            tr=table.add_row()
            if idx==0:tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
            tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for c,value in zip(tr.cells,row):c.text=value
        continue
    if line.startswith('# '):doc.add_paragraph(line[2:],'Title')
    elif line.startswith('## '):doc.add_paragraph(line[3:],'Subtitle')
    elif line.startswith('### '):doc.add_heading(line[4:],1)
    elif line:doc.add_paragraph(line)
    i+=1
doc.save('docs/TransitGap_Technical_Report.docx')
