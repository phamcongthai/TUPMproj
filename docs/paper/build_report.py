"""Render the Vietnamese manuscript to editable Word and a portable HTML preview."""
from pathlib import Path
import hashlib
import html
import json
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'build/artifacts'
OUT.mkdir(parents=True, exist_ok=True)
SOURCE = HERE/'report.md'
STATS = json.loads((HERE/'verified-statistics.json').read_text(encoding='utf-8'))
DOCX = OUT/'bao-cao-baseline-startup-food-app.docx'
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.1)
sec.left_margin = Cm(2.7)
sec.right_margin = Cm(2.2)
sec.header_distance = sec.footer_distance = Cm(1)
sec.different_first_page_header_footer = True

normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(13)
normal.paragraph_format.line_spacing = 1.25
normal.paragraph_format.space_after = Pt(7)
normal.paragraph_format.widow_control = True
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for name, size in [('Title',20),('Heading 1',17),('Heading 2',14),('Heading 3',13)]:
    style = doc.styles[name]
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor.from_string('16324A')
    style.font.bold = True
    style.paragraph_format.space_before = Pt(8)
    style.paragraph_format.space_after = Pt(9)
    style.paragraph_format.keep_with_next = True
caption = doc.styles['Caption']
caption.font.name = 'Times New Roman'
caption.font.size = Pt(11)
caption.font.italic = True
caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
caption.paragraph_format.space_after = Pt(8)
caption.paragraph_format.line_spacing = 1.05

hp = sec.header.paragraphs[0]
hp.text = 'FOOD APP  |  BASELINE PROFILES VÀ STARTUP PROFILES'
hp.style = 'Normal'
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hp.runs[0].font.size = Pt(9)
hp.runs[0].font.color.rgb = RGBColor.from_string('657382')
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
run._r.addnext(field)

def inline(p, text):
    for part in re.split(r'(`[^`]+`|\*\*[^*]+\*\*)', text):
        if not part: continue
        if part.startswith('`'):
            r=p.add_run(part[1:-1]); r.font.name='Consolas'; r.font.size=Pt(9.5)
            # Word can wrap long paths/hashes without changing the stored text.
            rPr=r._r.get_or_add_rPr(); wrap=OxmlElement('w:noProof'); rPr.append(wrap)
        elif part.startswith('**'):
            p.add_run(part[2:-2]).bold=True
        else: p.add_run(part)

def add_table(rows, widths=None):
    table=doc.add_table(rows=1, cols=len(rows[0]))
    table.style='Table Grid'
    table.autofit=widths is None
    if widths:
        for col,width in zip(table.columns,widths): col.width=Cm(width)
    for i, row in enumerate(rows):
        cells=table.rows[0].cells if i==0 else table.add_row().cells
        for cell, value in zip(cells,row):
            p=cell.paragraphs[0]
            p.paragraph_format.space_after=Pt(4)
            p.paragraph_format.space_before=Pt(4)
            p.paragraph_format.line_spacing=1.05
            p.alignment=WD_ALIGN_PARAGRAPH.LEFT
            inline(p,value)
            for r in p.runs:
                r.font.size=Pt(10.5)
                r.bold = i==0
            if i==0:
                shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'E8EFF5')
                cell._tc.get_or_add_tcPr().append(shade)
        if widths:
            for cell,width in zip(cells,widths): cell.width=Cm(width)
        trPr=table.rows[i]._tr.get_or_add_trPr()
        no_split=OxmlElement('w:cantSplit'); trPr.append(no_split)
        if i==0:
            repeat=OxmlElement('w:tblHeader'); trPr.append(repeat)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

def fmt(v):
    return f'{v:,.3f}'.replace(',','@').replace('.',',').replace('@','.')

def statistics_rows(key):
    rows=[['Chỉ số / bản','n','Trung vị (ms)','TB (ms)','Min–max (ms)']]
    for metric in ['TTID','TTFD']:
        for c in (['D','E'] if key=='baseline' else ['E','F']):
            s=STATS[key][f'{c}_{metric}']
            rows.append([f'{metric} / {c}',str(s['n']),fmt(s['median']),fmt(s['mean']),f"{fmt(s['min'])}–{fmt(s['max'])}"])
    return rows

def html_table(rows):
    return '<table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 else "td"}>{html.escape(v)}</{"th" if i==0 else "td"}>' for v in row)+'</tr>' for i,row in enumerate(rows))+'</table>'

def html_inline(s):
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',html.escape(s))

