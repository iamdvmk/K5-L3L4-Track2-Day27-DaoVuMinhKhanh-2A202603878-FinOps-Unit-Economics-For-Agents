# Bài làm Ngày 27 · FinOps

Họ tên:
Mã sinh viên:

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Per call B (Haiku) rẻ hơn A (Sonnet) 20 lần ($0.0005 so với $0.0100). Per resolved ticket B đắt A hơn khoảng 3.9 lần ($0.6486 so với $0.1652). Phần lớn cost của B đến từ human escalation: 30 ticket × $1.50 = $45, trong tổng khoảng $45.4 (≈99%). Token chỉ chiếm khoảng $0.2.
2. Gọi h là chi phí escalation cho mỗi ticket:
Tổng cost của A = 100 × (3 × 0.01 + 0.002) + 8h = 3.2 + 8h, chia cho 92 ticket resolved.
Tổng cost của B = 100 × (4 × 0.0005 + 0.002) + 30h = 0.4 + 30h, chia cho 70 ticket resolved.
Để A và B có cost per resolved ticket bằng nhau thì ta có phương trình:
(3.2 + 8h)/92 = (0.4 + 30h)/70 => h ≈ $0.085. 
Vậy chỉ cần escalation hơn khoảng $0.085 là Haiku sẽ thua Sonnet về per resolved ticket.
3. "Per token" hay "requests served" chỉ đo phần đầu vào mà các chỉ số này lại bỏ qua tỉ lệ giải quyết, số call mỗi ticket (retry) và chi phí người xử lý ticket thất bại. Kết quả là đội vận hành có thể chuyển sang model rẻ hơn per call trong khi tổng chi phí cho mỗi kết quả thực tế lại tăng gấp vài lần. Bài 1 là ví dụ: rẻ hơn 20× per call nhưng đắt hơn 3.9× per resolved ticket.

## Bài 2 · Visibility & attribution

1. Tenant tốn nhất là acme với $0.132, chiếm 40.8% spend prod. Tuy vậy còn 8.3% ($0.027, request req-012) không xác định được tenant, vì log này thiếu cả tag tenant lẫn team_id. Khoản này lớn hơn khoảng cách giữa acme và lawfirm ($0.016): nếu req-012 thuộc lawfirm thì lawfirm ($0.143) sẽ vượt acme. Vì vậy chưa thể khẳng định chắc acme là tenant tốn nhất. Thứ hạng của startup_x thì không đổi, vì nó kém lawfirm $0.067. Ngoài ra req-010 chỉ được tính cho lawfirm nhờ fallback sang team_id. Báo cáo cần ghi rõ phần sai số này.
2. Luật gateway đề xuất:
- Ở môi trường env:prod, từ chối (HTTP 400) request thiếu user_id, feature hoặc model.
- Tự điền tenant từ API key hoặc virtual key, vì key đã gắn với team, thay vì bắt client tự gửi.
- Để tránh chặn nhầm request hợp lệ, chạy chế độ log-only/warn 1–2 tuần trước rồi mới bật enforce.
- Môi trường dev/staging chỉ cảnh báo, không chặn.
- Có thể dùng một tag mặc định như feature:unknown cho client cũ trong thời gian chuyển đổi.
3. Nên bắt đầu bằng showback, vì dữ liệu chưa sạch (còn 5.8% thiếu tag, 8.3% không có tenant). Nếu tính tiền thật cho tenant ngay, việc phân bổ sai sẽ gây tranh chấp. Rủi ro của showback là các tenant không có động lực giảm chi phí vì không phải trả tiền thật. Cách xử lý là đặt mốc chuyển sang chargeback khi untagged_share xuống dưới khoảng 1%.

## Bài 3 · Routing & cascade theo Pareto

