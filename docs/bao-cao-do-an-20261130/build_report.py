from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
import csv
import re
ROOT=Path('/home/ad/Desktop/Smart-Green')
OUT=ROOT/'docs/bao-cao-do-an-20261130/Bao_cao_do_an_Smart_Garden.docx'
doc=Document(); sec=doc.sections[0]
sec.page_width=Inches(8.2677); sec.page_height=Inches(11.6929)
sec.top_margin=sec.bottom_margin=Inches(.72); sec.left_margin=Inches(.95);sec.right_margin=Inches(.60)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3']:
 s=doc.styles[name];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
 s.font.size=Pt(12 if name=='Normal' else {'Title':22,'Subtitle':13,'Heading 1':16,'Heading 2':13,'Heading 3':12}[name])
 s.paragraph_format.space_after=Pt(7)
 s.paragraph_format.line_spacing=1.12
normal=doc.styles['Normal'];normal.paragraph_format.alignment=3
for n in ['Heading 1','Heading 2','Heading 3']: doc.styles[n].paragraph_format.keep_with_next=True
header=sec.header.paragraphs[0];header.text='SMART GARDEN • BÁO CÁO ĐỒ ÁN CUỐI KỲ';header.style='Caption';header.runs[0].font.color.rgb=RGBColor(90,90,90)
f=sec.footer.paragraphs[0];f.alignment=2
f.add_run('Smart Garden | ')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
def p(t): return doc.add_paragraph(t)
def heading_text(t):
 if re.match(r'^\d+\.\d+\.', t) and t.upper()==t:
  a,b=t.split(' ',1); b=b.lower(); b=b[0].upper()+b[1:]
  for old,new in [('deltasoil','ΔSoil'),('ai','AI'),('iot','IoT'),('adc','ADC'),('w10','W10'),('w11','W11'),('w12','W12')]: b=re.sub(r'\b'+old+r'\b',new,b)
  return a+' '+b
 return t
def h(t): doc.add_heading(heading_text(t),2)
def page(t):
 q=doc.add_heading(heading_text(t),1);q.paragraph_format.page_break_before=True
def table(headers,rows,widths=None):
 t=doc.add_table(rows=1, cols=len(headers));t.autofit=False
 if widths:
  for c,w in zip(t.columns,widths): c.width=Inches(w)
 for c,x in zip(t.rows[0].cells,headers): c.text=str(x)
 rep=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(rep)
 for row in rows:
  for c,x in zip(t.add_row().cells,row): c.text=str(x)
 for i,row in enumerate(t.rows):
  for c in row.cells:
   for para in c.paragraphs:
    para.paragraph_format.space_after=Pt(4);para.paragraph_format.space_before=Pt(4);para.paragraph_format.line_spacing=1
    for r in para.runs:r.font.size=Pt(10);r.bold=(i==0)
   pr=c._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
   for side in ['top','left','bottom','right']:
    el=OxmlElement('w:'+side);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'C8CDD0');b.append(el)
   pr.append(b)
   if i==0:
    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'EDF0F1');pr.append(sh)
 return t
def eq(t):
 par=doc.add_paragraph();par.alignment=1
 om=OxmlElement('m:oMath');r=OxmlElement('m:r');tx=OxmlElement('m:t');tx.text=t;r.append(tx);om.append(r);par._p.append(om)
def caption(t):
 q=p(t);q.style='Caption';q.alignment=1
doc.core_properties.author='Hứa Như Quỳnh'
doc.core_properties.subject='N23DCCN118 — Khoa Công nghệ Thông tin 2 — Học viện Công nghệ Bưu chính Viễn thông'
doc.add_heading('TÓM TẮT ĐỒ ÁN',1)
p('Sinh viên: Hứa Như Quỳnh — Mã số sinh viên: N23DCCN118.')
p('Khoa Công nghệ Thông tin 2 — Học viện Công nghệ Bưu chính Viễn thông.')
p('Đồ án xây dựng hệ thống Smart Garden nhằm thu thập dữ liệu môi trường, theo dõi trạng thái thiết bị và hỗ trợ quyết định tưới cho một chậu cây. Hệ thống sử dụng ESP32 để đọc cảm biến độ ẩm đất, nhiệt độ, độ ẩm không khí, ánh sáng và phao mực nước; dữ liệu được truyền đến Backend, lưu trong PostgreSQL và hiển thị trên Dashboard. Chức năng điều khiển bơm theo quy tắc được tách biệt với chức năng dự báo bằng học máy.')
p('Bài toán dự báo tập trung vào độ ẩm đất sau 30 và 60 phút trong điều kiện không tưới thêm. Ngoài mô hình cơ sở Persistence, đồ án khảo sát Ridge, Random Forest và HistGradientBoosting theo hướng dự báo độ thay đổi độ ẩm (ΔSoil). Dữ liệu được kiểm định theo phiên và chu kỳ tưới, giữ nguyên bản gốc, cách ly các khoảng có lỗi ADC hoặc can thiệp vào đầu dò. Cách chia tập theo chu kỳ được sử dụng để hạn chế rò rỉ dữ liệu giữa huấn luyện và đánh giá.')
p('Thực nghiệm bổ sung ngày 21/12 điều tra biến động W05 và so sánh hàm mũ, Ridge pha trộn với Persistence theo chu kỳ. Hàm mũ chưa cải thiện; Ridge pha trộn còn suy giảm ở một số chu kỳ và pha sau tưới, nên chưa đủ bằng chứng thay mô hình triển khai.')
p('Trong đánh giá tiến theo chu kỳ (v4), Ridge giảm MAE so với Persistence 17,94%, 2,88% và −13,26% ở 30 phút; 26,26%, 5,92% và 1,95% ở 60 phút. Mô hình chưa đạt tiêu chí ổn định. Đối chứng HGB/VPD cũng chưa tạo ưu thế ổn định.')
p('Tại mốc báo cáo, bộ huấn luyện tại mốc W10 có 2.237 cửa sổ cho chân trời 30 phút và 2.027 cửa sổ cho chân trời 60 phút. Trong phép đánh giá phát triển trên đoạn W10 được chọn theo chính sách chất lượng, HistGradientBoosting sử dụng nhóm đặc trưng control giảm MAE 5,64% và 24,10% so với Persistence tương ứng hai chân trời. Kết quả này chưa phải bằng chứng thắng trên tập kiểm thử cuối độc lập. Persistence tiếp tục được triển khai; các ứng viên ΔSoil chưa thay thế mô hình đang phục vụ.')
p('Các phiên W11 và R1–R4 đã được kiểm định; ΔSoil v4 hoàn thành 60 lượt fit Ridge nhưng chưa đạt tiêu chí ổn định. Dashboard bổ sung Ridge thử nghiệm song song Persistence, không thay dự báo cơ sở. Các kết quả này là phát triển hồi cứu. W12 được dành cho kiểm thử độc lập sau khi khóa mô hình và tiêu chí đánh giá. Báo cáo chưa khẳng định hiệu quả tiết kiệm nước, độ chính xác tuyệt đối của cảm biến hoặc khả năng điều khiển tưới tự động bằng AI. Hai ràng buộc can_trigger_pump=false và SG_AI_COMMANDS_ENABLED=false được duy trì trong phạm vi triển khai đã mô tả.')
h('Từ khóa')
p('IoT; ESP32; Smart Garden; độ ẩm đất; dữ liệu chuỗi thời gian; ΔSoil; Persistence; kiểm định dữ liệu; hỗ trợ quyết định tưới.')
h('Quy ước đọc báo cáo')
p('Các số liệu là kết quả lưu trong hồ sơ thực nghiệm của dự án, không phải kết quả chạy lại toàn bộ hệ thống trong lần soạn tài liệu này. Thời gian trong nội dung dùng giờ Việt Nam (UTC+07), trừ nơi ghi rõ UTC. Dấu phẩy là dấu thập phân trong phần diễn giải; mã và tệp dữ liệu có thể dùng dấu chấm. Sai số dự báo tính theo điểm phần trăm độ ẩm đã chuẩn hóa.')
page('MỤC LỤC')
p('[[TOC]]')
page('DANH MỤC BẢNG')
p('[[TABLES]]')
page('DANH MỤC HÌNH')
p('[[FIGURES]]')
page('DANH MỤC VIẾT TẮT')
table(['Viết tắt','Ý nghĩa'],[['ADC','Analog-to-Digital Converter – bộ chuyển đổi tương tự sang số'],['AI / ML','Trí tuệ nhân tạo / học máy'],['IoT','Internet of Things – Internet vạn vật'],['MAE','Sai số tuyệt đối trung bình'],['RMSE','Căn bậc hai của sai số bình phương trung bình'],['RH','Độ ẩm tương đối của không khí'],['QC','Kiểm soát chất lượng dữ liệu'],['ΔSoil','Độ thay đổi độ ẩm đất trong chân trời dự báo'],['Persistence','Dự báo giữ nguyên giá trị quan sát hiện tại'],['Holdout','Tập dữ liệu được giữ riêng để đánh giá']],[1.25,5.45])
page('CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI')
h('1.1. Bối cảnh và vấn đề nghiên cứu')
p('Việc chăm sóc cây trong chậu thường dựa vào quan sát thủ công và thời điểm tưới cố định. Tuy nhiên, tốc độ thay đổi độ ẩm phụ thuộc điều kiện môi trường, vị trí cảm biến và lịch sử tưới. Một hệ thống giám sát có khả năng lưu dữ liệu theo thời gian giúp người chăm sóc theo dõi quá trình này và kiểm tra lại những thay đổi bất thường.')
p('Đồ án lựa chọn một chậu cây làm đối tượng thực nghiệm, xây dựng đồng thời đường truyền dữ liệu và quy trình đánh giá dự báo. Thách thức không chỉ nằm ở mô hình học máy: lỗi đầu nối, ADC bão hòa, thiếu nhật ký tưới hoặc thay đổi vị trí đầu dò đều có thể tạo ra quan hệ giả trong dữ liệu. Vì vậy, chất lượng dữ liệu và tính truy xuất nguồn gốc được đặt trước việc tối ưu chỉ số mô hình.')
h('1.2. Mục tiêu')
p('Mục tiêu kỹ thuật là xây dựng chuỗi thu thập – lưu trữ – hiển thị – phân tích có thể kiểm tra được, đồng thời duy trì cơ chế bảo vệ bơm độc lập với AI. Mục tiêu thực nghiệm là tạo bộ dữ liệu thật theo phiên, đánh giá dự báo 30/60 phút và xác định khi nào một mô hình có thể được cân nhắc thay cho Persistence.')
h('1.3. Phạm vi và giới hạn')
p('Hệ thống khảo sát dữ liệu của cùng một chậu cây, với mã hiệu chuẩn soil-2511-979. Độ ẩm đất biểu diễn theo thang tương đối hiệu chuẩn tại hệ thống; ánh sáng được sử dụng dưới dạng ADC thô. Đồ án chưa thực hiện hiệu chuẩn độ ẩm thể tích, hiệu chuẩn lux, thử nghiệm nhiều loài cây hoặc đo lượng nước tự động bằng cảm biến lưu lượng. Tưới tay được ghi nhận bằng nhật ký của người thực nghiệm.')
p('Dự báo giả định không có lần tưới mới trong khoảng tương lai cần dự báo. Vì vậy, các cửa sổ đi qua sự kiện tưới không được sử dụng như ví dụ của quá trình khô tự nhiên. Dự báo không trực tiếp xác định lượng nước cần tưới và không được cấp quyền bật bơm.')
h('1.4. Phương pháp và đóng góp')
p('Phương pháp thực hiện gồm phát triển hệ thống IoT, tổ chức thực nghiệm có nhật ký, kiểm định dữ liệu theo quy tắc, so sánh mô hình với baseline và kiểm thử tích hợp. Đóng góp chính là một quy trình có thể truy vết từ dữ liệu gốc đến cửa sổ dự báo và kết quả đánh giá; đồng thời phân biệt rõ trạng thái kết nối, chất lượng tín hiệu và quyền điều khiển thiết bị.')
page('1.5. Câu hỏi nghiên cứu')
p('Câu hỏi thứ nhất là liệu dữ liệu từ hệ thống IoT có đủ tính liên tục, ngữ cảnh tưới và độ tin cậy để hình thành cửa sổ dự báo hay không. Câu trả lời được đánh giá bằng số mẫu, lỗi ADC, khoảng gián đoạn và số cửa sổ còn lại sau kiểm định, thay vì chỉ bằng thời lượng thu.')
p('Câu hỏi thứ hai là mô hình dự báo ΔSoil có giảm sai số so với Persistence ở cả hai chân trời và trên nhiều chu kỳ hay không. Điều kiện so sánh là sử dụng cùng cửa sổ, giữ nguyên ranh giới chu kỳ và không sử dụng kết quả kiểm thử cuối để lựa chọn mô hình. Câu hỏi thứ ba là kết quả dự báo có thể tích hợp vào web với thông tin nguồn, trạng thái không khả dụng và lịch sử truy xuất được hay không.')
h('1.6. Cấu trúc báo cáo')
p('Báo cáo gồm bảy chương. Chương 1 xác định vấn đề và phạm vi. Chương 2 trình bày nền tảng đo lường và dự báo. Chương 3 mô tả thiết kế hệ thống. Chương 4 trình bày phương pháp thu, kiểm định và đánh giá. Chương 5 trình bày triển khai. Chương 6 phân tích bằng chứng thực nghiệm và các giới hạn. Chương 7 tổng kết đóng góp cùng hướng phát triển. Tài liệu tham khảo và phụ lục cung cấp nguồn đối chiếu và quy trình trình diễn.')

