# Bài làm Ngày 27 · FinOps

Họ tên: Đào Vũ Minh Khánh
Mã sinh viên: 2A202603878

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
2. "Order ID lên đầu" làm hit rate gần về 0 là vì prefix cache chỉ khớp được từ đầu prompt. Khi order ID nằm đầu, mỗi đơn hàng tạo ra một prefix khác nhau, nên cache key khác nhau, dù 8,000 token system/policy/tools phía sau giống hệt. Mọi đơn mới đều là miss, và mỗi miss vẫn ghi cache với giá 1.25 lần input. Hệ thống trả premium cho những bản ghi không bao giờ được đọc lại. Trong mô phỏng chỉ có 2 hit, đến từ A1 và B2 bị lặp lại. Với traffic thật, order ID hiếm khi lặp lại trong 5 phút, nên chi phí phần prefix gần bằng 1.25 lần so với không cache.
3. Tỉ trọng output sau khi cache: output = 500 × $10/MTok = $0.005, chiếm khoảng 50% của $0.01004 (trước khi cache chỉ khoảng 23%). Phần prefix còn $0.00464, nhưng trong đó $0.004 đến từ 20% miss (ghi 1.25 lần) và chỉ $0.00064 đến từ 80% hit. Các đòn bẩy tiếp theo:
- Giảm output token: đặt max_tokens, yêu cầu câu trả lời ngắn gọn hoặc dùng định dạng có cấu trúc.
- Tăng hit rate để bớt số lần ghi cache.
- Dùng Batch API (giảm 50%) cho các tác vụ không cần realtime.
- Dùng cascade sang model rẻ hơn (bài 3).
4. (tuỳ chọn) Bỏ qua

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0.85, false-hit rate là 88%: có 8 hit nhưng 7 hit trả sai đáp án, chỉ 1 hit đúng ("giao hàng chủ nhật"). Hậu quả cho khách hàng:
- Nhận trạng thái của đơn hàng khác, hoặc nhận nhầm thông tin hoàn tiền.
- Được báo mã SALE20 còn dùng được trong khi thực tế không dùng được.
- Nghiêm trọng nhất là khi khách hàng hỏi theo số điện thoại mà nhận về đơn hàng của một số điện thoại khác, tức là lộ dữ liệu cá nhân của người khác.
-> Sai theo kiểu này còn tệ hơn không trả lời, vì câu trả lời trông rất tự tin.
2. Tăng lên 0.95 thì false hit về 0, nhưng hit đúng cũng về 0 (0 hit), nên cache trở nên vô dụng. Nguyên nhân gốc là điểm của hai nhóm chồng lên nhau: near-miss nằm trong khoảng 0.83–0.93, paraphrase nằm trong khoảng 0.51–0.92. Near-miss chỉ khác 1–2 ký tự nên luôn có điểm rất cao. Vì vậy không có ngưỡng nào tách được hai nhóm. Bài toán cần thêm một tín hiệu khác ngoài similarity, ví dụ entity guard.
3. Entity guard chỉ bắt được khác biệt nằm ở các từ có chữ số. Nó bỏ sót:
- Phủ định: "có" và "không", "được" và "không được".
- Ngày tháng hoặc số viết bằng chữ: "thứ hai" và "thứ ba", "hôm qua" và "hôm nay", "hai món" và "ba món".
- Tên sản phẩm, màu sắc, địa điểm không có số: "áo đỏ" và "áo xanh", "Hà Nội" và "HCM".
- Câu hỏi phụ thuộc người hỏi mà không có entity, như "Đơn của tôi đang ở đâu?". Hai khách khác nhau hỏi câu giống hệt nhau vẫn cần hai đáp án khác nhau.
Cách khắc phục: scope cache theo user hoặc tenant, không cache câu hỏi có dữ liệu cá nhân hoặc dữ liệu động, và chỉ cache các câu FAQ tĩnh.
4. Đã đo với gemini-embedding-001. Embedding thật đẩy paraphrase lên 0.930–0.996 (trigram: 0.509–0.924), nên ở ngưỡng 0.85 hit đúng tăng từ 1 lên 8/8 và false-hit rate giảm từ 88% xuống 50%. Nhưng near-miss cũng tăng lên 0.860–0.950, và ở 0.85 cả 8/8 near-miss đều thành false hit (trigram: 7). Tỉ lệ giảm chỉ vì có thêm hit đúng; số khách nhận sai đáp án không giảm. Vì vậy bẫy nặng thêm theo nghĩa nguy hiểm hơn: hit rate trông đẹp (100% ở 0.85) khiến đội dễ tin cache, trong khi mọi câu hỏi chỉ khác mã đơn/số điện thoại đều bị trả nhầm.
Hai nhóm vẫn chồng nhau ở dải 0.930–0.950: near-miss "Hủy đơn #55501/#55510" đạt 0.950, cao hơn paraphrase "đổi trả hàng lỗi" (0.930). Ngưỡng 0.95 cho 0 false hit nhưng mất 3/8 paraphrase và nằm sát lưỡi dao (cặp "Hủy đơn" chỉ hụt ngưỡng ở chữ số thập phân thứ tư), nên không phải ngưỡng ổn định khi gặp dữ liệu thật.
Lời giải bền vững là kết hợp: embedding thật + entity guard ở ngưỡng 0.85–0.90 cho 8/8 paraphrase hit và 0 false hit. Embedding giúp nhận ra cùng ý, còn guard chặn khác biệt về mã số mà embedding không phân biệt được.

