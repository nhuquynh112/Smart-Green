"""Format report navigation and captions; refresh cached page references after render."""
from pathlib import Path
import re, json
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.shared import Pt, Inches

BASE=Path(__file__).resolve().parent

def bookmark(p,name,idx):
 a=OxmlElement('w:bookmarkStart');a.set(qn('w:id'),str(idx));a.set(qn('w:name'),name)
 b=OxmlElement('w:bookmarkEnd');b.set(qn('w:id'),str(idx))
 p._p.insert(0,a);p._p.append(b)

def field(p,kind,text=None):
 r=OxmlElement('w:r');e=OxmlElement('w:fldChar');e.set(qn('w:fldCharType'),kind);r.append(e);p._p.append(r)
 if text:
  r=OxmlElement('w:r');e=OxmlElement('w:instrText');e.set(qn('xml:space'),'preserve');e.text=text;r.append(e);p._p.append(r)

def finalize(doc,out):
 # Three-level semantic headings; no cover generated.
 for p in doc.paragraphs:
  if re.match(r'^(\d+|[A-Z])\.\d+\.\d+\.',p.text):p.style='Heading 3'
  elif re.match(r'^(\d+|[A-Z])\.\d+\.',p.text):p.style='Heading 2'
 doc.core_properties.title='Smart Garden — Hệ thống giám sát và tưới cây IoT kết hợp dự báo độ ẩm đất'
 # Every table receives a caption based on its surrounding section.
 chapter='';section='';counts={};caps=[]
 for el in list(doc.element.body):
  if el.tag==qn('w:p'):
   p=Paragraph(el,doc._body);t=p.text
   m=re.match(r'^CHƯƠNG (\d+)\.',t)
   if m:chapter=m.group(1)
   appendix=re.match(r'^PHỤ LỤC ([A-Z])\.',t)
   if appendix:chapter=appendix.group(1)
   if p.style.name.startswith('Heading'):section=t
  elif el.tag==qn('w:tbl'):
   if not chapter:continue
   counts[chapter]=counts.get(chapter,0)+1
   title=re.sub(r'^(?:\d+|[A-Z])(?:\.\d+)*\.\s*','',section)
   if section.startswith('6.3.3.'):title='Tổng hợp hồ sơ kiểm thử phần mềm'
   if section.startswith('C.1.'):title='MAE mức tuyệt đối và ΔSoil trên cùng cửa sổ W04–W05'
   if section.startswith('4.8.'):title='Thời gian, nhật ký tưới và vai trò các phiên W11-R1–W11-R6'
   if section.startswith('5.1.'):title='Kết nối cảm biến, bơm và nguồn cấp theo hồ sơ thiết kế'
   titles={
    '3.4.2.':'Thông số bảo vệ bơm trong cấu hình nguồn',
    'F.2.2.':'Tín hiệu tại phần đầu sau tưới — HGB control, lịch sử 15 phút',
    'C.2.1.':'MAE, RMSE và Bias trên W10 tại chân trời 30 phút',
    'C.2.2.':'MAE, RMSE và Bias trên W10 tại chân trời 60 phút',
    'C.3.1.':'Thay đổi MAE khi bổ sung C4 vào tập huấn luyện',
    'G.2.1.':'Sai số Persistence và Ridge v4 theo chu kỳ ở 30 phút',
    'G.2.2.':'Sai số Persistence và Ridge v4 theo chu kỳ ở 60 phút',
    'G.3.1.':'Biến thiên ADC sau loại xu hướng trong các đoạn kiểm tra',
    'E.2.1.':'MAE và skill trung bình qua ba lượt forward',
    'E.2.2.':'MAE và skill trung bình trong LOCO sáu chu kỳ',
    'E.3.1.':'Skill Ridge pha trộn theo chu kỳ và giai đoạn sau tưới'}
   for prefix,description in titles.items():
    if section.startswith(prefix):title=description
   custom=el.find('./'+qn('w:tblPr')+'/'+qn('w:tblCaption'))
   if custom is not None:title=custom.get(qn('w:val'))
   cp=OxmlElement('w:p');el.addprevious(cp);p=Paragraph(cp,doc._body)
   p.text=f'Bảng {chapter}.{counts[chapter]}. {title}';p.style='Caption'
   p.paragraph_format.keep_with_next=True;p.paragraph_format.space_before=Pt(6)
   caps.append(p)
 # Ensure table widths and paragraphs fit A4 printable width.
 for t in doc.tables:
  for row in t.rows:
   rowpr=row._tr.get_or_add_trPr()
   if rowpr.find(qn('w:cantSplit')) is None:rowpr.append(OxmlElement('w:cantSplit'))
   for c in row.cells:
    for p in c.paragraphs:p.paragraph_format.widow_control=True
 # Source locations for numeric evidence remain explicit in prose and appendix.
 excluded={'TÓM TẮT ĐỒ ÁN','MỤC LỤC','DANH MỤC BẢNG','DANH MỤC HÌNH','DANH MỤC VIẾT TẮT','Từ khóa','Quy ước đọc báo cáo'}
 entries=[];figs=[];tables=[]
 for p in doc.paragraphs:
  if p.style.name.startswith('Heading') and p.text not in excluded:
   level=int(p.style.name.split()[-1]);entries.append((p,level))
  if p.style.name=='Caption' and p.text.startswith('Hình '):figs.append((p,1))
  if p.style.name=='Caption' and p.text.startswith('Bảng '):tables.append((p,1))
 mapping_path=BASE/'navigation-pages.json'
 pages=json.loads(mapping_path.read_text()) if mapping_path.exists() else {}
 nav=[];idx=100
 for marker,items,instr in [('[[TOC]]',entries,' TOC \\o "1-3" \\h \\z \\u '),('[[TABLES]]',tables,' TOC \\t "Caption,1" \\h '),('[[FIGURES]]',figs,' TOC \\t "Caption,1" \\h ')]:
  slot=next(p for p in doc.paragraphs if p.text==marker)
  slot.clear();slot.paragraph_format.space_after=Pt(0)
  # TOC field can be refreshed after the student's cover is inserted.
  # Lists use cached hyperlinks; Word's main TOC field updates all headings.
  if marker=='[[TOC]]':field(slot,'begin',instr);field(slot,'separate')
  tail=slot._p
  for source,level in items:
   idx+=1;anchor=f'sg_report_{idx}';bookmark(source,anchor,idx)
   el=OxmlElement('w:p');tail.addnext(el);tail=el;q=Paragraph(el,doc._body)
   q.paragraph_format.left_indent=Inches(.18*(level-1));q.paragraph_format.space_after=Pt(2)
   q.paragraph_format.line_spacing=Pt(13.5);q.paragraph_format.tab_stops.add_tab_stop(Inches(6.6),2,1)
   link=OxmlElement('w:hyperlink');link.set(qn('w:anchor'),anchor)
   r=OxmlElement('w:r');pr=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'22');pr.append(sz);r.append(pr)
   tx=OxmlElement('w:t');tx.text=source.text;r.append(tx);link.append(r);q._p.append(link)
   q.add_run('\t')
   pf=OxmlElement('w:fldSimple');pf.set(qn('w:instr'),' PAGEREF '+anchor+' \\h ')
   rr=OxmlElement('w:r');rp=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'22');rp.append(sz);rr.append(rp);tt=OxmlElement('w:t');tt.text=str(pages.get(source.text,'—'));rr.append(tt);pf.append(rr);q._p.append(pf)
   nav.append({'text':source.text,'level':level,'anchor':anchor,'kind':marker})
  if marker=='[[TOC]]':field(Paragraph(tail,doc._body),'end')
 # References have hanging indent, normal numerals, and italic journal/book titles.
 inrefs=False
 for p in doc.paragraphs:
  if p.text=='TÀI LIỆU THAM KHẢO':inrefs=True;continue
  if p.text.startswith('PHỤ LỤC A'):inrefs=False
  if inrefs and re.match(r'^\[\d+\]',p.text):
   p.paragraph_format.left_indent=Inches(.35);p.paragraph_format.first_line_indent=Inches(-.35)
   p.paragraph_format.space_after=Pt(8);p.paragraph_format.line_spacing=1.08
   text=p.text
   if text.startswith('[11] '):p.paragraph_format.page_break_before=True
   for title in ['Technometrics','Mach. Learn.','Ann. Statist.','Comput. Electron. Agric.','IFAC-PapersOnLine','Forecasting: Principles and Practice']:
    if title in text:
     a,b=text.split(title,1);p.clear();p.add_run(a);p.add_run(title).italic=True;p.add_run(b);break
   for r in p.runs:r.font.size=Pt(11)
 (BASE/'navigation-manifest.json').write_text(json.dumps(nav,ensure_ascii=False,indent=2))
 doc.save(out)

if __name__=='__main__':
 import sys
 from pypdf import PdfReader
 pdf=PdfReader(sys.argv[1]);norm=lambda t:re.sub(r'\s+','',t).lower()
 texts=[norm(p.extract_text()) for p in pdf.pages]
 manifest=json.loads((BASE/'navigation-manifest.json').read_text());mapping={};unmatched=[]
 # Last match ignores duplicate mentions in the TOC itself.
 for item in manifest:
  needle=norm(item['text']);matches=[i+1 for i,t in enumerate(texts) if needle in t]
  if matches:mapping[item['text']]=matches[-1]
  else:unmatched.append(item['text'])
 (BASE/'navigation-pages.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2))
 print(json.dumps({'pages':len(texts),'entries':len(mapping),'unmatched':unmatched},ensure_ascii=False))
