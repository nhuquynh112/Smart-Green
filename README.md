# Smart-Green — Smart Garden

**Hệ thống tưới cây thông minh tích hợp IoT và AI**, sử dụng ESP32 để theo dõi môi trường trồng cây, thu thập dữ liệu và phát triển cơ chế tưới có kiểm soát.

Dự án hướng đến một hệ thống gồm thiết bị IoT, FastAPI backend, PostgreSQL, dashboard web và mô hình dự đoán độ ẩm đất trước 30/60 phút. AI hiện chỉ dự báo, không có quyền điều khiển bơm; ESP32 kiểm tra điều kiện và giới hạn an toàn cho các lệnh điều khiển.

> **Cập nhật 22/12/2026:** Đã có dữ liệu thực đến nhóm phiên W11, dự báo Persistence và tùy chọn Ridge v4 thử nghiệm trên Dashboard. Ridge chưa vượt Persistence ổn định qua các chu kỳ, nên Persistence vẫn là dự báo chính và AI không điều khiển bơm. Báo cáo đã bổ sung mô tả cây/chậu/đầu dò và bốn ca an toàn được Như Quỳnh xác nhận đạt; số đo định lượng và thử mất Wi-Fi chưa có hồ sơ đầy đủ. W11-R6 đang được theo dõi riêng; W12 chưa kiểm thử độc lập.

- [Việc còn lại của TV1](docs/TV1_REMAINING_TASKS.md)
- [Kết quả Ridge v4 trên W11-R1–W11-R4](docs/w11-r1-r4-summary-20261206/README.md)
- [Báo cáo đồ án mới nhất — Word](docs/bao-cao-do-an-20261130/Bao_cao_do_an_Smart_Garden.docx)
- [Bằng chứng thực nghiệm bổ sung ngày 22/12](docs/bao-cao-do-an-20261130/evidence/USER_CONFIRMATION_20261222.md)
- [Kế hoạch đánh giá R6 đã chốt](docs/r6-next-evaluation-20261222/PLAN.md)
- [R6 sau dịch đầu dò và tưới 100 mL ngày 22/12](docs/r6-events-20261222/README.md)
- [Tổng hợp R6 tại snapshot 23:42 ngày 22/12](docs/r6-final-20261222/README.md)
- [R6 sau tưới đến 18:53 ngày 22/12](docs/r6-post-water-20261222T115309Z/README.md)
- [Chạy backend/Dashboard](backend/README.md)
- [Gói dữ liệu W05 và cách kiểm chứng](datasets/w05/README.md)

## Mục tiêu

- Theo dõi độ ẩm đất, nhiệt độ, độ ẩm không khí, ánh sáng và mực nước.
- Lưu dữ liệu theo thời gian để quan sát môi trường và đánh giá nhu cầu tưới.
- Cung cấp dashboard theo dõi cảm biến, lịch sử tưới và điều khiển thủ công có xác nhận.
- Xây dựng Auto-Rule với hysteresis, khoảng nghỉ và hạn mức tưới.
- Dự đoán độ ẩm đất sau 30/60 phút, so sánh với baseline và đánh giá bằng MAE.

## Tiến độ hiện tại

