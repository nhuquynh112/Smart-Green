"""Package an explicit set of report evidence; never include device secrets or live DBs."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=Path(__file__).resolve().parent
OUT=ROOT/'artifacts/report-restructure-20261222'
OUT.mkdir(parents=True,exist_ok=True)
paths=set()
def add(path):
    p=ROOT/path
    assert p.is_file(),path
    paths.add(p)
def select(directory,patterns):
    for pattern in patterns:
        for p in (ROOT/directory).glob(pattern):
            if p.is_file():paths.add(p)

for name in ['Bao_cao_do_an_Smart_Garden.docx','build_report.py','finalize_report.py','restructure_report.py','package_report.py','navigation-pages.json','navigation-manifest.json','HOAN_THIEN_BUOC_2_4_20261222.md','TAI_LIEU_DA_DOI_CHIEU_20261222.md','AI_INTEGRATION_20261208.txt']:
    add('docs/bao-cao-do-an-20261130/'+name)
select('docs/bao-cao-do-an-20261130/evidence',['*.png','*.svg','USER_CONFIRMATION_20261221.md'])
select('docs/buoc-1-bang-chung-20261222',['*.png','*.md','kiem-tra-so-lieu.json'])
add('docs/decay-study-20261221/w05-context.png')
for folder in ['artifacts/delta-v4-20261206','artifacts/public-pilot-20261204','artifacts/decay-study-20261221','artifacts/history-vpd-20261221']:
    select(folder,['*.csv','protocol.json','decision.json','splits.json','completion.json','tests.txt','README.md'])
select('artifacts/delta-experiment-20261116/evaluation',['*.csv','report.json'])
select('datasets/w10',['*.csv','quality.json','segment-policy.json','segment-window-counts.csv','tests-completed.txt','http-test-host.txt','verification.txt','README.md'])
for folder in ['datasets/w11','datasets/w11-r1','datasets/w11-r2','datasets/w11-r3','datasets/w11-r4','datasets/w11-r5','datasets/sensor-check-wet-01']:
    select(folder,['README.md','quality.json'])
for name in ['docs/history-vpd-20261221/README.md','docs/decay-study-20261221/README.md','datasets/sensor-check-wet-01/review/README.md','docs/DELTA_AI_EVALUATION_2026-11-17.md','docs/AUTO_LOGIC_AUDIT_2026-11-20.md']:
    add(name)

head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
tracked=subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','docs/bao-cao-do-an-20261130'],cwd=ROOT,text=True)
assert 'restructure_report.py' in tracked,'Commit the report revision before creating the package.'
files={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
manifest={'editorial_commit':head,'scope':'Report and selected derived evidence; hardware evidence pending; not a complete application/runtime snapshot.','independent_test_completed':False,'files_sha256':files}
commit=f'Editorial commit: {head}\nThis identifies the report revision only. Hardware evidence for Step 1 is pending. Unrelated application changes are not part of this commit.\n'
readme='''# Bản báo cáo sau Bước 2–4

Mở docs/bao-cao-do-an-20261130/Bao_cao_do_an_Smart_Garden.docx.
HOAN_THIEN_BUOC_2_4_20261222.md mô tả nội dung và ánh xạ số mục.

Phụ lục bằng chứng kèm các CSV dự báo, chỉ số, quy trình và nhật ký kiểm thử được chọn để đối chiếu bảng/hình. Đây không phải bản sao đầy đủ cơ sở dữ liệu hoặc môi trường huấn luyện. Các đường dẫn giữ theo thư mục gốc Smart-Green. Không có cấu hình Wi-Fi/API key, cơ sở dữ liệu live hoặc mô hình nhị phân trong gói này.

COMMIT.txt ghi commit biên tập báo cáo; manifest.json ghi SHA-256 từng tệp đóng gói, gồm cả bằng chứng dẫn xuất không nằm trong commit đó. Không coi commit này là phiên bản firmware đang nạp hoặc toàn bộ Backend đang chạy.

Bước 1 còn chờ thông tin cây/đất/chậu/đầu dò, ảnh lắp đặt/nguồn 3V3, ba lần đo lưu lượng, biên bản an toàn gồm mất Wi-Fi, phân công và rubric nếu có. Chưa tự gán Đạt. W12 chưa kiểm thử độc lập. Bản này cần cập nhật sau khi nhận bằng chứng trước khi nộp chính thức.
'''
out=OUT/'Bao_cao_va_phu_luc_bang_chung_20261222.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('README.md',readme)
    z.writestr('COMMIT.txt',commit)
    z.writestr('manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    for p in sorted(paths):z.write(p,p.relative_to(ROOT))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for name,digest in files.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
(OUT/'COMMIT.txt').write_text(commit)
print(json.dumps({'archive':str(out),'files':len(files),'bytes':out.stat().st_size,'commit':head},ensure_ascii=False))
