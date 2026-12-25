"""BƯỚC 5 — Kiểm thử phần mềm (Nhiệm vụ 6 của đề).

    python 5_kiem_thu.py

Chạy các ca kiểm thử cho mã nguồn của quy trình, chia 4 nhóm:
    1. Xử lý dữ liệu        (đọc lương, địa điểm, loại hình, ngành, đọc file thô)
    2. Tính đúng phép tính  (quy đổi tỷ giá, chọn ngày tỷ giá, thống kê mô tả)
    3. Đầu ra mô hình       (hồi quy, phân loại, phân cụm, kiểm định trên dữ liệu sạch thật)
    4. Đầu vào không hợp lệ (thiếu cột, sai mã hóa chữ, thiếu tỷ giá, file không tồn tại, robots.txt lỗi)

Đầu ra: data/kiem_thu/
    ket_qua_kiem_thu.xlsx   sheet "ca_kiem_thu": mã ca, nhóm, mô tả, dữ liệu kiểm thử, mong đợi, thực tế, đạt/không đạt
                            sheet "nhat_ky_loi": lỗi nhóm đã gặp khi làm dự án, mức độ, nguyên nhân, cách sửa,
                                                  ca kiểm thử lại và kết quả kiểm thử lại (lấy từ lần chạy này)
                            sheet "thong_ke": số ca đạt / không đạt theo nhóm
    ket_qua_kiem_thu.csv    như sheet "ca_kiem_thu"
    bieu_do_kiem_thu.png    biểu đồ số ca theo nhóm + số lỗi theo mức độ
    du_lieu/                các file CSV nhỏ tạo ra để kiểm thử (đổi tên cột, gộp dòng, sai mã hóa...)

Không cần thư viện kiểm thử riêng: mỗi ca là một hàm trả về kết quả thực tế, so với kết quả mong đợi.
"""
import importlib
import sys
import unicodedata
from datetime import date, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

crawl = importlib.import_module("1_crawl")
ls = importlib.import_module("2_lam_sach")
pt = importlib.import_module("4_phan_tich")
import ty_gia

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "kiem_thu"
DATA = OUT / "du_lieu"
TG = {"USD": 25_720.0}            # tỷ giá Vietcombank thật ngày 13/10/2026, dùng làm dữ liệu kiểm thử

CA = []                            # (mã, nhóm, mô tả, dữ liệu kiểm thử, mong đợi, hàm lấy kết quả thực tế)


def ca(ma, nhom, mo_ta, du_lieu, mong_doi):
    def dang_ky(ham):
        CA.append((ma, nhom, mo_ta, du_lieu, mong_doi, ham))
        return ham
    return dang_ky


def kieu_excel_cu(text: str) -> str:
    """Viết chữ Việt như Excel lưu kiểu 'CSV' thường trên Windows (bảng mã cp1258): chữ cái ư, ơ, â, ê, ô, ă
    giữ nguyên, dấu thanh (sắc, huyền, hỏi, ngã, nặng) tách thành ký tự dấu riêng. Ví dụ 'ự' -> 'ư' + dấu nặng."""
    ra = []
    for ch in text:
        try:
            ch.encode("cp1258")
            ra.append(ch)
        except UnicodeEncodeError:
            d = unicodedata.normalize("NFD", ch)
            thanh = "".join(c for c in d if c in "\u0300\u0301\u0303\u0309\u0323")   # 5 dấu thanh
            ra.append(unicodedata.normalize("NFC", "".join(c for c in d if c not in thanh)) + thanh)
    return "".join(ra)


def ghi_csv(ten: str, noi_dung: str, encoding: str = "utf-8-sig") -> Path:
    DATA.mkdir(parents=True, exist_ok=True)
    f = DATA / ten
    f.write_text(kieu_excel_cu(noi_dung) if encoding == "cp1258" else noi_dung, encoding=encoding)
    return f


