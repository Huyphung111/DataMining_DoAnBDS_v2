# -*- coding: utf-8 -*-
"""
Giai đoạn 1: EDA & Làm sạch chung dữ liệu bất động sản

Mục tiêu của giai đoạn 1:
- Chỉ xử lý những lỗi chung cho 3 prototype: Đất, Căn hộ chung cư, Nhà riêng
- Không làm sạch quá sâu theo từng loại, vì phần đó sẽ xử lý ở giai đoạn riêng
- Giữ lại Title, Description, Property Type Slug để phục vụ chuẩn hóa location,
  sửa sai prototype và trích xuất feature ở các giai đoạn sau

Input mặc định:
    data/raw/data_public.csv

Output:
    data/interim/data_common_cleaned.csv
    data/interim/data_common_cleaned_suspect_type.csv
    reports/giai_doan_1_report.txt
    reports/eda_distributions.png
"""

import os
import re
import unicodedata

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ═══════════════════════════════════════════════════════════════════════════
# CẤU HÌNH ĐƯỜNG DẪN
# ═══════════════════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_CSV = os.path.join(BASE_DIR, "data", "raw", "data_public.csv")
OUT_DIR = os.path.join(BASE_DIR, "data", "interim")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

OUT_CSV = os.path.join(OUT_DIR, "data_common_cleaned.csv")
SUSPECT_TYPE_CSV = os.path.join(OUT_DIR, "data_common_cleaned_suspect_type.csv")
REPORT_TXT = os.path.join(REPORT_DIR, "giai_doan_1_report.txt")
EDA_PNG = os.path.join(REPORT_DIR, "eda_distributions.png")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# Nếu bạn chạy thử trong notebook/Colab và file nằm cùng thư mục script,
# đoạn này giúp tránh lỗi không tìm thấy data/raw/data_public.csv
if not os.path.exists(RAW_CSV):
    fallback_csv = os.path.join(BASE_DIR, "data_public.csv")
    if os.path.exists(fallback_csv):
        RAW_CSV = fallback_csv


# ═══════════════════════════════════════════════════════════════════════════
# HÀM TIỆN ÍCH
# ═══════════════════════════════════════════════════════════════════════════
log_lines = []

def log(msg=""):
    print(msg)
    log_lines.append(str(msg))


def normalize_spaces(value):
    """Chuẩn hóa khoảng trắng cơ bản, chưa thay đổi nội dung gốc quá mạnh."""
    if pd.isna(value):
        return np.nan
    text = str(value).strip()
    text = re.sub(r"\s+", " ", text)
    return text


def strip_accents(text):
    """Bỏ dấu tiếng Việt để phục vụ dò keyword, không dùng thay thế dữ liệu gốc."""
    if pd.isna(text):
        return ""
    text = str(text)
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = text.replace("đ", "d").replace("Đ", "D")
    return text.lower()


def contains_any_no_accent(text, keywords):
    text_norm = strip_accents(text)
    return any(keyword in text_norm for keyword in keywords)


def safe_value_counts(series):
    if series is None:
        return pd.Series(dtype="int64")
    return series.value_counts(dropna=False)


def log_basic_stats(df, title):
    log(f"\n  [{title}]")
    for col in ["Price", "Area"]:
        if col in df.columns:
            s = df[col].describe()
            log(
                f"    {col}: min={s['min']:,.2f}  "
                f"median={s['50%']:,.2f}  mean={s['mean']:,.2f}  max={s['max']:,.2f}"
            )