page('CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ NGHIÊN CỨU LIÊN QUAN')
h('2.1. Đo lường và chuẩn hóa độ ẩm đất')
p('Cảm biến đất cung cấp tín hiệu ADC. Với mốc khô 2.511 và mốc ướt 979, hệ thống quy đổi tuyến tính về phần trăm tương đối, sau đó giới hạn kết quả trong miền 0–100. Ký hiệu a là ADC đo được, d là mốc khô và w là mốc ướt:')
eq('S = clip(100 × (d − a) / (d − w), 0, 100)')
p('Phép giới hạn có thể biến nhiều giá trị ADC bất thường thành cùng 100%. Do đó, phần trăm nằm trong miền 0–100 không đủ chứng minh tín hiệu hợp lệ. Ví dụ ADC 182 trong W10 cho kết quả bị cắt về 100%, trong khi thấp hơn nhiều so với mốc ướt 979. Cần giữ ADC gốc và kiểm tra đồng thời miền giá trị, biến động thời gian và nhật ký tác động [1, 4].')
h('2.2. Bài toán dự báo và mô hình cơ sở')
p('Gọi S(t) là độ ẩm ở thời điểm t và h là chân trời 30 hoặc 60 phút. Persistence dự báo bằng giá trị hiện tại. Phương pháp ΔSoil học phần thay đổi thay vì trực tiếp học mức độ ẩm:')
eq('ΔS(t, h) = S(t + h) − S(t)')
eq('Ŝ(t + h) = S(t) + fₕ(X(t))')
p('X(t) chỉ chứa thông tin đã có tại thời điểm t. Không sử dụng nhiệt độ, độ ẩm hoặc nhật ký của tương lai để tạo đặc trưng tại t. Với Persistence, fₕ bằng 0. Baseline này đặc biệt cạnh tranh khi đất biến đổi chậm; vì vậy mô hình phức tạp hơn không mặc nhiên tốt hơn.')
h('2.3. Các mô hình được khảo sát')
p('Ridge là mô hình tuyến tính có điều chuẩn, dùng làm ứng viên đơn giản để học ΔSoil. Random Forest tổng hợp nhiều cây quyết định; HistGradientBoosting xây dựng tổ hợp cây theo cơ chế boosting và phân khoảng đặc trưng. Hai nhóm mô hình cây có khả năng mô tả quan hệ phi tuyến nhưng vẫn phụ thuộc độ bao phủ và chất lượng của dữ liệu huấn luyện [8]. Ngoài ra, ngoại suy xu hướng tuyến tính 15 phút được sử dụng như một baseline động trong báo cáo W10.')
h('2.4. Chỉ số đánh giá')
p('MAE là trung bình độ lớn sai số tuyệt đối. RMSE nhấn mạnh các sai số lớn; bias là trung bình sai số có dấu (dự báo trừ thực tế). Cả MAE và RMSE càng nhỏ càng tốt. Tỷ lệ giảm MAE so với Persistence không phải “độ chính xác AI”. Các chỉ số phải được tính trên cùng các cửa sổ hợp lệ để so sánh công bằng.')
h('2.5. Cơ sở lựa chọn phương pháp và nghiên cứu liên quan')
p('Nghiên cứu Ridge của Hoerl và Kennard đề xuất điều chuẩn cho hồi quy khi các biến giải thích có tương quan [11]. Trong Smart Garden, độ ẩm hiện tại, các giá trị trễ và xu hướng được tính từ cùng tín hiệu nên Ridge là một đối chứng tuyến tính phù hợp để khảo sát. Sự phù hợp về cấu trúc không bảo đảm mô hình vượt Persistence trên dữ liệu của chậu cây.')
p('Random Forest của Breiman kết hợp nhiều cây để tạo bộ dự báo [12]. Gradient boosting của Friedman xây dựng hàm dự báo theo từng bước tối ưu [13]; HistGradientBoosting là cách triển khai dựa trên phân khoảng được mô tả trong tài liệu scikit-learn [8]. Các phương pháp này là cơ sở thuật toán, không phải bằng chứng rằng đã có hiệu quả trên hệ thống Smart Garden.')
p('Đánh giá chuỗi thời gian phải giữ thứ tự thông tin: tập huấn luyện đứng trước mốc dự báo trong các phép đánh giá tiến theo thời gian [14]. Dự án bổ sung ranh giới chu kỳ tưới vì một chu kỳ có thể kéo dài qua nhiều phiên. Đây là điểm khác biệt giữa chia tập theo tên phiên và chia tập theo quá trình vật lý.')
h('2.6. Giới hạn chuyển giao giữa các bộ dữ liệu')
p('Thang độ ẩm tương đối từ hai mốc ADC không được đồng nhất với hàm lượng nước thể tích VWC. Việc kết hợp dataset công khai cần xác minh cảm biến, loại đất, vị trí đo, tần suất lấy mẫu và nhật ký tưới. Đã thực hiện thử nghiệm sơ bộ chuyển miền bằng HydReSGeo ngày 04/12/2026, với kết quả trình bày riêng ở mục 6.14. Flanders bị giữ ngoài tập học vì nhịp đo và nhật ký không phù hợp bài toán. Kết quả này chưa chứng minh khả năng tổng quát và không dùng dữ liệu giả lập làm bằng chứng hiệu quả ngoài thực tế [17].')

h('2.7. Nghiên cứu dự báo độ ẩm đất phục vụ tưới')
p('Goap và cộng sự xây dựng hệ thống tưới IoT kết hợp cảm biến đất, điều kiện môi trường và dự báo thời tiết [15]. Công trình liên quan trực tiếp đến kiến trúc kết hợp giám sát và dự báo của đồ án. Tuy nhiên, điều kiện ngoài đồng và biến thời tiết khác thực nghiệm một chậu cây; không sử dụng kết quả của công trình để suy ra độ chính xác cho Smart Garden.')
p('Brinkhoff, Hornbuckle và Ballester Lurbe kết hợp cảm biến độ ẩm đất, chỉ số thực vật và thời tiết trên năm ô trồng bông, đồng thời cung cấp Dashboard hỗ trợ tưới [16]. Công trình khảo sát Lasso, cây quyết định, Random Forest và SVM với chân trời nhiều ngày. Đại lượng sai số được báo theo kPa, khác thang phần trăm tương đối của đồ án; vì vậy không so sánh trực tiếp MAE giữa hai hệ thống.')
p('Hai nghiên cứu cho thấy ý nghĩa của việc kết hợp dữ liệu cảm biến và dự báo để hỗ trợ người chăm sóc. Khoảng trống thực nghiệm mà đồ án tập trung là dự báo ngắn hạn 30/60 phút trên một chậu, kiểm soát lỗi ADC và thay đổi vị trí đầu dò, đối chiếu Persistence trên cùng cửa sổ và lưu nguồn kết quả trên web. Đây là lựa chọn phạm vi ứng dụng, chưa phải tuyên bố thuật toán mới hoặc vượt kết quả các nghiên cứu trước.')

