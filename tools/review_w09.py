from pathlib import Path
import json,hashlib,sys,zipfile
import pandas as pd,numpy as np
sys.path[:0]=['ai','tools']
from smart_green_ai.features import supervised
from smart_green_ai.light_features import light_supervised
from smart_green_ai.final_experiment import score
p=Path('datasets/w09');q=json.loads((p/'quality.json').read_text());rows=pd.read_json(p/'telemetry.jsonl',lines=True);times=pd.to_datetime(rows.timestamp,utc=True);delta=rows.soil_pct.diff();suspect=rows.loc[delta.abs()>10,['timestamp','soil_pct','soil_raw']].copy();suspect['change_pp']=delta[delta.abs()>10]
review={'user_confirmation':'User confirmed no watering, probe/pot/wiring/float intervention or manual reset during W09, including flagged times.','source':'conversation after audit','fault_cause':'unresolved; no physical cause established','suspect_changes':suspect.to_dict('records'),'policy':'Quarantine derived data from 2026-11-25T12:49:00Z (19:49 Vietnam, beginning of minute of first jump) to end; no raw deletion. Earlier segment remains development candidate, not independent holdout.','excluded_from_training_until_resolved':True}
(p/'incident-review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2,default=str)+'\n')
minutes=pd.read_csv(p/'minutes.csv');cut=pd.Timestamp('2026-11-25T12:49:00Z');mask=pd.to_datetime(minutes.timestamp,utc=True)>=cut
minutes.loc[mask,'soil_pct']=np.nan;minutes.loc[mask,'excluded_reason']='quarantined_unexplained_soil_step';minutes.to_csv(p/'minutes-conservative.csv',index=False)
counts={};metrics=[]
for h in (30,60):
 r,_=light_supervised(minutes,h);counts[str(h)]={'control':len(supervised(minutes,h)[0]),'light':len(r),'light_no_saturation':len(light_supervised(minutes,h,True)[0])}
 pred=pd.read_csv(p/f'development-predictions-{h}.csv');filtered=pred[pd.to_datetime(pred.timestamp,utc=True).isin(r.index)]
 assert len(filtered)==len(r)
 for model in pred.columns[3:]:metrics.append({'horizon':h,'model':model,**score(filtered.actual.to_numpy(),filtered[model].to_numpy())})
pd.DataFrame(metrics).to_csv(p/'development-metrics-conservative.csv',index=False)
q['technical_valid_percent_not_physical_verification']=q.pop('valid_percent', q.get('technical_valid_percent_not_physical_verification'));q['confirmed_no_intervention']=True;q['analysis_disposition']='CONDITIONAL: unexplained soil steps; conservative pre-19:49 subset only for development candidate';q['conservative_windows']=counts;q['quarantined_minutes']=int(mask.sum());(p/'quality.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/smart-green-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(4,1,figsize=(12,9),sharex=True)
t=times.dt.tz_convert('Asia/Ho_Chi_Minh')
for a,col,label in zip(ax,['soil_pct','soil_raw','temperature_c','light_raw'],['Soil relative (%)','Soil ADC','Temperature (C)','Light ADC (not lux)']):
 a.plot(t,rows[col],lw=.8);a.set_ylabel(label);a.grid(alpha=.25);a.axvspan(cut.tz_convert('Asia/Ho_Chi_Minh'),t.iloc[-1],color='orange',alpha=.15)
ax[0].set_title('W09 real telemetry — shaded: quarantined pending cause verification')
import matplotlib.dates as md
ax[-1].xaxis.set_major_formatter(md.DateFormatter('%H:%M',tz=t.dt.tz));ax[-1].set_xlabel('25 Nov 2026 — Vietnam UTC+07')
fig.tight_layout();fig.savefig(p/'sensor-quality.png',dpi=160);plt.close(fig)
def table(df):
 return '| '+' | '.join(df.columns)+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(f'{x:.3f}' if isinstance(x,float) else str(x) for x in r)+' |' for r in df.itertuples(index=False,name=None))
full=pd.read_csv(p/'development-metrics.csv');con=pd.DataFrame(metrics)
report=f'''# W09 — Kiểm định và định hướng AI

## Kết luận: CẦN ĐỐI SOÁT CHẤT LƯỢNG VẬT LÝ

Phiên đã đóng và dữ liệu lưu đầy đủ. Không đủ cơ sở gọi toàn bộ W09 là dữ liệu đất khô tự nhiên sạch: ba bước nhảy đất lớn xảy ra khi người dùng xác nhận không tác động. Không thay mô hình triển khai, không huấn luyện lại. AI vẫn can_trigger_pump=false; cấu hình SG_AI_COMMANDS_ENABLED=false được kiểm tra từ nguồn cấu hình.

## Dữ liệu gốc

- Session4b15d40d66258a2268678facbb8d99d4, revision6, active0; không còn phiên mở tại snapshot.
- Bắt đầu10:35:15, kết thúc22:35:29 ngày25/11/2026, **12 giờ00 phút14 giây**.
- Lần tưới trước phiên15:58:09 ngày24/11/**2026**; DB hiện tại đúng năm, không dùng mốc2016. history_complete=true, không có events/unknown_intervals/observations; người dùng xác nhận không thao tác.
- **1440 bản ghi**,1 boot, calibrationsoil-2511-979 toàn bộ; sample_seq46–1485 liên tục.
- Mẫu đầu đo10:35:27, nhận10:35:29.510532; mẫu cuối đo22:34:59, nhận22:35:02.013209. Thời gian đo thực tế11 giờ59 phút32 giây.
- Mẫu đầu thật38.3812%, ADC1923; mẫu cuối39.29504%, ADC1909,32°C,RH66.1%,light2556,phao đủ nước,modeOFF. Số37.86% do người dùng ghi là quan sát đầu phiên, không phải mẫu đầu trong khoảng đã lưu.
- Min/max đất28.32898–45.56136%; ADC1813–2077. Đầu→cuối **+0.91384 điểm%**, không phải giảm đều.
- Nhiệt31.9–34.2°C,RH54–67.1%,light985–4095. Không có lux.
-0 ADCzero,0invalidsoil,0invalidair,0clock/storagefault,0trùng định danh/timestamp,0timestamp quay ngược,0reset phát hiện trong phiên,0gaps>90s. Nhịp đo trung vị30s.
- **100% vượt kiểm tra cờ/miền số**, KHÔNG đồng nghĩa100% chính xác vật lý. Có79 mẫu ánh sáng bão hòa4095, giữ nguyên và thống kê độ nhạy.
- Bộ đếm telemetry_failures55→211:156lần tăng bộ đếm lỗi gửi; không được gọi là156mẫu mất. Sequence đầy đủ, không thấy mất bản ghi trong phiên. Không kết luận mạng không có lỗi.
- Mẫu trước phiên nhận10:35:00.088010; không ghép dữ liệu trước phiên để lấp lịch sử. Phút10:35không đầy đủ coverage bị loại.
- ModeOFF/pumpOFF toàn bộ; không có command hay watering_event thiết bị trong phiên. Tưới tay không thể bị loại trừ chỉ bằng điều này; xác nhận người thực nghiệm đã được lưu riêng.

## Sự cố và quyết định xử lý

| Giờ Việt Nam | Biến động liên tiếp |
|---|---|
|19:49:59|+17.10183điểm% lên45.56136%|
|20:03:29|−11.29243điểm% xuống30.87467%|
|21:16:30|+12.66318điểm% lên42.36292%|

Không có tưới/di chuyển được xác nhận tại các mốc này; không có reset đồng thời trong telemetry. Chưa biết nguyên nhân cảm biến, tiếp xúc, nguồn hay đọc ADC. Ngưỡng cảnh báo20điểm% trước đây bỏ sót các bước nhảy này; không dùng việc thiếu cảnh báo làm bằng chứng bình thường.

Giữ nguyên telemetry-raw.jsonl,telemetry.jsonl,journal.json. Bản minutes-conservative.csv tạm loại từ19:49đến hết phiên ({int(mask.sum())}phút). Đây là chính sách phân tích bảo thủ sau phát hiện chất lượng, không phải bằng chứng mọi mẫu trong đoạn đó đều hỏng. Đoạn trước19:49là ứng viên phát triển; độ chính xác vật lý chưa được xác nhận bằng cảm biến tham chiếu. Không tự thêm sự kiện tưới hoặc sửa hiệu chuẩn để khớp dữ liệu.

## Cửa sổ AI

| Phạm vi |30 phút|60 phút|
|---|---:|---:|
|Toàn phiên, chỉ điều kiện kỹ thuật|674|644|
|Trước19:49, không qua vùng cách ly|{counts['30']['control']}|{counts['60']['control']}|
|Trước19:49, thêm loại bão hòa ánh sáng trong lịch sử|{counts['30']['light_no_saturation']}|{counts['60']['light_no_saturation']}|

Phút đã đóng, median;16phút lịch sử đầy đủ và đủ nhãn tương lai. Không nội suy, không nối W08-R1vớiW09 qua đêm. Cửa sổ chồng lấn không phải các quan sát độc lập. Các counts dựa trên nhật ký đã lưu và xác nhận không tưới.

## Đóng góp của W09 và vai trò dữ liệu

Vai trò W09 được ghi trước khi tính metrics trong protocol.json: development/training candidate, **cùng chu kỳ với phần sau lần tưới cuối W08-R1**. Không gọi W09 là holdout độc lập mới.

Toàn bộ cửa sổ W09 có độ ẩm hiện tại ngoài miền độ ẩm trainW01–W03 của các artifact đang kiểm tra. W09 bổ sung vùng28–46%, diễn biến ban ngày–ban đêm và xu hướng có cả tăng/giảm. Tuy nhiên đoạn nhảy chưa rõ nguyên nhân không được dùng để tạo nhãn học máy. Giá trị thực tế là mở rộng coverage và phát hiện vấn đề phép đo, chưa phải chứng minh mô hình cải thiện sau huấn luyện.

W06/W07 có1237/868mẫu nhưng0cửa sổ pipeline do thiếu mốc tưới trước phiên. R1có962mẫu,338/253cửa sổ sau đối soát di chuyển đầu dò. W09có lịch sử tưới rõ và nhiều cửa sổ hơn, nhưng có các bước nhảy không giải thích được nên không được coi tốt hơn chỉ nhờ số lượng.

|Dataset|Vai trò|
|---|---|
|W01–W03|Chu kỳC1, train lịch sử; validation trước đây cùng chu kỳ có hạn chế|
|W04–W05|Chu kỳC2, kết quả kiểm thử lịch sử đã xem; không còn là test mới để chọn lại|
|W06–W07|Giữ raw, thiếu lịch sử tưới nên không đủ điều kiện pipeline hiện tại|
|W08|Cách ly vì lỗi ADC và lịch sử chưa đủ|
|W08-R1 + W09|Nhóm phát triển cùng chu kỳ sau tưới24/11; chỉ dùng đoạn qua kiểm định|
|W10|Chu kỳ tưới mới cho train|
|W11|Chu kỳ khác cho validation/chọn mô hình|
|W12|Chu kỳ tương lai sau khi freeze, test cuối; không chỉnh theo kết quả|

## Chẩn đoán mô hình đóng băng — KHÔNG huấn luyện/chọn mô hình

Tái sử dụng artifact đã fitW01–W03, hash được kiểm tra. Thêm baseline ngoại suy tuyến tính15phút, không fit. Metrics dưới đây là chẩn đoán trên dữ liệu phát triển. Bảng toàn phiên giữ cả bất thường, không dùng để promote:

'''+table(full[['horizon','model','n','mae','rmse','mae_improvement_pct','rmse_improvement_pct']])+'''

Độ nhạy trên đoạn trước19:49, sau quyết định loại theo chất lượng (không phải holdout mới):

'''+table(con[['horizon','model','n','mae','rmse']])+'''

MAE/RMSE đơn vị điểm% độ ẩm tương đối. Mức cải thiện dương là tốt hơnPersistence. Không chọn mô hình chỉ theo MAE khi RMSE xấu hơn. Bảng theo mức ẩm nằm trong development-moisture-bins.csv (toàn phiên, gồm đoạn chưa rõ nguyên nhân). Không có giai đoạn tưới trongW09 để báo sai số đáp ứng tưới. Không thể kết luận bổ sungW09 làm giảm sai số mô hình vì chưa fit lại và chưa có chu kỳ kiểm thử mới.

## Đặc trưng và phần còn thiếu

Giữsoil hiện tại/lag5/15/slope15,nhiệt,RH,thời gian từ tưới,giờ trong ngày; so sánh ánh sángADC/lag/mean/slope có và không ánh sáng. Ánh sáng4095là bão hòa, khônglux. Không tự điền lượng nước; chưa thêm volume làm đặc trưng vì lượng đo ít và nhiều lịch sử không rõ. Chưa thêm nhiều đặc trưng/độ phức tạp khi dữ liệu chu kỳ độc lập còn ít.

Thiếu: nguyên nhân bước nhảy đất, kiểm chứng độ lặp lại cảm biến, thêm chu kỳ tưới–khô độc lập, nhiều vùng độ ẩm với lịch sử đầy đủ, và test tương lai chưa sử dụng chọn mô hình. Chưa đo lại độ trễ phao hoặc kiểm thử phần cứng bằng audit này.

## Cách thu W10–W12

1. TrướcW10: cố định đầu nối và đầu dò, quan sátADC khi không tác động. Nếu tái xuất bước nhảy, lưuSerialMonitor và giờDashboard; xử lý phép đo trước khi tiếp tục huấn luyện. Kiểm tra/chỉnh dây khi không thu; ghi nhận mọi thay đổi. Không đổi mã hiệu chuẩn nếu chưa hiệu chuẩn lại.
2. W10: bắt đầu trước lần tưới thực tế khi cây cần nước; cố gắng có30–60phút nền ổn định nếu phù hợp chăm cây. Ghi giờ/khối lượng hoặc thể tích nước đo, tưới tay, AUTO OFF. Tiếp tục12–24giờ hoặc lâu hơn theo chu kỳ thực tế. Không tưới chỉ để tạo sự kiện hoặc cố làm cây khô.
3. W11: một chu kỳ tưới mới khácW10, điều kiện chăm cây bình thường. Dùng chọn biến thể, tham số và quy tắc xử lý. Nhiều phiên trong cùng chu kỳ vẫn thuộc một nhóm; không randomsplit.
4. SauW11: freeze danh sáchfeatures,preprocessing,model,hyperparameters và tiêu chí soPersistence30/60. Có thểfit lại trên toàn bộ development đã qua kiểm định, không chạmW12.
5. W12: chu kỳ mới saufreeze, không xem nhãn để sửa mô hình. BáoMAE,RMSE,n và theo giai đoạn. Một chu kỳ mới chỉ là bằng chứng ban đầu; cần thêm chu kỳ để khẳng định ổn định. Nếu tinh chỉnh theoW12, cần test mới.

GiữPersistence triển khai; AI không có quyền bơm. Không thay Dashboard, firmware, AUTO hoặc dữ liệu các phiên cũ trong lần xử lý này.

## Tệp và khả năng tái lập

Nguồn snapshot chỉ đọc:artifacts/w09-audit-20261125/database-snapshot.json. tools/audit_w09.py xuất dataset và chẩn đoán đóng băng. Dataset gồm telemetry nguyên gốc/chuẩn hóa,session/revisions,journal,quality,provenance,protocol,incident-review,minutes gốc/phân tích bảo thủ,metrics/predictions và sensor-quality.png. verify.py kiểm tra hash,định danh,sequence và cửa sổ bảo thủ. Không sửaDB và không tạo dữ liệu giả.
'''
(p/'README.md').write_text(report)
print(counts)