def save_eda_chart(df, path):
    target_types = ["Đất", "Căn hộ chung cư", "Nhà riêng"]
    df_3 = df[df["Property Type"].isin(target_types)].copy()

    if df_3.empty:
        log("  Không có dữ liệu 3 prototype để vẽ EDA.")
        return

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("EDA — Phân bố Price & Area theo loại BĐS", fontsize=14)

    for ptype in target_types:
        sub = df_3[df_3["Property Type"] == ptype]
        if sub.empty:
            continue
        p99_price = sub["Price"].quantile(0.99)
        sub[sub["Price"] <= p99_price]["Price"].hist(
            ax=axes[0, 0], bins=50, alpha=0.6, label=ptype
        )
    axes[0, 0].set_title("Phân bố Price (≤ P99)")
    axes[0, 0].set_xlabel("Price (triệu đồng)")
    axes[0, 0].legend()

    for ptype in target_types:
        sub = df_3[df_3["Property Type"] == ptype]
        if sub.empty:
            continue
        p99_area = sub["Area"].quantile(0.99)
        sub[sub["Area"] <= p99_area]["Area"].hist(
            ax=axes[0, 1], bins=50, alpha=0.6, label=ptype
        )
    axes[0, 1].set_title("Phân bố Area (≤ P99)")
    axes[0, 1].set_xlabel("Area (m²)")
    axes[0, 1].legend()

    df_3.boxplot(column="Price", by="Property Type", ax=axes[1, 0], showfliers=False)
    axes[1, 0].set_title("Boxplot Price theo loại, bỏ outlier cực đoan")
    axes[1, 0].set_xlabel("")

    df_3["Property Type"].value_counts().plot(kind="bar", ax=axes[1, 1])
    axes[1, 1].set_title("Số dòng theo Property Type")
    axes[1, 1].tick_params(axis="x", rotation=30)

    plt.tight_layout()
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()


# ═══════════════════════════════════════════════════════════════════════════
# CHƯƠNG TRÌNH CHÍNH
# ═══════════════════════════════════════════════════════════════════════════
log("=" * 80)
log("GIAI ĐOẠN 1 — EDA & LÀM SẠCH CHUNG DỮ LIỆU BĐS")
log("=" * 80)
log(f"Input : {RAW_CSV}")
log(f"Output: {OUT_CSV}")

if not os.path.exists(RAW_CSV):
    raise FileNotFoundError(
        f"Không tìm thấy file input: {RAW_CSV}\n"
        "Hãy đặt data_public.csv vào data/raw/ hoặc cùng thư mục với script."
    )

rows_after = {}

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.1 — ĐỌC DỮ LIỆU & CHUẨN HÓA KIỂU CƠ BẢN
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.1: ĐỌC DỮ LIỆU & CHUẨN HÓA KIỂU CƠ BẢN ──")
df = pd.read_csv(RAW_CSV, low_memory=False)
rows_after["0_raw"] = len(df)

log(f"  Rows gốc: {len(df):,}")
log(f"  Columns : {len(df.columns)} → {list(df.columns)}")

# Chuẩn hóa numeric cho các cột quan trọng
numeric_cols = [
    "Price", "Area", "Width", "Length", "Bedrooms", "Bathrooms", "Floors",
    "Alley Width", "Latitude", "Longitude", "Agent Listing Count"
]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Chuẩn hóa khoảng trắng cho các cột text quan trọng
text_cols = [
    "Title", "Description", "Location", "Property Type", "Property Type Slug",
    "Position", "Direction", "Road Type", "Province"
]
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].apply(normalize_spaces)

log("  Đã chuẩn hóa kiểu số và khoảng trắng text cơ bản.")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.2 — EDA CƠ BẢN
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.2: EDA CƠ BẢN ──")

log("\n  [Phân bố Property Type]")
if "Property Type" in df.columns:
    pt_counts = df["Property Type"].value_counts(dropna=False)
    for k, v in pt_counts.items():
        log(f"    {str(k):<30} {v:>6,}  ({v/len(df)*100:.1f}%)")

log_basic_stats(df, "Thống kê Price & Area ban đầu")

log("\n  [Missing values, chỉ hiện cột có null]")
miss = df.isnull().sum()
for col, n in miss[miss > 0].items():
    log(f"    {col:<25} {n:>6,}  ({n/len(df)*100:.1f}%)")

save_eda_chart(df, EDA_PNG)
log(f"\n  → Biểu đồ EDA lưu tại: {EDA_PNG}")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.3 — LỌC 3 PROTOTYPE CHÍNH
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.3: LỌC 3 LOẠI BĐS CHÍNH ──")
kept_types = ["Đất", "Căn hộ chung cư", "Nhà riêng"]

if "Property Type" not in df.columns:
    raise KeyError("Thiếu cột Property Type, không thể lọc prototype.")

dropped_type = df[~df["Property Type"].isin(kept_types)]
log(f"  Loại bỏ không thuộc 3 prototype: {len(dropped_type):,} dòng")
if len(dropped_type) > 0:
    log(f"  Các loại bị loại: {list(dropped_type['Property Type'].dropna().unique())}")