page('CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG')
h('3.1. Yêu cầu chức năng và phi chức năng')
table(['Nhóm','Yêu cầu thiết kế'],[['Thu thập','Đọc cảm biến, gắn định danh và thời gian, truyền telemetry.'],['Giám sát','Hiển thị số đo, độ mới, trạng thái kết nối và phao nước.'],['Nhật ký','Quản lý phiên, lần tưới, can thiệp cảm biến và đối soát.'],['Điều khiển','Tách OFF, MANUAL, AUTO; kiểm tra các điều kiện bảo vệ.'],['AI','Dự báo 30/60 phút, lưu nguồn và kết quả, không gửi lệnh bơm.'],['Dữ liệu','Giữ bản gốc, xuất phiên, kiểm tra trùng và khoảng gián đoạn.'],['Khả năng kiểm tra','Lưu cấu hình, mã hiệu chuẩn, phiên bản và kết quả thử nghiệm.']],[1.35,5.35])
h('3.2. Kiến trúc tổng thể')
table(['Tầng','Thành phần và luồng thông tin'],[['Thiết bị','Cảm biến → ESP32 → telemetry; bộ bảo vệ → relay/bơm.'],['Dịch vụ','ESP32 ↔ Backend FastAPI; Backend ↔ PostgreSQL.'],['Giao diện','Dashboard ↔ API: giám sát, nhật ký, điều khiển được phân quyền.'],['Phân tích','Xuất dữ liệu → QC → cửa sổ → đánh giá → artifact mô hình.'],['Dự báo phục vụ','API dự báo → kết quả + lịch sử; không có đường cấp quyền bật bơm.']],[1.35,5.35])
p('Luồng chức năng ở mức khối không thay thế sơ đồ đấu dây.')
p('FastAPI đảm nhiệm giao tiếp giữa thiết bị, giao diện và kho dữ liệu. PostgreSQL lưu thông tin phục vụ truy xuất và đối soát. Pipeline ngoại tuyến được tách khỏi tiến trình thu, nhờ đó việc kiểm định hoặc huấn luyện không yêu cầu thay đổi firmware trong lúc đang thu phiên [3, 5–7].')
page('3.2.1. Sơ đồ khối hệ thống')
doc.add_picture(str(Path(__file__).resolve().parent/'evidence/so_do_khoi.png'),width=Inches(6.7));caption('Hình 3.1. Kiến trúc Smart Garden và luồng phân tích ngoại tuyến')
p('Nguồn: sơ đồ do sinh viên cung cấp ngày 21/12/2026, đối chiếu với cấu trúc dự án. Nét đứt biểu diễn nạp artifact phục vụ dự báo; không biểu diễn quyền AI điều khiển relay. Persistence là mô hình cơ sở, không cần huấn luyện tham số.')
h('3.3. Mô hình dữ liệu logic')
p('Telemetry được nhận diện bằng thiết bị, boot_id và sample_seq. Dữ liệu cần giữ thời gian đo, thời gian nhận, mã hiệu chuẩn và cờ chất lượng. Nhật ký phiên xác định khoảng bao phủ; nhật ký tưới bổ sung thời điểm, lượng nước và phương pháp. Lệnh điều khiển, sự kiện bơm và kết quả dự báo là các nhóm dữ liệu khác nhau. Không suy luận “không tưới” chỉ vì không có lệnh bơm: tưới tay không tạo ra lệnh thiết bị.')
page('3.4. THIẾT KẾ AN TOÀN VÀ TÍNH TOÀN VẸN')
h('3.4.1. Tách điều khiển theo quy tắc và AI')
p('AUTO trên ESP32 là cơ chế điều khiển theo quy tắc độ ẩm và các điều kiện bảo vệ. Nó không đồng nghĩa với AI. AI hiện phục vụ dự báo và diễn giải trên Dashboard; kết quả luôn mang can_trigger_pump=false. Cấu hình SG_AI_COMMANDS_ENABLED=false tiếp tục được giữ. Việc một ứng viên giảm sai số so với Persistence cũng không tự động đáp ứng điều kiện nghiệm thu an toàn điều khiển.')
h('3.4.2. Các lớp kiểm tra')
p('Firmware kiểm tra điều kiện phần cứng, hiệu chuẩn, chế độ vận hành, chất lượng cảm biến, phao, thời gian chạy và hạn mức. Bộ bảo vệ theo thời gian có khả năng ngắt đầu ra khi điều kiện không thỏa mãn, độc lập với việc chờ giao tiếp mạng. Tuy nhiên, bộ định thời phần mềm không thay thế thiết bị ngắt điện vật lý, và trạng thái GPIO không xác nhận rằng nước thực sự chảy [5].')
table(['Thông số trong cấu hình nguồn cục bộ','Giá trị'],[['Ngưỡng độ ẩm thấp / cao','38% / 45%'],['Xung tưới / xung tối đa','3.000 ms / 3.000 ms'],['Cooldown AUTO','300.000 ms (5 phút)'],['Ngân sách thời gian','20.000 ms / cửa sổ 24 giờ'],['Số lần khởi động tối đa','20 lần']],[4.3,2.4])
p('Ngưỡng 38%/45% lấy từ SG_LOW/SG_HIGH trong firmware/include/site_config.h: đây là cấu hình thử có giám sát trên thang ADC tương đối, chưa có bằng chứng xác lập ngưỡng nhu cầu nước cho loài cây và đất đang dùng. Ngưỡng thấp/cao tạo vùng trễ để hạn chế bật tắt liên tục; không phải dự báo hoặc ngưỡng do AI học. SG_DAY_MS=20000 là tổng thời gian xung được đặt trước trong một cửa sổ 86.400 giây. Cửa sổ bắt đầu khi bộ điều khiển khởi tạo/reset hạn mức và chỉ reset khi lần kiểm tra tiếp theo thấy đã đủ 24 giờ; không reset cố định lúc nửa đêm và không phải cửa sổ trượt tính lại mọi thời điểm. Bộ điều khiển giữ ngân sách riêng AUTO/MANUAL; dừng sớm không hoàn lại phần đã đặt trước. Giới hạn số lần khởi động áp dụng AUTO, cấu hình hiện tại không giới hạn số lần MANUAL nhưng vẫn giới hạn thời gian [5].')
p('Bảng trên mô tả cấu hình nguồn được đọc khi lập báo cáo, không xác nhận cấu hình đang nạp trên từng thiết bị. Giới hạn 20 lần và 20 giây là hai ràng buộc khác nhau. Biên bản đối chiếu cấu hình firmware thực tế: Chưa có biên bản nghiệm thu cuối.')
h('3.4.3. Bảo toàn dữ liệu và phân quyền')
p('Bản xuất gốc không bị sửa để làm đẹp chỉ số. Các quyết định cách ly được lưu trong chính sách và tập dẫn xuất. Nhật ký đã rà soát phải giữ nguồn xác nhận; lịch sử thiếu không được tự chuyển thành đầy đủ. Các thao tác quản trị và dự báo có kiểm tra quyền; thông tin mật không đưa vào báo cáo hoặc kho dữ liệu công khai.')
h('3.4.4. Trạng thái thực nghiệm và bằng chứng nghiệm thu')
p('Ngày 21/12/2026, người thực nghiệm xác nhận đã thực hiện phần thử nghiệm thực tế, ngoại trừ thử mất Wi-Fi. Xác nhận này được lưu riêng trong hồ sơ; chưa có biên bản chi tiết từng ca, thời điểm, log và số đo để gán kết quả PASS định lượng cho từng cơ chế. Hai sơ đồ được bổ sung tại mục 3.2.1 và 5.1.1. Kiểm thử mất Wi-Fi chưa thực hiện; không thay thế bằng sự cố mất mạng từng ghi nhận trong phiên thu.')
table(['Ca thử','Cách thử','Kết quả mong đợi','Kết quả thực tế','Ảnh/log'],[
['OFF khi khởi động','Quan sát đầu ra khi cấp nguồn/reset','Relay và bơm giữ OFF','Chưa đủ bằng chứng từng ca','Chưa có ảnh/log từng ca'],
['Phao báo thiếu nước','Thay trạng thái phao khi kiểm tra có giám sát','Chặn/ngắt bơm khi thiếu nước','Chưa đủ bằng chứng từng ca','Xác nhận chung 21/12; thiếu log'],
['Giới hạn xung','Đo thời gian một xung và thử yêu cầu vượt giới hạn','Không vượt 3.000 ms theo cấu hình','Chưa đủ số đo thực tế','Chưa có bản đo thời gian'],
['Cooldown và ngân sách','Kiểm tra yêu cầu lặp và hạn mức trên thiết bị','Chặn theo cooldown/hạn mức đã nạp','Chưa có biên bản cấu hình và kết quả','Kiểm thử phần mềm không thay phép đo thật'],
['Lưu lượng qua ống','Đo nước thu được và thời gian chạy','Có lượng nước/thời gian đo để đối chiếu','README ghi nhận đã thử; thiếu hồ sơ đo từng ca','Chưa có ảnh/log định lượng'],
['Mất Wi-Fi','Ngắt mạng có chủ đích khi thử có giám sát','Bảo vệ tại thiết bị vẫn hoạt động','Chưa thực hiện','Người thu xác nhận 21/12']],[1.0,1.5,1.5,1.4,1.3])
p('Nguồn: evidence/USER_CONFIRMATION_20261221.md và README của dự án. Xác nhận đã thử tổng quát không đủ để đánh dấu Đạt cho từng ca; bảng phân biệt nghiệm thu phần cứng với kiểm thử phần mềm.')
page('CHƯƠNG 4. PHƯƠNG PHÁP NGHIÊN CỨU')
h('4.1. Tổ chức thực nghiệm')
p('Các phiên W01–W10 được sử dụng để quan sát những điều kiện và sự cố phát sinh trên hệ thống thật. W08 ban đầu và W08-R1 được lưu thành hai phiên riêng do gián đoạn kiểm tra thiết bị. W09 tiếp tục theo dõi quá trình khô sau lần tưới của W08-R1. W10 có lần tưới tay 20 mL và nhiều đoạn nghi vấn cảm biến. Tên phiên không đồng nghĩa với một chu kỳ tưới độc lập.')
p('Nhóm W11 và các phiên lặp W11-R1–W11-R4 mở rộng đánh giá tiến theo chu kỳ; W11-R2 và W11-R3 cùng lịch sử tưới nên được gộp một nhóm đánh giá. W11-R5 là kiểm tra ổn định cảm biến ngắn ngày 07/12 với 245 mẫu, chưa biết lần tưới trước phiên nên không có cửa sổ AI đầy đủ. Phiên sensor-check-wet-01 (wet-check) ngày 07–08/12 gồm 259 mẫu, nhật ký ghi tưới tay 40 mL, dùng kiểm tra phản ứng quanh tưới; lịch sử trước phiên chưa đầy đủ, không gộp vào tập huấn luyện hoặc W12. Tín hiệu ổn định và đáp ứng gần lúc tưới không tự chứng minh độ chính xác đo vật lý [18].')
h('4.2. Quy trình kiểm định')
p('Quy trình kiểm tra gồm: xác nhận trạng thái phiên; đối chiếu mốc đầu/cuối; kiểm tra định danh và sequence; tính khoảng cách mẫu; kiểm tra boot, clock, hiệu chuẩn và miền ADC; đối chiếu tưới tay với sự kiện bơm; cuối cùng xác định các đoạn sử dụng được. Dữ liệu không bị xóa khỏi bản gốc. Những đoạn chưa có đủ bằng chứng được giữ để phân tích độ nhạy, tách khỏi tập huấn luyện chính.')
p('Một mẫu được truyền liên tục vẫn có thể sai về mặt đo lường. Với các đoạn nhảy mức không có tưới hoặc tác động được xác nhận, không thể kết luận đó là quy luật đất chỉ dựa vào số đo. Đồng thời, không được gán toàn bộ phần không chọn huấn luyện là “dữ liệu hỏng”: một phần bị loại do thiếu ngữ cảnh hoặc chính sách thận trọng.')
h('4.3. Tạo cửa sổ nhân quả')
p('Telemetry được tổng hợp theo phút đã hoàn thành. Đặc trưng tại thời điểm t chỉ sử dụng quá khứ của độ ẩm, môi trường, lịch sử tưới và xu hướng biến đổi. Nhãn là độ ẩm hoặc ΔSoil tại t+h. Cửa sổ không được đi qua khoảng gián đoạn, sự cố, thay đổi hiệu chuẩn hoặc sự kiện tưới không phù hợp với giả định bài toán. Không nối W08 với W08-R1 để tăng độ dài chuỗi.')
h('4.4. Nhóm đặc trưng và kiểm soát ánh sáng')
p('Hai nhóm control và light cho phép kiểm tra đóng góp của ánh sáng ngoài các đặc trưng nền. Giá trị ánh sáng là ADC, chưa phải lux. Khi ADC chạm 4.095, thông tin cường độ có thể bị bão hòa; vì vậy báo cáo có thêm đánh giá bỏ cửa sổ chứa bão hòa, nhưng không thay thế âm thầm tập chính. Kết quả của các tập có số cửa sổ khác nhau phải ghi rõ điều kiện so sánh.')
page('4.5. CHIA TẬP VÀ TIÊU CHÍ LỰA CHỌN MÔ HÌNH')
p('Chia ngẫu nhiên các cửa sổ chồng lấn có thể đưa những đoạn gần giống nhau vào cả tập học và tập đánh giá. Dự án phân nhóm theo chu kỳ tưới: C1 gồm W01–W03; C2 gồm W04–W05 sau lần tưới trong W04; C3 gồm phần sau tưới W08-R1 và W09; C4 bắt đầu từ lần tưới trong W10. Phần trước tưới W10 thuộc chu kỳ trước, không được xem là chu kỳ độc lập chỉ vì có tên phiên mới.')
table(['Tập / phiên','Vai trò trong kế hoạch hiện tại'],[['W01–W03, W08-R1 sau tưới, W09, W10 chọn lọc','Phát triển và huấn luyện ứng viên theo chính sách chất lượng.'],['W04–W05','Giữ ngoài lần fit hiện tại; đã có vai trò đánh giá lịch sử, không tái gọi là holdout mới.'],['W11 và các phiên lặp','Phát triển/lựa chọn hồi cứu; không còn là kiểm thử độc lập.'],['W12','Kiểm thử cuối độc lập sau khi khóa mô hình, đặc trưng và tiền xử lý.']],[2.65,4.05])
p('Các so sánh trước/sau bổ sung W10 theo kiểu bỏ riêng một chu kỳ được xem là phân tích hồi cứu. Một số phép thử dùng chu kỳ xảy ra muộn hơn để dự báo chu kỳ sớm hơn, nên không được báo cáo như kiểm thử tương lai. Vai trò và giới hạn này phải đi kèm mọi bảng kết quả.')
h('4.5.1. Tiêu chí lựa chọn và trạng thái đánh giá W11')
p('So sánh trên cùng cửa sổ hợp lệ; kiểm tra MAE, RMSE, bias và kết quả từng đoạn. Ưu tiên mô hình cải thiện có tính ổn định ở các chân trời mục tiêu, không chỉ tốt nhờ một đoạn thuận lợi. Xem xét thêm tính đơn giản, khả năng xử lý thiếu dữ liệu và thời gian suy luận. W11 và các phiên lặp hiện đã được dùng trong phát triển; tiêu chí và kết quả thực nghiệm v4 cập nhật tại 6.9. Không diễn giải tiêu chí v4 là đã được khóa trước các thí nghiệm lịch sử.')
h('4.5.2. Nguyên tắc đối với W12')
p('Chỉ mở kết quả W12 sau khi đã khóa ứng viên từ W11. Nếu sử dụng W12 để chỉnh mô hình hoặc chính sách lọc dựa trên sai số, W12 không còn là kiểm thử cuối độc lập cho phiên bản đó. Khi mô hình không đạt tiêu chí, báo cáo trung thực và giữ Persistence; không thử liên tục đến khi thu được một phiên thắng rồi coi đó là bằng chứng tổng quát.')
page('4.6. THIẾT KẾ THỰC NGHIỆM CẢI THIỆN DELTASOIL')
p('Đơn vị đánh giá chính là chu kỳ tưới. Mẫu theo phút và cửa sổ chồng lấn được dùng để tính sai số nhưng không được coi là số lần lặp độc lập của thí nghiệm. Vì vậy, báo cáo vừa trình bày số cửa sổ vừa trình bày kết quả theo chu kỳ; không suy ra độ chắc chắn thống kê chỉ từ số cửa sổ lớn.')
h('4.6.1. Giả thuyết và đối chứng')
p('Giả thuyết phát triển v4 là lịch sử độ ẩm dài hơn và đặc trưng tuổi tưới có thể giảm sai lệch phụ thuộc chu kỳ. Đối chứng gồm Persistence, Ridge với đặc trưng hiện tại và Ridge có xu hướng dài. Mỗi cấu hình được đánh giá ở 30 và 60 phút. Phép thử có hoặc không ánh sáng nhằm kiểm tra đóng góp của tín hiệu ADC ánh sáng, không nhằm hiệu chuẩn cường độ chiếu sáng.')
table(['Yếu tố','Thiết lập trong protocol v4'],[['Ngân sách','10 cấu hình × 3 fold × 2 chân trời = 60 lượt fit Ridge'],['Lịch sử','60 phút liên tục cộng mốc hiện tại; không có thiếu mẫu hoặc tưới'],['Đặc trưng','Nhóm hiện tại; nhóm bổ sung trễ 30/60 phút, xu hướng dài và tuổi tưới'],['Điều chuẩn','Alpha 100 cho đối chứng; alpha 100 hoặc 1000 cho nhóm xu hướng dài'],['Trọng số','Đồng đều hoặc cân bằng theo chu kỳ có giới hạn'],['So sánh','Cùng cửa sổ hợp lệ cho tất cả ứng viên và Persistence']],[1.55,5.15])
h('4.6.2. Quy trình chống rò rỉ dữ liệu')
p('Mỗi fold chỉ fit bộ chuẩn hóa và mô hình trên dữ liệu quá khứ của fold. Nhãn tại t+h không được dùng để tính đặc trưng tại t. Các cửa sổ đi qua tưới, sự cố hoặc khoảng thiếu bị loại theo chính sách chất lượng chung trước khi so sánh mô hình. R2 và R3 thuộc cùng chu kỳ nên được giữ cùng phía đánh giá. Không fit R2 rồi coi R3 là một chu kỳ kiểm chứng mới.')
table(['Fold đánh giá','Dữ liệu được phép fit'],[['R1','Các chu kỳ trước R1'],['R2 và R3','Các chu kỳ trước và R1'],['R4','Các chu kỳ trước, R1 và chu kỳ R2–R3']],[1.55,5.15])
p('Protocol được ghi trước lượt chạy v4, nhưng các phiên R1–R4 đã từng được xem trong quá trình phát triển. Vì vậy, toàn bộ kết quả v4 được phân loại là đánh giá phát triển hồi cứu; không gọi là kiểm thử độc lập mới [4a].')
page('4.7. TIÊU CHÍ ĐÁNH GIÁ VÀ KHẢ NĂNG TÁI LẬP')
h('4.7.1. Định nghĩa các đại lượng')
p('Với eᵢ = ŷᵢ − yᵢ và n cửa sổ hợp lệ, MAE = Σ|eᵢ|/n, RMSE = √(Σeᵢ²/n), Bias = Σeᵢ/n. Bias dương thể hiện dự báo cao hơn quan sát trung bình; bias âm thể hiện dự báo thấp hơn. Bias gần 0 không loại trừ sai số lớn vì sai số trái dấu có thể triệt tiêu nhau.')
p('Mức cải thiện MAE được tính bằng 100 × (MAE Persistence − MAE mô hình) / MAE Persistence. Giá trị dương là cải thiện, giá trị âm là suy giảm. Khi MAE Persistence bằng 0, tỷ lệ này không xác định; phải báo sai số tuyệt đối thay vì chia cho 0. Các bảng thực nghiệm phải nêu chân trời, tập đánh giá và số cửa sổ đi kèm.')
h('4.7.2. Cổng lựa chọn trong v4')
p('Mỗi chân trời được xét riêng. Tiêu chí v4 yêu cầu cả ba fold cải thiện MAE ít nhất 10%, RMSE không lớn hơn Persistence và các pha có ít nhất 30 cửa sổ không suy giảm MAE quá 5%. Pha không đủ mẫu chặn kết luận sẵn sàng. Trung bình relative MAE với trọng số ngang nhau giữa chu kỳ chỉ dùng để xếp hạng phát triển, không thay cho các điều kiện từng chu kỳ.')
p('Ngay cả khi một ứng viên đạt các điều kiện phát triển, vẫn cần khóa đặc trưng, tham số, tiền xử lý, artifact và tiêu chí trước W12. Nếu dùng W12 để sửa mô hình, cần một tập kiểm thử độc lập khác cho phiên bản sau sửa. Khả năng điều khiển bơm là bài toán nghiệm thu riêng và không được tự động cấp từ kết quả dự báo.')
h('4.7.3. Hồ sơ tái lập và bảo toàn dữ liệu')
p('Hồ sơ gồm bản xuất dữ liệu gốc, nhật ký, chính sách phân đoạn, danh sách cửa sổ, cấu hình mô hình, dự báo từng cửa sổ, bảng chỉ số và checksum artifact. Các tập dẫn xuất được lưu riêng. Checksum giúp phát hiện thay đổi tệp nhưng không chứng minh cảm biến đo đúng; nhật ký người thu giúp giải thích sự kiện nhưng không thay cho phép đo đối chứng.')
p('Mốc thời gian đo, mốc nhận dữ liệu và mốc dự báo phải được phân biệt. Dữ liệu đến muộn không được xem là đã sẵn có ở thời điểm quá khứ khi kiểm tra một quyết định trực tuyến. Các bản báo cáo cần giữ tên protocol để tránh cộng cửa sổ từ chính sách lịch sử 15 phút với chính sách v4 60 phút.')

