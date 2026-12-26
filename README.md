# Nhận diện deepfake trong quy trình xác minh danh tính đa kênh

Đồ án cuối kỳ học phần **An toàn và Bảo mật Hệ thống Thông tin** — Đề tài DT096
Trường Đại học Tài nguyên và Môi trường TP.HCM — Khoa Công nghệ Thông tin

| | |
|---|---|
| Sinh viên | Phạm Gia Bảo — MSSV 1150080043 — Lớp 11_ĐH_CNPM1 |
| Giảng viên hướng dẫn | ThS. Phạm Trọng Huynh |
| Repository | https://github.com/GBboiz/ANBMTT-detai096 |
| Notebook Colab | https://colab.research.google.com/drive/1DxIofI2Oz9m0xs1DgOsAkb232JlfEX5v |

## Tóm tắt

Đề tài tái lập có chọn lọc bài báo *“Emerging need to regulate deepfakes in international law: the Russo–Ukrainian war as an example”* (Journal of Cybersecurity, 2025, DOI 10.1093/cybsec/tyaf008) và đánh giá ở hai tầng:

1. **Detector (đo thật):** mô hình AASIST với trọng số công bố (huấn luyện trên ASVspoof 2019 LA) được chạy trên **ASVspoof 2021 DF**, 3 seed × 180 mẫu cân bằng, GPU Tesla T4.
2. **Quy trình xác minh (mô phỏng):** risk-based workflow 4 tầng — AASIST, liveness, callback, human review — đánh giá bằng mô phỏng Monte Carlo 5 seed × 200.000 phiên, hiệu chỉnh theo điểm vận hành đo được của AASIST.

## Kết quả chính

**AASIST trên ASVspoof 2021 DF** (mỗi seed 90 thật + 90 giả, quyết định argmax):

| Seed | Accuracy | Precision (giả) | Recall (giả) | F1 (giả) | FAR | FRR |
|---|---|---|---|---|---|---|
| 42 | 80,00% | 77,00% | 85,56% | 81,05% | 14,44% | 25,56% |
| 100 | 83,89% | 80,81% | 88,89% | 84,66% | 11,11% | 21,11% |
| 2026 | 84,44% | 81,63% | 88,89% | 85,11% | 11,11% | 20,00% |
| **TB ± ĐLC** | **82,78 ± 2,42** | **79,81 ± 2,47** | **87,78 ± 1,92** | **83,61 ± 2,22** | **12,22 ± 1,92** | **22,22 ± 2,94** |

- FAR gộp 12,22% (Wilson 95% [8,84; 16,67]), FRR gộp 22,22% ([17,67; 27,55]); FRR > FAR có ý nghĩa thống kê (Fisher p = 0,0029).
- So với EER 0,83% công bố trên ASVspoof 2019 LA, mô hình suy giảm rõ trên dữ liệu nén DF.

**Workflow (mô phỏng, hiệu chỉnh theo điểm đo AASIST):** ở cùng FRR 0,33%, workflow risk-based giảm FAR từ 32,6% (gộp điểm một ngưỡng) xuống **8,78%**, với khối lượng duyệt 4,05% và tỉ lệ gọi lại 17,68%. Khi liveness bị vượt bằng injection, phép gộp điểm tệ hơn baseline đơn kênh.

> Số liệu workflow là **mô phỏng** với tham số giả định công khai trong `results/simulation/config.json`, chỉ có giá trị so sánh tương đối giữa các chính sách.

## Cấu trúc thư mục

```
ANBMTT-detai096/
├─ README.md
├─ run_all.py                    # chạy lại thống kê + mô phỏng + hình + kiểm thử bằng 1 lệnh
├─ requirements.txt / requirements-lock.txt
├─ configs/experiment_config.json
├─ data/data_manifest.json       # nguồn, commit, kiểm tra chất lượng, chống rò rỉ
├─ notebooks/Deepfake_PhamGiaBao.ipynb   # thực nghiệm AASIST trên Colab (có output)
├─ src/                          # tiền xử lý âm thanh, quy ước nhãn, chỉ số
├─ scripts/                      # real_stats, simulate_workflow, sweep, aasist_workflow, make_figures*
├─ tests/test_pipeline.py        # 13 kiểm thử unit / integration / negative
├─ results/
│  ├─ aasist_df/                 # summary_3seeds.csv, real_stats.json, environment.json
│  ├─ simulation/                # config.json, raw_results.csv, summary.csv, sweep.json, aasist_workflow.json
│  └─ tables/DT096_Ket_Qua_Tong_Hop.xlsx
├─ figures/                      # 17 hình dùng trong báo cáo
└─ docs/                         # phiếu tái lập, bảng ánh xạ paper, báo cáo Word (.docx), slide (.pptx)
```

