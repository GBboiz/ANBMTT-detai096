# Bảng ánh xạ kết quả DT096 với bài báo nền

| Nhận định của bài báo [Kuźnicka-Błaszkowska & Kostyuk, 2025] | Kết quả DT096 | Nguồn số liệu | Mức độ |
|---|---|---|---|
| Deepfake thường có thể nhận ra bằng công cụ công nghệ | AASIST đạt 82,78% (p < 1e-50 so với ngẫu nhiên) nhưng vẫn lọt 12,22% mẫu giả trên DF | `results/aasist_df/` | Bổ sung định lượng |
| Người dùng khó tiếp cận công cụ phát hiện | 82–89% ca chấp nhận nhầm của workflow P2 do người duyệt bỏ sót | `figures/c4_nguon_loi.png` | Nhất quán |
| Gắn nhãn / minh bạch có giới hạn | Khi một kênh bị xâm phạm, phép gộp điểm sai lệch (FAR 45,40–55,14%) | `results/simulation/` | Mở rộng sang kỹ thuật |
| Cần trách nhiệm của khu vực tư nhân | Decision policy, quy tắc fail-safe, audit log cho bên cung cấp eKYC | Báo cáo mục 3.8 | Đề xuất thiết kế |
| Quyền “cognitive liberty” | Không đo được trong phạm vi môn học | — | Không tái lập |

## Đối chiếu với mốc kỹ thuật đã công bố

| Hệ thống | Dữ liệu | Chỉ số | Giá trị | Nguồn |
|---|---|---|---|---|
| AASIST | ASVspoof 2019 LA eval | EER | 0,83% | Jung et al., ICASSP 2022 |
| LFCC-LCNN | ASVspoof 2021 DF eval | EER | 23,48% | Yamagishi et al., 2021 |
| RawNet2 | ASVspoof 2021 DF eval | EER | 22,38% | Yamagishi et al., 2021 |
| **AASIST (đo trong DT096)** | **ASVspoof 2021 DF, 540 mẫu** | **HTER (argmax)** | **17,22%** | `results/aasist_df/` |

EER công bố quét mọi ngưỡng trên toàn tập; DT096 đo một điểm vận hành cố định trên mẫu cân bằng, nên hai con số không so sánh trực tiếp được.
