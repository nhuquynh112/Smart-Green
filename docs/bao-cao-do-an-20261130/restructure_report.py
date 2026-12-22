"""Organize the report around the three research questions; preserve evidence tables."""
import csv
import re
from copy import deepcopy
from pathlib import Path
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.shared import Inches, Pt

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
ABSTRACT = 'Đồ án xây dựng hệ thống Smart Garden cho một chậu cây, gồm ESP32, FastAPI, PostgreSQL và Dashboard, đồng thời đánh giá khả năng dự báo độ ẩm đất sau 30 và 60 phút khi không tưới thêm. Dữ liệu thực được kiểm định theo phiên và chia theo chu kỳ tưới để hạn chế rò rỉ. Mô hình học máy dự báo độ thay đổi độ ẩm và được so sánh với Persistence (giữ nguyên giá trị hiện tại). Trong đánh giá hồi cứu trên ba chu kỳ, Ridge thay đổi MAE so với Persistence như sau (dấu dương là giảm sai số): 17,94%, 2,88% và −13,26% ở 30 phút; 26,26%, 5,92% và 1,95% ở 60 phút. Kết quả chưa đạt tiêu chí ổn định, nên Persistence được giữ làm dự báo chính, Ridge chỉ chạy thử nghiệm và AI không có quyền điều khiển bơm. Hạn chế chính là chỉ có một chậu cây, ít chu kỳ và chưa có kiểm thử độc lập.'