def hang(**kw) -> pd.Series:
    """Một dòng tin giả để thử các hàm chuẩn hóa (các cột còn lại để trống)."""
    goc = dict(title="", employment_type="", hinh_thuc="", experience="", industry="", location_text="",
               location=None, country="VN")
    return pd.Series({**goc, **kw})


DONG_DAU = "source,job_id,title,company,salary_text,location_text"


# =========================================================================== 1. Xử lý dữ liệu
X = "1. Xử lý dữ liệu"


@ca("KT01", X, "Đọc khoảng lương 'a - b triệu'", "'4 - 5 triệu'", (4e6, 5e6, "MONTH", "VND"))
def _(): return ls.parse_salary("4 - 5 triệu", TG)


@ca("KT02", X, "Số đầu ghi bằng đồng, số sau ghi bằng triệu", "'800.000 - 5 Triệu VND'", (8e5, 5e6, "MONTH", "VND"))
def _(): return ls.parse_salary("800.000 - 5 Triệu VND", TG)


@ca("KT03", X, "'Lên đến' chỉ có lương cao nhất", "'Lên đến 8 Triệu VND'", (None, 8e6, "MONTH", "VND"))
def _(): return ls.parse_salary("Lên đến 8 Triệu VND", TG)


@ca("KT04", X, "Lương theo giờ", "'25.000đ/giờ'", (25000.0, 25000.0, "HOUR", "VND"))
def _(): return ls.parse_salary("25.000đ/giờ", TG)


@ca("KT05", X, "Tin không ghi số lương -> để trống (gắn nhãn Thỏa thuận ở bước sau)", "'Thỏa thuận', 'Cạnh tranh'",
    [(None, None, None, None)] * 2)
def _(): return [ls.parse_salary(t, TG) for t in ("Thỏa thuận", "Cạnh tranh")]


@ca("KT06", X, "Chuẩn hóa địa điểm về tên tỉnh chuẩn", "'Hồ Chí Minh' ; 'Hà Nội, Hải Phòng, Đà Nẵng' ; 'Sài Gòn'",
    ["TP. Hồ Chí Minh", "Hà Nội", "TP. Hồ Chí Minh"])
def _(): return [ls.to_province(t) for t in ("Hồ Chí Minh", "Hà Nội, Hải Phòng, Đà Nẵng", "Sài Gòn")]


@ca("KT07", X, "Tin 'International Sales' (khớp nhầm chữ intern) bị loại", "title='International Sales Executive', "
    "employment_type=FULL_TIME", "khác")
def _(): return ls.to_contract_type(hang(title="International Sales Executive", employment_type="FULL_TIME"))


@ca("KT08", X, "Nhà tuyển dụng chọn loại INTERN thì giữ là thực tập", "title='Thực tập sinh Tester', "
    "employment_type='FULL_TIME, INTERN'", "internship")
def _(): return ls.to_contract_type(hang(title="Thực tập sinh Tester", employment_type="FULL_TIME, INTERN"))


@ca("KT09", X, "Vị trí cấp cao ghi 'việc làm thêm' vẫn bị loại", "title='Trưởng Phòng Đào Tạo', "
    "hinh_thuc='Việc làm thêm'", "khác")
def _(): return ls.to_contract_type(hang(title="Trưởng Phòng Đào Tạo", hinh_thuc="Việc làm thêm"))


@ca("KT10", X, "Gom ngành: ưu tiên ngành khớp tiêu đề", "title='Thực tập sinh Tester', industry='Mới tốt nghiệp / "
    "Thực tập, Ngân hàng, CNTT - Phần mềm'", "CNTT - Phần mềm")
def _(): return ls.to_category(hang(title="Thực tập sinh Tester",
                                    industry="Mới tốt nghiệp / Thực tập, Ngân hàng, CNTT - Phần mềm"))