page('4.8. Định danh các phiên lặp W11')
p('Các phiên W11-R1–W11-R6 không phải sáu chu kỳ tưới độc lập. Các mốc dưới đây dùng UTC+7, năm 2026; thời gian thu lấy từ bản xuất session, lần tưới lấy từ nhật ký đã rà soát. Hồ sơ nguồn: datasets/w11-r1 đến datasets/w11-r5 [4a, 18].')
table(['Phiên','Bắt đầu → kết thúc','Tưới trong phiên','Vai trò / chu kỳ'],[
['W11-R1','01/12 14:16:13 → 02/12 14:04:17','01/12 19:02:58–19:03:10; 30 mL','Chu kỳ R1; validation phát triển'],
['W11-R2','02/12 16:09:03 → 03/12 14:57:16','02/12 21:29:30–21:30:06; 30 mL','Chu kỳ R2–R3; có mất mạng'],
['W11-R3','04/12 08:58:25 → 04/12 19:00:00','Không tưới thêm theo xác nhận','Cùng chu kỳ R2; có chạm dây'],
['W11-R4','05/12 11:13:37 → 06/12 12:01:01','05/12 11:19:00–11:19:35; 30 mL','Chu kỳ R4; phát triển'],
['W11-R5','07/12 14:04:01 → 07/12 16:06:32','Không tưới hoặc tác động theo xác nhận','Kiểm tra cảm biến; không fit'],
['W11-R6','Chưa đối chiếu mốc đóng phiên','Không tưới (người thu xác nhận). Lần tưới trước phiên khoảng 09–10h ngày 20/12, chưa đo lượng.','Giữ riêng; chưa dùng trong kết quả']],[.85,2.05,2.15,1.65])
p('R1: nhật ký gốc ghi bắt đầu tưới 19:02:58. Bản reviewed dùng mốc ước lượng 19:02:45 theo phản ứng cảm biến và xác nhận sai số ghi giây của người thu; đây không phải thời điểm tưới đo độc lập. Dữ liệu gốc được giữ nguyên. R3 dùng mốc kết thúc đã đối soát hồi cứu; không suy ra thiết bị tiếp tục đo ổn định sau mốc này.')
p('Kho sáu chu kỳ ở 6.17–6.20 gồm C1, C3, C4, R1, R2–R3 và R4, kế thừa tập fit của protocol v4. C2 không được đưa vào lần fit này vì giữ vai trò đánh giá lịch sử và điều tra W05; không có nghĩa toàn bộ C2 hỏng. Kết quả sáu chu kỳ không đại diện đầy đủ mọi chu kỳ đã thu và không được gọi là đánh giá trên toàn bộ dữ liệu.')
page('CHƯƠNG 5. TRIỂN KHAI HỆ THỐNG')
h('5.1. Firmware và kết nối cảm biến')
p('Cấu hình nguồn và bơm đối chiếu README.md của kho dự án; đây là cấu hình được ghi chép, chưa thay thế nghiệm thu phần cứng cuối [3].')
table(['Thiết bị / tín hiệu','Chân theo cấu hình thiết kế'],[['Độ ẩm đất','GPIO34'],['Ánh sáng ADC','GPIO35'],['DHT22','GPIO27'],['Phao mực nước','GPIO26'],['Relay điều khiển bơm','GPIO25; bơm qua tiếp điểm COM–NO'],['Máy bơm mini','3–5V; đã ghi nhận thử bơm qua ống trong README'],['Nguồn cấp','ESP32 qua USB; relay và bơm dùng adapter 5V–2A theo README']],[3.5,3.2])
p('Firmware sử dụng lấy mẫu ADC và lọc trung vị để giảm ảnh hưởng của một số nhiễu ngắn hạn. Lọc tín hiệu không khắc phục được đầu nối lỏng hoặc việc thay đổi vị trí đầu dò. Các thay đổi trạng thái phao cần được xử lý với chống rung và truyền cập nhật phù hợp; thời điểm hiển thị còn phụ thuộc truyền dữ liệu và chu kỳ lấy dữ liệu của Dashboard. Báo cáo chưa đưa ra cam kết độ trễ đầu-cuối vì chưa có bảng đo nghiệm thu hoàn chỉnh.')
page('5.1.1. Sơ đồ đấu dây chi tiết')
doc.add_picture(str(Path(__file__).resolve().parent/'evidence/so_do_chi_tiet.png'),width=Inches(6.7));caption('Hình 5.1. Sơ đồ kết nối ESP32, cảm biến, relay và nguồn bơm')
p('Nguồn: sơ đồ do sinh viên cung cấp ngày 21/12/2026. GPIO34/35/27/26/25 lần lượt khớp cấu hình đất/ánh sáng/DHT22/phao/relay trong runtime_config.h. Firmware cấu hình phao INPUT_PULLUP và kiểm tra mức thấp. Nguồn 3V3 có dấu sao trong bản gốc vẫn cần đối chiếu mạch thực; sơ đồ không xác nhận điện áp đã đo, mức kích relay hoặc phiên bản firmware đang nạp. Chỉ các điểm có chấm tròn là mối nối.')
h('5.2. Backend và Dashboard')
p('Dashboard hiển thị số đo gần nhất, đồ thị và trạng thái thiết bị. Nhãn dữ liệu cũ phải được phân biệt với lỗi cảm biến: thiết bị có thể mất liên lạc nhưng số đo cũ vẫn còn trong cơ sở dữ liệu. Ngược lại, thiết bị Online vẫn có thể truyền ADC không đáng tin cậy. Đồ thị nhiệt độ dùng trục riêng, do đó thay đổi nhỏ có thể trông lớn khi trục tự co giãn; cần đọc giá trị và đơn vị thay vì chỉ nhìn độ dốc.')
p('Giao diện phiên thu quản lý thời điểm bắt đầu, kết thúc, hiệu chuẩn, lần tưới và các sự cố. Ô xác nhận đối soát là thông tin về lịch sử đã kiểm tra, không phải bằng chứng độc lập về chất lượng cảm biến. Nhập nhầm AM/PM có thể đặt sự kiện tưới ngoài khoảng phiên; Backend phải từ chối lưu và hiển thị nguyên nhân.')
h('5.3. Tích hợp dự báo')
p('Đường xử lý dự báo dữ liệu thực nằm trong backend/real_forecast.py. API POST /api/v1/web/devices/{device_id}/predict-real hỗ trợ chế độ xem lại lịch sử và chế độ dữ liệu gần hiện tại theo các điều kiện đã triển khai. Xem lại một phiên đã kết thúc là dự báo tại mốc lịch sử, không phải dự báo cho thời điểm người dùng đang mở Dashboard.')
p('Persistence được giữ cho dữ liệu thực. Hai kết quả 30 và 60 phút có thể bằng nhau vì baseline giữ nguyên độ ẩm hiện tại. Các artifact mô hình được huấn luyện bằng dữ liệu giả lập không được diễn giải thành kết quả thực nghiệm trên cây thật. Ridge ΔSoil v4 được tích hợp tùy chọn ở chế độ thử nghiệm, tách khỏi Persistence; xem mục 6.10.')
h('5.4. QUY TRÌNH DỰ BÁO VÀ KIỂM TRA ĐẦU VÀO')
p('Một lần dự báo phải được gắn với phiên, phiên bản nhật ký và mốc dữ liệu cụ thể. Backend kiểm tra tính đầy đủ của lịch sử, mốc tưới trước phiên, mã hiệu chuẩn, dữ liệu gần mốc dự báo và tình trạng cảm biến. Khi điều kiện chưa đạt, giao diện cần trình bày lý do không khả dụng thay vì trả về con số thay thế.')
table(['Bước','Xử lý'],[['1','Người dùng chọn phiên đã kết thúc và chế độ dự báo.'],['2','Kiểm tra nhật ký tưới, sự cố và trạng thái lưu.'],['3','Xác nhận đối soát cho lần dự báo; gửi yêu cầu có phân quyền.'],['4','Backend kiểm tra cửa sổ, hiệu chuẩn, cảm biến và độ mới theo chế độ.'],['5','Trả dự báo hoặc lý do bị chặn; lưu lịch sử theo cơ chế hiện có.'],['6','Hiển thị mô hình, nguồn real, mốc dự báo và trạng thái không điều khiển bơm.']],[.65,6.05])
p('Trong triển khai được rà soát, dữ liệu gần mốc dự báo cần đủ 16 mốc phút liên tục (lịch sử 15 phút cộng mốc hiện tại); ADC đất phải nằm trong miền phân tích và không có sự kiện tưới gần đó. Chế độ live còn kiểm tra thời gian nhận, thời gian đo và boot đang sử dụng. Phiên đang hoạt động không phải đối tượng được hỗ trợ bởi đường dự báo yêu cầu phiên đã kết thúc. Không nên đóng phiên đang thu chỉ để thử tính năng này.')
h('5.4.1. Trường hợp W10 chưa chạy được trên Dashboard')
p('Hồ sơ W10 gốc trong cơ sở dữ liệu chưa có mốc tưới trước phiên tại lần kiểm tra đã lưu. Người thực nghiệm đã xác nhận mốc 15:58:09 ngày 24/11; thông tin được ghi trong journal-reviewed.json phục vụ kiểm định, nhưng không vì thế mà nhật ký PostgreSQL tự thay đổi. Đây là khác biệt giữa dữ liệu phân tích đã bổ sung bằng chứng và dữ liệu Backend đang kiểm tra. Việc đồng bộ nhật ký phải có thao tác lưu và kiểm tra lại, không bỏ qua ràng buộc lịch sử.')
h('5.4.2. Những phần cần hoàn thiện giao diện')
p('Bảng lịch sử W08-R1 hiển thị MAE hai horizon và số cửa sổ; phần Ridge v4 hiển thị mức cải thiện từng chu kỳ, tách khỏi sai số dự báo vừa chạy. Bộ kiểm thử DOM xác nhận cập nhật nền không tự xóa checkbox đối soát, đổi phiên/chế độ sẽ yêu cầu xác nhận lại. Ảnh người dùng ngày 09/12 xác nhận hiển thị kết quả sau khi chạy và tải lại trang; đây là kiểm tra một luồng, chưa thay thế nghiệm thu toàn bộ trình duyệt/phần cứng.')
page('CHƯƠNG 6. KẾT QUẢ THỰC NGHIỆM VÀ THẢO LUẬN')
h('6.1. Tổng quan dữ liệu đến W10')
table(['Phiên','Bản ghi gốc','Cửa sổ 30/60 phút¹','Nhận xét chính'],[['W01','1.061','483 / 453','Được sử dụng trong tập phát triển.'],['W02','952','385 / 325','Có khoảng gián đoạn, tách cửa sổ.'],['W03','956','433 / 403','Được sử dụng trong tập phát triển.'],['W04','1.313','485 / 455','Vai trò đánh giá lịch sử.'],['W05','927','418 / 388','Vai trò đánh giá lịch sử.'],['W06','1.237','0 / 0','Thiếu ngữ cảnh tưới trước phiên.'],['W07','868','0 / 0','Thiếu ngữ cảnh tưới trước phiên.'],['W08','424','0 / 0','ADC lỗi, cách ly khỏi tập chính.'],['W08-R1','962','338 / 253','Rà soát 24/11; tập fit hiện tại hẹp hơn.'],['W09','1.440','508 / 478','Chính sách thận trọng, cắt trước nhảy mức.'],['W10','2.883','146 / 116','Đoạn sau tưới trước sự cố đầu nối.']],[.7,1.05,1.65,3.3])
p('¹ W01–W08-R1 lấy từ lần rà soát 24/11; W09 và W10 lấy từ chính sách chính của từng báo cáo. Không cộng cột này thành một bộ train đồng nhất. Riêng W08-R1, tập fit hiện tại chỉ dùng phần sau lần tưới cuối với 282/252 cửa sổ. Tổng bản ghi gốc của các phiên liệt kê là 13.023; đây không phải tổng số ví dụ huấn luyện độc lập [1, 2, 4].')
page('6.1.1. Thực nghiệm chuyển từ mức tuyệt đối sang ΔSoil ngày 17/11')
p('Thực nghiệm hoàn tất ngày 17/11/2026, lưu trong thư mục delta-experiment-20261116 do bắt đầu từ ngày 16/11. Fit W01; chọn tham số trên W02–W03 cùng chu kỳ C1; đánh giá W04–W05 thuộc C2. W05 đã được xem trong nghiên cứu mô hình tuyệt đối trước đó, nên đây không phải kiểm thử hoàn toàn mù [21].')
import pandas as pd
hist=[]
for model,label in [('persistence','Persistence'),('absolute_rf_control','RF tuyệt đối – control'),('absolute_rf_light','RF tuyệt đối – light'),('random_forest_control','RF Δ – control'),('random_forest_light','RF Δ – light'),('ridge_control','Ridge Δ – control'),('ridge_light','Ridge Δ – light'),('hist_gradient_boosting_control','HGB Δ – control'),('hist_gradient_boosting_light','HGB Δ – light')]:
 vals=[]
 for session,horizon in [('W04',30),('W04',60),('W05',30),('W05',60)]:
  pred=pd.read_csv(ROOT/f'artifacts/delta-experiment-20261116/evaluation/{session}-predictions-{horizon}.csv')
  vals.append(f'{(pred[model]-pred.target).abs().mean():.4f}'.replace('.',','))
 hist.append([label]+vals)
table(['Mô hình','W04 30′','W04 60′','W05 30′','W05 60′'],hist,[2.3,1.1,1.1,1.1,1.1])
p('MAE tính bằng điểm phần trăm chỉ số soil, tính lại từ CSV dự báo trên cùng cửa sổ: W04 có 485/455, W05 có 418/388 cửa sổ cho 30/60 phút. RF tuyệt đối là bundle control/light W01-fit đã đóng băng, không đồng nhất với mọi bundle RF cũ.')
p('RF Δ giảm đáng kể sai lệch mức nền so với RF tuyệt đối. Đây là cơ sở thực nghiệm để tiếp tục ΔSoil, nhưng là so sánh các pipeline hiện có, không phải thí nghiệm chỉ thay duy nhất target với mọi tham số cố định. RF Δ vẫn kém Persistence ở W05; Persistence thắng validation cả hai horizon.')
p('HGB Δ có sáng trên W05/60 phút giảm MAE từ 1,4411 xuống 1,4223, khoảng 1,3%. Nguồn cụ thể là hai cột persistence và hist_gradient_boosting_light trong W05-predictions-60.csv [21]. Mức cải thiện nhỏ ở một chân trời, một chu kỳ không đủ chứng minh ưu thế ổn định; không chọn lại tham số theo W05.')
h('6.2. Đóng góp và hạn chế của W08-R1, W09')
p('W08-R1 bổ sung lịch sử tưới xác định và diễn biến sau tưới. Can thiệp tháo, di chuyển đầu dò quanh 14:38 được ghi nhận nên không xem toàn phiên là tín hiệu đồng nhất. W09 có 1.440 mẫu, cùng boot và hiệu chuẩn, nhưng xuất hiện các bước nhảy lớn khoảng 19:50, 20:03 và 21:16 không có thao tác được người thực nghiệm xác nhận. Chính sách chính dừng phần sử dụng trước 19:49, giữ 508/478 cửa sổ thay vì 674/644 cửa sổ kỹ thuật.')
page('6.3. KIỂM ĐỊNH CHI TIẾT W10')
p('W10 bắt đầu lúc 10:44:01 ngày 28/11 và kết thúc 10:45:34 ngày 29/11/2026, kéo dài 24 giờ 01 phút 33 giây. Phiên có 2.883 mẫu, trung vị khoảng cách mẫu 30 giây, không có trùng định danh, thiếu sequence hoặc khoảng đo lớn hơn 90 giây trong snapshot kiểm định. Cùng một boot và mã hiệu chuẩn xuyên suốt phiên. Trạng thái đối soát đã lưu là true ở snapshot báo cáo [4].')
p('Tưới tay 20 mL được ghi từ 16:01:26 đến 16:01:59 ngày 28/11. Mốc tưới trước phiên được xác nhận bổ sung là 15:58:09 ngày 24/11. Toàn bộ telemetry ghi chế độ OFF và đầu ra bơm tắt, không có lệnh hoặc sự kiện bơm chồng phiên. Sự kiện tưới tay vẫn được giữ vì có nhật ký và xác nhận riêng.')
table(['Khoảng / hiện tượng','Bằng chứng và cách xử lý'],[['11:35–11:42; khoảng 12:04','Nhảy mức trước tưới chưa có giải thích; không đưa vào tập chính.'],['19:13:24–19:15:24 ngày 28/11','5 mẫu ADC=0; người dùng ấn lại đầu nối, không rút điện hoặc reset.'],['23:04–23:06 ngày 28/11','Nhảy tăng rồi giảm lớn; chưa có bằng chứng xác nhận trạng thái vật lý.'],['00:56–01:00 ngày 29/11','Có ADC182 bị quy đổi 100%, sau đó nhiều mức bất thường; người dùng không tác động.'],['Sau 01:02 ngày 29/11','Tín hiệu ổn định ở mức khác trước sự cố; giữ riêng phân tích độ nhạy.']],[2.25,4.45])
p('Nhiệt độ quan sát 28,9–32,5°C; độ ẩm không khí 65,1–80,0%; ánh sáng ADC 747–4.095. Có 784 mẫu ánh sáng bão hòa. Sáu mẫu đất ngoài miền phân tích gồm năm ADC=0 và một ADC182. Cờ hợp lệ ở mức giao thức không thay thế kiểm tra vật lý của tín hiệu.')
h('6.3.1. Ba mức sử dụng dữ liệu')
p('W10 có 1.255/1.135 cửa sổ đạt điều kiện kỹ thuật với nhật ký đã bổ sung; 1.123/968 cửa sổ trong phương án phân đoạn độ nhạy; tập chính dùng đoạn 16:02–19:13 với 146/116 cửa sổ. Đoạn chính chứa 382 bản ghi, tương đương 13,25% số mẫu gốc. Điều đó không có nghĩa 86,75% mẫu còn lại được chứng minh là hỏng. Chúng chưa đủ căn cứ để đưa vào tập chính theo chính sách đang áp dụng.')
page('6.4. MINH HỌA CHẤT LƯỢNG TÍN HIỆU W10')
for name,cap in [('sensor-quality.png','Hình 6.1. Diễn biến và dấu hiệu chất lượng W10 từ công cụ kiểm định của dự án.'),('adc-incident.png','Hình 6.2. Minh họa sự cố ADC trong hồ sơ kiểm định W10.')]:
 doc.add_picture(str(ROOT/'datasets/w10'/name),width=Inches(6.55));caption(cap)
p('Nguồn: datasets/w10/. Các hình phản ánh dữ liệu đã lưu và chính sách đánh dấu tại lần kiểm định. Nhãn số đo không phải kết quả đo độc lập bằng thiết bị chuẩn. Đoạn tín hiệu trông phẳng sau can thiệp vẫn cần ngữ cảnh trước khi được sử dụng làm nhãn học máy.')
page('6.5. KẾT QUẢ DỰ BÁO TRÊN ĐOẠN W10 CHỌN LỌC')
p('Phép thử dưới đây huấn luyện bằng các chu kỳ trước C1+C3 và đánh giá trên đoạn C4 của W10. W10 không tham gia fit trong phép thử này, nhưng đã được sử dụng trong quá trình phát triển và kiểm định. Vì vậy, kết quả không thay thế kiểm thử cuối W12. Tất cả mô hình trong mỗi chân trời được chấm trên cùng 146 hoặc 116 cửa sổ [4].')
rows=list(csv.DictReader(open(ROOT/'datasets/w10/development-metrics.csv')))
names={'persistence':'Persistence','linear_extrapolation_15min':'Ngoại suy 15 phút','ridge_control':'Ridge – control','random_forest_control':'RF – control','hist_gradient_boosting_control':'HGB – control','ridge_light':'Ridge – light','random_forest_light':'RF – light','hist_gradient_boosting_light':'HGB – light'}
for horizon in ['30','60']:
 h('6.5.'+('1' if horizon=='30' else '2')+'. Chân trời '+horizon+' phút')
 selected=[r for r in rows if r['experiment']=='prior_cycles_eval_W10' and r['horizon']==horizon]
 table(['Mô hình','MAE','RMSE','Bias'],[[names[r['model']]]+[f"{float(r[k]):.4f}".replace('.',',') for k in ['mae','rmse','bias']] for r in selected],[3.4,1.1,1.1,1.1])