def restructure(doc, table):
    body = doc.element.body
    original_elements=set(body)
    def txt(el):
        return Paragraph(el, doc._body).text if el.tag == qn('w:p') else ''
    def para(t, style=None):
        return doc.add_paragraph(t, style)
    def head(t, level=2, newpage=False):
        p = doc.add_heading(t, level)
        p.paragraph_format.page_break_before = newpage
        return p
    def titled_table(title, headers, rows, widths):
        t = table(headers, rows, widths)
        tag = OxmlElement('w:tblCaption'); tag.set(qn('w:val'), title)
        t._tbl.tblPr.append(tag)
        return t
    def figure(path, title):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Inches(6.5))
        para(title, 'Caption').alignment = 1

    # Abstract replaces the six older result paragraphs, with exact supplied text.
    first = next(p for p in doc.paragraphs if p.text.startswith('Đồ án xây dựng hệ thống Smart Garden nhằm'))
    stop = next(p for p in doc.paragraphs if p.text == 'Từ khóa')
    cur = first._p.getnext()
    first.text = ABSTRACT
    while cur is not stop._p:
        nxt = cur.getnext(); body.remove(cur); cur = nxt

    c6 = next(p._p for p in doc.paragraphs if p.text.startswith('CHƯƠNG 6.'))
    c7 = next(p._p for p in doc.paragraphs if p.text.startswith('CHƯƠNG 7.'))
    refs = next(p._p for p in doc.paragraphs if p.text == 'TÀI LIỆU THAM KHẢO')
    # Save original sections before replacing the main narrative.
    blocks = {}; key = None; cur = c6.getnext()
    while cur is not c7:
        nxt = cur.getnext(); value = txt(cur)
        m = re.match(r'^(6\.\d+)\.(?!\d)', value)
        if value.startswith('6.1.1.'): key = '6.1.1'
        elif m: key = m.group(1)
        if key: blocks.setdefault(key, []).append(cur)
        body.remove(cur); cur = nxt
    # All original table data used in the appendices remain unchanged.
    before = set(body)
    head('6.1. Dữ liệu có dùng được không')
    para('Dữ liệu đủ để hình thành cửa sổ dự báo ở những đoạn đáp ứng chính sách chất lượng, nhưng không phải mọi mẫu thu được đều dùng để học máy. Bảng tổng hợp phân biệt dữ liệu phát triển, các phiên kiểm tra cảm biến và phần chưa đưa vào đánh giá. Số cửa sổ thuộc những chính sách lịch sử khác nhau nên không cộng thành một tập huấn luyện duy nhất [1, 2, 4, 4a, 18].')
    old_table = next(e for e in blocks['6.1'] if e.tag == qn('w:tbl'))
    from docx.table import Table
    old_rows = [[c.text for c in r.cells] for r in Table(old_table,doc._body).rows][1:]
    rows = [[r[0],r[2],r[3]] for r in old_rows]
    rows += [
        ['W11 gốc','Không dùng như chuỗi ổn định','2.898 mẫu; 79 ADC=0; có di chuyển đầu dò.'],
        ['W11-R1','1050 / 1020','Cửa sổ v4, một chu kỳ phát triển.'],
        ['W11-R2 và W11-R3','1143 / 1023','Cửa sổ v4; hai phiên thuộc cùng chu kỳ.'],
        ['W11-R4','1391 / 1361','Cửa sổ v4; chu kỳ phát triển thứ ba.'],
        ['W11-R5 và wet-check','Không đưa vào học máy','245 và 259 mẫu; kiểm tra cảm biến.'],
        ['W11-R6','Chưa đưa vào kết quả báo cáo','Trạng thái theo hồ sơ đến 21/12; không đổi thành W12.'],
        ['W12','Chưa kiểm thử độc lập','Chưa dùng để chọn hoặc đánh giá ứng viên.']]
    titled_table('Tổng hợp phiên và phạm vi sử dụng dữ liệu', ['Phiên','Cửa sổ 30/60 phút','Phạm vi và giới hạn'], rows,[1.25,1.5,3.95])
    para('W01–W10 trong bảng dùng chính sách lịch sử; riêng tập huấn luyện tại mốc W10 giữ W08-R1 sau lần tưới cuối với 282/252 cửa sổ, khác 338/253 trong bảng. Các phiên W11-R1–W11-R4 ở đây dùng lịch sử 60 phút của v4; W11-R2/W11-R3 được gộp đúng một chu kỳ. Các cửa sổ chồng lấn không phải thí nghiệm độc lập.')
    head('6.1.1. Ví dụ lỗi ADC và quyết định sử dụng dữ liệu',3,True)
    para('W10 kéo dài hơn 24 giờ với 2.883 mẫu, nhưng tập chính chỉ giữ đoạn sau tưới và trước sự cố đầu nối: 146/116 cửa sổ cho 30/60 phút. Lúc 19:13:24–19:15:24 ngày 28/11 có năm mẫu ADC=0; người thu xác nhận gắn lại đầu nối và không rút điện hoặc reset. Phần sau sự cố được giữ để chẩn đoán, không tự nối vào tập chính [4].')
    # Use the close-up ADC figure only; the full trace remains in the evidence package.
    pics = [e for e in blocks['6.4'] if e.tag==qn('w:p') and e.findall('.//'+qn('w:drawing'))]
    assert len(pics)==2
    body.insert(len(body)-1, deepcopy(pics[1]))
    para('Hình 6.1. Ví dụ lỗi ADC trong W10 và vùng cách ly theo hồ sơ kiểm định.', 'Caption').alignment=1
    para('ADC nằm ngoài miền hiệu chuẩn có thể bị quy đổi thành 100% sau bước giới hạn, nên phần trăm hợp lệ về miền giá trị không chứng minh phép đo đúng. Độ liên tục, ADC gốc và nhật ký phải được kiểm tra đồng thời. Hồ sơ chi tiết W10, độ phủ và biến thiên cảm biến được giữ ở Phụ lục G. Chưa có phép đo chuẩn để kết luận độ chính xác vật lý.')

    head('6.2. Học máy có hơn Persistence không',2,True)
    head('6.2.1. Kết quả v4 trên ba chu kỳ',3)
    para('Đánh giá tiến theo chu kỳ dùng 60 phút lịch sử liên tục; bộ chuẩn hóa và mô hình chỉ học dữ liệu quá khứ của từng lượt. Cấu hình Ridge được trình bày sử dụng xu hướng dài, tuổi tưới, không dùng ánh sáng, hệ số điều chuẩn 1000 và trọng số đồng đều. Các phiên đã được xem trong phát triển, nên đây là đánh giá hồi cứu, chưa phải kiểm thử độc lập [4a].')
    data=list(csv.DictReader((ROOT/'artifacts/delta-v4-20261206/metrics.csv').open()))
    def metric(f,h,model,phase='overall'):
        return next(r for r in data if r['fold']==f and r['horizon']==str(h) and r['model']==model and r['phase']==phase)
    def fmt(x,n=4): return f'{float(x):.{n}f}'.replace('.',',')
    model='long_control_a1000_uniform'; summary=[]
    for h in [30,60]:
        for f,label in [('R1','W11-R1'),('R2_R3','W11-R2/W11-R3'),('R4','W11-R4')]:
            r=metric(f,h,model); b=metric(f,h,'persistence')
            summary.append([label,str(h),r['n'],fmt(b['mae']),fmt(r['mae']),fmt(r['skill_pct'],2)+'%'])
    titled_table('Persistence và Ridge v4 trên cùng cửa sổ đánh giá',['Chu kỳ','Phút','N','MAE Persistence','MAE Ridge','Cải thiện MAE'],summary,[1.5,.45,.55,1.35,1.25,1.6])
    para('Dấu dương là giảm sai số, dấu âm là tăng sai số; MAE tính bằng điểm phần trăm đất tương đối. Ridge cải thiện ở W11-R1 và W11-R2/W11-R3 tại cả hai chân trời, nhưng kém Persistence 13,26% ở W11-R4/30 phút. Cải thiện trung bình với mỗi chu kỳ có trọng số ngang nhau là 2,52% và 11,38%. Không ứng viên nào đạt đủ mức cải thiện 10% ở từng chu kỳ, RMSE không kém và giới hạn suy giảm theo pha; giữ Persistence làm dự báo chính. RMSE, Bias và cỡ mẫu đầy đủ nằm ở Phụ lục G.')
    for f,desc in [('R1','Cải thiện tổng thể ở cả hai chân trời'),('R4','Suy giảm ở 30 phút và cải thiện nhỏ ở 60 phút')]:
        head('6.2.'+('2' if f=='R1' else '3')+'. Dự báo và thực đo W11-'+f,3,True)
        figure(ROOT/f'docs/buoc-1-bang-chung-20261222/du-bao-W11-{f}.png',f'Hình 6.{2 if f=="R1" else 3}. Thực đo, Persistence và Ridge v4 trên W11-{f}.')
        para(desc+'. Ba đường được đặt tại cùng thời điểm nhãn t+h, theo giờ Việt Nam. Hình giữ toàn bộ cửa sổ hợp lệ của phiên, không chọn riêng đoạn mô hình tốt; khoảng thiếu không được nội suy. Nhãn là mức đất tương đối theo pipeline, không phải độ ẩm thể tích VWC. Nguồn là CSV dự báo v4 đã lưu; kiểm tra lại MAE từ từng dòng cho kết quả khớp bảng [4a].')
    head('6.2.4. Sai số theo giai đoạn sau tưới',3,True)
    phases=[]
    for f,label in [('R1','W11-R1'),('R2_R3','W11-R2/W11-R3'),('R4','W11-R4')]:
        for ph,name in [('0-2h','0–2 giờ'),('2-6h','2–6 giờ'),('over6h','Sau 6 giờ')]:
            a,b=metric(f,30,model,ph),metric(f,60,model,ph)
            phases.append([label,name,a['n']+'/'+b['n'],fmt(a['skill_pct'],2)+'%',fmt(b['skill_pct'],2)+'%'])
    titled_table('Cải thiện MAE của Ridge v4 theo pha sau tưới',['Chu kỳ','Pha','N 30/60','30 phút','60 phút'],phases,[1.5,1.05,1.15,1.5,1.5])
    para('W11-R1 có MAE toàn phiên tốt hơn nhưng các pha đầu vẫn kém. W11-R4 cải thiện ở hai pha đầu, suy giảm sau 6 giờ; vì vậy chỉ số cả phiên không thay thế kiểm tra từng pha. Lịch sử 60 phút loại phần đầu ngay sau tưới, nên nhóm 0–2 giờ không đại diện trọn hai giờ đầu. Những cửa sổ chồng lấn không được coi là các lần tưới độc lập [4a].')
    head('6.2.5. Phân tích sai số W05',3,True)
    for el in blocks['6.16'][1:]: body.insert(len(body)-1,deepcopy(el))
    head('6.2.6. Các thử nghiệm bổ sung và giới hạn kết luận',3,True)
    para('Dữ liệu công khai: thử nghiệm hai lượt cho thấy Ridge chỉ học dữ liệu nội bộ có MAE thấp hơn Persistence ở cả hai chân trời; các nhánh công khai và trộn chưa cải thiện. Lưới thời gian và cách chia tập khác v4, nên không dùng kết quả này để kết luận ổn định. Chi tiết ở Phụ lục D [17].')
    para('Hàm mũ và pha trộn: hàm mũ đơn thuần kém Persistence ở ba lượt tiến theo thời gian. Ridge pha trộn có cải thiện trung bình nhưng vẫn suy giảm ở một số chu kỳ và pha; đánh giá bỏ một chu kỳ là hồi cứu, không thay kiểm thử tương lai. Thiết kế, kết quả và giới hạn ở Phụ lục E [20].')
    para('HGB và VPD: không cấu hình nào cải thiện ở cả ba lượt cho đồng thời hai chân trời trên tập chung; VPD không cải thiện nhất quán. HGB với lịch sử 15 phút có tín hiệu tốt ở chân trời 60 phút trên phần đầu sau tưới, nhưng mỗi phần chỉ gồm 45 cửa sổ chồng lấn. Chưa đủ cơ sở thay Persistence. Chi tiết ở Phụ lục F [22].')
    para('Các so sánh lịch sử W04–W05 và W10 được giữ ở Phụ lục C. Không ghép các chỉ số tốt từ những tập cửa sổ hoặc quy trình khác nhau thành tuyên bố một mô hình thắng toàn bộ. Thang đo tương đối, số chu kỳ nhỏ, dữ liệu đã được xem và thiếu kiểm thử độc lập tiếp tục giới hạn khả năng khái quát.')

    head('6.3. Hệ thống chạy thế nào',2,True)
    head('6.3.1. Dự báo trên Dashboard và giới hạn vận hành',3)
    for el in blocks['6.10'][1:]: body.insert(len(body)-1,deepcopy(el))
    head('6.3.2. Bằng chứng hiển thị và lưu kết quả',3,True)
    for el in blocks['6.11'][1:]: body.insert(len(body)-1,deepcopy(el))
    head('6.3.3. Kiểm thử phần mềm và nghiệm thu phần cứng',3,True)
    test_table=next(e for e in blocks['6.7'] if e.tag==qn('w:tbl'))
    body.insert(len(body)-1,deepcopy(test_table))
    para('Các số ca là hồ sơ của từng lần chạy, không cộng thành một lần nghiệm thu mới. Kiểm thử phần mềm và ảnh giao diện chưa thay bằng chứng trên mạch thật. Bảng dưới tổng hợp trạng thái nghiệm thu; cách thử và kết quả mong đợi giữ tại mục 3.4.4 [9, 10, 19].')
    titled_table('Trạng thái bằng chứng nghiệm thu phần cứng',['Ca thử','Bằng chứng hiện có','Trạng thái'],[
        ['OFF khi khởi động/reset','Xác nhận chung ngày 21/12; thiếu ảnh/log riêng','Chưa đủ bằng chứng'],
        ['Phao thiếu nước','Thiếu số đo phản ứng và log từng ca','Chưa đủ bằng chứng'],
        ['Giới hạn xung','Chưa có thời gian chạy đo thực tế','Chưa đủ bằng chứng'],
        ['Cooldown và ngân sách','Thiếu biên bản cấu hình đang nạp và kết quả','Chưa đủ bằng chứng'],
        ['Lưu lượng bơm','Chưa có hồ sơ ba lần đo thời gian và mL','Chưa đủ bằng chứng'],
        ['Mất Wi-Fi có chủ đích','Người thực nghiệm xác nhận chưa thử ngày 21/12','Chưa thực hiện']],[1.7,3.3,1.7])
    para('AI không được cấp quyền điều khiển bơm. Bằng chứng Bước 1 về cây, đất, chậu, vị trí đầu dò, ảnh lắp đặt, phân công và số đo phần cứng đang chờ người thực nghiệm bổ sung. Chưa có rubric chính thức của khoa trong hồ sơ để đối chiếu mức hoàn thành theo từng tiêu chí chấm.')
    # Move newly authored main chapter before Chapter 7.
    for el in list(body):
        if el not in before and el.tag != qn('w:sectPr'): c7.addprevious(el)

    # Chapter 7 answers the exact three research questions in order.
    cur=c7.getnext()
    while cur is not refs:
        nxt=cur.getnext();body.remove(cur);cur=nxt
    before=set(body)
    for title,text in [
        ('7.1. Câu hỏi 1 về khả năng sử dụng dữ liệu','Dữ liệu thực dùng được có điều kiện sau kiểm định ADC, tính liên tục và nhật ký tưới. Ví dụ W10 chỉ giữ 146/116 cửa sổ trong tập chính, dù đã thu hơn 24 giờ. V4 hình thành ba chu kỳ đánh giá từ W11-R1, W11-R2/W11-R3 và W11-R4. Quy trình giữ nguyên dữ liệu gốc và lý do cách ly giúp truy xuất kết quả; chưa đủ để chứng minh cảm biến đạt độ chính xác vật lý hoặc dữ liệu đại diện cho nhiều cây.'),
        ('7.2. Câu hỏi 2 về hiệu quả so với Persistence','Chưa có bằng chứng mô hình vượt Persistence ổn định theo tiêu chí đã đặt. Ridge v4 giảm MAE 17,94%, 2,88% và −13,26% ở 30 phút; 26,26%, 5,92% và 1,95% ở 60 phút trên ba chu kỳ. Có cải thiện cục bộ nhưng không đạt yêu cầu từng chu kỳ và từng pha. Các đối chứng phụ chưa thay đổi kết luận. Persistence được giữ làm dự báo chính; W12 chưa kiểm thử độc lập.'),
        ('7.3. Câu hỏi 3 về tích hợp vào hệ thống web','Đã tích hợp dự báo hai chân trời, lựa chọn Ridge thử nghiệm, thông tin nguồn, lý do không khả dụng và xem lại kết quả trên Dashboard. Kiểm thử tự động cùng ảnh chạy/tải lại hỗ trợ kết luận về các luồng đã kiểm tra. Chưa coi toàn bộ trình duyệt và phần cứng là đã nghiệm thu; các ca thiếu ảnh/log vẫn chưa đủ bằng chứng. AI không có quyền điều khiển bơm.'),
        ('7.4. Hạn chế và phạm vi đóng góp','Đóng góp chính là hệ thống giám sát có dữ liệu thực, quy trình kiểm định truy xuất được và đánh giá dự báo có đối chứng. Một chậu cây, ít chu kỳ, cửa sổ chồng lấn và việc dữ liệu phát triển đã được xem hạn chế khái quát hóa. Chưa xác lập tiết kiệm nước, độ ẩm thể tích hay an toàn điều khiển tưới bằng AI. Hồ sơ mô tả thí nghiệm, phân công, phép đo lưu lượng và thử mất Wi-Fi cần được hoàn thiện từ bằng chứng thật.'),
        ('7.5. Hướng phát triển','Ưu tiên hoàn thiện bằng chứng đo lường và nghiệm thu, sau đó mở rộng có kế hoạch sang nhiều chu kỳ và chậu cây. Chỉ tiến hành kiểm thử độc lập khi có ứng viên, tiền xử lý và tiêu chí được khóa phù hợp; không thu thêm chỉ để tìm phiên thắng. Kết quả không cải thiện vẫn được báo cáo. Trạng thái chưa kiểm thử độc lập là giới hạn của đồ án, không được thay bằng kết luận đạt hoặc không đạt khi chưa có phép thử.')]:
        head(title);para(text)
    for el in list(body):
        if el not in before and el.tag!=qn('w:sectPr'):refs.addprevious(el)

    # Add academic grounding adjacent to the method, without claiming the student read it.
    anchor=next(p for p in doc.paragraphs if p.text.startswith('4.6.2.'))
    p=para('Đánh giá tiến theo thời gian chỉ dùng quan sát quá khứ để dự báo mốc sau, phù hợp nguyên tắc đánh giá với mốc dự báo dịch chuyển của Hyndman và Athanasopoulos [14]. Kapoor và Narayanan phân biệt rò rỉ từ tiền xử lý chung tập học/đánh giá với rò rỉ thời gian [24]. Trong đồ án, bộ chuẩn hóa chỉ học trên tập huấn luyện và cửa sổ được tách theo chu kỳ; đây là biện pháp hạn chế rò rỉ, không biến dữ liệu phát triển đã xem thành kiểm thử độc lập.')
    anchor._p.addnext(p._p)
    refnote=next(p for p in doc.paragraphs if p.text.startswith('Các đường dẫn nội bộ được tính'))
    p=para('[24] S. Kapoor and A. Narayanan, “Leakage and the Reproducibility Crisis in ML-based Science,” arXiv:2207.07048v1, 2022, sec. 2.4. Accessed: Dec. 22, 2026. [Online]. Available: https://arxiv.org/abs/2207.07048v1')
    refnote._p.addprevious(p._p)
    refnote.text='Các đường dẫn nội bộ tính từ gốc kho Smart-Green. Bộ bàn giao kèm manifest SHA-256 và COMMIT.txt để xác định phiên bản biên tập cùng phạm vi tệp đã đóng gói. Đây là bản chờ bổ sung bằng chứng Bước 1; không đồng nghĩa đã nghiệm thu toàn bộ phần cứng hoặc hoàn tất bản nộp cuối.'

    # Move supporting studies into separate appendices with stable new section numbers.
    groups=[('C','SO SÁNH MÔ HÌNH TRONG CÁC THỬ NGHIỆM LỊCH SỬ',['6.1.1','6.5','6.6']),
            ('D','ĐỐI CHỨNG DỮ LIỆU CÔNG KHAI',['6.14']),
            ('E','HÀM MŨ VÀ PHA TRỘN VỚI PERSISTENCE',['6.18','6.19','6.20']),
            ('F','ĐỐI CHỨNG LỊCH SỬ HGB VÀ VPD',['6.21','6.22']),
            ('G','KIỂM ĐỊNH VÀ CHỈ SỐ CHI TIẾT',['6.3','6.15','6.17'])]
    section_map={'6.1':'6.1','6.2':'6.1','6.4':'6.1.1','6.7':'6.3.3','6.8':'6.1','6.9':'6.2.1','6.10':'6.3.1','6.11':'6.3.2','6.12':'7','6.13':'7.4','6.16':'6.2.5'}
    for letter,title,keys in groups:
        head(f'PHỤ LỤC {letter}. {title}',1,True)
        for i,key in enumerate(keys,1):
            new=f'{letter}.{i}';section_map[key]=new
            for j,el in enumerate(blocks[key]):
                if el.tag==qn('w:p'):
                    p=Paragraph(el,doc._body)
                    if p.style.name.startswith('Heading'):
                        p.text=re.sub(r'^'+re.escape(key)+r'(?=\.)',new,p.text)
                        p.style='Heading 3' if re.match(r'^[A-Z]\.\d+\.\d+\.',p.text) else 'Heading 2'
                        if j==0:p.paragraph_format.page_break_before=(i>1)
                body.insert(len(body)-1,el)
    # Label lookup belongs in provenance, not in the main narrative.
    b3=next(p for p in doc.paragraphs if p.text.startswith('B.3.'))
    new=para('Tên hiển thị “Ridge v4” ánh xạ tới cột long_control_a1000_uniform trong CSV. R1/R2/R3/R4 trong khóa nguồn lần lượt là W11-R1/W11-R2/W11-R3/W11-R4. Nhóm control là nhóm không dùng ánh sáng; light là nhóm có ánh sáng. Các khóa và đường dẫn gốc giữ nguyên để truy xuất. Bộ CSV và biểu đồ kèm theo dùng thời điểm nhãn t+h và giờ Việt Nam. Nhật ký đọc tài liệu bổ sung được lưu trong TAI_LIEU_DA_DOI_CHIEU_20261222.md; không dùng nhật ký biên tập để xác nhận thay phần tự đọc của sinh viên.')
    b3._p.getnext().addnext(new._p)

    # Update old section references in prose only, never modify CSV paths or numbers.
    for p in doc.paragraphs:
        if p.style.name.startswith('Heading'):continue
        value=p.text
        value=value.replace('ở 6.8–6.10','ở mục 6.1–6.3').replace('ở bảng 6.1','ở bảng tổng hợp phiên tại mục 6.1')
        value=value.replace('cập nhật tại 6.9','cập nhật tại phần kết quả v4').replace('Kho sáu chu kỳ ở 6.17–6.20','Kho sáu chu kỳ ở Phụ lục E và G')
        if p._p in original_elements or re.search(r'(?i)mục 6\.(?:[4-9]|\d{2})\b',value):
            value=re.sub(r'(?i)(mục\s+)(6\.\d+(?:\.\d+)?)',lambda m:m.group(1)+next((section_map[k]+m.group(2)[len(k):] for k in sorted(section_map,key=len,reverse=True) if m.group(2)==k or m.group(2).startswith(k+'.')),m.group(2)),value)
        value=value.replace('long_control_a1000_uniform','Ridge v4') if not value.startswith('Tên hiển thị') else value
        value=value.replace('Ridge Ridge v4','Ridge v4')
        value=value.replace('cấu hình v4 Ridge v4','cấu hình Ridge v4')
        value=value.replace('can_trigger_pump=false','AI không có quyền điều khiển bơm').replace('SG_AI_COMMANDS_ENABLED=false','lệnh bơm từ AI bị vô hiệu hóa')
        value=value.replace('kết quả luôn mang AI không có quyền điều khiển bơm. Cấu hình lệnh bơm từ AI bị vô hiệu hóa tiếp tục được giữ','AI không có quyền điều khiển bơm và các lệnh bơm từ AI tiếp tục bị vô hiệu hóa')
        value=value.replace('API trả Persistence ở trường forecasts như trước; kết quả học máy ở experimental, kèm tên mô hình, SHA256 và cảnh báo chưa kiểm thử độc lập. Cả hai horizon được lưu trong raw_output và đọc lại từ lịch sử dự báo.','Dịch vụ trả Persistence làm dự báo chính và Ridge ở phần thử nghiệm, kèm tên mô hình, mã kiểm tra toàn vẹn và cảnh báo chưa kiểm thử độc lập. Kết quả của cả hai chân trời được lưu và đọc lại từ lịch sử dự báo.')
        if value!=p.text and not p._p.findall('.//'+qn('w:drawing')):p.text=value
    # Renumber visible figures sequentially by chapter after all moves.
    counts={};chapter=''
    for p in doc.paragraphs:
        m=re.match(r'^CHƯƠNG (\d+)\.',p.text) or re.match(r'^PHỤ LỤC ([A-Z])\.',p.text)
        if m:chapter=m.group(1)
        if p.style.name=='Caption' and p.text.startswith('Hình '):
            counts[chapter]=counts.get(chapter,0)+1
            p.text=re.sub(r'^Hình [\dA-Z]+\.\d+\.',f'Hình {chapter}.{counts[chapter]}.',p.text)
    return section_map
