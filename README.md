# PTDL Nhóm 3 — Tin tuyển dụng thực tập & part-time tại Việt Nam

## Môi trường
Python 3.14 (Windows 11). Thư viện và đúng phiên bản nhóm đã chạy: `requirements.txt`
(requests 2.34.2, beautifulsoup4 4.15.0, pandas 3.0.6, numpy 2.5.3, openpyxl 3.1.5, matplotlib 3.11.2,
seaborn 0.13.2, scipy 1.18.1, scikit-learn 1.9.1, streamlit 1.66.1, altair 6.3.0).

## Cài 1 lần
```
pip install -r requirements.txt
```

## Chạy lại để đối chiếu kết quả (thứ tự)
```
python chay.py --chi-lam-sach     # làm sạch + phân tích trên dữ liệu đã nộp, không tải tin mới
python 5_kiem_thu.py              # 30 ca kiểm thử
python 3_kiem_chung.py            # (cần mạng) mở lại 15 tin ngẫu nhiên, so với trang gốc
python web/app.py                 # trang web
```
- Seed ngẫu nhiên: `SEED = 42` (trong `4_phan_tich.py`) cho chia dữ liệu, đánh giá chéo, cây quyết định, K-Means, PCA
  → chạy lại ra đúng số cũ. `3_kiem_chung.py` chọn tin ngẫu nhiên không cố định (mỗi lần kiểm tin khác).
- Tham số chính: chia 80% huấn luyện / 20% kiểm tra; đánh giá chéo 5 lần trên phần huấn luyện; mức ý nghĩa α = 0,05;
  K-Means thử k = 2…6.
- Dữ liệu nộp kèm: tin công khai thu thập từ careerviet.vn và vn.joboko.com, 9 lần từ 13/10/2026 đến 16/12/2026
  (`data/raw`); tỷ giá chuyển khoản Vietcombank theo ngày (`data/ty_gia.csv`). Không có thông tin cá nhân.
- Kết quả để đối chiếu: `data/phan_tich/<ngày>/ket_qua_phan_tich.xlsx` (bảng kết quả), `data/kiem_thu/` (đầu ra kiểm thử).

## Chạy
```
python chay.py
```
Tự động: **crawl** tin mới từ CareerViet + JobOKO → **làm sạch 7 bước** → **phân tích** (Chương 2–5 của môn).
Chạy lại mỗi ngày để tăng mẫu (chỉ tải tin mới, không trùng). Crawl mất khoảng 15–45 phút (tùy số tin mới) vì cố ý nghỉ 1,5 giây
giữa các lượt truy cập; `Ctrl+C` giữa chừng vẫn giữ dữ liệu đã tải.

Cột `con_han` (còn hạn nộp) được tính lại theo ngày hôm nay mỗi lần phân tích / mở web.

Thư mục `data/` không đưa lên GitHub. Máy mới tải code về chạy lệnh trên một lần để tạo dữ liệu.

## Trang web
**Mở web:** mở `web/app.py` trong VS Code rồi **bấm ▶ Run**, hoặc gõ:
```
python web/app.py
```
Trình duyệt tự mở http://localhost:8501. Tắt web: `Ctrl+C` trong terminal của VS Code.

**Sử dụng:**
1. **Hàng chọn trên cùng:** *Ngày lấy tin* (từng ngày trong 5 ngày gần nhất, hoặc tất cả), *Loại hình*,
   *Ngành*, *Tỉnh / thành*. Mọi con số, biểu đồ đổi theo lựa chọn.
2. **Tổng quan:** nhận định & khuyến nghị cho sinh viên / nhà trường / doanh nghiệp, biểu đồ ngành, tỉnh, loại hình,
   số tin mới theo ngày.
3. **Lương & thương lượng:** khoảng lương phổ biến, so sánh thực tập với part-time cùng ngành, ước tính lương.
4. **Tra cứu tin:** tìm theo từ khóa, lọc tin còn hạn / có lương, mở tin gốc, **tải danh sách ra CSV**.
5. **Cập nhật dữ liệu không cần terminal:** bấm **Lấy dữ liệu hôm nay** ở góc trên bên phải (tương đương
   `python chay.py`). Chạy nền 15–45 phút, ngay dưới nút hiện tiến độ; xong bấm **Hiển thị dữ liệu mới**.
   Nhật ký lưu ở `data/cap_nhat.log`.

