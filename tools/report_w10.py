"""Build W10 report from measured audit and saved development predictions."""
from pathlib import Path
import json,sys,shutil
import pandas as pd,numpy as np
sys.path[:0]=['ai','tools']
from audit_w08 import write
from smart_green_ai.final_experiment import score
from smart_green_ai.light_features import light_supervised
from train_w10 import source_frames
P=Path('datasets/w10');A=Path('artifacts/w10-ai-20261129')

def table(df):
    return '| '+' | '.join(df.columns)+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(f'{v:.4f}' if isinstance(v,float) else str(v) for v in row)+' |' for row in df.itertuples(index=False,name=None))

def run():
    q=json.loads((P/'quality.json').read_text());m=pd.read_csv(A/'development-metrics.csv');frames=source_frames();by_session=[];examples=[]
    for h in [30,60]:
        indexes={s:light_supervised(f,h)[0].index for s,f in frames.items()}
        for path in (A/f'horizon-{h}').glob('*-predictions.csv'):
            pred=pd.read_csv(path);t=pd.to_datetime(pred.timestamp,utc=True)
            for s,idx in indexes.items():
                part=pred[t.isin(idx)]
                if part.empty:continue
                for model in pred.columns[3:]:
                    by_session.append(dict(experiment=path.stem.removesuffix('-predictions'),session=s,horizon=h,model=model,**score(part.actual.to_numpy(),part[model].to_numpy())))
            if path.name=='prior_cycles_eval_W10-predictions.csv':
                for model in pred.columns[3:]:
                    err=(pred[model]-pred.actual).abs()
                    for label,i in [('largest_error',err.idxmax()),('smallest_error',err.idxmin())]:
                        examples.append(dict(horizon=h,model=model,case=label,**pred.loc[i,['timestamp','actual','current']].to_dict(),prediction=float(pred.loc[i,model]),absolute_error=float(err.loc[i])))
    pd.DataFrame(by_session).to_csv(P/'development-metrics-by-session.csv',index=False);pd.DataFrame(examples).to_csv(P/'prediction-examples.csv',index=False)
    pairs=[]
    for c in ['C1','C3']:
        sub=m[m.test_cycle==c];left=sub[sub.experiment.str.startswith('before')];right=sub[sub.experiment.str.startswith('after')]
        joined=left.merge(right,on=['horizon','model'],suffixes=('_before','_after'))
        for row in joined.to_dict('records'):
            pairs.append(dict(test_cycle=c,horizon=row['horizon'],model=row['model'],n=row['n_before'],mae_before=row['mae_before'],mae_after=row['mae_after'],rmse_before=row['rmse_before'],rmse_after=row['rmse_after'],mae_change=row['mae_after']-row['mae_before']))
    paired=pd.DataFrame(pairs);paired.to_csv(P/'W10-contribution-paired.csv',index=False)
    shutil.copyfile(A/'development-metrics.csv',P/'development-metrics.csv');shutil.copyfile(A/'window-counts.csv',P/'training-window-counts.csv')
    # Correct old wording after explicit user confirmation; model inputs unaffected.
    proto=json.loads((A/'protocol.json').read_text());proto['excluded']=[x.replace('W10 unknown prior history and quarantine','W10 pre-watering unexplained steps and post-fault quarantine (prior watering subsequently confirmed)') for x in proto['excluded']];write(A/'protocol.json',proto)
    d=json.loads((P/'device-events.json').read_text());seg=pd.read_csv(P/'segment-window-counts.csv')
    report='''# W10 — Kiểm định, tái huấn luyện ΔSoil và kế hoạch W11

Ngày chốt: 29/11/2026. Kết luận: **ĐẠT CÓ ĐIỀU KIỆN cho phát triển, không đạt để coi toàn bộ 24 giờ là tín hiệu đất đã xác minh.** Đã tái huấn luyện 12 artifact ứng viên; không triển khai, không lựa chọn người thắng theo W10. Persistence giữ nguyên.

## 1. Nguồn và thời gian thực tế

PostgreSQL được đọc bằng giao dịch repeatable-read, read-only. Session `4fe989ffda735df63a8e6ca8c66ea96e`, revision 8, active=0, history_complete=true. Không có phiên đang mở tại snapshot. Bắt đầu **10:44:01 28/11**, kết thúc **10:45:34 29/11**, đúng **24 giờ 01 phút 33 giây**. Tưới tay 20 mL đã lưu: **16:01:26–16:01:59 28/11**. Trước tưới 5 giờ 17 phút 25 giây; sau kết thúc tưới 18 giờ 43 phút 35 giây.

Nhật ký DB gốc để trống lần tưới trước phiên. Người dùng sau đó xác nhận lần cuối trước W10 chính là W08-R1, kết thúc **15:58:09 ngày 24/11**, không tưới thêm đến sự kiện W10. `journal-reviewed.json` ghi mốc này và nguồn xác nhận; `journal.json`, telemetry và PostgreSQL không bị sửa. Không suy đoán mốc từ câu “hai ngày trước”. Các số cửa sổ kỹ thuật cuối báo cáo dùng nhật ký đã xác nhận; lần tính cũ khi chưa biết lịch sử chỉ có 984/894 cửa sổ, không còn là số cuối cùng.

## 2. Chất lượng toàn phiên

'''
    summary=pd.DataFrame([['Bản ghi gốc',q['rows']],['Mẫu hợp lệ theo cờ đất',q['rows']-q['invalid_soil']],['Mẫu ADC=0 / soil_valid=false',q['adc_zero']],['Mẫu ngoài miền ADC phân tích, gồm ADC=0',q['rows']-q['technical_valid_records']],['Mẫu đạt các quy tắc kỹ thuật',q['technical_valid_records']],['Tỷ lệ đạt kỹ thuật (%)',q['technical_valid_percent']],['Mẫu ánh sáng bão hòa 4095',q['light_saturated']],['Trùng định danh',q['duplicate_identity']],['Mất thứ tự sequence',q['sequence_gaps']],['Khoảng đo >90 giây',len(q['timestamp']['gaps_over90'])],['Lỗi clock / storage',str(q['fault_counts'])],['Sai lệch quy đổi ADC lớn nhất (điểm %)',q['adc_conversion_max_error_pp']]],columns=['Chỉ tiêu','Kết quả'])
    report+=table(summary)+f'''

Một boot xuyên suốt (`79575673ce3f5dc3`), calibration `soil-2511-979` toàn bộ. Median nhịp đo 30 giây. Không timestamp quay ngược/trùng, không sequence thiếu, không reset phát hiện. Không suy diễn “không có lỗi gửi mạng” từ tính liên tục này.

Mẫu đầu đo {q['first_sample']['timestamp']}, mẫu cuối {q['last_sample']['timestamp']} (UTC; cộng 7 giờ để đổi sang Việt Nam). Mẫu đầu đất {q['first_sample']['soil_pct']:.4f}%, cuối {q['last_sample']['soil_pct']:.4f}%. Nhiệt {q['ranges']['temperature_c']['min']}–{q['ranges']['temperature_c']['max']}°C; RH {q['ranges']['humidity_pct']['min']}–{q['ranges']['humidity_pct']['max']}%; light ADC {q['ranges']['light_raw']['min']}–4095. Không có lux. ADC đất 0–2477; 100% tại ADC 182 là kết quả cắt ngưỡng của công thức, không phải bằng chứng đất thực sự bão hòa.

Tất cả 2.883 mẫu mode OFF, pump_running=false. Có {len(d['commands'])} lệnh và {len(d['watering_events'])} sự kiện bơm chồng thời gian phiên. Tưới tay được xác nhận bởi nhật ký, không dựa vào việc không có sự kiện bơm.

## 3. Sự cố, đoạn loại và mức chắc chắn

- Trước tưới: bước tăng khoảng 11:35–11:42 và giảm lúc 12:04; chưa có xác nhận thao tác tương ứng. Không gọi là tưới hay hỏng phần cứng khi chưa có bằng chứng.
- **19:13:24–19:15:24 28/11:** 5 mẫu ADC=0. Mẫu trước lỗi 19:12:54; mẫu có tín hiệu trở lại 19:15:54 (ADC 2281, 15,013%). Đây là mốc lấy mẫu, không phải thời điểm vật lý bắt đầu/kết thúc chính xác. 19:14:02 và 19:15:57 trong bàn giao là mốc quan sát Dashboard.
- Người dùng xác nhận chỉ gắn/ấn lại đầu nối khi thiết bị chạy khoảng 19 giờ; **không rút thiết bị, không reset**. Độ ẩm sau phục hồi giảm tiếp khoảng 6,40 điểm % lúc 19:16:24. Không khẳng định đã khôi phục mức đo đúng chỉ vì cờ hợp lệ.
- **23:04:55–23:05:55 28/11:** tăng khoảng 16,51 điểm %, rồi giảm khoảng 11,10 điểm %. Thao tác tại mốc này chưa được xác nhận riêng.
- **00:56:25–00:59:55 29/11:** ADC 182 cho 100%, rồi xuống 5,42%, lên 19,97–50,85%, rồi xuống 5,48%. Người dùng xác nhận ngày 29 không tác động. Sau đó tín hiệu ổn định ở mức thấp hơn trước sự cố, chưa chứng minh sự thay đổi là độ ẩm thật.

Không xóa mẫu hoặc nội suy qua lỗi. Bản huấn luyện chính chỉ giữ **16:02–19:13 28/11** (khoảng nửa mở, không gồm 19:13). Đây là ứng viên ổn định theo dữ liệu, vẫn chưa được kiểm chứng bằng thiết bị tham chiếu. Chỉ 382 mẫu nằm trong khoảng này, tương đương 13,25% toàn phiên; **không được hiểu 86,75% còn lại đều đã được chứng minh hỏng**.

## 4. Tận dụng thêm dữ liệu: phân đoạn thay vì coi toàn bộ phần còn lại hỏng

Sau yêu cầu rà lại, đã tạo `minutes-segmented-sensitivity.csv`. Các khoảng bên dưới không nối qua lỗi hoặc tưới. Ngoài post_A, chúng chỉ dùng phân tích khả năng tận dụng; chưa thêm vào huấn luyện chính vì tín hiệu ổn định không đảm bảo mức đo đúng sau chỉnh đầu nối.

'''+table(seg[['block','start','end_exclusive','cycle','horizon','n','no_light_saturation']])+'''

Tổng cửa sổ theo ba mức:

| Chính sách | 30 phút | 60 phút |
|---|---:|---:|
| Chỉ kiểm tra kỹ thuật + nhật ký đã xác nhận | 1255 | 1135 |
| Phân đoạn độ nhạy, loại vùng bất thường cục bộ | 1123 | 968 |
| Huấn luyện chính: post_A trước lỗi đầu tiên | 146 | 116 |
| Huấn luyện chính, thêm loại lịch sử light bão hòa | 49 | 19 |

Như vậy dữ liệu 24 giờ đã được kiểm tra và lưu đầy đủ; chưa “vứt bỏ” phần còn lại. Đoạn sau 01:02 kéo dài 9 giờ 43 phút có 538/508 cửa sổ theo kỹ thuật, nhưng cần xác minh mức đo sau bước nhảy trước khi coi là nhãn thật. Khôi phục đoạn này chỉ để tăng số mẫu có thể khiến mô hình học lỗi cảm biến.

## 5. Tiền xử lý, chu kỳ và chống rò rỉ

Dùng phút đã đóng, median mẫu hợp lệ, không nội suy. Cần 16 phút lịch sử đủ dữ liệu và toàn bộ đoạn đến nhãn 30/60 phút hợp lệ, không tưới mới. Không lấy giờ tưới tương lai làm đầu vào. Ánh sáng giữ ADC thô, báo độ nhạy bão hòa; không đổi sang lux giả.

- C1: W01–W03.
- C3: W08-R1 **sau lần tưới cuối** và W09 trước cách ly. Nếu sau này dùng W10 trước tưới, phần đó cũng thuộc C3 theo xác nhận lịch sử mới; không tạo chu kỳ độc lập chỉ vì đổi tên phiên.
- C4: W10 sau tưới 28/11. Những đoạn trước/sau sự cố vẫn cùng C4, không chia ngẫu nhiên thành train/test.
- W04/W05 không được fit, không dùng để chọn tham số trong thí nghiệm này. W06/W07/W08 không thêm vào train.
- W11 dành validation chu kỳ mới; W12 dành test sau freeze. Chưa có kết quả W11/W12 trong báo cáo này.

Ridge, RF, HGB với/không ánh sáng đều dùng tham số đã đóng băng từ artifact cũ. Không tìm siêu tham số theo W10. Target ΔSoil, kết quả = độ ẩm hiện tại + delta, cắt [0,100]. Đặc trưng gồm soil hiện tại, lag5/15, slope15, nhiệt, RH, thời gian từ tưới, giờ trong ngày; bản ánh sáng thêm các đặc trưng ADC ánh sáng có sẵn. Chưa thêm lượng nước vì số sự kiện đo thể tích còn quá ít.

'''+table(pd.read_csv(A/'window-counts.csv'))+'''

## 6. Kết quả trên cùng đoạn W10 trước khi fit W10

Mô hình fit C1+C3 rồi dự báo đoạn C4 giữ lại; chưa dùng C4 trong lượt fit này. Dữ liệu W10 đã được xem để kiểm định chất lượng nên đây là chẩn đoán phát triển, không phải chứng nhận prospective test. Đơn vị MAE/RMSE/Bias: điểm phần trăm độ ẩm tương đối. Bias âm là dự báo thấp hơn thực tế.

'''+table(m[m.test_cycle=='C4'][['horizon','model','n','mae','rmse','bias','mae_improvement_pct']])+'''

HGB không ánh sáng tốt hơn Persistence trên đoạn W10 này ở cả hai mốc; RF có/không ánh sáng không cải thiện ổn định. Ngoại suy tuyến tính kém hơn Persistence. Phần sau tưới giữ lại còn có xu hướng tăng chậm nên baseline giữ nguyên thường dự báo thấp; không đại diện cho cả quá trình khô qua đêm. Ánh sáng không mặc định có lợi (nhiều mẫu bão hòa).

## 7. Đóng góp W10: so sánh trước/sau trên đúng cùng tập đánh giá

Để đo ảnh hưởng của thêm C4, giữ nguyên các cửa sổ đánh giá C1 hoặc C3, thêm C4 vào train của mô hình có cùng tham số. Toàn bộ chu kỳ đánh giá luôn bị loại khỏi train. Đây là leave-cycle-out **hồi cứu**, có lượt học dữ liệu thời gian muộn để đánh giá chu kỳ sớm, không giả làm dự báo tương lai. Các cửa sổ chồng lấn không phải số lần thử độc lập. Không báo CI giả hoặc coi 3 chu kỳ là đủ khẳng định tổng quát hóa.

'''+table(paired)+'''

`mae_change` âm nghĩa là tốt hơn sau thêm W10. Kết quả không đồng đều: Ridge trên C3 cải thiện rõ, nhưng HGB trên C3 kém đi; một số RF 60 phút trên C1 cải thiện nhưng các mô hình 30 phút trên C1 kém đi. Do đó **chưa kết luận thêm W10 giúp mọi mô hình tốt hơn hay AI đã thắng Persistence ổn định**. Bảng MAE/RMSE/Bias theo từng phiên nằm trong `development-metrics-by-session.csv`, gồm cả kết quả xấu. Các mẫu sai nhiều/ít theo từng mô hình nằm trong `prediction-examples.csv`; chỉ là ví dụ mô tả, không phải tập chọn tham số.

## 8. Artifact và triển khai

Đã fit lại 12 artifact ứng viên: Ridge/RF/HGB × 2 bộ đặc trưng × 2 horizon, trong `artifacts/w10-ai-20261129/horizon-30` và `horizon-60`. Train toàn bộ C1+C3+C4 hợp lệ; **không báo training error như test error**. Các model này chờ W11/W12, chưa phải mô hình được chọn. Manifest chứa SHA256 đầu vào, model mới và model cũ. Sau bổ sung xác nhận lịch sử, hai frame feature/target dùng train được kiểm tra bằng `assert_frame_equal`: hoàn toàn không đổi; giữ bản đầu vào đúng lúc fit tại `training-input-W10.csv`.

Persistence triển khai không bị đổi. File cấu hình runtime lưu `SG_AI_COMMANDS_ENABLED=false`; code real_forecast trả `can_trigger_pump=false`, model mới cũng ghi false. Không gửi lệnh thiết bị, không nạp firmware, không đổi AUTO/STOP/phao/cooldown/giới hạn tưới. Không kiểm tra được biến đã nạp trong tiến trình backend đang chạy từ sandbox; kiểm tra cấu hình lưu và mã nguồn không được trình bày như phép đo runtime live. Không khởi động lại server để kiểm tra.

## 9. Mã nguồn và kiểm thử

- `tools/audit_w10.py`: xuất chỉ đọc từ snapshot, QC, nhật ký phân tích, phút/cửa sổ và biểu đồ.
- `tools/train_w10.py`: tái sử dụng pipeline ΔSoil, fit cố định tham số, đánh giá tách chu kỳ, model ứng viên.
- `tools/review_w10_segments.py`: phân đoạn độ nhạy, không nối lỗi, không cấp nhãn vật lý “đã đúng”.
- `tools/report_w10.py`: tổng hợp kết quả tính thực tế, theo phiên và bảng đóng góp trước/sau.
- `tools/tests/test_w10_audit.py`: bảo vệ dữ liệu gốc và chặn cửa sổ xuyên lỗi/tưới.
- `datasets/w10/verify.py`: kiểm tra hash, định danh, số cửa sổ, biên cách ly và artifact cũ không đổi.

Kết quả kiểm thử cuối nằm trong `tests-completed.txt` và `http-test-host.txt`; quy trình xác minh ở `verification.txt`. Bộ test có 64 bài chạy thành công trong sandbox; 1 bài ASGI bị treo trong sandbox được chạy riêng ngoài sandbox với SQLite trong bộ nhớ và PASS (2,76 giây), không gọi thiết bị hoặc PostgreSQL. Tổng 65 kiểm thử PASS. Lượt chạy ban đầu bị dừng/timeout được giữ trong evidence; không tính chúng là PASS. Không sửa UI/backend/firmware trong task này. Việc lưu lịch sử lỗi tự động và tô vùng lỗi live trên Dashboard chưa triển khai trong audit; hiện đã có bằng chứng ngoại tuyến đầy đủ, còn tính năng live cần task riêng và kiểm thử tích hợp.

## 10. W11: chuẩn bị cụ thể

1. Trước thu: kiểm tra và cố định đầu nối, dây nguồn/GND/tín hiệu khi không thu. Ghi mọi thay đổi. Không tự đổi mốc 2511/979 nếu chưa hiệu chuẩn lại. Cần kiểm tra thực tế vì lỗi tái diễn ngay cả khi bơm OFF.
2. Theo dõi ít nhất 1–2 giờ sau xử lý trong điều kiện bình thường, kiểm tra ADC liên tục và thử độ chắc đầu nối trước phiên. Nếu còn ADC=0 hoặc bước nhảy vô cớ, xử lý phép đo trước; không dùng làm phẳng để che lỗi.
3. Bắt đầu W11 trước một lần tưới cây thực sự cần. Ghi **lần tưới gần nhất thực tế**, không tự sao chép 28/11 nếu sau đó có tưới. Đo lượng nước, giờ bắt đầu/kết thúc. Không cố làm cây khô hay áp lượng 20 mL bất kể nhu cầu.
4. W11 phải có chu kỳ mới sau lần tưới, không lấy tiếp dữ liệu cùng C4 làm validation độc lập. Có nền trước tưới, theo dõi sau tưới 12–24 giờ nếu phù hợp; giữ vị trí đầu dò/chậu, nguồn và kết nối ổn định. Mọi thao tác phải có mốc giờ.
5. Kết thúc, lưu nhật ký và đối soát; kiểm định QC **trước** nhìn sai số model. Dùng W11 lựa chọn bộ đặc trưng/mô hình theo MAE và RMSE cả 30/60, độ ổn định theo giai đoạn; không chỉ chọn ô đẹp nhất.
6. Khóa pipeline, tham số, model và tiêu chí trước W12. W12 là chu kỳ tưới khác sau freeze. Nếu dùng kết quả W12 để chỉnh thì cần tập test mới. Sau đó chạy song song tư vấn với Persistence; không cấp quyền bơm dù MAE tốt hơn.

## Hạn chế còn lại

Nguyên nhân phần cứng chưa chứng minh; không có cảm biến tham chiếu để xác nhận mức đo sau sự cố. W10 chỉ bổ sung **một** chu kỳ tưới có một đoạn ổn định rõ để fit chính. Ba nhóm phát triển chưa đủ đa dạng cây/chậu/môi trường. Lịch sử trước W10 là xác nhận người dùng, chưa ghi trở lại DB. Không nội suy hoặc tạo dữ liệu giả. Không tuyên bố toàn bộ W10 hỏng, cũng không coi ổn định sau sự cố là bằng chứng đã chính xác.
'''
    (P/'README.md').write_text(report)
if __name__=='__main__':run()