p('HGB-control đạt MAE 0,8034 điểm % ở 30 phút và 1,1660 điểm % ở 60 phút, giảm tương ứng 5,64% và 24,10% so với Persistence. RF-control kém Persistence ở 30 phút và gần như ngang ở 60 phút (1,5346 so với 1,5362). Những khác biệt giữa control và light cho thấy bổ sung đặc trưng ánh sáng không bảo đảm giảm sai số khi dữ liệu ít hoặc bão hòa.')
p('Tỷ lệ 5,64% được tính từ MAE chưa làm tròn: Persistence 0,8514700856 và HGB-control 0,8034048324, cho 5,6449726%. Tính lại bằng hai số đã làm tròn trong bảng có thể ra 5,65%; báo cáo giữ tỷ lệ từ dữ liệu gốc.')
page('6.6. ĐÓNG GÓP W10 VÀ TẬP HUẤN LUYỆN TẠI MỐC W10')
table(['Phiên dùng fit','30 phút','60 phút'],[['W01',483,453],['W02',385,325],['W03',433,403],['W08-R1 sau tưới cuối',282,252],['W09',508,478],['W10 chọn lọc',146,116],['Tổng',2237,2027]],[3.7,1.5,1.5])
p('Sau bổ sung W10, 12 artifact ứng viên được tái huấn luyện: ba thuật toán Ridge/RF/HGB, hai nhóm đặc trưng control/light và hai chân trời. Các artifact đặt tại artifacts/w10-ai-20261129/. Việc tạo đủ artifact không đồng nghĩa các mô hình đã đạt tiêu chí triển khai.')
p('W08-R1 ở bảng 6.1 dùng chính sách đánh giá lịch sử: 338/253 cửa sổ. Tập fit tại mốc W10 chỉ giữ đoạn sau lần tưới cuối, từ 15:59 ngày 24/11: còn 282/252, tức loại 56/1 cửa sổ. Cả 56 cửa sổ 30 phút và một cửa sổ 60 phút bị loại đều có mốc dự báo trước lần tưới 15:57:35–15:58:09. Hai horizon có điều kiện đầy đủ tương lai khác nhau, nên số bị loại không cần bằng nhau. Không cộng hai bảng như cùng một tập dữ liệu.')
h('6.6.1. So sánh trước và sau bổ sung W10')
table(['Phép so sánh hồi cứu','MAE trước → sau','Diễn giải'],[['C1, Ridge-control, 30 phút','0,4535 → 0,6089','Xấu hơn'],['C1, RF-control, 60 phút','1,1015 → 0,4255','Tốt hơn'],['C3, Ridge-control, 30 phút','4,9297 → 0,4130','Tốt hơn'],['C3, HGB-control, 60 phút','0,5626 → 0,6887','Xấu hơn']],[3.25,1.85,1.6])
p('Các cặp trên dùng cùng tập đánh giá của từng chu kỳ, thay đổi việc có đưa C4 vào tập học. Kết quả hai chiều cho thấy dữ liệu W10 có đóng góp nhưng không cải thiện mọi mô hình trên mọi chu kỳ. Nguồn cặp chỉ số: datasets/w10/W10-contribution-paired.csv [4]. Không thể kết luận “càng thêm dữ liệu càng tốt” nếu chưa xét khác biệt phân bố và chất lượng đo. Đây là phân tích hồi cứu, không phải đánh giá tiến về tương lai.')
h('6.6.2. Quyết định triển khai')
p('Giữ Persistence là dự báo chính trên Dashboard. Ridge v4 được cung cấp ở chế độ thử nghiệm tùy chọn, chưa đạt kiểm thử độc lập. W11 và các phiên lặp đã được xem nên chỉ dùng phát triển; W12 chưa dùng. Báo cáo không chọn HGB-control chỉ vì đây là mô hình tốt nhất trên bảng W10 rồi tuyên bố cùng bảng là bằng chứng cuối. Quyền điều khiển bơm vẫn bị khóa đối với mọi mô hình.')
page('6.7. Hồ sơ kiểm thử và trạng thái kiểm chứng')
table(['Hồ sơ kiểm thử','Kết quả đã ghi nhận','Giới hạn'],[['Kiểm định AUTO ngày 20/11','32 trường hợp lõi PASS','Mô phỏng C++/mock, không thay nghiệm thu phần cứng.'],['Bộ Python tại lần kiểm định AUTO','185 passed; 8 skipped; 8 subtests passed','Kết quả lịch sử của thời điểm kiểm định.'],['Bộ kiểm thử W10','64 passed, 1 deselected; ca HTTP riêng 1 passed','Tổng 65 ca thành công; HTTP dùng SQLite trong bộ nhớ.'],['Bảo toàn bộ W10','Kiểm tra hash, định danh, ranh giới cách ly và ZIP CRC đạt','Không chứng minh độ chính xác vật lý của cảm biến.'],['Tích hợp Ridge ngày 08/12','22 ca Python đạt; bộ Dashboard Node đạt','SQLite và DOM mô phỏng; chưa nghiệm thu trình duyệt/phần cứng trực tiếp.']],[2.15,2.25,2.3])
p('Các bộ kiểm thử ở những thời điểm khác nhau không được cộng thành một con số nghiệm thu duy nhất. Lần cập nhật 08/12 chạy các kiểm thử dự báo và Dashboard liên quan, không chạy lại toàn bộ Backend, không gửi lệnh bơm và không thay đổi dữ liệu phiên. Bằng chứng gốc được liệt kê tại Phụ lục B [9, 10].')
h('6.7.1. Phạm vi cập nhật W11 và W12')
p('W11 gốc có 2.898 mẫu, 79 mẫu ADC=0 và sự kiện di chuyển đầu dò; không coi là chuỗi ổn định để nghiệm thu mô hình. Các phiên lặp và kết quả phát triển được trình bày ở 6.8–6.10. W12 chưa được sử dụng; kiểm thử độc lập chưa thực hiện.')
p('Kết quả W12 chỉ được ghi nhận sau khi phiên đóng, nhật ký được đối soát và chính sách phân tích được lưu. Cần ghi cả kết quả không thuận lợi; không xóa các đoạn chỉ vì mô hình dự báo sai. Các khoảng bị loại phải dựa trên bằng chứng chất lượng đã xác định, áp dụng như nhau cho baseline và mô hình.')
h('6.8. Cập nhật thực nghiệm đến ngày 08 tháng 12 năm 2026')
p('R1–R4 gồm 9.541 mẫu gốc và 3.854/3.674 cửa sổ hậu tưới ở chân trời 30/60 phút theo pipeline lịch sử 15 phút. R2 và R3 cùng chu kỳ tưới, nên bốn phiên chỉ tương ứng ba chu kỳ có tưới ghi nhận. Không coi các cửa sổ chồng lấn là các thí nghiệm độc lập.')
table(['Phiên','Cửa sổ 30 / 60','Giới hạn'],[['R1','1095 / 1065','Chỉ hậu tưới; thiếu lịch sử trước phiên'],['R2','841 / 781','Loại khoảng mất mạng, chỉ hậu tưới'],['R3','482 / 422','Cùng chu kỳ R2; cách ly lỗi chạm dây'],['R4','1436 / 1406','Ánh sáng bão hòa 55,08%; đối soát dẫn xuất']],[1,1.5,4.2])
p('R5 là kiểm tra cảm biến riêng: 245 mẫu trong 2 giờ 02 phút 31 giây, không ADC=0, mất sequence hoặc reset trong phiên. Sensor-check-wet-01 có 259 mẫu, tưới 40 mL theo xác nhận người thu; trước tưới 34 phút 37 giây, sau tưới 1 giờ 34 phút 27 giây. Đất phản ứng 1,89% lên 27,42% rồi giảm nhanh. Chưa có phép đo đối chứng để xác nhận độ chính xác vật lý hoặc nguyên nhân giảm nhanh; không đưa hai phiên này vào train hay W12 [18].')
h('6.9. Thực nghiệm cải thiện DeltaSoil v4')
p('Đã ghi cấu hình trước lượt chạy: 10 cấu hình Ridge, ba fold tiến theo chu kỳ, hai horizon, tổng 60 lần fit. Dùng 60 phút lịch sử liên tục, xu hướng dài, tuổi tưới; đối chứng có/không ánh sáng và trọng số chu kỳ có giới hạn. Không dùng R2 để fit rồi chấm R3. Cả scaler và mô hình chỉ fit dữ liệu quá khứ. Số cửa sổ khác pipeline 15 phút nên không so sánh trực tiếp điểm giữa hai tập.')
table(['Horizon','R1 skill','R2 R3 skill','R4 skill'],[['30 phút','17,94%','2,88%','−13,26%'],['60 phút','26,26%','5,92%','1,95%']],[1.6,1.7,1.7,1.7])
p('Bảng là phương án long_control_a1000_uniform, đo mức giảm MAE so với Persistence trên cùng cửa sổ. Trung bình mỗi chu kỳ trọng số ngang nhau: 2,52% và 11,38%. Không ứng viên nào đạt đồng thời cải thiện 10% từng chu kỳ, RMSE không kém và từng pha đủ mẫu không kém quá 5%. Giữ nguyên các kết quả âm; không tuyên bố vượt baseline ổn định. Nguồn chỉ số: artifacts/delta-v4-20261206/metrics.csv và decision.json [4a]. Sáu kiểm thử v4 đã đạt, bao gồm ranh giới thời gian/chu kỳ, tính nhân quả, khoảng thiếu, tái lập artifact và checksum.')
h('6.10. Tích hợp mô hình học máy thử nghiệm trên web')
p('Người dùng chọn phiên đã đóng, xác nhận nhật ký, chọn replay và bật so sánh Ridge thử nghiệm. API trả Persistence ở trường forecasts như trước; kết quả học máy ở experimental, kèm tên mô hình, SHA256 và cảnh báo chưa kiểm thử độc lập. Cả hai horizon được lưu trong raw_output và đọc lại từ lịch sử dự báo. Không gửi bất kỳ lệnh bơm nào.')
p('Artifact dùng bản v4 fold R4: huấn luyện trước R4, không fit R4 hoặc W12. Đây là bản trình diễn đã được lựa chọn qua development, không phải model production được chứng nhận. Nếu thiếu 61 phút hợp lệ, có tưới trong lịch sử hoặc checksum sai, chỉ phần thử nghiệm bị từ chối. Các kiểm tra chung về nhật ký, Offline, cảm biến lỗi và reset tiếp tục áp dụng trước mọi dự báo.')
p('Kiểm thử cập nhật: 21 ca Python thông thường và một ca HTTP xác thực đạt; bộ kiểm thử Dashboard Node đạt. Bao gồm dự báo Ridge khớp artifact, thiếu lịch sử, khoảng thiếu, checksum sai, lưu/truy xuất kết quả, không tạo lệnh bơm; các ca chung kiểm tra Offline, reset, cảm biến lỗi và đối soát. Ca HTTP chạy ngoài sandbox với SQLite trong bộ nhớ. Đây là kiểm thử tự động, chưa phải nghiệm thu trực tiếp trên trình duyệt và ESP32 [19].')
p('Giới hạn vận hành: luồng hiện tại yêu cầu phiên đã kết thúc để đối soát. Live chỉ khả dụng gần mốc kết thúc với dữ liệu còn mới; không quảng cáo là dự báo tự động liên tục trong phiên đang thu. Replay là dữ liệu lịch sử, không phải trạng thái cây hiện tại. Không suy ra lượng nước tưới từ phần trăm dự báo.')


page('6.11. Kiểm tra Dashboard ngày 09 tháng 12 năm 2026')
p('Người thực nghiệm cung cấp ảnh giao diện lúc 10:56 sau khi chạy dự báo và lúc 10:58 sau thao tác tải lại trang. Cả hai ảnh hiển thị cùng kết quả từ mốc lịch sử 12:01 ngày 06/12/2026 của W11-R4. Đây là bằng chứng quan sát trên giao diện do người dùng cung cấp; không thay thế truy vấn cơ sở dữ liệu hoặc phép kiểm định độ chính xác dự báo.')
table(['Mô hình','Sau 30 phút','Sau 60 phút'],[['Persistence','10,15%','10,15%'],['Ridge thử nghiệm','10,04%','10,03%']],[3.1,1.8,1.8])
p('Kết quả vẫn hiển thị sau khi tải lại trang. Ô xác nhận nhật ký được đặt lại sau khi gửi yêu cầu, còn kết quả đã chạy được giữ để xem lại. Bảng bên phải đánh giá cố định trên W08-R1, không phải sai số của dự báo W11-R4; phần Ridge v4 có bảng riêng. Chưa đối chiếu số đo mục tiêu trong bước này nên không kết luận Ridge chính xác hơn từ hai con số dự báo.')
doc.add_picture(str(Path(__file__).resolve().parent/'evidence/dashboard-reload-20261209.png'),width=Inches(6.1))
caption('Hình 6.3. Ảnh người dùng sau tải lại Dashboard, ngày 09/12/2026.')
p('Sửa lỗi liên quan: giữ phiên đã chọn khi tải danh sách; báo riêng lỗi chưa chọn phiên và nhật ký chưa lưu; chặn tạo lại phiên trùng trong giao diện. Backend cho phép dùng lần tưới tay đã hoàn tất trong phiên làm mốc khi không biết lịch sử trước phiên, chỉ lấy dữ liệu sau mốc đó. Không tự điền lịch sử còn thiếu hoặc sửa telemetry. Kết quả chạy kiểm thử của lần sửa 09/12 cần kèm log riêng trước khi dùng làm số liệu nghiệm thu. Hồ sơ 08/12 ở mục 6.10 có biên bản lưu; không cộng số ca của các lượt khác nhau.')
p('Phạm vi nghiệm chứng giao diện gồm các ảnh chạy và tải lại đã lưu; những luồng chưa có bằng chứng không được coi là đã nghiệm thu. Persistence giữ vai trò dự báo chính, Ridge là thử nghiệm và can_trigger_pump=false. W12 chưa dùng nên không có kết quả kiểm thử độc lập để báo cáo.')

