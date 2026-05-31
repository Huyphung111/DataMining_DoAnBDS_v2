# -*- coding: utf-8 -*-
"""
Giai đoạn 2: Chuẩn hoá Location theo danh mục phường/xã mới,
sau đó tách 3 prototype: Nhà riêng, Căn hộ chung cư, Đất.

Input chính:
    data/interim/data_common_cleaned.csv
    mapping/chuan_hoa_phuong_xa_thay_the.md

Output:
    data/interim/data_location_normalized.csv
    data/interim/location_needs_review.csv
    data/interim/location_non_standard_ward.csv
    data/interim/house_location_normalized.csv
    data/interim/apartment_location_normalized.csv
    data/interim/land_location_normalized.csv
    reports/giai_doan_2_report.txt

Ghi chú:
    - File input nên là output của giai_doan_1_common_cleaning_improved.py
    - Code này chưa clean outlier riêng từng prototype, chỉ chuẩn hoá Location và tách file nền
    - price_per_m2_audit chỉ dùng kiểm tra lỗi, không đưa vào X khi train
"""

import os
import re
import sys
import unicodedata
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)

# ═══════════════════════════════════════════════════════════════════════════
# 0. CẤU HÌNH ĐƯỜNG DẪN
# ═══════════════════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_INTERIM_DIR = os.path.join(BASE_DIR, "data", "interim")
MAPPING_DIR = os.path.join(BASE_DIR, "mapping")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
SRC_DIR = os.path.join(BASE_DIR, "src")

