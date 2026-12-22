"""Render evidence summaries without changing raw data or deployed models."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('artifacts/decay-study-20261221');D=Path('docs/decay-study-20261221');D.mkdir(exist_ok=True)
m=pd.read_csv(P/'metrics.csv');s=pd.read_csv(P/'cycle-summary.csv');b=pd.read_csv(P/'w05-bin-metrics.csv');cov=pd.read_csv(P/'coverage-windows.csv');v=pd.read_csv(P/'observed-variability.csv')
def md(frame):
 def cell(x):return f'{x:.4f}' if isinstance(x,float) else str(x)
 lines=['| '+' | '.join(map(str,frame.columns))+' |','| '+' | '.join(['---']*len(frame.columns))+' |']
 lines += ['| '+' | '.join(cell(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None)]
 return '\n'.join(lines)
raw=pd.read_json('artifacts/session-w05-2026-11-15/telemetry.jsonl',lines=True);raw.timestamp=pd.to_datetime(raw.timestamp,utc=True).dt.tz_convert('Asia/Ho_Chi_Minh')
step=raw.copy();step['soil_change']=step.soil_pct.diff();step['adc_change']=step.soil_raw.diff();step['temperature_change']=step.temperature_c.diff();step['humidity_change']=step.humidity_pct.diff();step['local_time']=step.timestamp.astype(str)
step.loc[step.soil_change.abs().ge(1),['local_time','soil_pct','soil_raw','soil_change','adc_change','temperature_change','humidity_change','pump_on','tank_ok','boot_id']].to_csv(P/'w05-raw-steps-over1pp.csv',index=False)
fig,axes=plt.subplots(3,1,figsize=(10,7),sharex=True)
for ax,col,label in zip(axes,['soil_pct','temperature_c','humidity_pct'],['Relative soil (%)','Air temperature (C)','Air humidity (%)']):
 ax.plot(raw.timestamp,raw[col],linewidth=.9);ax.set_ylabel(label);ax.grid(alpha=.25)
 ax.axvspan(pd.Timestamp('2026-11-15T14:33+07:00'),pd.Timestamp('2026-11-15T16:32+07:00'),alpha=.12,color='orange')
import matplotlib.dates as dates
axes[-1].xaxis.set_major_formatter(dates.DateFormatter('%H:%M',tz=raw.timestamp.dt.tz));axes[-1].set_xlabel('15 Nov 2026, UTC+7; shading = union of flagged 60-min windows')
fig.tight_layout();fig.savefig(D/'w05-context.png',dpi=170);plt.close(fig)
ct=cov.groupby(['soil_bin','horizon']).n.sum().unstack().reindex(['[0,5)','[5,10)','[10,20)','[20,40)','[40,60)','[60,100]']).fillna(0).astype(int)
noise=v.groupby('session').agg(blocks=('n','size'),median_residual_SD_ADC=('residual_sd_adc','median'),median_p95_abs_residual_ADC=('residual_p95_abs_adc','median')).reset_index()
forward=m.query('mode=="forward" and group=="overall"')
phase=m.query('mode=="forward" and group=="phase" and model=="ridge_blend"')
summary=s.query('mode=="forward"')[['horizon','model','cycles','mae_cycle_mean','mae_cycle_sd','skill_cycle_mean','skill_cycle_sd','worst_cycle_skill']]
loco=s.query('mode=="loco_retrospective"')[['horizon','model','cycles','mae_cycle_mean','mae_cycle_sd','skill_cycle_mean','skill_cycle_sd','worst_cycle_skill']]
text='''# Kiểm định W05 và thực nghiệm mô hình ít tham số — 21/12/2026

## Kết luận và phạm vi

Hoàn tất kiểm định offline, thống kê độ phủ và thử nghiệm có đối chứng trên dữ liệu đã lưu. Hàm mũ hai tham số không cải thiện ổn định. Ridge pha trộn cải thiện trung bình trên ba lượt tiến theo thời gian nhưng vẫn kém ở R4/30 phút và nhiều pha đầu sau tưới. Không đủ bằng chứng thay Persistence. Không thay backend, firmware, raw, cơ sở dữ liệu, mô hình triển khai hoặc quyền bơm.

W11-R6 được người dùng xác nhận đang thu. Không đọc dữ liệu phiên này, không dùng để fit/chọn tham số. Vai trò dự kiến: validation bổ sung sau kiểm định. W12 vẫn dành cho kiểm thử độc lập sau khi có ứng viên và protocol được chốt. Không tự đổi tên R6 thành W12.

## 1. W05: đối chiếu nhận định với bằng chứng

Các dự báo đã lưu của thí nghiệm delta 16/11 được đánh giá lại, không fit bằng W05. Phân nhóm theo soil tại thời điểm dự báo, không dùng giá trị tương lai để xếp nhóm. Tỷ trọng sai số là tổng sai số tuyệt đối của nhóm chia tổng sai số tuyệt đối trên cùng horizon. Các cửa sổ chồng lấn nên không phải 103 sự kiện độc lập.

'''+md(b[b.model.eq('persistence')][['horizon','soil_bin','n','window_pct','mae','error_share_pct']])+'''

Ngưỡng điều tra cố định: soil hiện tại <5 và tăng >=3 điểm trong 30/60 phút. Có 30 cửa sổ 30 phút (hợp khoảng 15:03–16:02) và 60 cửa sổ 60 phút (14:33–16:32), giờ Việt Nam ngày 15/11. Tăng lớn nhất trong cửa sổ là 6,1031 và 6,2337 điểm. Đây là lát cắt chẩn đoán, không phải quy tắc loại tự động cho các phiên khác.

Toàn phiên: 927 mẫu, một boot, toàn bộ mode=OFF/pump_on=false. Từ cực tiểu lúc 15:28:42 (ADC2460, soil3,329%) tới cực đại sau đó lúc 18:39:13 (ADC2338, soil11,292%) tăng 7,963 điểm. Khoảng dài này khác mức tăng 6,2 điểm trong một cửa sổ 60 phút. Nhiệt độ hai đầu 31,7→31,5°C, RH69,7→71,7%. Hồ sơ người dùng xác nhận không tưới thêm trong W05.

![Đối chiếu W05](w05-context.png)

Bước nhảy rõ nhất ở telemetry lúc15:33:12: soil tăng4,8956điểm, ADC giảm75 mã so với mẫu trước; nhiệt độ tăng0,1°C, RHkhông đổi, pump_on=false và boot không đổi. Đến15:33:41 soil tăng thêm1,1097điểm. Chưa có bằng chứng thao tác vật lý để giải thích; chi tiết ở w05-raw-steps-over1pp.csv.

Tương quan Pearson giữa thay đổi soil và thay đổi nhiệt độ với lag1/5/30/60 phút chỉ khoảng 0,027–0,074. Đây không phải kiểm định bác bỏ mọi ảnh hưởng nhiệt; độ trễ, độ phân giải và một phiên quan sát hạn chế kết luận. Không tìm thấy bằng chứng xác định nguyên nhân trong các nguồn đã lưu. Chưa có phép đo nước rò, ẩm chuẩn hay nhiệt độ bản thân đầu dò; giữ nhãn “biến động chưa rõ nguyên nhân”. Không thêm bù nhiệt dựa riêng vào tương quan, không sửa raw và không loại cửa sổ chỉ vì model sai.

W04/W05 được ghi nhận là development/diagnostic từ lần nghiên cứu này; kết quả và nhãn holdout lịch sử giữ nguyên để truy xuất. Không dùng lại chúng làm test chưa nhìn thấy.

## 2. Độ phủ dữ liệu thực sự dùng được

Nguồn: các minute-frame đã kiểm định của W01–W03, W08-R1, W09, W10, R1, R2, R3, R4. Sáu nhóm chu kỳ vật lý: C1, C3, C4, R1, R2–R3, R4. R2/R3 là một chu kỳ; không tách hai nhóm để tăng cỡ mẫu độc lập. W06/W07 thiếu lịch sử, W08 lỗi, W11 có lỗi và thay vị trí, R5/wet-check chỉ phục vụ kiểm tra cảm biến: không đưa thêm vào fit trong nghiên cứu này.

Tái sử dụng cửa sổ v4: lịch sử60 phút liên tục, nhãn30/60 phút, không qua tưới/gap/quarantine, không nội suy. Vẫn yêu cầu đủ đặc trưng ánh sáng để so sánh cùng hàng với v4 mặc dù model mới không dùng ánh sáng; điều này có thể làm giảm độ phủ. “0–2h” ở đây không đại diện toàn bộ giờ đầu sau tưới.

'''+md(ct.reset_index())+'''

Tổng 5.506/5.131 cửa sổ trên sáu chu kỳ; đây là kho cửa sổ phát triển, không phải cỡ mẫu kiểm thử độc lập hay số hàng training của mỗi fold. Vùng20–60 đã có dữ liệu, vùng60–100 chưa có cửa sổ hợp lệ trong chính sách này. Không vì thiếu vùng cao mà tưới quá nhu cầu cây.

## 3. ADC và độ dao động quan sát

2511−979=1532, vì vậy 1 điểm soil tương ứng15,32 mã ADC trong vùng tuyến tính. Cải thiện MAE1,4411→1,4223 tương đương0,288 mã ADC, nhưng trung bình nhỏ hơn1 mã không tự chứng minh vô nghĩa thống kê.

Tính residual sau bỏ xu hướng tuyến tính riêng trong block10 phút, ít nhất15 mẫu, không gap>45 giây. R5: người dùng xác nhận không tác động; wet-check: chỉ phần trước tưới22:26:35. Đây là biến thiên quan sát, bao gồm nhiễu, trôi và thay đổi đất, không phải đo chuẩn độ chính xác hay phép xác lập dung sai tương đương.

'''+md(noise)+'''

R5 SD residual trung vị2,992ADC≈0,195điểm; wet-check2,209ADC≈0,144điểm. Chỉ ở vùng khô, ít block; không suy rộng sang đất ướt hoặc thời gian60 phút. Chưa khóa dung sai “không kém hơn” từ các con số này. Cần phép đo lặp ổn định và đối chứng phù hợp nếu muốn tuyên bố tương đương theo độ bất định cảm biến.

## 4. Thực nghiệm có giới hạn và chống rò rỉ

Protocol được ghi và băm trước khi chạy. Hàm mũ b+(soil−b)exp(−h/τ): b trong0–100, τ trong5–10080 phút, fit riêng mỗi horizon bằng bình phương tối thiểu trọng số bằng nhau giữa chu kỳ. Đây là mô hình hồi quy về nền thực nghiệm; khi soil<b mô hình cho tăng, không phải mô hình vật lý đã được xác nhận. Giữ phiên bản này để báo cáo kết quả bất lợi, không tiếp tục sửa tham số dựa vào outer-fold.

Ridge dùng cấu hình v4 long_control_a1000_uniform. Với mỗi outer-fold, λ∈{0;0,25;0,5;0,75;1} được chọn theo MAE trên chu kỳ training cuối, fit trên các chu kỳ trước đó; hòa chọn λ nhỏ hơn. Sau chọn λ, fit lại toàn bộ training của outer-fold. Không dùng outer test chọn λ. Chỉ số đánh giá và clipping0–100 thống nhất.

Ba lượt forward: train các chu kỳ trước R1→đánh giáR1; bổ sungR1→R2–R3; bổ sungR2–R3→R4. Có kiểm tra nhãn training kết thúc trước đầu lịch sử test. Bổ sung LOCO sáu chu kỳ chỉ để phân tích độ nhạy hồi cứu: có thể train trên chu kỳ tương lai so với chu kỳ bị giữ lại, nên không phải kiểm thử tiến theo thời gian.

## 5. Kết quả forward

Skill=100×(1−MAE_model/MAE_Persistence). Trung bình và SD là giữa các chu kỳ (ddof=1), không tính hàng chồng lấn như thí nghiệm độc lập; không phải khoảng tin cậy. Trung bình skill khác tỷ lệ của hai MAE trung bình.

'''+md(summary)+'''

Ridge blend giảm tác hại R4/30 phút từ−13,26% xuống−5,14%, nhưng chưa hết suy giảm. 60 phút có skill trung bình11,28%, song R4 chỉ+1,64%; không đạt mức cải thiện rõ trên mọi chu kỳ. Hàm mũ blend quay về Persistence ở R2–R3 và R4 vì inner-validation chọn λ=0.

### MAE/RMSE/Bias/N theo chu kỳ

'''+md(forward[['horizon','cycle','model','n','mae','rmse','bias','skill_pct']])+'''

### Theo pha của Ridge blend

'''+md(phase[['horizon','cycle','stratum','n','mae','rmse','bias','skill_pct']])+'''

## 6. LOCO hồi cứu, sáu chu kỳ

'''+md(loco)+'''

Kết quả LOCO không ổn định và không thay thế forward. Sáu chu kỳ ít, cùng cây/chậu/cảm biến; không suy rộng sang cây khác. Toàn bộ phân tầng theo soil, pha, MAE/RMSE/Bias và N ở metrics.csv, không chỉ trình bày các hàng có lợi.

## 7. Khóa nghiên cứu và W11-R6

Bốn artifact đối chứng cuối (Ridge blend và hàm mũ blend, mỗi loại hai horizon) fit trên dữ liệu cũ đã lưu trong frozen-research cùng frozen.json, checksum, phiên bản thư viện và λ chọn trên inner-validation. Chúng chưa được duyệt triển khai và không ghi đè model đang chạy. Không có ứng viên được tuyên bố vượt toàn bộ tiêu chí. can_trigger_pump=false; SG_AI_COMMANDS_ENABLED=false.

Trong lúc R6 thu: giữ đầu dò cố định, giữ nguồn/mạng, chỉ tưới khi cây cần, ghi mọi lần tưới hoặc sự cố. Không cần bắt đầu lại. Lần tưới đẫm20/12 khoảng09–10h là thông tin ước lượng do người dùng cung cấp; lượng chưa đo. Chưa xác minh từ DB rằng đây là mốc trước phiên R6; không tự điền giờ chính xác hoặc suy giờ tưới từ soil tăng.

Sau khi em kết thúc R6: xuất snapshot chỉ đọc, đối soát sự kiện, kiểm tra mã hiệu chuẩn/ADC/gap, phân đoạn và áp dụng protocol đã khóa. Nếu lịch sử tưới chỉ biết khoảng giờ, giữ khoảng bất định và báo phân tích độ nhạy theo hai đầu mốc; không chọn mốc cho sai số đẹp. Nếu không đủ điều kiện, giữ phiên ở vai trò kiểm tra cảm biến/coverage. R6 không tự trở thành W12. Không yêu cầu tưới thêm chỉ để lấp bin.

## 8. Kiểm thử, tái lập và giới hạn

9 kiểm thử offline đạt: nguồn bất biến, chu kỳ không trùng, purge thời gian, λ chọn bằng inner-validation, số liệu tính lại từ dự báo, hợp đồng hàm mũ, không đọc R6/W12, quyền bơm false. Đây không phải nghiệm thu phần cứng hoặc kiểm thử Backend. Input/output manifests lưu checksum. Thực nghiệm tạo đầu ra riêng và từ chối ghi đè kết quả đã có.

Lệnh từ gốc repo: `.venv-ai/bin/python tools/study_decay_20261221.py`, sau đó `tools/freeze_decay_study.py`, `tools/report_decay_study.py`; muốn chạy lại phải dùng thư mục output mới trong bản sao script/protocol có phiên bản. Kiểm tra: `.venv-ai/bin/python -m unittest discover -s tools/tests -p test_decay_study.py -v`.

Không có dữ liệu mới giả lập, không đổi nhãn lỗi để tăng điểm, không mở quyền bơm. Còn thiếu nguyên nhân W05, độ bất định cảm biến đủ tin cậy, dữ liệu sạch pha ẩm cao/giờ đầu sau tưới, kiểm thử độc lập W12 và nghiệm thu phần cứng.
'''
(D/'README.md').write_text(text)
(P/'coverage-table.csv').write_text(ct.to_csv())
noise.to_csv(P/'variability-summary.csv',index=False)
print(D/'README.md')