## Bài 6 · Log sampling

1. Volume giảm 5.9 lần (từ 50,000 xuống 8,538). Con số này thấp hơn mức 10–100 lần trong slide vì hai lý do:
- Khoảng 11% trace rơi vào nhóm phải giữ 100%: WARN 5%, chậm 3%, ERROR 2%, đắt 1%. Riêng nhóm này đã chiếm 2/3 số log giữ lại.
- Ngay cả với trace bình thường, policy 10% INFO / 1% DEBUG trên cơ cấu 6 INFO + 4 DEBUG chỉ giữ khoảng 6.4% log, tức giảm tối đa khoảng 15.6 lần.

Dữ liệu giả lập ở đây có tỉ lệ lỗi/chậm khá cao, cộng thêm mỗi trace chỉ có 10 log. Hệ thống thật thường có tỉ lệ lỗi thấp hơn nhiều và nhiều log DEBUG hơn, nên mới đạt được 10–100 lần.
2. Lí do dùng chung bucket(trace_id) là vì nếu tung đồng xu riêng cho từng log, mỗi trace chỉ còn lại vài bước rời rạc. Ta sẽ thấy bước 3 nhưng mất bước 2 và 4, nên không thể dựng lại agent loop: đã gọi tool gì, lặp lại bao nhiêu lần, chậm ở đâu. Dùng chung bucket thì một trace hoặc được giữ trọn (theo từng level), hoặc bị bỏ trọn. Cách này còn có tính tất định (deterministic): nhiều service khác nhau cùng ra một quyết định cho cùng một trace mà không cần trao đổi với nhau, và chạy lại thì kết quả vẫn giống hệt.
3. Head sampling bỏ sót gì: head sampling quyết định giữ hay bỏ ngay ở đầu request, khi chưa biết request đó sẽ chậm hơn 10 giây hay tốn hơn $1. Với tỉ lệ 10%, nó bỏ khoảng 90% trace chậm và trace đắt, trong khi đây chính là những trace đáng debug nhất: outlier cost, vòng lặp agent chạy mất kiểm soát, timeout. Tail sampling chờ trace kết thúc rồi mới quyết định, nên bắt được cả hai nhóm này. Đổi lại, tail sampling phải buffer toàn bộ trace trong lúc chờ.
4. Để thấy pattern của request bình thường mà không vỡ ngân sách:
- Giữ một tỉ lệ nhỏ trace bình thường trọn vẹn, gồm cả DEBUG. Thực ra policy hiện tại đã làm vậy với bucket < 1%. Có thể tăng lên 2–5% nhưng chỉ cho route hoặc feature cần debug.
- Hoặc tạm thời nâng tỉ lệ cho một tenant hoặc feature trong cửa sổ debug có thời hạn.
- Thay log chi tiết bằng metrics/aggregates (số bước, số tool call, phân phối latency) cho 100% request. Cách này rẻ hơn nhiều so với log.
- Đưa log sampled ra cold storage (S3) với giá rẻ, chỉ index khi cần. Lý do là chi phí index ($1.70/1M event) cao hơn chi phí ingest.
- Theo dõi lại chi phí bằng log_cost sau mỗi lần chỉnh policy.

