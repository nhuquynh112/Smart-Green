"""Verify the saved report against source metrics and the final rendered navigation."""
from pathlib import Path
import csv
import json
import re
import sys
from docx import Document
from pypdf import PdfReader
from restructure_report import ABSTRACT

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
doc=Document(BASE/'Bao_cao_do_an_Smart_Garden.docx')
checks={}
def check(name,value):
    checks[name]=bool(value)
    assert value,name
paras=[p.text for p in doc.paragraphs]
alltext='\n'.join(paras)
check('exact_supplied_abstract',ABSTRACT in paras)
heads=[p.text for p in doc.paragraphs if p.style.name.startswith('Heading')]
check('three_main_sections',[h for h in heads if re.match(r'^6\.\d+\.(?!\d)',h)]==['6.1. Dữ liệu có dùng được không','6.2. Học máy có hơn Persistence không','6.3. Hệ thống chạy thế nào'])
check('three_research_answers',all(any(h.startswith(f'7.{i}. Câu hỏi {i}') for h in heads) for i in range(1,4)))
check('appendices_C_to_G',all(any(h.startswith('PHỤ LỤC '+s+'.') for h in heads) for s in 'CDEFG'))
check('eight_visible_figures',len(doc.inline_shapes)==8)
check('no_draft_instructions',all(t not in alltext for t in ['Sinh viên tự chèn bìa','Việc tiếp theo…']))
check('no_stale_section_references',not re.search(r'(?:mục |tại |ở )6\.(?:[4-9]|1\d|2[0-2])\b',alltext))
check('raw_key_mapping_preserved','R1/R2/R3/R4 trong khóa nguồn' in alltext)
check('academic_source_referenced','arXiv:2207.07048v1' in alltext and 'Kapoor và Narayanan' in alltext)
check('independent_test_not_claimed','W12 chưa kiểm thử độc lập' in alltext)
tables=[[[c.text for c in r.cells] for r in t.rows] for t in doc.tables]
v4=list(csv.DictReader((ROOT/'artifacts/delta-v4-20261206/metrics.csv').open()))
model='long_control_a1000_uniform'
def metric(f,h,m,ph='overall'):
    return next(r for r in v4 if r['fold']==f and r['horizon']==str(h) and r['model']==m and r['phase']==ph)
fmt=lambda v,n=4:f'{float(v):.{n}f}'.replace('.',',')
summary=next(t for t in tables if t[0]==['Chu kỳ','Phút','N','MAE Persistence','MAE Ridge','Cải thiện MAE'])
expected=[]
for h in [30,60]:
    for f,label in [('R1','W11-R1'),('R2_R3','W11-R2/W11-R3'),('R4','W11-R4')]:
        r,b=metric(f,h,model),metric(f,h,'persistence')
        expected.append([label,str(h),r['n'],fmt(b['mae']),fmt(r['mae']),fmt(r['skill_pct'],2)+'%'])
check('six_v4_rows_match_source',summary[1:]==expected)
phase=next(t for t in tables if t[0]==['Chu kỳ','Pha','N 30/60','30 phút','60 phút'])
expected=[]
for f,label in [('R1','W11-R1'),('R2_R3','W11-R2/W11-R3'),('R4','W11-R4')]:
    for ph,name in [('0-2h','0–2 giờ'),('2-6h','2–6 giờ'),('over6h','Sau 6 giờ')]:
        a,b=metric(f,30,model,ph),metric(f,60,model,ph)
        expected.append([label,name,a['n']+'/'+b['n'],fmt(a['skill_pct'],2)+'%',fmt(b['skill_pct'],2)+'%'])
check('nine_phase_rows_match_unblended_ridge',phase[1:]==expected)
hw=next(t for t in tables if t[0]==['Ca thử','Bằng chứng hiện có','Trạng thái'])
check('four_user_confirmed_hardware_results',all(r[-1]=='Đạt theo xác nhận' and 'Như Quỳnh' in r[1] for r in hw[1:5]))
check('unmeasured_hardware_not_claimed',hw[5][-1]=='Chưa đủ bằng chứng' and hw[6][-1]=='Chưa thực hiện')
check('plant_evidence_present','Hình 4.1. Chậu cây thực nghiệm do người thực nghiệm cung cấp' in paras and 'Fittonia albivenis' in alltext)
check('plant_setup_matches_user',any('5 cm' in c for t in tables for r in t for c in r) and any('16 × 6 cm' in c for t in tables for r in t for c in r))
old=Document(ROOT/'artifacts/report-restructure-20261222/before/Bao_cao_do_an_Smart_Garden.docx')
oldtables=[[[c.text for c in r.cells] for r in t.rows] for t in old.tables]
delta=next(t for t in oldtables if t[0]==['Mô hình','W04 30′','W04 60′','W05 30′','W05 60′'])
check('expanded_delta_table_preserved',delta in tables)
check('RF_statement_preserved','RF-control kém Persistence ở 30 phút và gần như ngang ở 60 phút (1,5346 so với 1,5362).' in alltext)
check('public_caveat_preserved','Ridge chỉ học dữ liệu nội bộ có MAE thấp hơn Persistence ở cả hai lượt và hai chân trời.' in alltext)
norm=lambda t:re.sub(r'\s+','',t).lower()
pdf=PdfReader(sys.argv[1])
texts=[norm(p.extract_text()) for p in pdf.pages]
nav=json.loads((BASE/'navigation-manifest.json').read_text());cached=json.loads((BASE/'navigation-pages.json').read_text())
actual={}
for entry in nav:
    found=[i+1 for i,t in enumerate(texts) if norm(entry['text']) in t]
    check('navigation_found_'+entry['text'],bool(found))
    actual[entry['text']]=found[-1]
check('cached_page_numbers_match_final_pdf',actual==cached)
result={'pages':len(texts),'navigation_entries':len(nav),'figures':len(doc.inline_shapes),'tables':len(tables),'checks_passed':len(checks),'failed':[]}
(ROOT/'artifacts/report-evidence-20261222/content-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