Tab **Phân tích thống kê** đang ẩn; đặt `HIEN_PHAN_TICH = True` trong `web/app.py` để hiện lại.
Giao diện web (màu, khung) nằm riêng trong `web/style.css`.

Chạy riêng từng bước: `python 1_crawl.py` · `python 2_lam_sach.py` · `python 3_kiem_chung.py` (kiểm chứng 15 tin)
· `python 4_phan_tich.py` · `python 5_kiem_thu.py`.

## Các file
| File | Việc |
|---|---|
| `1_crawl.py` | Crawl CareerViet (careerviet.vn) + JobOKO (vn.joboko.com). Kiểm tra robots.txt (không đọc được robots.txt thì không tải), nghỉ 1,5s giữa các lượt |
| `2_lam_sach.py` | 7 bước làm sạch (bên dưới) |
| `3_kiem_chung.py` | Kiểm chứng 15 tin ngẫu nhiên với link gốc |
| `4_phan_tich.py` | Phân tích theo đề cương: Chương 2 (dữ liệu thiếu, mã hóa, chia train/test), Chương 3 (8 loại biểu đồ), Chương 4 (thống kê mô tả, kiểm định), Chương 5 (Regression, Logistic, Decision Tree, k-NN, K-Means, PCA) |
| `5_kiem_thu.py` | 30 ca kiểm thử (xử lý dữ liệu, tính đúng, đầu ra mô hình, đầu vào không hợp lệ) + nhật ký 10 lỗi đã sửa → `data/kiem_thu/` |
| `web/app.py` | Trang web (Streamlit): bộ lọc theo ngày/loại hình/ngành/tỉnh, nhận định, lương, tra cứu, nút cập nhật dữ liệu |
| `web/style.css` | Giao diện web (màu, khung) |
| `ty_gia.py` | Tỷ giá Vietcombank theo ngày, dùng chung cho bước 1 và 2 |
| `chay.py` | Chạy 1 → 2 → 4 |
| `data/ty_gia.csv` | Tỷ giá chuyển khoản từng ngày thu thập (ngay, ma, ty_gia, lay_luc) |
| `data/snapshot/` | Ảnh chụp trang danh sách mỗi ngày + file `thay_doi_*` (tin mới / đã sửa / không còn) |
| `data/raw/<nguồn>_<ngày>.csv` | Dữ liệu thô, tin **mới** của ngày đó; mỗi dòng có `url` tin gốc |
| `data/clean/jobs_clean_<ngày>.csv` | Dữ liệu sạch (gộp mọi ngày) để phân tích; lương tính bằng **triệu VND** |
| `data/clean/jobs_clean_<ngày>.xlsx` | Bản Excel để xem + sheet báo cáo 7 bước |
| `data/phan_tich/<ngày>/` | 10 biểu đồ PNG + `ket_qua_phan_tich.xlsx` (bảng kết quả Chương 2, 4, 5) |
| `data/kiem_thu/` | `ket_qua_kiem_thu.xlsx` (ca kiểm thử: mong đợi, thực tế, đạt/không đạt; nhật ký lỗi; thống kê), `bieu_do_kiem_thu.png`, dữ liệu kiểm thử trong `du_lieu/` |
| `Slide_Nhom3_CuoiKy.pptx` / `.pdf` | Slide cuối kỳ (15 trang) |
| `BaoCao_Nhom3_CuoiKy.docx` / `.pdf` | Báo cáo kỹ thuật cuối kỳ |
| `Kich_ban_video_va_huong_dan_nop.docx` | Phân công, kịch bản video tối đa 5 phút, hướng dẫn nộp bài |

Chi tiết toàn bộ dự án: xem báo cáo `BaoCao_Nhom3_CuoiKy.docx`.