1. Chọn ngưỡng 0.6, với resolution 90.5% và $0.00199/resolved. So với gọi thẳng Sonnet ($0.00819), mức tiết kiệm là ≈ 75.7%. Đổi lại, resolution giảm từ 98.3% xuống 90.5%.
2. Khi human_cost_usd = 1.5 thì ngưỡng tối ưu nhảy lên 1.0, tức escalate toàn bộ ticket. Mỗi ticket thất bại tốn $1.50, gấp khoảng 190–3000 lần cost token (≈ $0.0005–0.008). Vì vậy tối ưu chi phí lúc này đồng nghĩa với tối đa resolution: cost per resolved giảm dần khi ngưỡng tăng, từ $0.334 ở ngưỡng 0.0 xuống $0.0345 ở ngưỡng 1.0. Đáng chú ý là ngay cả ngưỡng 1.0 ($0.0345) vẫn đắt hơn gọi thẳng Sonnet ($0.0341). Vậy khi chi phí người cao, lựa chọn tốt nhất là bỏ cascade và dùng Sonnet trực tiếp.
3. Cascade đắt hơn gọi thẳng Sonnet ở ngưỡng 1.0, cost là $0.00860 so với $0.00819 của Sonnet. Ở ngưỡng này 100% ticket bị escalate, nên ticket nào cũng trả cả hai lần call (Haiku + Sonnet) mà resolution vẫn chỉ bằng Sonnet (98.3%). Phần trả cho Haiku thành chi phí thừa, khoảng 5%. Ở ngưỡng 0.9, escalation là 70.7% và cost vẫn rẻ hơn ($0.00620). Như vậy cascade chỉ có lời khi đủ nhiều ticket dừng lại ở Haiku.
4. Cần kiểm tra thêm trước khi đưa vào production:
- Calibration của confidence trên dữ liệu thật: confidence 0.6 có thực sự tương ứng với khả năng trả lời đúng không.
- Phân bố ticket thật: tỉ lệ ticket dễ/khó có giống tỉ lệ 70/30 của dữ liệu giả lập không. Nếu phân bố lệch, ngưỡng tối ưu sẽ khác.
- Resolution theo từng loại ticket: 90.5% trung bình có thể che giấu một nhóm quan trọng (hoàn tiền, khiếu nại) bị kém hẳn.
- Latency: ticket bị escalate phải chờ hai lần call, nên cần đo p95 latency và TTFT. Bài 7 sẽ kiểm phần này.
- Khoảng tin cậy: 90.5% chỉ cách gate 90% có 0.5 điểm. Với 1000 mẫu, sai số khoảng ±1.8%, nên ngưỡng này đang rất sát gate. Cân nhắc chọn 0.7 (93.8%) để có biên an toàn.
- Triển khai an toàn: chạy shadow hoặc canary trước, sau đó theo dõi liên tục sau khi ship.

## Bài 4 · Prompt caching

1. Hit rate hoà vốn với TTL 5 phút là 20.8% còn TTL 1 giờ là 51.3%. TTL 1h có write premium gấp 2.0 lần giá input (so với 1.25 lần của TTL 5 phút), nên cần hit nhiều hơn mới có lời. Chỉ nên trả thêm cho TTL 1h khi traffic thưa: các request dùng chung prefix cách nhau hơn 5 phút nhưng dưới 1 giờ (ví dụ ban đêm, tenant nhỏ, batch job chạy rải rác). Khi đó TTL 5 phút hết hạn liên tục, hit rate thấp. Điều kiện cụ thể: hit rate thực đo được với TTL 1h phải vượt 51.3%, và chi phí kỳ vọng phải thấp hơn so với TTL 5m, tức là h₁·0.05 + (1−h₁)·2.0 < h₅·0.05 + (1−h₅)·1.25.
2. "Order ID lên đầu" làm hit rate gần về 0 là vì prefix cache chỉ khớp được từ đầu prompt. Khi order ID nằm đầu, mỗi đơn hàng tạo ra một prefix khác nhau, nên cache key khác nhau, dù 8,000 token system/policy/tools phía sau giống hệt. Mọi đơn mới đều là miss, và mỗi miss vẫn ghi cache với giá 1.25 lần input. Bạn trả premium cho những bản ghi không bao giờ được đọc lại. Trong mô phỏng chỉ có 2 hit, đến từ A1 và B2 bị lặp lại. Với traffic thật, order ID hiếm khi lặp lại trong 5 phút, nên chi phí phần prefix gần bằng 1.25 lần so với không cache.
3. Tỉ trọng output sau khi cache: output = 500 × $10/MTok = $0.005, chiếm khoảng 50% của $0.01004 (trước khi cache chỉ khoảng 23%). Phần prefix còn $0.00464, nhưng trong đó $0.004 đến từ 20% miss (ghi 1.25 lần) và chỉ $0.00064 đến từ 80% hit. Các đòn bẩy tiếp theo:
- Giảm output token: đặt max_tokens, yêu cầu câu trả lời ngắn gọn hoặc dùng định dạng có cấu trúc.
- Tăng hit rate để bớt số lần ghi cache.
- Dùng Batch API (giảm 50%) cho các tác vụ không cần realtime.
- Dùng cascade sang model rẻ hơn (bài 3).
4. (tuỳ chọn) Bỏ qua

## Bài 5 · Semantic-cache trap

1. 
2. 
3. 
4. (tuỳ chọn)

## Bài 6 · Log sampling

1. 
2. 
3. 
4. 

## Bài 7 · Cut-validation gate

1. 
2. 
3. 
4. 
