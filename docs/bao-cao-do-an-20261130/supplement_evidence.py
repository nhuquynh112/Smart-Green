"""Apply the experimenter's 22 December evidence without inventing measurements."""
from pathlib import Path
from docx.shared import Inches, Pt

BASE = Path(__file__).resolve().parent

def supplement(doc, table):
    replacements = {
        'Ngày 21/12/2026, người thực nghiệm xác nhận':
            'Ngày 22/12/2026, người thực nghiệm bổ sung phiếu ghi kết quả từng ca: OFF khi khởi động/reset, phao thiếu nước, giới hạn xung và cooldown/ngân sách đều được ghi “đạt, kiểm chứng bởi Như Quỳnh”. Đây là xác nhận định tính theo phiếu; thời điểm thử, firmware đang nạp, ảnh/log riêng và số đo phản ứng chưa được cung cấp. Thử mất Wi-Fi có chủ đích chưa thực hiện theo xác nhận ngày 21/12 và chưa có kết quả bổ sung trong phiếu ngày 22/12.',
        'Nguồn: evidence/USER_CONFIRMATION_20261221.md':
            'Nguồn: phiếu bổ sung do người thực nghiệm gửi ngày 22/12/2026, lưu tại evidence/PHIEU_20261222_01.png và PHIEU_20261222_02.png. Kết quả “Đạt theo xác nhận” là lời ghi nhận của Như Quỳnh, chưa phải phép đo định lượng hoặc nghiệm thu độc lập.',
        'Các số ca là hồ sơ của từng lần chạy':
            'Các số ca là hồ sơ của từng lần chạy, không cộng thành một lần nghiệm thu mới. Kiểm thử phần mềm và ảnh giao diện chưa thay bằng chứng trên mạch thật. Bảng dưới cập nhật bốn kết quả định tính từ phiếu ngày 22/12/2026; cách thử và kết quả mong đợi giữ tại mục 3.4.4.',
        'AI không được cấp quyền điều khiển bơm. Bằng chứng Bước 1':
            'AI không được cấp quyền điều khiển bơm. Mô tả cây, chậu và đầu dò đã được bổ sung tại mục 4.1. Hồ sơ hiện có bốn ca được người thực nghiệm xác nhận đạt; chưa có số đo thời gian đáp ứng, thời gian xung thực tế hoặc lưu lượng ba lần. Phép thử mất Wi-Fi và các nội dung chưa có hồ sơ được dành cho phần trình diễn khi bảo vệ; báo cáo chưa ghi nhận kết quả của phần trình diễn đó.',
        'Các đường dẫn nội bộ tính từ gốc kho':
            'Các đường dẫn nội bộ tính từ gốc kho Smart-Green. Phiếu ngày 22/12/2026 và ảnh chậu cây được lưu trong thư mục evidence để truy xuất phần mô tả thực nghiệm và kết quả do người thực nghiệm xác nhận. Các kết quả định lượng còn thiếu không được suy ra từ cấu hình nguồn hoặc thay bằng kết quả kiểm thử phần mềm.',
    }
    for p in doc.paragraphs:
        for prefix, value in replacements.items():
            if p.text.startswith(prefix):
                p.text = value
                break
        if p.text.startswith('Nguồn: sơ đồ do sinh viên cung cấp ngày 21/12/2026.'):
            p.text = p.text.replace('Nguồn 3V3 có dấu sao trong bản gốc vẫn cần đối chiếu mạch thực; sơ đồ không xác nhận điện áp đã đo, mức kích relay hoặc phiên bản firmware đang nạp.', 'Phiếu bổ sung ngày 22/12 ghi điện áp 3V3 “đạt”, nhưng chưa ghi giá trị đo bằng V; chưa dùng nhận xét này để xác nhận sai số điện áp, mức kích relay hoặc phiên bản firmware đang nạp.')
        if p.text.startswith('Đã tích hợp dự báo hai chân trời, lựa chọn Ridge thử nghiệm'):
            p.text = p.text.replace('Chưa coi toàn bộ trình duyệt và phần cứng là đã nghiệm thu; các ca thiếu ảnh/log vẫn chưa đủ bằng chứng.', 'Bốn ca an toàn được Như Quỳnh xác nhận đạt trong phiếu ngày 22/12; hồ sơ chưa có phép đo định lượng và chưa có kết quả thử mất Wi-Fi.')
        if p.text.startswith('Đóng góp chính là hệ thống giám sát có dữ liệu thực'):
            p.text = p.text.replace('Hồ sơ mô tả thí nghiệm, phân công, phép đo lưu lượng và thử mất Wi-Fi cần được hoàn thiện từ bằng chứng thật.', 'Mô tả cây, chậu và đầu dò đã được bổ sung; hồ sơ vẫn thiếu số đo lưu lượng ba lần, kết quả thử mất Wi-Fi và xác nhận phân công. Các nội dung dành cho demo chưa được tính là kết quả đã hoàn thành.')

    for t in doc.tables:
        headers = [c.text for c in t.rows[0].cells]
        if headers == ['Ca thử','Cách thử','Kết quả mong đợi','Kết quả thực tế','Ảnh/log']:
            for row in t.rows[1:5]:
                row.cells[3].text = 'Đạt theo xác nhận của Như Quỳnh'
                row.cells[4].text = 'Phiếu 22/12; chưa có ảnh/log riêng'
        if headers == ['Ca thử','Bằng chứng hiện có','Trạng thái']:
            for row in t.rows[1:5]:
                row.cells[1].text = 'Phiếu 22/12: “đạt, kiểm chứng bởi Như Quỳnh”; chưa kèm số đo/log riêng'
                row.cells[2].text = 'Đạt theo xác nhận'
        if headers in (['Ca thử','Cách thử','Kết quả mong đợi','Kết quả thực tế','Ảnh/log'], ['Ca thử','Bằng chứng hiện có','Trạng thái']):
            for row in t.rows[1:]:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for run in p.runs:
                            run.font.size = Pt(10)

    anchor = next(p for p in doc.paragraphs if p.text == '4.1. Tổ chức thực nghiệm')
    additions = []
    def para(text):
        p = doc.add_paragraph(text)
        additions.append(p._p)
        return p
    para('Đối tượng thực nghiệm là cây may mắn (cẩm nhung). Tên Fittonia albivenis là nhận định sơ bộ từ ảnh, chưa có xác minh phân loại. Theo phiếu người thực nghiệm gửi ngày 22/12/2026, cây có lá xanh, đỏ và hồng, được người thực nghiệm nhận xét là khỏe. Thông tin bố trí dưới đây mô tả mô hình tại thời điểm bổ sung, không thay cho nhật ký vị trí đầu dò của từng phiên trước đó.')
    p = doc.add_paragraph();p.alignment = 1
    p.add_run().add_picture(str(BASE/'evidence/chau_cay_20261222.jpg'),width=Inches(4.1))
    p.paragraph_format.keep_with_next = True
    additions.append(p._p)
    p = para('Hình 4.1. Chậu cây thực nghiệm do người thực nghiệm cung cấp')
    p.style = 'Caption';p.alignment = 1
    rows = [
        ['Đất và chậu','Đất trồng cây thông thường, chưa xác định thành phần. Chậu tròn màu nâu, kích thước ghi trong phiếu là 16 × 6 cm; 8 lỗ thoát nước cỡ trung bình và 8 lỗ nhỏ quanh đáy theo mô tả của người thực nghiệm.'],
        ['Đầu dò đất','Capacitive soil moisture sensor v1.2; cắm sâu 5 cm, vuông góc. Chưa có khoảng cách đến thân và thành chậu.'],
        ['Bố trí môi trường','Cảm biến không khí đặt theo mô hình phần cứng; ánh sáng tự nhiên trong phòng; đầu ống tưới bố trí theo mô hình demo.'],
        ['Nguồn và điện áp','Nguồn cấp cảm biến chưa xác định trong phiếu. Mục điện áp 3V3 ghi “đạt”; chưa có giá trị đo bằng V hoặc thông tin dụng cụ.'],
    ]
    t = table(['Hạng mục','Thông tin người thực nghiệm cung cấp'],rows,[1.35,5.35]);additions.append(t._tbl)
    para('Ảnh chậu cây được lấy nguyên từ tệp phiếu bổ sung, không phải ảnh toàn bộ mạch. Thời điểm chụp chưa xác định. Phiếu không kèm số đo lưu lượng, thông số dụng cụ đo hoặc log riêng cho các ca thử an toàn.')
    tail = anchor._p
    for el in additions:
        tail.addnext(el);tail = el