page('6.12. THẢO LUẬN THEO CÂU HỎI NGHIÊN CỨU')
h('6.12.1. Khả năng sử dụng dữ liệu thực')
p('Kết quả kiểm định cho thấy thời gian thu dài không đồng nghĩa với lượng dữ liệu học máy đủ điều kiện lớn. W10 có 24 giờ dữ liệu nhưng tập chính chỉ sử dụng đoạn sau tưới trước sự cố đầu nối. Phần ngoài tập chính vẫn có giá trị chẩn đoán và phân tích độ nhạy. Việc giữ bản gốc cùng lý do cách ly cho phép người đọc kiểm tra quyết định này thay vì chỉ nhận một tập đã làm sạch.')
p('Các phiên kiểm tra khô R5 và tưới sensor-check-wet-01 bổ sung bằng chứng phản ứng tín hiệu trong điều kiện được ghi nhật ký. Chúng chưa xác nhận độ chính xác vật lý, và không được đưa vào huấn luyện chỉ vì tín hiệu trông ổn định. Sai số đo, thời điểm tiếp xúc nước và tính không đồng nhất của đất cần được tách khỏi sai số của thuật toán dự báo.')
h('6.12.2. Mức độ cải thiện so với Persistence')
p('Kết quả HGB trên W10 và kết quả Ridge v4 trả lời các câu hỏi khác nhau vì khác tập dữ liệu, lịch sử đầu vào và protocol. Không ghép các chỉ số thuận lợi từ hai thực nghiệm thành kết luận một mô hình thắng toàn bộ. Ridge v4 có cải thiện trung bình nhưng suy giảm ở R4 tại 30 phút; kết quả này không thỏa yêu cầu ổn định theo chu kỳ đã đặt ra.')
p('Persistence là đối chứng mạnh khi độ ẩm thay đổi chậm. Một dự báo gần giá trị hiện tại có thể đạt MAE nhỏ mà chưa mô tả được giai đoạn sau tưới. Vì vậy, cần đọc kết quả từng pha cùng số cửa sổ. Lịch sử 60 phút còn loại các mốc đầu sau tưới, khiến kết quả v4 không đại diện cho toàn bộ đáp ứng ngay khi tưới xong.')
h('6.12.3. Khả năng tích hợp vào hệ thống web')
p('Bằng chứng tự động và ảnh Dashboard xác nhận đường dự báo, hiển thị hai chân trời và xem lại kết quả đã được tích hợp. Đây là mức hoàn thiện phần mềm có thể trình diễn. Hai giá trị dự báo gần nhau không đủ chứng minh mô hình học máy tốt hơn: cần quan sát mục tiêu tương lai và chấm trên tập độc lập. Quyền điều khiển bơm tiếp tục bị khóa ở cả Persistence và Ridge thử nghiệm.')
h('6.13. Các nguy cơ ảnh hưởng đến tính hợp lệ')
p('Về đo lường, thang ADC tương đối, đầu nối và thay đổi vị trí đầu dò hạn chế diễn giải độ ẩm vật lý. Về đánh giá, số chu kỳ ít và cửa sổ chồng lấn hạn chế tính độc lập. Về lựa chọn, việc đã xem R1–R4 khiến kết quả phải được công bố là phát triển hồi cứu. Về khái quát hóa, một chậu cây không đại diện cho nhiều loại đất, cây và điều kiện môi trường.')
p('Các biện pháp hiện có gồm lưu dữ liệu gốc, phân đoạn theo sự kiện, kiểm định chung cho mọi mô hình, chia theo chu kỳ và giữ W12 chưa sử dụng. Những biện pháp này giảm rủi ro suy diễn nhưng không xóa các hạn chế. Báo cáo chưa xác lập hiệu quả tiết kiệm nước, độ chính xác VWC hoặc an toàn tưới tự động do AI quyết định.')

page('6.14. Đối chứng dữ liệu công khai và nội bộ')
p('Thử nghiệm ngày 04/12/2026 gồm 48 lượt fit: ba thuật toán Ridge/RF/HGB, bốn nhánh huấn luyện, hai chân trời và hai lượt đánh giá (Lượt 1, Lượt 2). HydReSGeo được dùng cho nhánh công khai; Flanders không đưa vào fit vì nhịp khoảng một giờ và nhật ký nước theo ngày không đáp ứng giả định không tưới trong horizon. Lưới ba phút và lịch sử 60 phút khác protocol v4; không so sánh trực tiếp MAE giữa hai protocol [17].')
p('Chuẩn hóa median/IQR chỉ fit trên tập học, tách từng cảm biến công khai và miền nội bộ. Nhánh public vẫn dùng thống kê thang đo từ train nội bộ để chuyển dự báo về điểm phần trăm Smart Garden, nên không phải dự báo không cần hiệu chỉnh. Không đồng nhất VWC với thang ADC tương đối. Các nhánh trộn có tổng trọng số public:internal là 1:1 hoặc 1:3.')
public_rows=list(csv.DictReader(open(ROOT/'artifacts/public-pilot-20261204/metrics.csv')))
for hz in ['30','60']:
 (h if hz=='30' else page)('6.14.'+('1' if hz=='30' else '2')+'. Kết quả Ridge và Persistence ở '+hz+' phút')
 sub=[r for r in public_rows if r['horizon']==hz and r['phase']=='overall' and (r['model']=='persistence' or r['model'].endswith('_ridge'))]
 table(['Lượt','Nhánh','N','MAE','RMSE','Bias'],[[{'R1':'Lượt 1','R2':'Lượt 2'}[r['fold']],r['model'].replace('mixed_','trộn ').replace('_ridge','').replace('persistence','Persistence'),r['n']]+[f"{float(r[k]):.4f}".replace('.',',') for k in ['mae','rmse','bias']] for r in sub],[.7,1.65,.45,1.25,1.25,1.4])
p('Ridge chỉ học dữ liệu nội bộ có MAE thấp hơn Persistence ở cả hai lượt và hai chân trời. Đây là kết quả hồi cứu trên hai lượt, khác protocol v4, nên chưa đủ để kết luận mô hình ổn định.')
p('Nguồn: metrics.csv trong hồ sơ thử nghiệm công khai [17]. Bảng trình bày đủ bốn nhánh Ridge cùng baseline; hồ sơ kèm kết quả RF/HGB. Tất cả nhánh public/mixed của cả ba thuật toán đều có MAE tổng thể kém Persistence trong hai lượt và hai chân trời. Kết quả âm này không phủ nhận mọi phương pháp chuyển miền; nó chỉ không ủng hộ triển khai các cấu hình đã thử. Lượt 1/Lượt 2 đã được xem trước nên đây là phát triển hồi cứu.')
page('6.15. Sai số tuyệt đối và cỡ mẫu của ứng viên v4')
p('Bảng bổ sung MAE, RMSE, Bias và N để người đọc kiểm tra mức cải thiện tại mục 6.9. P là Persistence; R là Ridge long_control_a1000_uniform. Đơn vị ba sai số là điểm phần trăm Smart Garden. W11-R2/W11-R3 được chấm như cùng một chu kỳ. Cửa sổ của mỗi dòng P/R trong cùng fold và chân trời giống nhau [4a].')
v4rows=list(csv.DictReader(open(ROOT/'artifacts/delta-v4-20261206/metrics.csv')))
for hz in ['30','60']:
 h('6.15.'+('1' if hz=='30' else '2')+'. Chân trời '+hz+' phút')
 sub=[r for r in v4rows if r['horizon']==hz and r['phase']=='overall' and r['model'] in ['persistence','long_control_a1000_uniform']]
 table(['Chu kỳ','Mô hình','N','MAE','RMSE','Bias'],[[r['fold'],'P' if r['model']=='persistence' else 'R',r['n']]+[f"{float(r[k]):.4f}".replace('.',',') for k in ['mae','rmse','bias']] for r in sub],[.9,.7,.7,1.4,1.4,1.6])
p('Nguồn: artifacts/delta-v4-20261206/metrics.csv, phase=overall. Tiêu chí theo pha và toàn bộ cấu hình được lưu cùng protocol.json và decision.json. Không dùng bảng này làm bằng chứng kiểm thử độc lập hoặc chọn bỏ các chu kỳ bất lợi.')


page('6.16. Điều tra sai số tập trung ở W05')
p('Rà soát ngày 21/12/2026 sử dụng dữ liệu gốc và dự báo đã lưu, không fit hay chọn tham số trên W05. Các cửa sổ được phân nhóm theo soil hiện tại. W04/W05 từ mốc nghiên cứu này chỉ còn vai trò development/diagnostic; nhãn holdout lịch sử được giữ để truy xuất, không gọi lại là tập chưa nhìn thấy [20].')
wb=list(csv.DictReader((ROOT/'artifacts/decay-study-20261221/w05-bin-metrics.csv').open()))
sub=[r for r in wb if r['model']=='persistence' and r['soil_bin']=='[0,5)']
table(['Horizon','N','Tỷ lệ cửa sổ','MAE','Tỷ trọng sai số'],[[r['horizon'],r['n'],f"{float(r['window_pct']):.2f}%".replace('.',','),f"{float(r['mae']):.4f}".replace('.',','),f"{float(r['error_share_pct']):.2f}%".replace('.',',')] for r in sub],[.9,.6,1.5,1.4,2.3])
p('Ngưỡng chẩn đoán soil<5 và tăng ít nhất 3 điểm cho 30 cửa sổ 30 phút và 60 cửa sổ 60 phút. Các cửa sổ chồng lấn, không phải 90 sự kiện độc lập. Hợp khoảng 60 phút trải từ 14:33 đến 16:32 ngày 15/11. Mức tăng lớn nhất trong cửa sổ là 6,2337 điểm; cực tiểu tới cực đại sau đó của toàn phiên tăng 7,9634 điểm trong khoảng 15:28:42–18:39:13.')
doc.add_picture(str(ROOT/'docs/decay-study-20261221/w05-context.png'),width=Inches(6.45))
caption('Hình 6.4. Đối chiếu soil, nhiệt độ và độ ẩm không khí W05; vùng tô là hợp các cửa sổ cần điều tra.')
p('927 mẫu cùng một boot, mode=OFF và pump_on=false; người dùng xác nhận không tưới thêm. Pearson giữa thay đổi soil và nhiệt độ với lag 1/5/30/60 phút khoảng 0,027–0,074: chưa chứng minh trôi nhiệt, cũng không bác bỏ mọi ảnh hưởng nhiệt. Không có phép đo nước rò hoặc độ ẩm chuẩn; giữ nguyên nhân chưa xác minh, không tự bù nhiệt hay loại dữ liệu vì sai số cao.')

page('6.17. Độ phủ dữ liệu và biến thiên cảm biến')
p('Kho cửa sổ đã kiểm định gồm sáu chu kỳ C1, C3, C4, R1, R2–R3 và R4. Tái sử dụng chính sách v4 với lịch sử 60 phút liên tục, không đi qua tưới, khoảng thiếu hoặc cách ly. Vẫn yêu cầu đầy đủ ánh sáng để so sánh cùng hàng với v4 dù mô hình mới không dùng ánh sáng. R5 và wet-check chỉ phục vụ kiểm tra cảm biến, không đưa thêm vào fit [20].')
cr=list(csv.DictReader((ROOT/'artifacts/decay-study-20261221/coverage-table.csv').open()))
table(['Soil hiện tại','Cửa sổ 30 phút','Cửa sổ 60 phút'],[[r['soil_bin'],r['30'],r['60']] for r in cr],[2.7,2,2])
p('Tổng 5.506/5.131 cửa sổ là kho phát triển, không phải số mẫu kiểm thử độc lập. Vùng 20–60 đã được bổ sung qua các phiên sau W05; vùng 60–100 chưa có cửa sổ hợp lệ theo chính sách này. Nhóm 0–2 giờ sau tưới vẫn không bao phủ giờ đầu do lịch sử 60 phút. Không tưới vượt nhu cầu cây để lấp khoảng trống.')
h('6.17.1. Quy đổi ADC và giới hạn độ bất định')
p('Khoảng hiệu chuẩn 2.511−979=1.532: một điểm soil tương ứng 15,32 mã ADC trong vùng tuyến tính. Chênh lệch MAE 1,4411→1,4223 của HGB Δ có sáng so với Persistence trên W05/60 phút (mục 6.1.1) chỉ tương đương 0,288 mã ADC [21]. Tuy nhiên, MAE là trung bình nhiều mẫu nên nhỏ hơn một mã ADC không tự chứng minh vô nghĩa. Cần phân biệt độ phân giải, độ lặp lại và độ chính xác vật lý.')
vr=list(csv.DictReader((ROOT/'artifacts/decay-study-20261221/variability-summary.csv').open()))
table(['Đoạn kiểm tra','Block 10 phút','SD residual ADC¹','P95 |residual| ADC¹'],[[r['session'],r['blocks'],f"{float(r['median_residual_SD_ADC']):.3f}".replace('.',','),f"{float(r['median_p95_abs_residual_ADC']):.3f}".replace('.',',')] for r in vr],[2.5,1.1,1.5,1.6])
p('¹ Trung vị giữa các block. Mỗi block có ít nhất 15 mẫu, không khoảng cách >45 giây; bỏ xu hướng tuyến tính riêng trong block. SD tương đương khoảng 0,195 điểm ở R5 và 0,144 điểm ở đoạn trước tưới wet-check. Đây là biến thiên quan sát ở vùng khô, không phải độ chính xác chuẩn hoặc nhiễu cảm biến thuần túy. Chưa đặt dung sai không kém hơn từ các giá trị này.')

page('6.18. Thiết kế thực nghiệm mô hình ít tham số')
p('Protocol được ghi và băm trước khi chạy thực nghiệm offline; không đọc PostgreSQL live hoặc W11-R6. Thử nghiệm có giới hạn, không tối ưu tiếp dựa vào kết quả các outer-fold [20].')
h('6.18.1. Hàm mũ và pha trộn với Persistence')
eq('ŷ(t+h) = b + (soil(t) − b) × exp(−h/τ)')
p('Fit 0≤b≤100 và 5≤τ≤10080 phút riêng cho mỗi horizon bằng bình phương tối thiểu, cho các chu kỳ tổng trọng số bằng nhau. Đây là mô hình thực nghiệm hồi quy về nền; nếu soil<b thì dự báo tăng. Không gọi nó là mô hình vật lý đã được kiểm chứng, và không giả định pha ngay sau tưới luôn giảm đơn điệu.')
eq('ŷ_blend = soil(t) + λ × (ŷ_candidate − soil(t))')
p('Đối chứng Ridge giữ cấu hình v4 long_control_a1000_uniform. λ chọn trong {0; 0,25; 0,5; 0,75; 1} bằng MAE trên chu kỳ cuối của phần training; ứng viên tại bước chọn λ chỉ fit trên những chu kỳ trước đó. Khi hòa chọn λ nhỏ hơn. Sau đó refit trên toàn bộ training của outer-fold. Không chọn λ bằng outer test.')
h('6.18.2. Chia tập và cách diễn giải')
table(['Phép đánh giá','Tập đánh giá','Vai trò'],[['Forward 1','R1','Train C1, C3, C4'],['Forward 2','R2–R3','Thêm R1 vào train'],['Forward 3','R4','Thêm R2–R3 vào train'],['LOCO sáu chu kỳ','Lần lượt giữ một chu kỳ','Phân tích độ nhạy hồi cứu; có thể train trên chu kỳ muộn hơn']],[1.4,1.5,3.8])
p('Forward kiểm tra nhãn train kết thúc trước đầu lịch sử test và chu kỳ không giao nhau. LOCO không được trình bày như kiểm thử tiến theo thời gian. Toàn bộ các phiên này đã được sử dụng trong phát triển trước đây nên cả hai phép đánh giá đều chưa phải kiểm thử cuối W12.')
p('Báo cáo MAE, RMSE, Bias, N, skill theo soil và pha sau tưới. Skill=100×(1−MAE_model/MAE_Persistence). Trung bình ± SD tính giữa chu kỳ, không coi hàng chồng lấn là lặp độc lập; SD không phải khoảng tin cậy. Chỉ số trung bình skill khác tỷ lệ giữa hai MAE trung bình.')

page('6.19. Kết quả mô hình ít tham số và pha trộn')
sr=list(csv.DictReader((ROOT/'artifacts/decay-study-20261221/cycle-summary.csv').open()))
labels={'persistence':'Persistence','decay':'Hàm mũ','decay_blend':'Hàm mũ + P','ridge':'Ridge v4','ridge_blend':'Ridge + P'}
for mode,title in [('forward','6.19.1. Ba lượt tiến theo thời gian'),('loco_retrospective','6.19.2. LOCO hồi cứu sáu chu kỳ')]:
 h(title)
 table(['Horizon','Mô hình','MAE TB ± SD','Skill TB ± SD (%)'],[[r['horizon'],labels[r['model']],f"{float(r['mae_cycle_mean']):.3f} ± {float(r['mae_cycle_sd']):.3f}".replace('.',','),f"{float(r['skill_cycle_mean']):.2f} ± {float(r['skill_cycle_sd']):.2f}".replace('.',',')] for r in sr if r['mode']==mode],[.8,1.6,2.1,2.2])