| Hạng mục | Trạng thái |
| --- | --- |
| Cảm biến, relay và máy bơm | Đã lắp ráp và kiểm thử cơ bản trên phần cứng |
| Firmware `bringup` | Đã thử đọc cảm biến, xuất JSON, hiệu chuẩn và bơm có giám sát |
| Firmware vận hành `esp32dev` | Đã có mã cho điều khiển, mạng và các cơ chế bảo vệ; còn cần nghiệm thu trên thiết bị và backend thật |
| Thu thập và xử lý dữ liệu | Đã có hồ sơ W01–W10 và W11/các phiên lặp; từng phiên có chính sách chất lượng, không phải mọi mẫu đều được dùng để học máy |
| PostgreSQL | Đã dùng để lưu các phiên thu thực nghiệm; cần nghiệm thu khôi phục backup |
| FastAPI và dashboard | Đã có telemetry, điều khiển, nhật ký phiên và xuất dữ liệu; cần nghiệm thu bản cuối |
| AI dự đoán độ ẩm | Persistence làm dự báo chính; Ridge v4 chạy thử nghiệm, chưa đạt tiêu chí ổn định qua ba chu kỳ; W12 chưa kiểm thử độc lập |
| Bằng chứng phần cứng | Bốn ca được Như Quỳnh xác nhận đạt: OFF/reset, phao, giới hạn xung và cooldown/ngân sách; chưa có số đo/log riêng đầy đủ |
| Báo cáo đồ án | Đã sắp xếp chương 6–7, bổ sung biểu đồ đối chứng và mô tả thực nghiệm ngày 22/12; phần demo còn do người thực nghiệm trình bày |
| Tưới tự động trên cây | Chưa triển khai |

Việc đã có mã nguồn hoặc kiểm thử trên máy tính không thay thế nghiệm thu phần cứng và thử nghiệm toàn hệ thống.

## Kiến trúc hệ thống

Luồng bringup ban đầu:

```text
Cảm biến → ESP32 / bringup → Serial JSON → Log trên máy tính
                  │
                  └── Relay → Máy bơm (thử có giám sát, hiện đã khóa)
```

Kiến trúc đã có trong mã nguồn (nghiệm thu bản cuối còn mở):

```text
Cảm biến → ESP32 ←──── Wi-Fi / HTTP ────→ FastAPI ←──→ Dashboard web
             │                             │
             │                             ├── PostgreSQL
             │                             └── Dự báo Persistence / Ridge thử nghiệm
             ▼
     Kiểm tra điều kiện an toàn
             │
             ▼
        Relay → Máy bơm
```

Định dạng telemetry, lệnh điều khiển và phản hồi được mô tả trong [hợp đồng tích hợp](docs/TV2_CONTRACT.md).

## Phần cứng

| Thiết bị | Kết nối ESP32 | Chức năng / kết quả kiểm thử |
| --- | --- | --- |
| Cảm biến độ ẩm đất | GPIO34 | Đọc ADC và hiệu chuẩn hai mốc |
| Cảm biến ánh sáng | GPIO35 | Đọc `light_raw`, phản ứng khi che và bỏ che |
| DHT22 | GPIO27 | Đọc nhiệt độ và độ ẩm không khí |
| Phao mực nước | GPIO26 | Phát hiện đủ nước / thiếu nước |
| Relay | GPIO25 | Đã kiểm thử bật / tắt |
| Máy bơm mini 3–5V | Qua tiếp điểm COM–NO của relay | Đã bơm nước qua ống |

**Nguồn cấp:** ESP32 dùng USB; relay và máy bơm dùng adapter 5V–2A. Hai cút PCT-213 được sử dụng để phân phối nguồn dương và âm.

**Cây thử nghiệm:** Cẩm nhung (*Fittonia*), trồng trong chậu có lỗ thoát nước. Cảm biến đã được thử trong đất thật; chưa vận hành tưới tự động cho cây.

### Hiệu chuẩn độ ẩm đất

| Thông số | Giá trị ghi nhận |
| --- | --- |
| Mốc khô `dry_raw` | `2511` |
| Mốc ướt `wet_raw` | `979` |
| Trạng thái `soil_valid` | `true` |
| Độ ẩm sau khi tưới chậu thử nghiệm | Khoảng `84–85%` |

Độ ẩm được nội suy giữa hai mốc và giới hạn trong khoảng 0–100%:

```text
soil_pct = clamp(100 × (soil_raw − dry_raw) / (wet_raw − dry_raw), 0, 100)
```

Đây là **độ ẩm tương đối theo hiệu chuẩn**, chưa phải hàm lượng nước tuyệt đối trong đất. Các mốc trên thuộc lần thử hiện tại, cần kiểm tra lại khi thay cảm biến hoặc điều kiện lắp đặt. Ánh sáng hiện sử dụng giá trị ADC, chưa quy đổi sang lux.