df = df[df["Property Type"].isin(kept_types)].copy()
rows_after["1.3_filter_type"] = len(df)
log(f"  Còn lại: {len(df):,} dòng")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.4 — LOẠI DUPLICATE
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.4: LOẠI DUPLICATE ──")

if "Listing ID" in df.columns:
    dup_id = df.duplicated(subset=["Listing ID"], keep="first")
    log(f"  Duplicate theo Listing ID: {dup_id.sum():,} dòng")
    df = df[~dup_id].copy()
else:
    log("  Không có cột Listing ID, bỏ qua duplicate theo ID.")

content_subset = [c for c in ["Title", "Price", "Area", "Location"] if c in df.columns]
if len(content_subset) >= 3:
    dup_content = df.duplicated(subset=content_subset, keep="first")
    log(f"  Duplicate theo {content_subset}: {dup_content.sum():,} dòng")
    df = df[~dup_content].copy()
else:
    log("  Không đủ cột để kiểm tra duplicate theo nội dung.")

rows_after["1.4_dedup"] = len(df)
log(f"  Còn lại: {len(df):,} dòng")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.5 — LỖI CRAWL LOCATION & NULL TARGET
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.5: LOẠI LỖI CRAWL & NULL TARGET ──")

if "Location" in df.columns:
    loc_parts = df["Location"].fillna("").str.split(",").str.len()
    crawl_err = loc_parts > 8
    log(f"  Lỗi crawl Location > 8 phần tử: {crawl_err.sum():,} dòng")
    df = df[~crawl_err].copy()
else:
    log("  Không có cột Location, bỏ qua kiểm tra lỗi crawl Location.")

null_price = df["Price"].isna() | (df["Price"] <= 0)
null_area = df["Area"].isna() | (df["Area"] <= 0)
log(f"  Price null / <= 0: {null_price.sum():,} dòng")
log(f"  Area  null / <= 0: {null_area.sum():,} dòng")
df = df[~(null_price | null_area)].copy()

# Lọc cực đoan chung rất rộng, chỉ bắt lỗi chắc chắn vô lý
common_bad = (
    (df["Price"] > 1_000_000_000) |
    (df["Area"] > 1_000_000_000)
)
log(f"  Price hoặc Area vượt ngưỡng cực rộng: {common_bad.sum():,} dòng")
df = df[~common_bad].copy()

rows_after["1.5_crawl_null"] = len(df)
log(f"  Còn lại: {len(df):,} dòng")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.6 — BỎ CỘT KHÔNG DÙNG Ở GIAI ĐOẠN SAU
# Lưu ý: KHÔNG bỏ Title, Description, Property Type Slug ở giai đoạn này
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.6: BỎ CỘT KHÔNG DÙNG CHUNG ──")
drop_cols = [
    "Avatar", "VIP Account", "Agent Role", "Agent Name", "Agent Listing Count",
    "Scraped At", "Last Updated", "Last Updated Date", "Province"
]
existing_drop_cols = [c for c in drop_cols if c in df.columns]
df = df.drop(columns=existing_drop_cols)
log(f"  Đã bỏ {len(existing_drop_cols)} cột: {existing_drop_cols}")
log("  Vẫn giữ Title, Description, Property Type Slug để xử lý ở giai đoạn sau.")
rows_after["1.6_drop_unused"] = len(df)

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.7 — ĐIỀU TRA & XỬ LÝ LỖI ĐƠN VỊ PRICE CĂN HỘ
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.7: ĐIỀU TRA LỖI ĐƠN VỊ PRICE CĂN HỘ ──")

can_ho_mask = df["Property Type"] == "Căn hộ chung cư"
can_ho = df[can_ho_mask].copy()
can_ho["unit_price"] = can_ho["Price"] / can_ho["Area"]

log(f"  Tổng dòng căn hộ: {len(can_ho):,}")

mask_normal = can_ho["unit_price"].between(10, 300)
mask_suspicious = can_ho["unit_price"] > 1000
mask_grey = ~(mask_normal | mask_suspicious)

log(f"  Nhóm A hợp lý 10–300 tr/m² : {mask_normal.sum():,} dòng ({mask_normal.mean()*100:.1f}%)")
log(f"  Nhóm B nghi lỗi >1000 tr/m²: {mask_suspicious.sum():,} dòng ({mask_suspicious.mean()*100:.1f}%)")
log(f"  Nhóm C vùng xám còn lại    : {mask_grey.sum():,} dòng ({mask_grey.mean()*100:.1f}%)")