@ca("KT11", X, "Đọc số năm kinh nghiệm", "'1 - 2 Năm' ; '6 tháng' ; 'Chưa có kinh nghiệm' ; ''", [1.0, 0.5, 0.0, None])
def _(): return [ls.to_years(t) for t in ("1 - 2 Năm", "6 tháng", "Chưa có kinh nghiệm", "")]


@ca("KT12", X, "File thô bị đổi tên cột vẫn nhận ra", "cột: job, Tiêu đề, Công ty, Mức lương, Địa điểm làm việc",
    ["job_id", "title", "company", "salary_text", "location_text", "A1"])
def _():
    f = ghi_csv("doi_ten_2026-12-01.csv", "job,Tiêu đề,Công ty,Mức lương,Địa điểm làm việc\n"
                                          "A1,Thực tập sinh Kế toán,Công ty X,4 - 5 triệu,Hà Nội\n")
    df, _ = ls.doc_file_tho(f)
    nhan = [c for c in ["job_id", "title", "company", "salary_text", "location_text"] if df[c].iloc[0] != ""]
    return nhan + [df["job_id"].iloc[0]]


@ca("KT13", X, "Excel gộp cả dòng vào 1 ô -> tách lại đúng", "3 dòng, 2 dòng bị gộp vào cột đầu",
    [3, ["Việc A", "Việc B", "Việc C"]])
def _():
    f = ghi_csv("gop_dong_2026-12-01.csv",
                f"{DONG_DAU}\ncareerviet,1,Việc A,Cty A,4 triệu,Hà Nội\n"
                '"careerviet,2,Việc B,Cty B,5 triệu,Hà Nội",,,,,\n'
                '"careerviet,3,Việc C,Cty C,Thỏa thuận,Hà Nội",,,,,\n')
    df, _ = ls.doc_file_tho(f)
    return [len(df), df["title"].tolist()]


@ca("KT14", X, "Lọc quốc gia với ô trống kiểu NaN của pandas 3", "location=NaN, location_text='Nhật Bản'",
    "Nước ngoài")
def _(): return ls.to_country(hang(location=float("nan"), location_text="Nhật Bản", country=""))


# =========================================================================== 2. Tính đúng phép tính
T = "2. Tính đúng phép tính"


@ca("KT15", T, "Quy đổi USD theo tỷ giá ngày thu thập", "'500 - 1.000 USD', 1 USD = 25.720 đ",
    (12_860_000.0, 25_720_000.0))
def _(): return ls.parse_salary("500 - 1.000 USD", TG)[:2]


@ca("KT16", T, "Thiếu tỷ giá đúng ngày -> dùng ngày gần nhất trước đó và đánh dấu",
    "bảng có 13/10 và 10/11, cần ngày 03/11", ("2026-10-13", True))
def _(): return ty_gia.chon({"2026-10-13": {"USD": 25720.0}, "2026-11-10": {"USD": 25410.0}}, "2026-11-03", "USD")


@ca("KT17", T, "Thống kê mô tả: trung vị, Q1, Q3, đếm đúng; bỏ lương theo giờ và lương bất thường",
    "lương tháng 2, 3, 4, 10 triệu + 1 tin theo giờ + 1 tin bất thường", [4, 3.5, 2.75, 5.5])
def _():
    df = pd.DataFrame({"loai_hinh": ["Thực tập"] * 6, "salary_mid": [2, 3, 4, 10, 0.03, 500],
                       "salary_unit": ["tháng"] * 4 + ["giờ", "tháng"],
                       "salary_outlier": [False] * 5 + [True]})
    r = pt.mo_ta_luong(df).iloc[0]
    return [int(r["so_tin"]), float(r["trung_vi"]), float(r["Q1"]), float(r["Q3"])]


@ca("KT18", T, "Còn hạn tính lại theo ngày hôm nay, không theo ngày làm sạch",
    "file sạch: hạn hôm qua (con_han=True cũ), hạn ngày mai", [False, True])