source=SOURCE.read_text(encoding='utf-8')
pages=source.split('<!-- page -->')
table_count=0
html_pages=[]
for page_idx, page in enumerate(pages):
    first_paragraph=len(doc.paragraphs)
    blocks=re.split(r'\n\s*\n',page.strip())
    hp=[]
    for block in blocks:
        block=block.strip()
        if not block: continue
        if block=='{{TOC}}':
            p=doc.add_paragraph()
            toc=OxmlElement('w:fldSimple'); toc.set(qn('w:instr'),'TOC \\o "1-1" \\h \\z \\u')
            p._p.append(toc)
            hp.append('<p>Mục lục tự động trong bản Word/PDF.</p>')
        elif block.startswith('{{TABLE:'):
            key=block[8:-2]
            table_count+=1
            label=f'Bảng {table_count}. '+{'baseline':'So sánh trước và sau khi dùng Baseline (đợt trước).',
                   'exploratory':'Startup Profile — đợt đo đầu.',
                   'confirmation':'Startup Profile — đợt đo lại.'}[key]
            doc.add_paragraph(label,'Caption')
            rows=statistics_rows(key); add_table(rows, [2.4,.8,3.2,3.2,6.5])
            hp.append('<p class="caption">'+label+'</p>'+html_table(rows))
        elif block.startswith('!['):
            match=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',block)
            label, name=match.groups()
            image_path=HERE/name
            with Image.open(image_path) as im: w,h=im.size
            # Tall process diagrams fit vertically; measured plots keep a readable width.
            max_height=9.0 if '08-' in name else 8.7
            width=min(16.1,max_height*w/h)
            p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next=True
            p.paragraph_format.space_after=Pt(3)
            p.add_run().add_picture(str(image_path),width=Cm(width))
            doc.add_paragraph(label,'Caption')
            hp.append(f'<figure><img src="{name}"><figcaption>{html.escape(label)}</figcaption></figure>')
        elif block.startswith('|'):
            table_count+=1
            labels={1:'Câu hỏi nghiên cứu và cách kiểm tra.',2:'Cách sử dụng hai loại profile.',
                    3:'Ý nghĩa của các chỉ số.',4:'Những yếu tố cần giữ giống nhau khi so sánh.',
                    5:'Thiết bị và công cụ.',6:'Các trường hợp được so sánh.',10:'Kích thước APK và DEX.',
                    11:'Kết quả những lần thử Startup trước đây.',12:'Kết quả chính và trường hợp đã đo.'}
            label=f'Bảng {table_count}. '+labels.get(table_count,'Đối chiếu cấu hình.')
            doc.add_paragraph(label,'Caption')
            rows=[]
            for line in block.splitlines():
                cells=[x.strip() for x in line.strip().strip('|').split('|')]
                if all(re.fullmatch(r':?-+:?',x) for x in cells): continue
                rows.append(cells)
            add_table(rows); hp.append('<p class="caption">'+label+'</p>'+html_table(rows))
        elif block.startswith('#'):
            m=re.match(r'(#+) (.*)',block,re.S); level=len(m[1]); text=m[2]
            p=doc.add_paragraph(text,'Title' if page_idx in (0,2) and level==1 else f'Heading {min(level,3)}')
            if page_idx==0:
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before=Pt(55)
                p.paragraph_format.space_after=Pt(28)
            hp.append(f'<h{level}>{html.escape(text)}</h{level}>')
        else:
            p=doc.add_paragraph(); inline(p,block.replace('\n',' '))
            if page_idx==0:
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after=Pt(16)
            if page_idx==24:
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing=1.05
                p.paragraph_format.space_after=Pt(5)
                for r in p.runs: r.font.size=Pt(11)
            hp.append('<p>'+html_inline(block.replace('\n',' '))+'</p>')
    if page_idx:
        doc.paragraphs[first_paragraph].paragraph_format.page_break_before=True
    html_pages.append('<section>'+''.join(hp)+'</section>')

doc.core_properties.title='Nghiên cứu và thực nghiệm Baseline Profiles và Startup Profiles trên Food App'
doc.core_properties.subject='Bản thảo báo cáo tiểu luận; dữ liệu thực nghiệm trên Android 13'
doc.core_properties.author='Nhóm thực hiện — cần bổ sung thông tin trên bìa'
doc.core_properties.keywords='Android, Baseline Profiles, Startup Profiles, Macrobenchmark'
doc.save(DOCX)
preview='''<!doctype html><html lang="vi"><meta charset="utf-8"><title>Báo cáo Food App</title>
<style>body{margin:0;background:#e8edf1;color:#172b3b;font:18px/1.5 Georgia,"Times New Roman",serif}section{box-sizing:border-box;width:210mm;min-height:297mm;padding:22mm 24mm;margin:16px auto;background:white;box-shadow:0 2px 8px #ccd}h1{font-size:26px;line-height:1.25}h2{font-size:21px}p{text-align:justify}figure{margin:16px 0;text-align:center}img{max-width:100%;max-height:340px}figcaption,.caption{font-size:14px;font-style:italic;text-align:center}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:7px;border:1px solid #b8c4cf;text-align:left}th{background:#e8eff5}code{font:12px Consolas,monospace;overflow-wrap:anywhere}a{overflow-wrap:anywhere}@media print{body{background:white}section{margin:0;box-shadow:none;break-after:page}}@media(max-width:820px){section{width:100%;padding:24px}}
</style>'''+''.join(html_pages)+'</html>'
(HERE/'report.html').write_text(preview,encoding='utf-8')
checks={'source_pages':len(pages),'figures':len(re.findall(r'!\[',source)),
        'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'docx':str(DOCX),'note':'Word repagination/PDF export must run after this step.'}
(OUT/'report-build.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False))