if mask_suspicious.sum() > 0 and "Title" in can_ho.columns:
    log("\n  [Mẫu 20 dòng căn hộ nghi lỗi đơn vị]")
    sample_B = can_ho[mask_suspicious][["Title", "Area", "Price", "unit_price"]].sample(
        min(20, mask_suspicious.sum()), random_state=42
    )
    for _, row in sample_B.iterrows():
        title_short = str(row["Title"])[:70]
        log(
            f"    Area={row['Area']:,.1f}m²  Price={row['Price']:,.0f}  "
            f"unit={row['unit_price']:,.0f} | {title_short}"
        )

# Nhóm B: thử chia 1000
can_ho_B = can_ho[mask_suspicious].copy()
can_ho_B["unit_price_fixed"] = (can_ho_B["Price"] / 1000) / can_ho_B["Area"]
rescuable_B = can_ho_B["unit_price_fixed"].between(10, 300)
rescued_B_idx = can_ho_B[rescuable_B].index
dropped_B_idx = can_ho_B[~rescuable_B].index

# Nhóm C: giữ nguyên nếu đã hợp lý, thử chia 1000 nếu chưa hợp lý
can_ho_C = can_ho[mask_grey].copy()
can_ho_C["unit_price"] = can_ho_C["Price"] / can_ho_C["Area"]
can_ho_C["unit_price_fixed"] = (can_ho_C["Price"] / 1000) / can_ho_C["Area"]
c_ok_already = can_ho_C["unit_price"].between(10, 300)
c_rescuable = can_ho_C["unit_price_fixed"].between(10, 300)
rescued_C_idx = can_ho_C[c_rescuable & ~c_ok_already].index
dropped_C_idx = can_ho_C[~c_ok_already & ~c_rescuable].index

log(f"\n  Chia 1000 cứu được nhóm B: {len(rescued_B_idx):,} dòng")
log(f"  Nhóm B không cứu được     : {len(dropped_B_idx):,} dòng")
log(f"  Chia 1000 cứu được nhóm C: {len(rescued_C_idx):,} dòng")
log(f"  Nhóm C không cứu được     : {len(dropped_C_idx):,} dòng")

# Áp sửa đơn vị
if len(rescued_B_idx) > 0:
    df.loc[rescued_B_idx, "Price"] = df.loc[rescued_B_idx, "Price"] / 1000
if len(rescued_C_idx) > 0:
    df.loc[rescued_C_idx, "Price"] = df.loc[rescued_C_idx, "Price"] / 1000

bad_apartment_idx = list(dropped_B_idx) + list(dropped_C_idx)
df = df.drop(index=bad_apartment_idx)

log(f"  → Đã hiệu chỉnh Price / 1000: {len(rescued_B_idx) + len(rescued_C_idx):,} dòng")
log(f"  → Đã loại căn hộ không cứu được: {len(bad_apartment_idx):,} dòng")

# Verify căn hộ sau xử lý
can_ho_after = df[df["Property Type"] == "Căn hộ chung cư"].copy()
if len(can_ho_after) > 0:
    up_after = can_ho_after["Price"] / can_ho_after["Area"]
    log("\n  [Verify unit_price căn hộ sau xử lý]")
    log(
        f"    min={up_after.min():.1f}  median={up_after.median():.1f}  "
        f"mean={up_after.mean():.1f}  max={up_after.max():.1f}"
    )
    log(f"    Dòng > 1000 tr/m² còn lại: {(up_after > 1000).sum():,}")

rows_after["1.7_apartment_unit_fix"] = len(df)
log(f"  Còn lại: {len(df):,} dòng")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.8 — TẠO CỘT AUDIT & LOG CHO MÔ HÌNH SAU NÀY
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.8: TẠO CỘT AUDIT & LOG ──")

df["price_per_m2_audit"] = df["Price"] / df["Area"]
df["log_price"] = np.log1p(df["Price"])
df["log_area"] = np.log1p(df["Area"])

log("  Đã tạo price_per_m2_audit, log_price, log_area.")
log("  Lưu ý: price_per_m2_audit chỉ dùng kiểm tra outlier, không đưa vào X khi train.")