## 7 bước làm sạch (`2_lam_sach.py`)
1. Gộp dữ liệu 2 nguồn
2. Khử trùng lặp theo (tên việc + công ty) đã bỏ dấu
3. Chuẩn hóa lương → `salary_min`, `salary_max` (triệu VND); rỗng/0 → `salary_label = "Thỏa thuận"`, không xóa;
   lương tháng ngoài 0,5–100 triệu, lương giờ ngoài 10.000đ–1 triệu → gắn cờ `salary_outlier`. Ngoại tệ: xem mục **Tỷ giá** bên dưới.
4. Chuẩn hóa địa điểm → `location` (tỉnh/thành)
5. Lọc `country = Việt Nam` (tin không nhận ra tỉnh mà ghi nước ngoài như Nhật Bản, Singapore… bị loại)
6. Lọc `contract_type` ghi RÕ internship / part-time (loại tin chỉ suy từ từ khóa tìm kiếm). Loại thêm vị trí
   cấp cao (trưởng phòng, giám đốc, manager, bác sĩ, kỹ sư, management trainee…) và tin đòi từ 3 năm kinh nghiệm,
   trừ khi tiêu đề ghi rõ thực tập
7. Gom ngành → `category`; encoding `category_code`, `location_code`; thêm `con_han` (còn hạn nộp)

Đầu bước làm sạch có **kiểm cấu trúc** (hàm `doc_file_tho` trong `2_lam_sach.py`):
- **Cột bị đổi tên** vẫn được nhận ra (hàm `doan_cot`, không phân biệt hoa thường, có dấu hay không):
  trùng tên quen (`ID`, `Mã tin` → `job_id`; `Lương` → `salary_text`), có chứa cụm từ quen (`Lương (VND)`,
  `Tiêu đề tin`, `Địa điểm làm việc`), hoặc là một phần tên chuẩn (`job` → `job_id`). Danh sách tên quen: `TEN_KHAC`.
- **Thiếu cột phụ** (mã tin, ngành, kinh nghiệm, hạn nộp…) vẫn chạy: cột đó để trống, in ghi chú. Nguồn và ngày
  thu thập lấy từ tên file (`careerviet_2026-12-14.csv`).
- **Thiếu 1 trong 4 cột chính** (tên việc, công ty, lương, địa điểm) thì dừng, báo rõ file nào thiếu cột nào.
- File lưu bằng Excel: đọc được cả dấu `;`. Máy để dấu phân cách `;` (cài tiếng Việt) mở file CSV thì cả dòng nằm
  trong 1 ô, lưu lại bị bọc dấu `"` -> chương trình tự tách lại và in ghi chú. Nên lưu kiểu **CSV UTF-8**; lưu kiểu
  "CSV" thường thì chữ có dấu bị mất, chương trình in cảnh báo.

**Muốn sửa dữ liệu thì sửa file thô** `data/raw/*.csv`. Nếu trang web đang mở, khoảng 5 giây sau khi lưu file web
**tự làm sạch + phân tích lại** (khoảng nửa phút, không lấy tin mới) rồi hiện số mới. Không mở web thì chạy
`python 2_lam_sach.py` (hoặc `python chay.py --chi-lam-sach`). File
`data/clean/*.xlsx` chỉ để xem, code không đọc file này. Nếu file sạch `.csv` bị đổi tên cột bằng tay, phân tích và
web báo lỗi tiếng Việt và nhắc chạy lại làm sạch.

## Tỷ giá (`ty_gia.py`, `data/ty_gia.csv`)
- **Tỷ giá nào:** tỷ giá **chuyển khoản** của Vietcombank.
- **Ngày nào:** **ngày thu thập** tin đó (`crawl_date`), không phải ngày chạy làm sạch. Chọn ngày thu thập vì
  CareerViet không ghi ngày đăng, chỉ có ngày "cập nhật". Nhờ vậy chạy lại bao nhiêu lần cũng ra cùng kết quả.
- `1_crawl.py` ghi tỷ giá của hôm thu thập vào `data/ty_gia.csv` (mỗi ngày 1 lần). Các ngày cũ (13/10–09/11) được
  bổ sung bằng **tỷ giá lịch sử thật** của đúng ngày đó (Vietcombank cho tra theo ngày), không phải ước lượng.