def _():
    sach = pd.read_csv(max(pt.CLEAN_DIR.glob("jobs_clean_*.csv")), nrows=2)
    sach["deadline"] = [str(date.today() - timedelta(days=1)), str(date.today() + timedelta(days=1))]
    sach["con_han"] = True
    f = DATA / "sach_con_han.csv"
    sach.to_csv(f, index=False)
    return pt.tai_du_lieu(f)["con_han"].tolist()


# =========================================================================== 3. Đầu ra mô hình (dữ liệu sạch thật)
M = "3. Đầu ra mô hình"
_df = {}


def du_lieu_that() -> pd.DataFrame:
    if "df" not in _df:
        _df["df"] = pt.tai_du_lieu()
    return _df["df"]


@ca("KT19", M, "Hồi quy: chia 80/20, sai số nhỏ hơn mốc đoán trung vị, dự đoán không trống",
    "file sạch mới nhất", ["80/20", True, True])
def _():
    hq, model = pt.hoi_quy_luong(du_lieu_that())
    tong = hq.attrs["n_train"] + hq.attrs["n_test"]
    pred = model.predict(du_lieu_that()[pt.CAT_FEATURES + pt.NUM_FEATURES])
    return [f"{round(hq.attrs['n_train'] / tong * 100)}/{round(hq.attrs['n_test'] / tong * 100)}",
            bool(hq.iloc[0]["MAE (triệu)"] < hq.iloc[1]["MAE (triệu)"]), bool(pd.notna(pred).all())]


@ca("KT20", M, "Phân loại: đủ 3 mô hình + mốc, mọi chỉ số trong [0, 1], chạy lại ra đúng kết quả cũ (seed 42)",
    "file sạch mới nhất, chạy 2 lần", [4, True, True])
def _():
    a, _ = pt.phan_loai_co_luong(du_lieu_that())
    b, _ = pt.phan_loai_co_luong(du_lieu_that())
    so = a.drop(columns="mo_hinh")
    return [len(a), bool(((so >= 0) & (so <= 1) | so.isna()).all().all()), a.equals(b)]


@ca("KT21", M, "Phân cụm: k trong 2..6, tổng số tin các cụm = số tin có lương tháng, PCA giữ 0-100%",
    "file sạch mới nhất", [True, True, True])
def _():
    ho_so, _, tt = pt.phan_cum(du_lieu_that())
    return [2 <= tt["k_tot_nhat"] <= 6, int(ho_so["so_tin"].sum()) == len(pt.loc_luong_thang(du_lieu_that())),
            0 < tt["pca_giai_thich_%"] <= 100]


@ca("KT22", M, "Kiểm định: đủ 7 dòng, mọi p-value trong [0, 1], kết luận khớp với α = 0,05",
    "file sạch mới nhất", [7, True, True])
def _():
    kd = pt.kiem_dinh(du_lieu_that())
    p = kd["p_value"].astype(float)
    khop = ((p < pt.ALPHA) == kd["ket_luan"].str.startswith("Bác bỏ")).all()
    return [len(kd), bool(p.between(0, 1).all()), bool(khop)]


# =========================================================================== 4. Đầu vào không hợp lệ
V = "4. Đầu vào không hợp lệ"


def loi(ham):
    """Chạy ham(); trả về tên lỗi + câu báo (hoặc 'không lỗi')."""
    try:
        ham()
        return "không lỗi"
    except Exception as e:                                        # noqa: BLE001 — muốn bắt mọi lỗi để ghi lại
        return f"{type(e).__name__}: {e}"


@ca("KT23", V, "File thô thiếu cột chính (không có cột lương) -> dừng, báo rõ tên file",
    "cột: job_id, title, company, location_text", "ValueError có tên file")
def _():
    f = ghi_csv("thieu_cot_2026-12-01.csv", "job_id,title,company,location_text\n1,Việc A,Cty A,Hà Nội\n")
    kq = loi(lambda: ls.doc_file_tho(f))
    return "ValueError có tên file" if kq.startswith("ValueError") and f.name in kq else kq