log("\n  [Thống kê price_per_m2_audit sau xử lý]")
for ptype in ["Đất", "Căn hộ chung cư", "Nhà riêng"]:
    sub = df[df["Property Type"] == ptype]
    if sub.empty:
        continue
    s = sub["price_per_m2_audit"].describe()
    log(
        f"    {ptype:<20} min={s['min']:,.2f}  median={s['50%']:,.2f}  "
        f"mean={s['mean']:,.2f}  max={s['max']:,.2f}"
    )

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.9 — XỬ LÝ TỌA ĐỘ SAI CỰC ĐOAN
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.9: XỬ LÝ TỌA ĐỘ SAI CỰC ĐOAN ──")

if "Latitude" in df.columns:
    lat_bad = df["Latitude"].notna() & ~df["Latitude"].between(10, 12)
    log(f"  Latitude ngoài khoảng 10–12: {lat_bad.sum():,} dòng → chuyển NaN")
    df.loc[lat_bad, "Latitude"] = np.nan
else:
    log("  Không có cột Latitude.")

if "Longitude" in df.columns:
    lon_bad = df["Longitude"].notna() & ~df["Longitude"].between(106, 108)
    log(f"  Longitude ngoài khoảng 106–108: {lon_bad.sum():,} dòng → chuyển NaN")
    df.loc[lon_bad, "Longitude"] = np.nan
else:
    log("  Không có cột Longitude.")

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 1.10 — GẮN CỜ NGHI NGỜ SAI PROTOTYPE
# Không sửa mạnh ở đây, chỉ tạo flag để xử lý sau
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 1.10: GẮN CỜ NGHI NGỜ SAI PROTOTYPE ──")

# Tạo text tổng hợp để dò keyword
for col in ["Title", "Description", "Property Type Slug"]:
    if col not in df.columns:
        df[col] = ""

df["_text_all_for_audit"] = (
    df["Title"].fillna("").astype(str) + " " +
    df["Description"].fillna("").astype(str) + " " +
    df["Property Type Slug"].fillna("").astype(str)
)

land_keywords = [
    "dat", "lo dat", "nen", "dat nen", "tho cu", "dat vuon",
    "dat nong nghiep", "dat trong", "ban nen"
]
apartment_keywords = [
    "can ho", "chung cu", "apartment", "officetel", "studio",
    "block", "tower", "toa", "pn", "phong ngu"
]
house_keywords = [
    "nha rieng", "nha pho", "nha hem", "nha mat tien", "biet thu",
    "shophouse", "nha xay", "nha cap"
]

df["flag_text_land"] = df["_text_all_for_audit"].apply(lambda x: contains_any_no_accent(x, land_keywords))
df["flag_text_apartment"] = df["_text_all_for_audit"].apply(lambda x: contains_any_no_accent(x, apartment_keywords))
df["flag_text_house"] = df["_text_all_for_audit"].apply(lambda x: contains_any_no_accent(x, house_keywords))

# Cờ nghi ngờ sai loại: chưa sửa nhãn, chỉ đánh dấu để kiểm tra sau
df["flag_suspect_type"] = False

# Nhà riêng nhưng text nghiêng về đất hoặc căn hộ
df.loc[(df["Property Type"] == "Nhà riêng") & df["flag_text_land"], "flag_suspect_type"] = True
df.loc[(df["Property Type"] == "Nhà riêng") & df["flag_text_apartment"], "flag_suspect_type"] = True

# Đất nhưng text nghiêng về căn hộ hoặc nhà
df.loc[(df["Property Type"] == "Đất") & df["flag_text_apartment"], "flag_suspect_type"] = True

# Căn hộ nhưng text nghiêng mạnh về đất
# Điều kiện loại trừ từ "đất" xuất hiện chung chung có thể được kiểm tra kỹ ở file suspect
# Ở đây chỉ flag để bạn xem, không xóa
_df_apartment_land = (df["Property Type"] == "Căn hộ chung cư") & df["flag_text_land"] & ~df["flag_text_apartment"]
df.loc[_df_apartment_land, "flag_suspect_type"] = True

log(f"  flag_text_land      : {df['flag_text_land'].sum():,} dòng")
log(f"  flag_text_apartment : {df['flag_text_apartment'].sum():,} dòng")
log(f"  flag_text_house     : {df['flag_text_house'].sum():,} dòng")
log(f"  flag_suspect_type   : {df['flag_suspect_type'].sum():,} dòng")

# Bỏ cột phụ nội bộ, giữ các flag audit
# Nếu muốn giữ để debug, bạn có thể comment dòng bên dưới
# df = df.drop(columns=["_text_all_for_audit"])