- Làm sạch đọc bảng này, không cần mạng. Ngày nào còn thiếu thì thử tải; không tải được thì dùng ngày gần nhất
  và đánh `fx_estimated = True`. Chỉ dừng khi có tin ngoại tệ mà chưa có tỷ giá nào của loại tiền đó.
- File sạch giữ số gốc: `salary_text` (chữ gốc), `salary_currency` (VND, USD…), `fx_rate` (tỷ giá đã dùng),
  `fx_date` (ngày của tỷ giá), `fx_estimated`.
- Bổ sung tỷ giá cho mọi ngày đã thu thập: `python ty_gia.py`.

## Phát hiện tin bị sửa / không còn (`data/snapshot/`)
Mỗi lần thu thập, ngoài tải chi tiết tin **mới**, chương trình lưu ảnh chụp **toàn bộ trang danh sách** (cả tin đã
thấy) vào `data/snapshot/<nguồn>_<ngày>.csv`, rồi so với ảnh chụp ngày gần nhất trước đó theo khóa **nguồn + mã tin**
→ `data/snapshot/thay_doi_<nguồn>_<ngày>.csv`:
- **mới**: chỉ có hôm nay; **đã sửa**: có cả 2 ngày nhưng tên việc / công ty / lương / nơi làm khác (ghi từng cột,
  giá trị cũ → mới); **không còn trong kết quả**: chỉ có ngày trước (chưa kết luận là đã xóa, vì trang chỉ hiện tin
  còn hạn và có thể đẩy tin xuống trang sau).
- Trước khi so: bỏ nhãn "(Mới)", khoảng trắng thừa; một ngày có, một ngày rỗng thì không tính là sửa.
- Giới hạn: chỉ so các cột có trên trang danh sách (hạn nộp không có ở đó nên chưa so); tin đăng lại có mã mới
  thì coi là tin mới; chỉ bắt đầu so được từ ngày thứ hai có ảnh chụp (bắt đầu từ 10/11/2026).
- Lúc thu thập, nếu trang danh sách không đọc ra tin nào (trang đổi cấu trúc / lỗi) thì **cảnh báo, không ghi file**;
  nếu các cột thường luôn có (tên, công ty, lương, loại hình, ngày đăng, hạn nộp) rỗng quá nửa thì cảnh báo to.

## Phân tích (`4_phan_tich.py`) — bám đề cương 71DAEE10012
| Chương | Nội dung trong code |
|---|---|
| 2. Thao tác dữ liệu | Đọc CSV → DataFrame; Series → NumPy array; lọc tin lương tháng; bảng dữ liệu thiếu + cách xử lý; one-hot; chia 80/20 |
| 3. Trực quan hóa | Bar, grouped bar, stacked bar, pie, histogram + box, scatter, line, area |
| 4. Thống kê | Thống kê mô tả (trung bình, trung vị, Q1, Q3, độ lệch); Welch t-test, Mann-Whitney U, ANOVA, Kruskal-Wallis, chi-square (α = 0,05); cột "ý nghĩa thực tiễn" (chênh trung vị, Cramér's V) |
| 5. Machine learning | Linear Regression (dự đoán lương: MAE, RMSE, R²; đánh giá chéo 5 lần; sai số theo loại hình, ngành); Logistic Regression, Decision Tree, k-NN (phân loại có lương / thỏa thuận; tham số chọn bằng GridSearchCV 5 lần trên tập huấn luyện, thước đo F1 trung bình 2 lớp; Accuracy, Precision, Recall, F1); K-Means (so k = 2…6 bằng silhouette và Davies-Bouldin) + PCA |

Tiền xử lý (one-hot, điền thiếu, chuẩn hóa) nằm trong `Pipeline` nên chỉ học từ tập huấn luyện; tập kiểm tra chỉ
dùng một lần ở cuối. Mỗi mô hình đều so với **mốc "đoán bừa"** (luôn đoán trung vị / lớp đa số) để biết mô hình có thực sự tốt hơn không.