## Công nghệ

| Thành phần | Công nghệ | Mức độ triển khai |
| --- | --- | --- |
| Thiết bị IoT | ESP32, Arduino Framework, PlatformIO, C++ | Có firmware thử mạch và firmware vận hành chờ nghiệm thu |
| Xử lý dữ liệu | Python | Có công cụ thu Serial, làm sạch và kiểm tra dữ liệu |
| Backend | FastAPI | Telemetry, lệnh, phiên thu, xuất dữ liệu và dự báo quan sát |
| Cơ sở dữ liệu | PostgreSQL | Lưu dữ liệu thực nghiệm; SQLite dùng cho test/demo |
| Giao diện | Dashboard web | Cảm biến, biểu đồ, điều khiển và nhật ký phiên |
| AI | pandas, NumPy, scikit-learn | Persistence, Linear Regression, RF; thử nghiệm delta Ridge/HGB/RF |
| Kiểm thử | pytest, kiểm thử C++ native | Có bộ kiểm thử logic và tích hợp mô phỏng |

## Cấu trúc thư mục

```text
Smart-Green/
├── firmware/
│   ├── bringup/          # Chương trình kiểm thử phần cứng có giám sát
│   ├── src/              # Điểm vào bringup và firmware vận hành
│   ├── include/          # Điều khiển, cảm biến, giao thức và cấu hình
│   ├── test/native/      # Kiểm thử logic C++ trên máy tính
│   ├── tool/             # Script parse_logs.py
│   └── platformio.ini    # Hai môi trường: bringup và esp32dev
├── backend/              # FastAPI, Dashboard, database adapter và tests
├── datasets/             # Hồ sơ phiên thực, nhật ký và dữ liệu đã chọn lọc
├── artifacts/            # Model, dữ liệu và kết quả thực nghiệm được chọn để theo dõi
├── ai/                   # Pipeline dự đoán và kiểm thử AI
├── db/                   # SQL nhập dữ liệu bench
├── tools/                # Thu Serial, chuẩn bị dữ liệu, mô phỏng và báo cáo
├── integration/          # Kiểm thử tích hợp HTTP mô phỏng
├── tests/                # Dữ liệu mẫu phục vụ kiểm thử
├── docs/                 # Hướng dẫn kỹ thuật và tài liệu bàn giao
├── pyproject.toml        # Cấu hình gói Python và dependencies
└── README.md
```

Log, môi trường, cấu hình cục bộ và output mới được ignore. Một số gói `artifacts/` được theo dõi có chủ đích để giữ model và bằng chứng thực nghiệm; không xóa chỉ vì là file sinh tự động. Các gói có manifest phải giữ nguyên byte. Báo cáo có ngày là lịch sử thí nghiệm, không mặc định phản ánh trạng thái mới nhất.

## Bắt đầu sử dụng

Các lệnh dưới đây chạy từ thư mục gốc repository, trừ khi có ghi chú khác. Ví dụ sử dụng Bash trên Linux.

### 1. Chuẩn bị môi trường Python

Yêu cầu Python 3.11 trở lên; kiểm thử firmware native cần trình biên dịch hỗ trợ C++17.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
```

### 2. Build firmware

```bash
python -m pip install platformio==6.1.18

# Firmware thử phần cứng
pio run -d firmware -e bringup