p('Nguồn: cycle-summary.csv và metrics.csv [20]. Hàm mũ đơn thuần kém Persistence ở cả ba lượt forward. Ridge pha trộn cải thiện skill trung bình forward 5,23%/11,28%, nhưng R4/30 phút vẫn −5,14%; kết quả LOCO thay đổi theo chu kỳ. Không đủ bằng chứng thắng ổn định, không chọn riêng phép đánh giá có lợi.')

page('6.20. Đánh giá theo pha và quyết định trước W11-R6')
mr=list(csv.DictReader((ROOT/'artifacts/decay-study-20261221/metrics.csv').open()))
h('6.20.1. Ridge pha trộn theo giai đoạn sau tưới')
sub=[r for r in mr if r['mode']=='forward' and r['group']=='phase' and r['model']=='ridge_blend']
rows=[]
for cy in ['R1','R2_R3','R4']:
 for ph in ['0-2h','2-6h','over6h']:
  a=next(r for r in sub if r['cycle']==cy and r['stratum']==ph and r['horizon']=='30');b=next(r for r in sub if r['cycle']==cy and r['stratum']==ph and r['horizon']=='60')
  rows.append([cy,ph,a['n']+'/'+b['n'],f"{float(a['skill_pct']):.2f}%".replace('.',','),f"{float(b['skill_pct']):.2f}%".replace('.',',')])
table(['Chu kỳ','Pha','N 30/60','Skill 30 phút','Skill 60 phút'],rows,[1,1,1.4,1.65,1.65])
p('Nhiều pha đầu sau tưới vẫn kém Persistence. Không đạt mục tiêu cải thiện rõ ở pha này; MAE tổng thể không thay thế đánh giá theo pha. Toàn bộ MAE/RMSE/Bias và cửa sổ dự báo được lưu trong metrics.csv cùng predictions-*.csv để đối chiếu [20].')
h('6.20.2. Quyết định và phần việc còn lại')
p('Giữ Persistence triển khai, can_trigger_pump=false và SG_AI_COMMANDS_ENABLED=false. Bốn artifact đối chứng nghiên cứu được khóa cùng checksum và metadata, chưa được duyệt triển khai. Fit trên dữ liệu cũ với λ chọn bằng inner-validation cuối cho Ridge 30/60 phút là 0/1; hàm mũ cả hai horizon là 0. Vì vậy đối chứng mới 30 phút quay về Persistence, không che giấu kết quả này.')
p('W11-R6 được người thu thông báo đang thu; mốc đóng chưa đối chiếu. Telemetry của phiên chưa được đọc hoặc dùng để fit/chọn cấu hình trong thực nghiệm này. Sau khi đóng phiên, kiểm định nhật ký, ADC, khoảng mất kết nối và cửa sổ trước khi dùng làm validation bổ sung. Mốc tưới đẫm khoảng 09–10h ngày 20/12 là ước lượng do người dùng cung cấp, chưa đo lượng và chưa xác minh liên kết trong DB với R6; không tự biến thành giờ chính xác. W12 vẫn giữ riêng, không mặc định đổi R6 thành kiểm thử cuối.')
p('Chín kiểm thử offline đạt: đối chiếu MAE/RMSE/Bias, tính λ từ inner-validation, tính toàn vẹn nguồn, tách chu kỳ và purge thời gian, không đọc R6/W12, cùng ràng buộc không cấp quyền bơm. Không phải kiểm thử phần cứng hoặc Backend. Các khoảng chưa rõ nguyên nhân, thiếu dữ liệu pha ẩm cao và thiếu độ bất định cảm biến vẫn là hạn chế mở.')

page('6.21. Chẩn đoán R4 và đối chứng lịch sử 15/60 phút')
p('Nghiên cứu bổ sung ngày 21/12 thực hiện 48 lượt fit cố định: hai horizon × hai lịch sử × hai nhóm đặc trưng × hai thuật toán × ba fold tiến theo chu kỳ. Protocol được ghi trước chạy; không đọc R6/W12 hoặc DB live, không đổi mô hình triển khai [22].')
h('6.21.1. Phân rã sai số R4')
p('Ridge v4 control không dùng ánh sáng. Ở R4/30 phút, skill theo pha 0–2h, 2–6h và sau 6h lần lượt là +29,92%, +12,97% và −19,91%. Pha sau 6h đóng góp thêm 190,48 tổng sai số tuyệt đối so với Persistence, trong khi hai pha đầu giảm 34,95. Suy giảm tổng thể chủ yếu nằm ở pha muộn; chưa xác minh nguyên nhân vật lý.')
p('Có 1.063 cửa sổ chứa ít nhất một mẫu ánh sáng bão hòa trong lịch sử 60 phút, skill −11,89%; 328 cửa sổ còn lại có skill −22,08%. Tỷ lệ cửa sổ này khác tỷ lệ 55,08% mẫu bão hòa của cả phiên. Không thể quy nguyên nhân cho ánh sáng: mô hình thua ở cả hai nhóm và không dùng ánh sáng làm đầu vào. Bảng sai số theo giờ, soil và các bước nhảy được lưu riêng; không loại mẫu vì mô hình sai [22].')
h('6.21.2. Thiết kế đối chứng có giới hạn')
p('Ridge alpha=1000; HGB 100 vòng, tối đa 3 lá, learning rate=0,05, tối thiểu 20 mẫu/lá, L2=10, seed42, tắt early stopping. Không tìm thêm tham số theo kết quả. Fold giữ nguyên C1/C3/C4 → R1; thêm R1 → R2–R3; thêm R2–R3 → R4. Tập nguồn và điều kiện chất lượng kế thừa v4, không sửa telemetry hoặc nhật ký gốc.')
p('VPD được tính từ nhiệt độ và độ ẩm không khí cùng thời điểm, đơn vị kPa; bổ sung giá trị hiện tại, trung bình 16 mốc và xu hướng 15 phút quá khứ. VPD phản ánh thiếu hụt áp suất hơi nước của không khí; không phải phép đo trực tiếp bốc thoát hơi của chậu hay VPD tại lá [23]. Không thêm lượng tưới chưa đo và không gọi tổng ADC là năng lượng ánh sáng.')
eq('VPD = 0,6108 × exp(17,27T/(T+237,3)) × (1−RH/100)')
p('Báo riêng test chung cho cả hai lịch sử và phần chỉ 15 phút dùng được. Lịch sử 15 phút có thêm mẫu train nên đây là so sánh hai pipeline khả dụng, không phải ablation chỉ đổi độ dài đặc trưng trên cùng train. W11-R1/W11-R4 thêm 45 cửa sổ/horizon; R2–R3 thêm 180, gồm 45 pha đầu và 135 pha muộn sau ranh giới/gián đoạn. Không gọi cả 180 là dữ liệu ngay sau tưới.')
page('6.22. Kết quả HGB, VPD và giới hạn áp dụng')
h('6.22.1. Skill trên cùng cửa sổ đánh giá')
hv=pd.read_csv(ROOT/'artifacts/history-vpd-20261221/metrics.csv')
common=hv[(hv.phase=='all')&(hv.cohort=='common')&(hv.model!='persistence')]
rr=[]
for (history,variant,kind),g in common.groupby(['history','variant','model']):
 vals=[]
 for fold in ['R1','R2_R3','R4']:
  z=g[g.fold==fold].set_index('horizon')
  vals.append('/'.join(f'{z.loc[h,"skill_pct"]:.2f}'.replace('.',',') for h in [30,60]))
 rr.append([str(history),variant,kind.upper()]+vals)
table(['Lịch sử','Nhóm','Mô hình','R1','R2–R3','R4'],rr,[.6,.7,.7,1.5,1.5,1.7])
p('Mỗi ô W11-R1, W11-R2–W11-R3, W11-R4 là skill (%) 30/60 phút, dương là giảm MAE. Control 60 phút tái lập kết quả Ridge v4. Không cấu hình nào cải thiện ở cả ba fold cho đồng thời hai horizon trên tập chung; VPD không cải thiện nhất quán. N, MAE, RMSE, Bias và mọi pha/cấu hình nằm trong metrics.csv [22].')
h('6.22.2. Tín hiệu tại phần đầu sau tưới được bổ sung')
early=hv[(hv.cohort=='extra15')&(hv.phase=='0-1h')&(hv.variant=='control')&(hv.model=='hgb')]
table(['Chu kỳ','N 30/60','Skill 30 phút (%)','Skill 60 phút (%)'],[[fold,'45/45']+[f'{early[(early.fold==fold)&(early.horizon==h)].iloc[0].skill_pct:.2f}'.replace('.',',') for h in [30,60]] for fold in ['R1','R2_R3','R4']],[1.3,1.1,2.15,2.15])
p('HGB control 15 phút cải thiện tại 60 phút trên cả ba phần đầu sau tưới; R1/30 phút gần như hòa và hơi kém (−0,013%). Mỗi phần chỉ gồm 45 cửa sổ chồng lấn, không phải 45 lần tưới. Đây là tín hiệu phát triển cần xác nhận, không đủ để triển khai hoặc chọn bộ chuyển mô hình theo pha rồi báo cùng dữ liệu là kiểm thử độc lập.')
h('6.22.3. Quyết định và xác nhận W11-R6')
p('Giữ Persistence triển khai và khóa quyền bơm cho AI. Bảy kiểm thử đạt về VPD, tính nhân quả, cửa sổ qua tưới/khoảng thiếu, đối chiếu v4, công thức sai số và bảo toàn nguồn/tách chu kỳ. Chưa chọn ứng viên mới để thay production; W12 vẫn giữ riêng.')
p('Người thu xác nhận không tưới trong W11-R6. Phiên có thể kiểm tra pha không tưới nhưng không bổ sung đáp ứng sau lần tưới mới, không mặc định là chu kỳ độc lập. Mốc tưới trước phiên khoảng 09–10h ngày 20/12 vẫn cần đối chiếu metadata; không sửa nhật ký gốc theo suy đoán. Không yêu cầu tưới chỉ để tạo dữ liệu. Sau khi phiên đóng mới kiểm định và xác định phạm vi đánh giá hợp lệ [22].')