rows_after["1.10_flags"] = len(df)

# ═══════════════════════════════════════════════════════════════════════════
# TỔNG KẾT GIAI ĐOẠN 1
# ═══════════════════════════════════════════════════════════════════════════
log("\n" + "=" * 80)
log("TỔNG KẾT GIAI ĐOẠN 1")
log("=" * 80)
log(f"  {'Bước':<40} {'Rows còn lại':>12}  {'Đã loại':>10}")
log(f"  {'-'*40} {'-'*12}  {'-'*10}")

labels = {
    "0_raw": "Dữ liệu gốc",
    "1.3_filter_type": "Sau lọc 3 prototype",
    "1.4_dedup": "Sau loại duplicate",
    "1.5_crawl_null": "Sau lỗi crawl + target lỗi",
    "1.6_drop_unused": "Sau bỏ cột không dùng",
    "1.7_apartment_unit_fix": "Sau xử lý đơn vị căn hộ",
    "1.10_flags": "Sau tạo cột audit/flag",
}

prev = rows_after["0_raw"]
for key, label in labels.items():
    if key not in rows_after:
        continue
    n = rows_after[key]
    dropped = prev - n if key != "0_raw" else 0
    log(f"  {label:<40} {n:>12,}  {dropped:>10,}")
    prev = n

log(f"\n  Tổng loại từ dữ liệu gốc: {rows_after['0_raw'] - len(df):,} dòng")
log(f"  Columns sau Giai đoạn 1 ({len(df.columns)}): {list(df.columns)}")

log("\n  [Phân bố 3 loại BĐS sau làm sạch chung]")
for k, v in df["Property Type"].value_counts().items():
    log(f"    {k:<25} {v:>6,}  ({v/len(df)*100:.1f}%)")

log("\n  [Thống kê Price sau làm sạch chung]")
for ptype in ["Đất", "Căn hộ chung cư", "Nhà riêng"]:
    sub = df[df["Property Type"] == ptype]
    if sub.empty:
        continue
    s = sub["Price"].describe()
    log(
        f"    {ptype:<20} min={s['min']:,.0f}  median={s['50%']:,.0f}  "
        f"mean={s['mean']:,.0f}  max={s['max']:,.0f}"
    )

log("\n  [Checklist đủ điều kiện chuyển sang chuẩn hóa Location / tách riêng]")
check_items = {
    "Chỉ còn 3 prototype": set(df["Property Type"].dropna().unique()).issubset(set(kept_types)),
    "Price không null và > 0": bool((df["Price"].notna() & (df["Price"] > 0)).all()),
    "Area không null và > 0": bool((df["Area"].notna() & (df["Area"] > 0)).all()),
    "Có price_per_m2_audit": "price_per_m2_audit" in df.columns,
    "Có log_price": "log_price" in df.columns,
    "Có log_area": "log_area" in df.columns,
    "Còn giữ Title": "Title" in df.columns,
    "Còn giữ Description": "Description" in df.columns,
    "Có flag_suspect_type": "flag_suspect_type" in df.columns,
}
for name, ok in check_items.items():
    log(f"    {'OK' if ok else 'FAIL'} - {name}")

# ═══════════════════════════════════════════════════════════════════════════
# LƯU OUTPUT
# ═══════════════════════════════════════════════════════════════════════════
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
log(f"\n  → Đã lưu dữ liệu sạch chung: {OUT_CSV}")

suspect_cols = [
    c for c in [
        "Listing ID", "Property Type", "Title", "Description", "Property Type Slug",
        "Price", "Area", "price_per_m2_audit", "Location",
        "flag_text_land", "flag_text_apartment", "flag_text_house", "flag_suspect_type"
    ] if c in df.columns
]
df[df["flag_suspect_type"]][suspect_cols].to_csv(
    SUSPECT_TYPE_CSV, index=False, encoding="utf-8-sig"
)
log(f"  → Đã lưu dòng nghi ngờ sai prototype: {SUSPECT_TYPE_CSV}")

with open(REPORT_TXT, "w", encoding="utf-8") as f:
    f.write("\n".join(log_lines))
log(f"  → Báo cáo: {REPORT_TXT}")

log("\nGiai đoạn 1 hoàn tất. File này phù hợp để đưa sang bước chuẩn hóa Location rồi mới tách 3 prototype.\n")