## Cài đặt và chạy

**Yêu cầu:** Python ≥ 3.9 (đã kiểm tra với 3.13). Phần mô phỏng chỉ cần CPU, chạy khoảng 10 giây.

**Bước 1 — Tạo môi trường ảo và cài thư viện**

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Windows
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Bước 2 — Chạy toàn bộ bằng 1 lệnh**

```bash
python run_all.py
```

Lệnh này lần lượt chạy thống kê kết quả AASIST (Wilson CI, Fisher), mô phỏng workflow (7 chính sách × 6 kịch bản × 5 seed), quét ngưỡng, vẽ lại hình và chạy kiểm thử.

**Bước 3 — Chỉ chạy kiểm thử**

```bash
python -m pytest -q
```

Bộ kiểm thử gồm: tiền xử lý âm thanh (lặp/cắt 64.600 mẫu, mono, lấy mẫu lại), kiểm thử âm tính (âm thanh rỗng, NaN, vô hạn, argmax sai), đổi quy ước nhãn, chỉ số khớp output notebook, Wilson CI, thứ tự ngưỡng và FRR thiết kế của workflow.

**Thực nghiệm AASIST (Google Colab, GPU T4)**

Mở `notebooks/Deepfake_PhamGiaBao.ipynb` trên Colab, chọn *Runtime → Change runtime type → T4 GPU*, rồi chạy lần lượt các ô. Notebook đọc nhãn ASVspoof 2021 DF ở commit `89e8ad0b…` bằng DuckDB, kiểm tra mã thiếu/lặp, lấy mẫu theo shard 19/39/59 và seed 42/100/2026, lưu manifest **trước** khi suy luận, kiểm tra SHA-256 trọng số AASIST, rồi lưu dự đoán và ma trận nhầm lẫn vào Google Drive.

## Tài liệu kèm theo

- [Phiếu tái lập bài báo](docs/PHIEU_TAI_LAP.md)
- [Bảng ánh xạ kết quả với bài báo](docs/BANG_ANH_XA_PAPER.md)
- [Bảng tổng hợp kết quả (Excel)](results/tables/DT096_Ket_Qua_Tong_Hop.xlsx)
- [Báo cáo Word (.docx)](docs/1150080043_PhamGiaBao_ATBMHTTT.docx)
- [Slide thuyết trình (.pptx)](docs/1150080043_PhamGiaBao_ATBMHTTT.pptx)
- [Notebook thực nghiệm AASIST](notebooks/Deepfake_PhamGiaBao.ipynb)

## Dữ liệu và giấy phép

- **ASVspoof 2021** — © ASVspoof consortium, giấy phép Open Data Commons Attribution. Nguồn chính thức: https://www.asvspoof.org/index2021.html. Bản dùng trong đề tài: https://huggingface.co/datasets/SpeechAntiSpoofingBenchmarks/ASVspoof2021_DF (do máy chủ chính thức trả về lỗi 503 khi thực nghiệm). Repo **không** chứa file âm thanh.
- **AASIST** — Clova AI Research (NAVER), giấy phép MIT: https://github.com/clovaai/aasist

## Bảo mật và đạo đức

Chỉ dùng dữ liệu và mô hình công khai; không sinh hay huấn luyện mô hình tạo deepfake; không thu thập giọng nói hay khuôn mặt người thật; không quét hay tấn công hệ thống thật. Các đường tấn công chỉ được mô hình hóa ở mức xác suất trong mô phỏng. Repo không chứa token, mật khẩu hay dữ liệu cá nhân.

## Tài liệu tham khảo chính

1. D. Kuźnicka-Błaszkowska, N. Kostyuk, *Emerging need to regulate deepfakes in international law: the Russo–Ukrainian war as an example*, Journal of Cybersecurity 11(1), tyaf008, 2025.
2. J. Yamagishi et al., *ASVspoof 2021: accelerating progress in spoofed and deepfake speech detection*, 2021. arXiv:2109.00537
3. J.-w. Jung et al., *AASIST: Audio anti-spoofing using integrated spectro-temporal graph attention networks*, ICASSP 2022. arXiv:2110.01200