page('CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN')
h('7.1. Kết quả đạt được')
p('Đồ án đã hình thành hệ thống giám sát IoT với dữ liệu thực, nhật ký thực nghiệm, pipeline kiểm định và đường dự báo trên Dashboard. Việc giữ telemetry gốc, tách dữ liệu dẫn xuất và lưu lý do cách ly giúp truy xuất các kết luận. Các phiên thu dài cung cấp bằng chứng về cả hành vi đất và vấn đề đo lường, thay vì chỉ tạo một bộ dữ liệu đã làm sạch nhưng thiếu nguồn gốc.')
p('Bài toán ΔSoil đã có ứng viên học máy, đối chứng Persistence và đánh giá tiến theo chu kỳ. V4 cải thiện trung bình ở hai horizon nhưng còn suy giảm 30 phút trên R4; chưa đạt tiêu chí từng chu kỳ và từng pha. Dashboard cung cấp Ridge thử nghiệm bên cạnh Persistence, có nguồn dữ liệu, lịch sử và giới hạn áp dụng; mô hình học máy không có quyền điều khiển bơm.')
p('Thực nghiệm 21/12 cho thấy hàm mũ chưa cải thiện và Ridge pha trộn chưa ổn định theo chu kỳ. W11-R6 được giữ riêng, chưa đối chiếu mốc đóng và chưa dùng trong kết quả báo cáo.')
p('Đối chứng bổ sung 48 lượt fit HGB/Ridge và VPD chưa tạo ưu thế ổn định trên tập chung. HGB lịch sử 15 phút có tín hiệu cải thiện 60 phút ở phần đầu sau tưới của ba chu kỳ cũ; cần kiểm chứng mới, chưa được dùng làm căn cứ thay Persistence.')
h('7.2. Hạn chế')
p('Dữ liệu tập trung vào một chậu cây và ít chu kỳ tưới độc lập. Một số phiên thiếu lịch sử trước thu; đầu nối và vị trí đầu dò từng gây gián đoạn độ tin cậy. Cảm biến đất chưa được đối chiếu bằng phép đo độ ẩm thể tích, ánh sáng chưa quy đổi lux và có bão hòa. Các cửa sổ chồng lấn không phải những thí nghiệm độc lập hoàn toàn. Kết quả kiểm thử phần mềm chưa thay thế kiểm tra dòng nước, relay hoặc hành vi phần cứng khi mất nguồn.')
p('Người thực nghiệm xác nhận đã làm phần thử nghiệm thực tế; hồ sơ giao diện cần giữ ảnh/log theo từng luồng đối soát, thông báo lỗi và bảng so sánh mô hình để truy xuất kết quả. Chế độ dự báo hiện tại có các điều kiện về phiên đã kết thúc và dữ liệu gần mốc dự báo, nên chưa đáp ứng mọi kịch bản dự báo trong khi đang thu. Báo cáo đã bổ sung các phiên lặp W11 và v4; chưa có W12 độc lập, đánh giá nhiều cây hoặc bằng chứng tiết kiệm nước.')
h('7.3. Hướng phát triển ưu tiên')
p('Ưu tiên xác minh độ tin cậy vật lý của đầu dò và hoàn thiện trình diễn Ridge thử nghiệm cạnh Persistence. Chỉ thu W12 kiểm thử độc lập sau khi ứng viên đạt tiêu chí phát triển và đã khóa mô hình; không tiếp tục thu vô hạn để tìm một phiên thắng. Song song, hoàn thiện giao diện nguồn dữ liệu, bảng MAE/RMSE và các trạng thái không khả dụng. Về dài hạn, mở rộng chu kỳ và chậu cây, tăng độ tin cậy đo lường, bổ sung đo lưu lượng nếu cần nghiên cứu lượng tưới.')
h('7.4. Kết luận cuối cùng của đồ án')
p('Tại mốc 21/12/2026, hệ thống đã tích hợp giám sát, nhật ký và dự báo học máy thử nghiệm. Kết quả phát triển chưa đủ thay Persistence; Ridge chỉ là đối chứng và AI không có quyền bơm. W12 và thử mất Wi-Fi có chủ đích chưa thực hiện. Các thử nghiệm thực tế khác đã được người thực nghiệm xác nhận; hồ sơ chi tiết từng ca còn cần bổ sung. Kết quả mới phải được lưu cùng protocol và bằng chứng, kể cả khi không cải thiện.')
page('TÀI LIỆU THAM KHẢO')
refs=[
'[1] Nhóm dự án Smart Garden, “Kiểm định và đánh giá AI trên dữ liệu thực đến W08-R1,” báo cáo kỹ thuật nội bộ, kho Smart-Green, docs/final-ai-20261124/README.md, Nov. 24, 2026.',
'[2] Nhóm dự án Smart Garden, “Báo cáo thực nghiệm W09,” báo cáo kỹ thuật nội bộ, kho Smart-Green, datasets/w09/README.md; quality.json; development-metrics-conservative.csv, 2026.',
'[3] Nhóm dự án Smart Garden, “Bản thảo báo cáo kỹ thuật TV1” và “Kiến trúc hệ thống”, docs/TV1_REPORT_DRAFT.md; docs/SYSTEM_ARCHITECTURE.md; README.md (cấu hình nguồn và bơm), 2026. Chỉ sử dụng phần thiết kế phù hợp; trạng thái thực nghiệm lấy từ hồ sơ mới hơn.',
'[4a] Nhóm dự án Smart Garden, “Tổng hợp R1–R4 và ΔSoil v4,” hồ sơ nghiên cứu nội bộ, kho Smart-Green, docs/w11-r1-r4-summary-20261206; artifacts/delta-v4-20261206; backend/tests/test_experimental_forecast.py, cập nhật 08/12/2026.',
'[4] Nhóm dự án Smart Garden, “W10 — Kiểm định, tái huấn luyện ΔSoil và kế hoạch W11,” báo cáo kỹ thuật nội bộ, kho Smart-Green, datasets/w10/README.md; quality.json; journal-reviewed.json; development-metrics.csv; training-window-counts.csv; W10-contribution-paired.csv, 29/11/2026.',
'[5] Nhóm dự án Smart Garden, mã nguồn firmware/include/hardware.h; runtime_profile.h; cấu hình site_config.h (không công bố thông tin mật); backend/real_forecast.py; backend/reviewed_history.py, bản làm việc được đọc ngày 30/11/2026.',
'[6] FastAPI, “FastAPI documentation.” Accessed: Nov. 30, 2026. [Online]. Available: https://fastapi.tiangolo.com/',
'[7] PostgreSQL Global Development Group, “PostgreSQL documentation.” Accessed: Nov. 30, 2026. [Online]. Available: https://www.postgresql.org/docs/current/',
'[8] scikit-learn developers, “Ensembles: Gradient boosting, random forests, bagging, voting, stacking.” Accessed: Nov. 30, 2026. [Online]. Available: https://scikit-learn.org/stable/modules/ensemble.html',
'[9] Nhóm dự án Smart Garden, “AUTO Logic Audit”, docs/AUTO_LOGIC_AUDIT_2026-11-20.md và bằng chứng kiểm thử liên quan, 20/11/2026.',
'[10] Nhóm dự án Smart Garden, bằng chứng kiểm thử W10: datasets/w10/tests-completed.txt; http-test-host.txt; verification.txt; manifest.json; code-manifest.json, 29/11/2026.'
]
refs.extend([
'[11] A. E. Hoerl and R. W. Kennard, “Ridge regression: Biased estimation for nonorthogonal problems,” Technometrics, vol. 12, no. 1, pp. 55–67, 1970, doi: 10.1080/00401706.1970.10488634.',
'[12] L. Breiman, “Random forests,” Mach. Learn., vol. 45, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.',
'[13] J. H. Friedman, “Greedy function approximation: A gradient boosting machine,” Ann. Statist., vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.',
'[14] R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. Melbourne, Australia: OTexts, 2021. Accessed: Dec. 20, 2026. [Online]. Available: https://otexts.com/fpp3/'
])
refs.extend([
'[15] A. Goap, D. Sharma, A. K. Shukla, and C. R. Krishna, “An IoT based smart irrigation management system using Machine learning and open source technologies,” Comput. Electron. Agric., vol. 155, pp. 41–49, 2018, doi: 10.1016/j.compag.2018.09.040.',
'[16] J. Brinkhoff, J. Hornbuckle, and C. Ballester Lurbe, “Soil moisture forecasting for irrigation recommendation,” IFAC-PapersOnLine, vol. 52, no. 30, pp. 385–390, 2019, doi: 10.1016/j.ifacol.2019.12.586.',
'[17] Nhóm dự án Smart Garden, “Kết quả thử nghiệm sơ bộ dữ liệu công khai,” báo cáo kỹ thuật nội bộ, kho Smart-Green, artifacts/public-pilot-20261204/README.md và metrics.csv, Dec. 4, 2026.',
'[19] Nhóm dự án Smart Garden, “Tích hợp AI thử nghiệm,” biên bản kỹ thuật nội bộ, kho Smart-Green, docs/bao-cao-do-an-20261130/AI_INTEGRATION_20261208.txt, Dec. 8, 2026.',
'[18] Nhóm dự án Smart Garden, “Kiểm định W11, R5 và sensor-check-wet-01,” hồ sơ thực nghiệm nội bộ, kho Smart-Green, datasets/w11/README.md; datasets/w11-r5/quality.json; datasets/sensor-check-wet-01/review/README.md, 2026.'
])
refs.append('[20] Nhóm dự án Smart Garden, “Kiểm định W05 và thực nghiệm mô hình ít tham số,” hồ sơ nghiên cứu nội bộ, docs/decay-study-20261221/README.md; artifacts/decay-study-20261221/protocol.json, metrics.csv, cycle-summary.csv, frozen-research/frozen.json, Dec. 21, 2026.')
refs.append('[21] Nhóm dự án Smart Garden, “Thí nghiệm dự đoán delta độ ẩm đất,” báo cáo kỹ thuật nội bộ, docs/DELTA_AI_EVALUATION_2026-11-17.md; artifacts/delta-experiment-20261116/evaluation/report.json và các CSV dự báo, Nov. 17, 2026.')
refs.append('[22] Nhóm dự án Smart Garden, “Đối chứng lịch sử 15/60 phút, HGB và VPD,” hồ sơ nghiên cứu nội bộ, docs/history-vpd-20261221/README.md; artifacts/history-vpd-20261221/protocol.json, metrics.csv, r4-diagnostics.csv và completion.json, Dec. 21, 2026.')
refs.append('[23] R. G. Allen, L. S. Pereira, D. Raes, and M. Smith, Crop Evapotranspiration: Guidelines for Computing Crop Water Requirements, FAO Irrigation and Drainage Paper 56. Rome, Italy: FAO, 1998, ch. 3. Accessed: Dec. 21, 2026. [Online]. Available: https://www.fao.org/4/x0490e/x0490e07.htm')
for r in refs:p(r)
p('Các đường dẫn nội bộ được tính từ thư mục gốc kho Smart-Green. Trước khi nộp, cần chốt commit và tạo bộ phụ lục bằng chứng đi kèm để người đọc có thể đối chiếu đúng phiên bản. Commit bản nộp: chưa chốt; báo cáo này là bản làm việc đã rà soát.')
page('PHỤ LỤC A. HƯỚNG DẪN VẬN HÀNH VÀ TRÌNH DIỄN')
h('A.1. Chuẩn bị')
p('Kiểm tra nguồn và kết nối cảm biến; giữ đầu dò cố định. Xác nhận PostgreSQL và Backend đang hoạt động trước khi khởi chạy thêm tiến trình. Nếu cổng 8000 đã được sử dụng, xác định tiến trình hiện tại thay vì liên tục chạy bản mới. Không khởi động lại hệ thống đang thu để phục vụ trình diễn.')
p('Lệnh Backend đang được dùng trong dự án, chạy từ thư mục Smart-Green:')
p('.venv-ai/bin/python artifacts/backend-local/run_backend.py')
p('Địa chỉ Dashboard trên máy chủ: http://127.0.0.1:8000/. Cấu hình kết nối thiết bị sử dụng địa chỉ mạng phù hợp của máy chủ; 0.0.0.0 là địa chỉ bind dịch vụ, không phải địa chỉ đích nên cấu hình cho ESP32. Không đưa mật khẩu quản trị vào slide hoặc video.')
h('A.2. Kịch bản trình diễn đề xuất')
table(['Thứ tự','Nội dung và bằng chứng'],[['1','Giới thiệu sơ đồ hệ thống, vai trò cảm biến và tách AI khỏi AUTO.'],['2','Mở Dashboard, giải thích số đo, timestamp và Online/Offline.'],['3','Mở một phiên đã đóng, trình bày tưới tay và nhật ký sự cố.'],['4','Chạy replay trên phiên đủ điều kiện; đọc mốc lịch sử, nguồn real và mô hình.'],['5','Giải thích vì sao Persistence cho hai chân trời bằng nhau.'],['6','Trình bày bảng W10 và giới hạn: kết quả phát triển, chưa phải W12.'],['7','Bật Ridge thử nghiệm, phân biệt dự báo với chỉ số đánh giá; W12 chưa sử dụng.'],['8','Trình bày nghiên cứu 21/12: W05 chưa rõ nguyên nhân; hàm mũ chưa cải thiện; Ridge pha trộn chưa ổn định theo chu kỳ.']],[.65,6.05])
h('A.3. Khi dự báo không khả dụng')
p('Đọc lý do trên Dashboard; kiểm tra phiên đã đóng, mốc tưới trước phiên, trạng thái lưu nhật ký và dữ liệu cảm biến. Không sửa dữ liệu gốc, đổi mốc tưới tùy ý hoặc tắt điều kiện bảo vệ để có một kết quả trình diễn. Với replay, giải thích đây là dữ liệu lịch sử; với live, kiểm tra thêm độ mới và thiết bị. Không cần cho AI điều khiển bơm để chứng minh đường dự báo đã tích hợp.')
page('PHỤ LỤC B. HỒ SƠ VÀ TRUY XUẤT BẰNG CHỨNG')
h('B.1. Phạm vi hồ sơ thực nghiệm')
p('Hồ sơ gồm dữ liệu gốc, nhật ký đối soát, chính sách chất lượng, dự báo đã lưu và kiểm tra toàn vẹn. Thử nghiệm mô hình là phát triển hồi cứu; W12 chưa thực hiện. Nghiệm thu phần cứng được phân biệt theo từng ca tại mục 3.4.4; sơ đồ thiết kế không thay thế phép đo nguồn hoặc kiểm tra trên mạch thực.')
h('B.2. Chỉ mục bằng chứng')
p('Dữ liệu W10 gốc: datasets/w10/telemetry-raw.jsonl và journal.json. Nhật ký bổ sung bằng chứng: journal-reviewed.json và user-confirmation.json. Chính sách phân đoạn: segment-policy.json và segment-window-counts.csv. Kết quả mô hình: development-metrics.csv, development-metrics-by-session.csv và W10-contribution-paired.csv. Kiểm tra toàn vẹn: manifest.json, code-manifest.json và verification.txt.')
p('Snapshot kiểm định: artifacts/w10-audit-20261129/database-snapshot.json. Bản sao lưu: artifacts/w10-audit-20261129/w10-reviewed-backup.zip. Mô hình ứng viên: artifacts/w10-ai-20261129/. Các đường dẫn chỉ phục vụ truy xuất bằng chứng; cần kiểm tra nội dung nhạy cảm trước khi đóng gói nộp hoặc công khai.')
h('B.3. Quy ước truy xuất một phiên thu')
p('Mỗi phiên được truy xuất bằng tên phiên, thời điểm bắt đầu/kết thúc và mã hiệu chuẩn. Nhật ký giữ lần tưới trước, sự kiện tưới trong phiên, can thiệp đầu dò/đầu nối, sự cố nguồn/mạng và khoảng chưa rõ lịch sử. Tập dẫn xuất đi kèm số mẫu, số cửa sổ từng chân trời, chính sách chất lượng và phiên bản mô hình/mã nguồn. Khoảng chưa có bằng chứng được giữ trạng thái chưa xác minh, không điền bằng suy đoán.')
OUT.parent.mkdir(parents=True,exist_ok=True);doc.save(OUT);print(OUT)
# Explicit typography avoids theme-dependent fonts and decorative title borders.
for style in doc.styles:
 if style.type in (1,2):
  rp=style.element.find(qn('w:rPr'))
  if rp is not None:
   rf=rp.find(qn('w:rFonts'))
   if rf is not None:
    for key in list(rf.attrib):
     if 'theme' in key.lower(): del rf.attrib[key]
    for key in ['ascii','hAnsi','eastAsia','cs']: rf.set(qn('w:'+key),'Times New Roman')
  pp=style.element.find(qn('w:pPr'))
  if pp is not None:
   for el in list(pp):
    if el.tag==qn('w:pBdr'): pp.remove(el)
doc.styles['Caption'].font.color.rgb=RGBColor(0,0,0)
doc.styles['Title'].font.bold=True
pages=[4,5,6,8,10,12,18,19,20,21];idx=0;in_toc=False
for para in doc.paragraphs:
 if para.text=='MỤC LỤC VÀ DANH MỤC VIẾT TẮT': in_toc=True;continue
 if in_toc and idx<10 and (para.text.startswith('Chương ') or para.text.startswith('Tài liệu tham khảo') or para.text.startswith('Phụ lục ')):
  para.paragraph_format.tab_stops.add_tab_stop(Inches(6.5),2,1)
  idx+=1
 if para.text.startswith('Mục lục trên thể hiện'):
  para.text='Mục lục là danh mục chương; cập nhật mục lục tự động theo Heading trong Word trước khi nộp.'
doc.save(OUT)

from restructure_report import restructure
restructure(doc, table)

# Disambiguate displayed W11 repeats; raw CSV keys and paths remain unchanged.
def repeat_labels(text):
 text=re.sub(r'(?<![\w/\-])R2_R3(?![\w/\-])', 'W11-R2/W11-R3', text)
 return re.sub(r'(?<![\w/\-])R([1-6])\b', r'W11-R\1', text)
for para in list(doc.paragraphs)+[p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs]:
 if para.text.startswith('Tên hiển thị'):continue
 for run in para.runs:
  updated=repeat_labels(run.text)
  if updated!=run.text:run.text=updated

# IEEE numbering follows first citation order; source keys remain stable above.
import re
ref_start=next(i for i,x in enumerate(doc.paragraphs) if x.text=='TÀI LIỆU THAM KHẢO')
ref_paras=[x for x in doc.paragraphs[ref_start+1:] if re.match(r'^\[(?:\d+|4a)\] ',x.text)]
source_text={re.match(r'^\[([^]]+)\]',x.text).group(1):x.text.split('] ',1)[1] for x in ref_paras}
reference_elements={x._p for x in ref_paras}
order=[]
def keys(value):
 out=[]
 for token in value.split(','):
  token=token.strip()
  if re.fullmatch(r'\d+[–-]\d+',token):
   a,b=re.split('[–-]',token);out.extend(str(i) for i in range(int(a),int(b)+1))
  else:out.append(token)
 return out
pattern=re.compile(r'\[((?:\d+a?)(?:\s*[,–-]\s*\d+a?)*)\]')
for para in [x for x in doc.paragraphs if x._p not in reference_elements]:
 for m in pattern.finditer(para.text):
  for key in keys(m.group(1)):
   if key in source_text and key not in order:order.append(key)
for key in source_text:
 if key not in order:order.append(key)
number={k:str(i+1) for i,k in enumerate(order)}
for para in [x for x in doc.paragraphs if x._p not in reference_elements]:
 for run in para.runs:
  if pattern.search(run.text): run.text=pattern.sub(lambda m:', '.join('['+str(v)+']' for v in sorted(set(int(number.get(k,k)) for k in keys(m.group(1))))),run.text)
for para,key in zip(ref_paras,order):
 para.text='['+number[key]+'] '+source_text[key]
# Subsections retain their page breaks, but not chapter-level outline status.
for para in doc.paragraphs:
 if re.match(r'^\d+\.\d+\.',para.text) and para.style.name=='Heading 1':
  para.style='Heading 2'
doc.save(OUT)

# Compact references prevent an isolated source-location note on a new page.
in_refs=False
for para in doc.paragraphs:
 if para.text=='TÀI LIỆU THAM KHẢO':
  in_refs=True;continue
 if para.text.startswith('PHỤ LỤC A.'):
  in_refs=False
 if in_refs:
  para.paragraph_format.space_after=Pt(5)
  para.paragraph_format.line_spacing=1.0
  for run in para.runs:run.font.size=Pt(11)
doc.save(OUT)

# Keep the expanded abstract on one readable page.
for para in doc.paragraphs:
 if para.text=='MỤC LỤC':break
 para.paragraph_format.line_spacing=1.03
 para.paragraph_format.space_after=Pt(5)

from finalize_report import finalize
from supplement_evidence import supplement
supplement(doc, table)
finalize(doc, OUT)
