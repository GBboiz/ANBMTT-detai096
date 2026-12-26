# Phiếu tái lập DT096

D. Kuźnicka-Błaszkowska và N. Kostyuk (2025), *Emerging need to regulate deepfakes in international law: the Russo–Ukrainian war as an example*, Journal of Cybersecurity 11(1), tyaf008. [DOI 10.1093/cybsec/tyaf008](https://doi.org/10.1093/cybsec/tyaf008) · Giấy phép CC BY-NC.

## Nội dung trích từ bài báo

| Mục | Bài báo | DT096 |
|---|---|---|
| Bài toán | Deepfake là công cụ tác chiến thông tin; luật quốc tế hiện hành có đủ bảo vệ cá nhân và xã hội hay không | Deepfake giọng nói trong quy trình xác minh danh tính đa kênh (tổng đài, eKYC) |
| Giả định | Deepfake thường nhận ra được bằng công cụ IT hoặc fact-check, nhưng người dân thời chiến khó tiếp cận | Kiểm chứng “nhận ra được” bằng AASIST trên ASVspoof 2021 DF |
| Pipeline | Nghiên cứu pháp lý ứng dụng và phân tích; diễn giải theo mục đích và diễn giải mở rộng | Dữ liệu ghim phiên bản → manifest → AASIST → chỉ số + CI → mô phỏng workflow |
| Dữ liệu | Sự cố từ nguồn thứ cấp và báo chí (Zelensky 3/2022, Putin 3/2022, Klitschko 6/2022, Shmyhal – Baykar, Bucha 4/2022, “Ghost of Kyiv”) | ASVspoof 2021 DF: 611.829 nhãn; 540 mẫu cân bằng qua 3 seed |
| Metric | Không có chỉ số định lượng | FAR, FRR, Precision, Recall, F1, HTER, Wilson CI; khối lượng duyệt, tỉ lệ gọi lại |
| Kết quả mục tiêu | Hình sự hóa, minh bạch, trách nhiệm khu vực tư đều chưa đủ → đề xuất quyền “cognitive liberty” | Bằng chứng định lượng cho nhận định của bài báo (xem `BANG_ANH_XA_PAPER.md`) |

## Sáu hạn chế / điểm cần tái lập

1. Không có dữ liệu và metric → chỉ tái lập được lập luận và kịch bản.
2. Ví dụ từ nguồn thứ cấp, nhiều deepfake chưa rõ nguồn gốc kỹ thuật → chuẩn hóa thành 6 đường tấn công AP1–AP6.
3. Không có phần công nghệ phát hiện → kiểm chứng bằng benchmark ASVspoof 2021 DF.
4. Không có mục hạn chế chính thức; tác giả thừa nhận bảo vệ ngoài lãnh thổ phần lớn mang tính giả định.
5. Bối cảnh chiến tranh, chưa bàn tới kênh dân sự (eKYC, tổng đài ngân hàng).
6. “Cognitive liberty” chưa có tiêu chí đo → thay bằng FAR, FRR, khối lượng duyệt, khả năng chống chịu.

## Đường tấn công chuẩn hóa từ sự cố

| ID | Đường tấn công | Nguồn gốc | Lớp kiểm soát | Kịch bản |
|---|---|---|---|---|
| AP1 | Nhân bản giọng gọi tổng đài | Shmyhal – Baykar | AASIST + callback | S1, S2, S5 |
| AP2 | Hoán đổi khuôn mặt thời gian thực | Klitschko 6/2022 | Liveness + human review | S1, S5 |
| AP3 | Injection qua camera ảo | — | Toàn vẹn thiết bị, weakest-link | S3, S4, S6 |
| AP4 | SIM swap vượt callback | — | Kiểm tra tuổi SIM | Tham số 5% |
| AP5 | Thao túng người duyệt | Mạo danh người có thẩm quyền | Checklist, quy tắc bốn mắt | S4 |
| AP6 | Người thật bị nghi là giả | Bucha 4/2022 | Kênh khiếu nại, theo dõi FRR | FRR |

Phiếu lập dựa trên toàn văn công khai của bài báo. Bài báo là nghiên cứu pháp lý, nên đề tài không tuyên bố vượt kết quả của bài báo.