# Firmware vận hành chờ nghiệm thu
pio run -d firmware -e esp32dev
```

Hai lệnh trên chỉ biên dịch. Môi trường `bringup` dùng `firmware/bringup/bringup.ino`; môi trường `esp32dev` dùng `firmware/src/main.cpp`.

Để đọc thiết bị đã nạp firmware qua Serial:

```bash
pio device monitor -d firmware -e bringup
```

Cấu hình hiện dùng tốc độ `115200` baud và cổng `/dev/ttyUSB0`; điều chỉnh cổng nếu thiết bị được nhận ở địa chỉ khác.

Các lệnh Serial của bản `bringup`:

| Lệnh | Chức năng |
| --- | --- |
| `help` | Hiển thị danh sách lệnh |
| `status` | Xuất một bản ghi trạng thái JSON |
| `dry` / `wet` | Ghi lại mốc hiệu chuẩn khô / ướt |
| `arm` / `pump` | Cho phép một xung bơm thử khi các điều kiện được đáp ứng; hiện bị khóa bằng `ENABLE_PUMP_TEST = false` |
| `stop` | Dừng bơm và hủy trạng thái cho phép bơm thử |

Đọc [hướng dẫn firmware vận hành](docs/TV1_RUNTIME.md) và [checklist phần cứng](docs/HARDWARE_CHECKLIST.md) trước khi cấu hình, nạp hoặc nghiệm thu runtime.

### 3. Xử lý log Serial

Parser dùng chung bộ kiểm tra với `tools/prepare_telemetry.py`. Chạy từ thư mục gốc để xử lý log mới nhất:

```bash
python3 firmware/tool/parse_logs.py
```

Hoặc truyền nhiều file theo thứ tự thu để loại trùng giữa các file:

```bash
python3 firmware/tool/parse_logs.py firmware/logs/*.log --output firmware/data/prepared/bench_clean.csv
```

Đầu ra gồm CSV sạch, báo cáo `.quality.json` và CSV `.postgres.csv` để bàn giao nhập database. Parser kiểm tra trường bắt buộc, kiểu dữ liệu, phạm vi ADC/phần trăm, cờ hợp lệ và thời gian có múi giờ. Bản ghi trùng được nhận diện bằng `device_id + boot_id + sample_seq`; nếu nội dung xung đột, giữ bản đầu và báo lỗi để rà soát. Dữ liệu thiếu thời gian không được tự gán giờ hiện tại.

Thu mẫu mới kèm thời gian nhận UTC (đóng Serial Monitor trước):

```bash
python -m pip install -e '.[capture]'
python tools/capture_serial.py /dev/ttyUSB0 --seconds 60 --output firmware/data/session01.jsonl
python3 firmware/tool/parse_logs.py firmware/data/session01.jsonl --output firmware/data/prepared/session01.csv
```

Bỏ `--seconds 60` để thu liên tục, dừng bằng `Ctrl+C`. Logger chỉ đọc Serial, không gửi lệnh tưới. Xem [quy trình thu và kiểm tra dữ liệu](docs/TV1_DATA_COLLECTION.md).

Telemetry có các trường định danh `device_id`, `boot_id`, `sample_seq`, thời gian hoạt động `uptime_ms`, dữ liệu cảm biến và trạng thái bơm. Bản bench chưa có thời gian UTC từ thiết bị (`timestamp = null`); cần quản lý thời gian nhận dữ liệu và các lần khởi động khi xây dựng chuỗi thời gian.

Xem thêm [hướng dẫn hiệu chuẩn và thu dữ liệu thực](docs/CALIBRATION_AND_REAL_DATA.md) và công cụ `tools/prepare_telemetry.py`.

### 4. Kiểm thử trên máy tính

```bash
python -m pip install -r backend/requirements.txt
python -m pytest -q
node --test backend/tests/dashboard_controls.test.cjs
bash tools/test_firmware.sh
```

Các bài kiểm thử này hỗ trợ xác minh pipeline dữ liệu, logic điều khiển và giao tiếp mô phỏng. Kết quả không chứng minh hệ thống đã vận hành ổn định với bơm, mạng và server thật.

### 5. Chạy thử pipeline AI

```bash
smart-green-simulate --days 10 --output data/synthetic.csv
smart-green-train data/synthetic.csv --horizon 30 --output artifacts/synthetic
```

Kết quả của lệnh trên sử dụng **dữ liệu giả lập**, chỉ phục vụ kiểm thử pipeline. Không sử dụng chúng làm bằng chứng về độ chính xác trên cây thật. Chi tiết nằm trong [AI runbook](docs/TV1_AI_RUNBOOK.md).

## Kết quả dự báo trên dữ liệu thực

Ridge v4 được so với Persistence trên cùng cửa sổ, với dấu dương là giảm MAE:

| Chu kỳ phát triển | 30 phút | 60 phút |
| --- | ---: | ---: |
| W11-R1 | +17,94% | +26,26% |
| W11-R2/W11-R3 | +2,88% | +5,92% |
| W11-R4 | −13,26% | +1,95% |

W11-R2 và W11-R3 thuộc cùng chu kỳ tưới. Đây là đánh giá hồi cứu trên dữ liệu phát triển đã xem, không phải kiểm thử độc lập. Mức cải thiện chưa ổn định theo chu kỳ và pha sau tưới; chưa đủ để thay Persistence. MAE dùng điểm phần trăm trên thang cảm biến tương đối, không phải VWC hoặc tỷ lệ tiết kiệm nước.

R6 được lưu và đánh giá riêng theo từng bản chụp, với mô hình đã chốt và nhật ký tưới thực tế. Bản chụp 16:25 ngày 22/12 có 5.290 mẫu, ghi nhận dịch đầu dò lúc 10:21 và tưới tay 16:13:40–16:14:50 (100 mL theo xác nhận người thu). Cửa sổ chính 10:15–16:15 chưa thể kết luận do bố trí đầu dò đã đổi; phân tích phụ trước dịch đầu dò có điều kiện và chưa cho thấy lợi thế trên đoạn mới. Xem [báo cáo sự kiện và phân tích R6 mới](docs/r6-events-20261222/README.md).

Kết quả R6 không tự cập nhật vào báo cáo đồ án hoặc trở thành kết quả W12. Giữ [bản chụp R6 lúc 01:09 ngày 22/12](docs/w11-r6-update-20261222/README.md) và [kế hoạch đã chốt](docs/r6-next-evaluation-20261222/PLAN.md) để đối chiếu lịch sử.

Tổng hợp R6 tại snapshot 23:42:02 ngày 22/12 có 5.988 bản ghi; phiên vẫn mở tại cutoff. Tách P1 trước mất nguồn và P2 sau cắm lại, không tạo cửa sổ qua gián đoạn 19:11–20:39. Trên 178/118 cửa sổ có chung lịch sử 60 phút cho 30/60 phút, Ridge kết hợp giảm MAE 5,04%/2,00% nhưng RMSE cao hơn Persistence; riêng P2/60 phút tăng MAE 6,83%. Chưa có ưu thế ổn định, không đổi mô hình triển khai hoặc cấp quyền bơm cho AI. [Kết quả cuối và kiểm chứng độc lập](docs/r6-final-20261222/README.md). Kết quả 18:53 trước đây giảm 38,73%/69,93% trên 68/38 cửa sổ được giữ như hồ sơ trung gian, không đại diện đoạn thu dài hơn.

## Nguyên tắc điều khiển

- Phao báo thiếu nước phải ngăn bơm khởi động và được kiểm tra trong quá trình chạy.
- Mỗi lần tưới phải có giới hạn thời gian, khoảng nghỉ và hạn mức phù hợp với lưu lượng thực tế.
- Dữ liệu cảm biến không hợp lệ không được dùng để quyết định tưới.
- Điều khiển từ web cần có xác nhận, kiểm tra hiệu lực lệnh và chống thực thi lặp.
- Hành vi khi mất mạng, reset hoặc mất điện phải được nghiệm thu trước khi vận hành tự động.
- AI hiện không tạo lệnh bơm; mọi mở rộng điều khiển AI cần kiểm thử và phê duyệt riêng.

Firmware runtime đã có mã cho nhiều cơ chế trên, nhưng còn cần nghiệm thu thực tế. Bộ hẹn giờ phần mềm không thay thế mạch bảo vệ điện hoặc xử lý được mọi hỏng hóc cơ khí của relay.

## Công việc còn lại

1. Trình diễn bản cuối: backend/Dashboard, nhật ký, xuất dữ liệu và dự báo có/không đủ điều kiện; phân biệt xem lại lịch sử với dự báo hiện tại.
2. Hoàn thiện phép đo lưu lượng ba lần và thử mất Wi-Fi; bốn ca đã xác nhận đạt vẫn chưa có hồ sơ đo định lượng đầy đủ. Không coi ACK là lượng nước thực đo.
3. Tiếp tục kiểm định R6 theo nhật ký tưới thực tế và kế hoạch đã chốt; không đổi mô hình hoặc cửa sổ chỉ để tìm kết quả tốt. R6 là dữ liệu phát triển, W12 giữ riêng.
4. Hoàn thiện slide/demo bảo vệ, xác nhận phân công và kiểm tra backup/restore trên database thử. Không tự ghi kết quả của demo tương lai là đã hoàn thành.

Xem [danh sách TV1](docs/TV1_REMAINING_TASKS.md) để phân biệt phần đã kiểm thử offline với phần chưa nghiệm thu thực tế.

## Tài liệu liên quan

- [Bàn giao tích hợp](docs/handoff/README.md)
- [Hợp đồng giao tiếp thiết bị – backend](docs/TV2_CONTRACT.md)
- [Firmware vận hành và giới hạn hiện tại](docs/TV1_RUNTIME.md)
- [Kiểm tra phần cứng](docs/HARDWARE_CHECKLIST.md)
- [Hiệu chuẩn và thu thập dữ liệu thực](docs/CALIBRATION_AND_REAL_DATA.md)
- [Thiết kế dữ liệu và AI](docs/DATA_AND_AI.md)
- [Hướng dẫn chạy pipeline AI](docs/TV1_AI_RUNBOOK.md)
- [Kết quả AI giả lập ngày 07/11/2026](docs/AI_OFFLINE_RESULTS_2026-11-07.md)
- [Hoàn thiện offline ngày 08/11/2026](docs/OFFLINE_COMPLETION_2026-11-08.md)
- [Nhật ký tưới và CSV AI v2](docs/WATERING_AND_AI_DATASET.md)
- [Tích hợp AI cho TV2](docs/handoff/AI_INTEGRATION.md)
- [Kịch bản nghiệm thu trên mạch](docs/TV1_HARDWARE_ACCEPTANCE.md)
- [Thiết lập ESP32: Wi-Fi, NTP và telemetry](docs/TELEMETRY_SETUP.md)
- [Kết quả phiên thu thật 01](docs/REAL_SESSION_01_2026-11-08.md)
- [Bản nháp báo cáo TV1](docs/TV1_REPORT_DRAFT.md)
- [Kế hoạch triển khai TV1](docs/TV1_PLAN.md)
- [Nguồn tham khảo](docs/REFERENCES.md)

Mốc tổng quan của README này là **22/12/2026**. Các báo cáo có ngày và tài liệu bàn giao cũ phản ánh lần thực nghiệm tương ứng; đọc cùng hồ sơ cập nhật ở đầu trang.


## Làm việc offline không cần ESP32 — cập nhật 08/11/2026

Pipeline AI v2 nhận sự kiện tưới tay/bơm qua nhật ký, tạo lưới phút đã hoàn tất và giữ rõ nguồn thời gian. Model v1 cần huấn luyện lại. Công cụ không điều khiển thiết bị.

Chạy toàn bộ demo bằng dữ liệu giả lập trong một thư mục mới:

```bash
python -m pip install -e '.[test,report]'
python tools/demo_offline.py --days 10 --output artifacts/offline-demo-v2
```

Đầu ra gồm telemetry synthetic, nhật ký tưới synthetic, CSV phút, báo cáo chất lượng, model, đề xuất mẫu và `report/index.html`. Thư mục đích phải chưa tồn tại để không ghi đè bằng chứng. Kết quả không đại diện cho cây thật.