@ca("KT24", V, "File thô lưu bằng Excel kiểu cũ (mã hóa Windows, dấu ;) -> vẫn đọc, nhắc lưu CSV UTF-8",
    "file cp1258, phân cách ';'", [1, "Thực tập sinh", True])
def _():
    f = ghi_csv("excel_cu_2026-12-01.csv", "source;job_id;title;company;salary_text;location_text\n"
                                           "careerviet;1;Thực tập sinh;Cty A;4 triệu;Hà Nội\n", encoding="cp1258")
    df, ghi_chu = ls.doc_file_tho(f)
    return [len(df), df["title"].iloc[0], any("UTF-8" in g for g in ghi_chu)]


@ca("KT25", V, "Lương ngoại tệ nhưng thiếu tỷ giá -> báo lỗi, không âm thầm coi là VND",
    "'500 USD', bảng tỷ giá rỗng", "KeyError")
def _(): return loi(lambda: ls.parse_salary("500 USD", {})).split(":")[0]


@ca("KT26", V, "Ô lương trống / None không làm chương trình dừng", "None ; '' ; NaN", [(None, None, None, None)] * 3)
def _(): return [ls.parse_salary(t, TG) for t in (None, "", float("nan"))]


@ca("KT27", V, "File sạch bị sửa tay mất cột -> báo lỗi tiếng Việt, chỉ cách sửa",
    "file sạch bỏ cột salary_mid", "LoiDuLieu nhắc chạy 2_lam_sach.py")
def _():
    sach = pd.read_csv(max(pt.CLEAN_DIR.glob("jobs_clean_*.csv")), nrows=3).drop(columns="salary_mid")
    f = DATA / "sach_thieu_cot.csv"
    sach.to_csv(f, index=False)
    kq = loi(lambda: pt.tai_du_lieu(f))
    return "LoiDuLieu nhắc chạy 2_lam_sach.py" if kq.startswith("LoiDuLieu") and "2_lam_sach.py" in kq else kq


@ca("KT28", V, "Đường dẫn file sạch không tồn tại -> báo lỗi, không chạy tiếp", "data/khong_co.csv",
    "FileNotFoundError")
def _(): return loi(lambda: pt.tai_du_lieu(ROOT / "data" / "khong_co.csv")).split(":")[0]


@ca("KT29", V, "Không đọc được robots.txt (mất mạng) -> không tải trang nào của trang đó",
    "session.get giả lập lỗi mạng", False)
def _():
    goc = crawl.session.get

    def mat_mang(*a, **k):
        raise requests.ConnectionError("giả lập mất mạng")
    crawl.session.get = mat_mang
    try:
        return crawl.allowed("https://trang-thu.test/viec-lam/thuc-tap")
    finally:
        crawl.session.get = goc
        crawl._robots.pop("https://trang-thu.test", None)


@ca("KT30", V, "robots.txt cấm một thư mục -> không tải trang trong đó, trang khác vẫn tải",
    "robots.txt: 'User-agent: *  Disallow: /admin'", [False, True])
def _():
    class TraLoi:
        status_code, text = 200, "User-agent: *\nDisallow: /admin\n"
    goc = crawl.session.get
    crawl.session.get = lambda *a, **k: TraLoi()
    try:
        return [crawl.allowed("https://trang-thu2.test/admin/a"), crawl.allowed("https://trang-thu2.test/viec-lam")]
    finally:
        crawl.session.get = goc
        crawl._robots.pop("https://trang-thu2.test", None)