## Bài 7 · Cut-validation gate

1. Rẻ nhất là 100% Haiku, rẻ hơn baseline 94% ($0.00049 so với $0.00819). Nó vẫn bị loại vì eval chỉ đạt 0.818, dưới mức tối thiểu 0.90, và giảm 0.102 so với baseline, gấp 5 lần mức cho phép (0.02). Latency của Haiku còn tốt hơn baseline, nhưng gate không đổi chất lượng lấy tiền. Kết quả này khớp với bài 1 và bài 3: Haiku giải quyết được ít ticket hơn, nên chi phí thật bị đẩy sang khâu người xử lý.
2. Scale-to-zero: trong 20 mẫu có 2 request (10%) gặp cold start, TTFT 8.9–9.3 giây. Vì vậy p95 TTFT = 8900 ms, gấp hơn 11 lần SLO 800 ms. Các cách giữ phần lớn khoản tiết kiệm (17%):
- Giữ 1 replica ấm (min replicas = 1) thay vì về 0 vào ban đêm. Chỉ tốn thêm một instance nhỏ nhưng loại bỏ hoàn toàn cold start.
- Fallback sang API (Sonnet) trong lúc instance self-hosted đang khởi động. Request đầu tiên vẫn nhanh, sau đó chuyển dần sang self-hosted.
- Pre-warm theo lịch, bật lại trước giờ traffic tăng vào buổi sáng, cộng thêm health-check định kỳ để instance không bị tắt.

Sau khi áp dụng, chạy lại gate để xác nhận p95 TTFT dưới 800 ms và cost vẫn thấp hơn baseline.
3. Vì sao gate fail khi cost không giảm: mục đích của "cut" là tiết kiệm tiền. Một thay đổi không giảm cost (trường hợp này còn tăng 11%) chỉ mang thêm rủi ro, độ phức tạp và rủi ro cấu hình, mà không đem lại lợi ích nào. Ứng viên order ID lên đầu vẫn giữ nguyên eval và latency nên sẽ lọt qua mọi kiểm tra chất lượng. Đây đúng là kiểu thay đổi "trông vô hại" nhưng âm thầm làm hoá đơn tăng, vì phải trả write premium 1.25 lần cho những cache không bao giờ được đọc (bài 4). Kiểm tra no_savings buộc mỗi lần cắt phải chứng minh được là có tiết kiệm.
4. Đặt script ở đâu và ai được override:
- Chạy trong CI cho mọi PR thay đổi cấu hình router, model, prompt template hay cache layout. Exit code 1 thì chặn merge.
- Chạy lại trước khi deploy (pre-deploy gate) trên kết quả eval mới nhất, và định kỳ sau khi ship (canary hoặc so sánh hằng ngày) để phát hiện drift.
- Quyền override nên giới hạn ở owner của SLO, ví dụ tech lead hoặc product owner của feature, kèm sự đồng ý của người chịu trách nhiệm FinOps. Mỗi lần override phải ghi lý do và có hạn chót xử lý. Không để người viết PR tự override.

Lưu ý thêm: cascade 0.6 PASS nhưng sát biên ở cả eval (0.905 so với ngưỡng 0.90) và p95 latency (3900 so với ngưỡng 4000 ms). Đây là lý do nên cân nhắc ngưỡng 0.7 như đã nêu ở bài 3.
