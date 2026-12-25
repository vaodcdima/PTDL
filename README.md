# Phân tích thị trường thực tập và part-time tại Việt Nam

Bài tập lớn môn Phân tích dữ liệu trong môi trường doanh nghiệp (71DAEE10012) - Nhóm 3

Dữ liệu lấy từ careerviet.vn và vn.joboko.com, từ 13/10/2026 đến 16/12/2026.

## Cài đặt
Cần Python 3.14.
```
pip install -r requirements.txt
```

## Cách chạy
```
python chay.py                    # lấy tin mới, làm sạch, phân tích (15-45 phút)
python chay.py --chi-lam-sach     # chỉ làm sạch và phân tích, không lấy tin mới
python 5_kiem_thu.py              # chạy 30 ca kiểm thử
python web/app.py                 # mở web tại http://localhost:8501
```
Thư mục `data/` không có trên GitHub. Máy mới tải code về thì chạy `python chay.py` trước để tạo dữ liệu.

## Các file
| File | Việc |
|---|---|
| `1_crawl.py` | Lấy tin tuyển dụng |
| `2_lam_sach.py` | Làm sạch dữ liệu |
| `3_kiem_chung.py` | So 15 tin ngẫu nhiên với trang gốc |
| `4_phan_tich.py` | Thống kê, biểu đồ, kiểm định, học máy |
| `5_kiem_thu.py` | Kiểm thử |
| `ty_gia.py` | Tỷ giá Vietcombank theo ngày |
| `chay.py` | Chạy lần lượt bước 1, 2, 4 |
| `web/` | Trang web |

## Kết quả
- `data/clean/`: dữ liệu sạch
- `data/phan_tich/`: bảng kết quả và biểu đồ
- `data/kiem_thu/`: kết quả kiểm thử