# =========================================================================== nhật ký lỗi
# Lỗi nhóm thật sự gặp trong quá trình làm dự án; "kiểm thử lại" là ca kiểm thử ở trên chạy lại sau khi sửa.
NHAT_KY_LOI = [
    ("L01", "Cao", "Bước 6 (loại hình)",
     "Tìm từ khóa 'intern' ra cả tin chính thức 'International Sales' -> lương thực tập bị đẩy lên",
     "Chỉ tính thực tập/part-time khi loại hình, ô Hình thức hoặc tiêu đề ghi rõ", "KT07, KT08"),
    ("L02", "Cao", "Bước 6 (loại hình)",
     "Vị trí cấp cao chọn loại 'việc làm thêm' (vd Trưởng phòng, 2.000-3.000 USD) lọt vào dữ liệu",
     "Thêm danh sách từ cấp cao + loại tin đòi từ 3 năm kinh nghiệm", "KT09"),
    ("L03", "Cao", "Bước 5 (quốc gia)",
     "Điều kiện viết 'is None' không đúng với pandas 3 (ô trống là NaN) -> lọc nước ngoài không chạy",
     "Đổi sang pd.isna", "KT14"),
    ("L04", "Trung bình", "Bước 3 (lương)",
     "Tỷ giá ngoại tệ ghi cố định trong code -> sai khi tỷ giá đổi (góp ý của giảng viên)",
     "Lấy tỷ giá Vietcombank theo ngày thu thập, lưu ty_gia.csv; thiếu ngày thì dùng ngày gần nhất và đánh dấu",
     "KT15, KT16, KT25"),
    ("L05", "Cao", "Bước 1 (gộp file)",
     "Mở file thô bằng Excel rồi lưu, Excel gộp cả dòng vào 1 ô -> cột source chứa cả dòng, mất tin",
     "Nhận ra dòng bị gộp và tách lại bằng csv.reader", "KT13"),
    ("L06", "Trung bình", "Bước 1 (gộp file)",
     "Cột bị đổi tên (vd 'job', 'Tiêu đề') không được nhận ra -> dừng hoặc mất dữ liệu",
     "Bảng tên khác cho từng cột + so khớp một phần tên", "KT12, KT23"),
    ("L07", "Trung bình", "Thu thập",
     "Không đọc được robots.txt thì chương trình coi như được phép tải hết",
     "Không đọc được thì coi như cấm, chỉ khi trang trả 404 mới hiểu là không có luật", "KT29, KT30"),
    ("L08", "Thấp", "Phân tích / web",
     "Cột 'còn hạn' tính lúc làm sạch, mở lại sau vài tuần vẫn báo còn hạn",
     "Tính lại theo ngày hôm nay mỗi lần đọc file sạch", "KT18"),
    ("L10", "Trung bình", "Bước 1 (gộp file)",
     "Phát hiện khi chạy ca KT24: file Excel kiểu cũ (cp1258) tách dấu thanh thành ký tự riêng, chương trình "
     "không gộp lại -> chữ trông giống nhưng so sánh khác (1 công ty có thể bị đếm thành 2). Rà lại dữ liệu thật: "
     "29 ô tên việc / tên công ty lấy từ web cũng bị tách dấu như vậy",
     "Đưa mọi ô và tên cột về dạng dựng sẵn (unicodedata NFC) ngay khi đọc file thô", "KT24"),
    ("L09", "Thấp", "Phân tích / web",
     "File sạch bị sửa tay mất cột -> web hiện lỗi code khó hiểu",
     "Kiểm tra cột khi đọc, báo lỗi tiếng Việt và cách sửa", "KT27"),
]