os.makedirs(DATA_INTERIM_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

IN_CSV = os.path.join(DATA_INTERIM_DIR, "data_common_cleaned.csv")
MAP_FILE = os.path.join(MAPPING_DIR, "chuan_hoa_phuong_xa_thay_the.md")

OUT_CSV = os.path.join(DATA_INTERIM_DIR, "data_location_normalized.csv")
REVIEW_CSV = os.path.join(DATA_INTERIM_DIR, "location_needs_review.csv")
NON_STANDARD_CSV = os.path.join(DATA_INTERIM_DIR, "location_non_standard_ward.csv")

HOUSE_CSV = os.path.join(DATA_INTERIM_DIR, "house_location_normalized.csv")
APARTMENT_CSV = os.path.join(DATA_INTERIM_DIR, "apartment_location_normalized.csv")
LAND_CSV = os.path.join(DATA_INTERIM_DIR, "land_location_normalized.csv")

REPORT = os.path.join(REPORT_DIR, "giai_doan_2_report.txt")

# Nếu chạy thử trong cùng thư mục file .py, cho phép fallback nhẹ
if not os.path.exists(IN_CSV):
    fallback = os.path.join(BASE_DIR, "data_common_cleaned.csv")
    if os.path.exists(fallback):
        IN_CSV = fallback

if not os.path.exists(MAP_FILE):
    fallback = os.path.join(BASE_DIR, "chuan_hoa_phuong_xa_thay_the.md")
    if os.path.exists(fallback):
        MAP_FILE = fallback

# Import mapping chính nếu project có module này
sys.path.insert(0, SRC_DIR)
try:
    import ward_mapping_nq1685 as nq1685
except Exception:
    nq1685 = None

log_lines = []
def log(msg=""):
    print(msg)
    log_lines.append(str(msg))

# ═══════════════════════════════════════════════════════════════════════════
# 1. HÀM TIỆN ÍCH
# ═══════════════════════════════════════════════════════════════════════════

def normalize_unicode_text(value):
    """Chuẩn hóa Unicode NFC + khoảng trắng, giữ nguyên chữ hoa/thường."""
    if pd.isna(value):
        return np.nan
    text = str(value)
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text if text else np.nan


def normalize_key(value):
    """Key để so khớp: Unicode NFC + lowercase + gom khoảng trắng."""
    value = normalize_unicode_text(value)
    if pd.isna(value):
        return None
    return str(value).lower()


def strip_admin_prefix(value):
    """Bỏ prefix quận/huyện/tp/thành phố để so khớp district linh hoạt."""
    key = normalize_key(value)
    if key is None:
        return None
    key = re.sub(r"^(quận|huyện|tp\.|thành phố)\s+", "", key)
    return key.strip()


def remove_new_marker(value):
    if pd.isna(value):
        return np.nan
    text = normalize_unicode_text(value)
    text = re.sub(r"\s*\(M[oớ]i\)\s*", "", text, flags=re.IGNORECASE)
    return normalize_unicode_text(text)


def load_mapping(md_path):
    """Parse bảng mapping từ file .md → {district: {old_ward: new_ward}}."""
    mapping = {}
    current_district = None

    with open(md_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = normalize_unicode_text(raw_line)
            if pd.isna(line):
                continue

            m_head = re.match(r"^##\s+\d+\.\s+(.+)", line)
            if m_head:
                current_district = normalize_unicode_text(m_head.group(1))
                mapping[current_district] = {}
                continue

            m_row = re.match(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$", line)
            if m_row and current_district:
                old_w = normalize_unicode_text(m_row.group(1))
                new_w = normalize_unicode_text(m_row.group(2))
                if old_w not in ("Tên cũ", "---", "") and not str(old_w).startswith("--"):
                    mapping[current_district][old_w] = new_w

    return mapping


def load_current_wards(md_path):
    """Load danh mục chuẩn 168 đơn vị từ block HCM_CURRENT_WARDS trong .md."""
    wards = []
    in_python_block = False

    with open(md_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = unicodedata.normalize("NFC", raw_line)
            if "HCM_CURRENT_WARDS" in line and "[" in line:
                in_python_block = True
            if in_python_block:
                wards.extend(re.findall(r"'([^']+)'", line))
                if "]" in line:
                    break

    wards = [normalize_unicode_text(w) for w in wards]
    wards = [w for w in wards if not pd.isna(w)]
    return set(wards)


def build_standard_lookup(current_wards):
    """Tạo lookup key → tên ward chuẩn sau Unicode normalize."""
    return {normalize_key(w): w for w in current_wards}


def standardize_ward_name(ward, standard_lookup):
    """Trả về ward đúng chuẩn nếu key khớp danh mục chuẩn, ngược lại trả ward đã normalize."""
    ward_norm = normalize_unicode_text(ward)
    if pd.isna(ward_norm):
        return np.nan
    key = normalize_key(ward_norm)
    return standard_lookup.get(key, ward_norm)


def district_to_mapping_key(district_raw, raw_mapping):
    """Tìm district trong bảng mapping, cho phép so khớp linh hoạt prefix."""
    if pd.isna(district_raw):
        return None

    d_key = normalize_key(district_raw)
    d_clean = strip_admin_prefix(district_raw)

    for map_key in raw_mapping:
        mk_key = normalize_key(map_key)
        mk_clean = strip_admin_prefix(map_key)

        if d_key == mk_key or d_clean == mk_clean:
            return map_key

    return None


def safe_col_list(df, columns):
    """Chỉ giữ các cột thực sự tồn tại trong df."""
    return [c for c in columns if c in df.columns]

# ═══════════════════════════════════════════════════════════════════════════
# 2. ĐỌC DỮ LIỆU VÀ CHUẨN HÓA TEXT NỀN
# ═══════════════════════════════════════════════════════════════════════════
log("=" * 78)
log("GIAI ĐOẠN 2 — CHUẨN HÓA LOCATION & TÁCH 3 PROTOTYPE")
log("=" * 78)

if not os.path.exists(IN_CSV):
    raise FileNotFoundError(f"Không tìm thấy input: {IN_CSV}")
if not os.path.exists(MAP_FILE):
    raise FileNotFoundError(f"Không tìm thấy mapping file: {MAP_FILE}")

df = pd.read_csv(IN_CSV)
log(f"\nInput: {IN_CSV}")
log(f"  Rows   : {len(df):,}")
log(f"  Columns: {len(df.columns)}")

# Chuẩn hóa các cột text có khả năng dùng trong location và feature engineering
text_cols = [
    "Title", "Description", "Location", "Property Type", "Property Type Slug",
    "Position", "Direction", "Road Type"
]
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].apply(normalize_unicode_text)

# Bảo vệ các cột bắt buộc
required_cols = ["Location", "Property Type", "Price", "Area"]
missing_required = [c for c in required_cols if c not in df.columns]
if missing_required:
    raise ValueError(f"Thiếu cột bắt buộc: {missing_required}")

# Chỉ giữ đúng 3 prototype nếu file input còn dư loại khác
kept_types = ["Đất", "Căn hộ chung cư", "Nhà riêng"]
before_type = len(df)
df = df[df["Property Type"].isin(kept_types)].copy()
log(f"\nLọc 3 prototype: {before_type:,} → {len(df):,} dòng")

# Đảm bảo các cột audit từ giai đoạn 1 có tồn tại
if "price_per_m2_audit" not in df.columns:
    df["price_per_m2_audit"] = df["Price"] / df["Area"]
if "log_price" not in df.columns:
    df["log_price"] = np.log1p(df["Price"])
if "log_area" not in df.columns:
    df["log_area"] = np.log1p(df["Area"])

# ═══════════════════════════════════════════════════════════════════════════
# 3. LOAD DANH MỤC CHUẨN VÀ MAPPING
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.1: LOAD DANH MỤC PHƯỜNG/XÃ CHUẨN & MAPPING ──")
raw_mapping = load_mapping(MAP_FILE)
HCM_CURRENT_WARDS = load_current_wards(MAP_FILE)
STANDARD_LOOKUP = build_standard_lookup(HCM_CURRENT_WARDS)

log(f"  File mapping                 : {MAP_FILE}")
log(f"  Số quận/huyện có rule        : {len(raw_mapping)}")
log(f"  Tổng rule thay thế           : {sum(len(v) for v in raw_mapping.values())}")
log(f"  Số đơn vị chuẩn trong danh mục: {len(HCM_CURRENT_WARDS)}")
log(f"  Có module ward_mapping_nq1685 : {'Có' if nq1685 is not None else 'Không'}")

# ═══════════════════════════════════════════════════════════════════════════
# 4. PARSE LOCATION
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.2: PARSE LOCATION ──")

WARD_PREFIX = r"^(Phường|Xã|Thị trấn|Thị Trấn|Đặc khu)\s"
DISTRICT_PREFIX = r"^(Quận\s\d+|Quận\s[A-Za-zÀ-ỹ]+|Huyện\s|TP\.\s(?!Hồ)|Thành phố\s(?!Hồ))"
PROVINCE_SKIP = r"^TP\.\s*Hồ Chí Minh"

# Chỉ xem là địa giới mới nếu location chứa marker (Mới)
df["is_new"] = df["Location"].fillna("").str.contains(r"\(M[oớ]i\)", regex=True, case=False)
log(f"  is_new=True : {df['is_new'].sum():,} dòng ({df['is_new'].mean()*100:.1f}%)")
log(f"  is_new=False: {(~df['is_new']).sum():,} dòng ({(~df['is_new']).mean()*100:.1f}%)")


def parse_location(loc_raw):
    """Tách ward_raw và district_raw từ chuỗi Location."""
    if pd.isna(loc_raw):
        return np.nan, np.nan

    loc = remove_new_marker(loc_raw)
    if pd.isna(loc):
        return np.nan, np.nan

    parts = [normalize_unicode_text(p) for p in str(loc).split(",")]
    parts = [p for p in parts if not pd.isna(p)]

    ward = np.nan
    district = np.nan

    for part in parts:
        if re.match(PROVINCE_SKIP, part, flags=re.IGNORECASE):
            continue
        if pd.isna(ward) and re.match(WARD_PREFIX, part, flags=re.IGNORECASE):
            ward = part
            continue
        if pd.isna(district) and re.match(DISTRICT_PREFIX, part, flags=re.IGNORECASE):
            district = part
            continue

    return ward, district

parsed = df["Location"].apply(parse_location)
df["ward_raw"] = parsed.apply(lambda x: x[0])
df["district_raw"] = parsed.apply(lambda x: x[1])

df["ward_raw"] = df["ward_raw"].apply(normalize_unicode_text)
df["district_raw"] = df["district_raw"].apply(normalize_unicode_text)

log(f"  Có ward_raw    : {df['ward_raw'].notna().sum():,}")
log(f"  Có district_raw: {df['district_raw'].notna().sum():,}")
log(f"  Không có ward  : {df['ward_raw'].isna().sum():,}")

# ═══════════════════════════════════════════════════════════════════════════
# 5. RESOLVE WARD
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.3: CHUẨN HÓA WARD ──")

def lookup_nq1685(district_raw, ward_raw):
    """Gọi module nq1685 nếu có, trả (ward, confidence) hoặc None."""
    if nq1685 is None:
        return None
    try:
        result = nq1685.lookup(district_raw, ward_raw)
        if result is None:
            return None
        ward_new, confidence = result
        ward_new = standardize_ward_name(ward_new, STANDARD_LOOKUP)
        return ward_new, confidence
    except Exception:
        return None


def resolve_ward(row):
    """Trả về ward, needs_review, resolve_path."""
    ward_raw = row["ward_raw"]
    district_raw = row["district_raw"]
    is_new = bool(row["is_new"])

    if pd.isna(ward_raw):
        return np.nan, True, "no_ward"

    ward_raw_std = standardize_ward_name(ward_raw, STANDARD_LOOKUP)
    ward_raw_key = normalize_key(ward_raw_std)

    # Nhánh A: Địa giới mới
    # Không giữ bừa ward_raw nữa, bắt buộc kiểm tra danh mục chuẩn
    if is_new:
        if ward_raw_key in STANDARD_LOOKUP:
            return STANDARD_LOOKUP[ward_raw_key], False, "is_new_in_standard"
        return ward_raw_std, True, "is_new_not_in_standard"

    # Nhánh B: Địa giới cũ, có district
    if not pd.isna(district_raw):
        # Ưu tiên module mapping đầy đủ nếu có
        nq_result = lookup_nq1685(district_raw, ward_raw)
        if nq_result is not None:
            ward_new, confidence = nq_result
            if normalize_key(ward_new) in STANDARD_LOOKUP:
                return STANDARD_LOOKUP[normalize_key(ward_new)], False, f"nq1685_{confidence}"
            return ward_new, True, f"nq1685_{confidence}_not_in_standard"

        # Fallback mapping từ file md
        map_key = district_to_mapping_key(district_raw, raw_mapping)
        if map_key is not None:
            ward_rules = raw_mapping.get(map_key, {})
            ward_rule_lookup = {normalize_key(k): v for k, v in ward_rules.items()}
            old_key = normalize_key(ward_raw)

            if old_key in ward_rule_lookup:
                ward_new = standardize_ward_name(ward_rule_lookup[old_key], STANDARD_LOOKUP)
                if normalize_key(ward_new) in STANDARD_LOOKUP:
                    return STANDARD_LOOKUP[normalize_key(ward_new)], False, "legacy_mapped"
                return ward_new, True, "legacy_mapped_not_in_standard"

            # Không có rule thay thế, nhưng ward_raw có thể đã là ward mới chuẩn
            if ward_raw_key in STANDARD_LOOKUP:
                return STANDARD_LOOKUP[ward_raw_key], False, "kept_no_rule_in_standard"

            return ward_raw_std, True, "kept_no_rule_not_in_standard"

        # Không có district trong mapping, vẫn kiểm tra ward có chuẩn không
        if ward_raw_key in STANDARD_LOOKUP:
            return STANDARD_LOOKUP[ward_raw_key], False, "kept_no_district_rule_in_standard"
        return ward_raw_std, True, "kept_no_district_rule_not_in_standard"

    # Nhánh C: Không có district
    if ward_raw_key in STANDARD_LOOKUP:
        return STANDARD_LOOKUP[ward_raw_key], False, "no_district_but_in_standard"

    return ward_raw_std, True, "needs_review_no_district"

results = df.apply(resolve_ward, axis=1)
df["ward"] = results.apply(lambda x: x[0])
df["needs_review"] = results.apply(lambda x: bool(x[1]))
df["_resolve_path"] = results.apply(lambda x: x[2])

log("\n  [Resolve path]")
for path, cnt in df["_resolve_path"].value_counts().items():
    log(f"    {path:<45} {cnt:>7,}")

log(f"\n  needs_review=True : {df['needs_review'].sum():,} dòng ({df['needs_review'].mean()*100:.2f}%)")
log(f"  needs_review=False: {(~df['needs_review']).sum():,} dòng ({(~df['needs_review']).mean()*100:.2f}%)")

# ═══════════════════════════════════════════════════════════════════════════
# 6. XUẤT FILE REVIEW, SAU ĐÓ LOẠI NEEDS_REVIEW KHỎI FILE CHÍNH
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.4: LƯU FILE REVIEW LOCATION ──")
review_cols = safe_col_list(df, [
    "Listing ID", "Property Type", "Title", "Price", "Area", "Location",
    "ward_raw", "district_raw", "ward", "is_new", "needs_review", "_resolve_path",
    "price_per_m2_audit", "Description"
])

df_review = df[df["needs_review"]].copy()
df_review[review_cols].to_csv(REVIEW_CSV, index=False, encoding="utf-8-sig")
log(f"  Đã lưu needs_review: {REVIEW_CSV} ({len(df_review):,} dòng)")

# File non-standard gồm cả dòng chưa loại để kiểm tra nguyên nhân
standard_keys = set(STANDARD_LOOKUP.keys())
df["_ward_in_standard"] = df["ward"].apply(lambda w: normalize_key(w) in standard_keys if not pd.isna(w) else False)
df_non_standard = df[~df["_ward_in_standard"]].copy()
df_non_standard[review_cols].to_csv(NON_STANDARD_CSV, index=False, encoding="utf-8-sig")
log(f"  Đã lưu non-standard ward: {NON_STANDARD_CSV} ({len(df_non_standard):,} dòng)")

before_drop_review = len(df)
df = df[~df["needs_review"]].copy()
log(f"  Loại khỏi file chính: {before_drop_review - len(df):,} dòng needs_review")
log(f"  Còn lại file chính  : {len(df):,} dòng")

# ═══════════════════════════════════════════════════════════════════════════
# 7. GOM WARD HIẾM THÀNH OTHER
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.5: GOM WARD HIẾM THÀNH OTHER ──")
MIN_WARD_ROWS = 10
ward_counts_raw = df["ward"].value_counts(dropna=False)
rare_wards = ward_counts_raw[ward_counts_raw < MIN_WARD_ROWS].index.tolist()
rare_rows = int(ward_counts_raw[ward_counts_raw < MIN_WARD_ROWS].sum())

log(f"  Ward unique trước gom : {df['ward'].nunique()}")
log(f"  Ward < {MIN_WARD_ROWS} dòng    : {len(rare_wards)} ward ({rare_rows:,} dòng)")

df["ward_original"] = df["ward"]
df["ward"] = df["ward"].apply(lambda w: "Other" if w in rare_wards else w)

log(f"  Ward unique sau gom  : {df['ward'].nunique()}")
log(f"  Số dòng Other        : {(df['ward'] == 'Other').sum():,}")

# Xóa cột kỹ thuật không cần trong file chính, giữ ward_raw/district_raw để audit nhẹ nếu cần
technical_drop = ["needs_review", "_ward_in_standard"]
df = df.drop(columns=technical_drop, errors="ignore")

# ═══════════════════════════════════════════════════════════════════════════
# 8. XUẤT FILE LOCATION CHUNG
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.6: LƯU FILE LOCATION NORMALIZED CHUNG ──")
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
log(f"  Đã lưu: {OUT_CSV}")

# ═══════════════════════════════════════════════════════════════════════════
# 9. TÁCH 3 PROTOTYPE VÀ CHỌN FEATURE PHÙ HỢP
# ═══════════════════════════════════════════════════════════════════════════
log("\n── BƯỚC 2.7: TÁCH 3 PROTOTYPE & CHỌN FEATURE PHÙ HỢP ──")

COMMON_ID_TEXT = [
    "Listing ID", "Property Type", "Title", "Description", "Property Type Slug",
    "Location", "is_new", "ward", "ward_original", "ward_raw", "district_raw",
    "Price", "log_price", "Area", "log_area", "price_per_m2_audit",
    "Latitude", "Longitude",
    "flag_suspect_type", "flag_text_land", "flag_text_apartment", "flag_text_house",
]

# Nhà riêng: giữ biến cấu trúc nhà
HOUSE_FEATURES = COMMON_ID_TEXT + [
    "Width", "Length", "Bedrooms", "Bathrooms", "Floors",
    "Position", "Direction", "Alley Width", "Road Type",
]

# Căn hộ: ưu tiên diện tích, phòng ngủ, WC, vị trí, text dự án/mô tả
# Không giữ Width/Length/Floors vì các cột này thường không phản ánh tốt căn hộ trong data crawl
APARTMENT_FEATURES = COMMON_ID_TEXT + [
    "Bedrooms", "Bathrooms", "Position", "Direction",
]

# Đất: giữ diện tích, kích thước, mặt tiền/hẻm/đường, bỏ Bedrooms/Bathrooms/Floors
LAND_FEATURES = COMMON_ID_TEXT + [
    "Width", "Length", "Position", "Direction", "Alley Width", "Road Type",
]

prototype_specs = [
    ("Nhà riêng", HOUSE_CSV, HOUSE_FEATURES),
    ("Căn hộ chung cư", APARTMENT_CSV, APARTMENT_FEATURES),
    ("Đất", LAND_CSV, LAND_FEATURES),
]

for ptype, out_path, columns in prototype_specs:
    sub = df[df["Property Type"] == ptype].copy()
    keep_cols = safe_col_list(sub, columns)
    sub = sub[keep_cols].copy()
    sub.to_csv(out_path, index=False, encoding="utf-8-sig")
    log(f"  {ptype:<20}: {len(sub):>7,} dòng | {len(sub.columns):>2} cột → {out_path}")

# ═══════════════════════════════════════════════════════════════════════════
# 10. TỔNG KẾT
# ═══════════════════════════════════════════════════════════════════════════
log("\n" + "=" * 78)
log("TỔNG KẾT GIAI ĐOẠN 2")
log("=" * 78)
log(f"  Input rows                         : {before_type:,}")
log(f"  Sau lọc 3 prototype                : {len(pd.read_csv(IN_CSV)) if os.path.exists(IN_CSV) else 'N/A'}")
log(f"  Output location normalized rows     : {len(df):,}")
log(f"  Needs review đã loại khỏi file chính: {len(df_review):,}")
log(f"  Ward unique sau gom                 : {df['ward'].nunique()}")
log(f"  Other rows                          : {(df['ward'] == 'Other').sum():,}")

log("\n  [Phân bố prototype sau Location Normalize]")
for pt, cnt in df["Property Type"].value_counts().items():
    log(f"    {pt:<25} {cnt:>7,} dòng ({cnt/len(df)*100:.1f}%)")

log("\n  [Top 20 ward nhiều dòng]")
for ward, cnt in df["ward"].value_counts().head(20).items():
    log(f"    {str(ward):<35} {cnt:>7,}")

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(log_lines))

log(f"\n  Báo cáo: {REPORT}")
log("\nGiai đoạn 2 hoàn tất.\n")