def ve_bieu_do(kq: pd.DataFrame, nk: pd.DataFrame, f: Path) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.5))
    bang = pd.crosstab(kq["nhom"], kq["trang_thai"]).reindex(columns=["Đạt", "Không đạt"], fill_value=0)
    bang.plot.barh(stacked=True, ax=a, color=["#8fd19e", "#f4a6a6"])
    a.set_title(f"Kết quả {len(kq)} ca kiểm thử theo nhóm")
    a.set_xlabel("Số ca kiểm thử")
    a.set_ylabel("")
    a.invert_yaxis()
    for i, (dat, khong) in enumerate(bang.values):
        a.text(dat + khong + 0.1, i, f"{dat}/{dat + khong} đạt", va="center")
    a.set_xlim(0, bang.sum(axis=1).max() + 2.5)
    muc = nk["muc_do"].value_counts().reindex(["Cao", "Trung bình", "Thấp"], fill_value=0)
    muc.plot.bar(ax=b, color=["#f4a6a6", "#ffd59e", "#a7c7e7"], rot=0)
    b.set_title(f"{len(nk)} lỗi đã phát hiện và sửa, theo mức độ")
    b.set_xlabel("Mức độ")
    b.set_ylabel("Số lỗi")
    for i, v in enumerate(muc.values):
        b.text(i, v + 0.05, str(v), ha="center")
    plt.tight_layout()
    plt.savefig(f, dpi=150)
    plt.close()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("=" * 70 + f"\nBƯỚC 5: KIỂM THỬ PHẦN MỀM — {len(CA)} ca kiểm thử\n" + "=" * 70)
    rows = []
    for ma, nhom, mo_ta, du_lieu, mong_doi, ham in CA:
        try:
            thuc_te = ham()
        except Exception as e:                                    # noqa: BLE001 — ca lỗi bất ngờ = không đạt
            thuc_te = f"LỖI BẤT NGỜ {type(e).__name__}: {e}"
        dat = thuc_te == mong_doi
        rows.append([ma, nhom, mo_ta, du_lieu, str(mong_doi), str(thuc_te), "Đạt" if dat else "Không đạt"])
        print(f"  {ma}  {'ĐẠT ' if dat else 'KHÔNG ĐẠT'}  {mo_ta}" + ("" if dat else f"\n        mong đợi {mong_doi}"
                                                                      f"\n        thực tế  {thuc_te}"))
    kq = pd.DataFrame(rows, columns=["ma_ca", "nhom", "mo_ta", "du_lieu_kiem_thu", "ket_qua_mong_doi",
                                     "ket_qua_thuc_te", "trang_thai"])
    trang_thai = dict(zip(kq["ma_ca"], kq["trang_thai"]))
    nk = pd.DataFrame(sorted(NHAT_KY_LOI), columns=["ma_loi", "muc_do", "vi_tri", "mo_ta_va_nguyen_nhan", "cach_sua",
                                            "ca_kiem_thu_lai"])
    nk["ket_qua_kiem_thu_lai"] = nk["ca_kiem_thu_lai"].map(
        lambda s: "Đạt" if all(trang_thai[c.strip()] == "Đạt" for c in s.split(",")) else "Không đạt")
    tk = pd.crosstab(kq["nhom"], kq["trang_thai"], margins=True, margins_name="Tổng").reset_index()

    kq.to_csv(OUT / "ket_qua_kiem_thu.csv", index=False, encoding="utf-8-sig")
    try:
        with pd.ExcelWriter(OUT / "ket_qua_kiem_thu.xlsx") as xw:
            kq.to_excel(xw, sheet_name="ca_kiem_thu", index=False)
            nk.to_excel(xw, sheet_name="nhat_ky_loi", index=False)
            tk.to_excel(xw, sheet_name="thong_ke", index=False)
    except PermissionError:
        sys.exit("LỖI: ket_qua_kiem_thu.xlsx đang mở trong Excel -> đóng file rồi chạy lại.")
    ve_bieu_do(kq, nk, OUT / "bieu_do_kiem_thu.png")

    so_dat = (kq["trang_thai"] == "Đạt").sum()
    print(f"\nKết quả: {so_dat}/{len(kq)} ca đạt ({so_dat / len(kq):.0%}).")
    print(tk.to_string(index=False))
    print(f"Nhật ký lỗi: {len(nk)} lỗi đã sửa, kiểm thử lại đạt {(nk['ket_qua_kiem_thu_lai'] == 'Đạt').sum()}/{len(nk)}")
    print(f"Đã lưu kết quả vào {OUT}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
