# -*- coding: utf-8 -*-
"""
Giai đoạn 2: Chuẩn hoá Location → tạo cột `ward` chuẩn mới
Input : data/interim/data_common_cleaned.csv
Output: data/interim/data_location_normalized.csv
        reports/giai_doan_2_report.txt
"""

import pandas as pd
import numpy as np
import re, os, sys

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, 'src'))
import ward_mapping_nq1685 as nq1685
IN_CSV    = os.path.join(BASE_DIR, 'data', 'interim', 'data_common_cleaned.csv')
OUT_CSV   = os.path.join(BASE_DIR, 'data', 'interim', 'data_location_normalized.csv')
MAP_FILE  = os.path.join(BASE_DIR, 'mapping', 'chuan_hoa_phuong_xa_thay_the.md')
REPORT    = os.path.join(BASE_DIR, 'reports', 'giai_doan_2_report.txt')

log_lines = []
def log(msg=''):
    print(msg)
    log_lines.append(msg)

# ═══════════════════════════════════════════════════════════════════════════
log('=' * 70)
log('GIAI ĐOẠN 2 — CHUẨN HOÁ LOCATION')
log('=' * 70)

df = pd.read_csv(IN_CSV)
log(f'\nInput: {len(df):,} dòng, {len(df.columns)} cột')

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 2.1 — Parse Location & xác định is_new
# ═══════════════════════════════════════════════════════════════════════════
log('\n── BƯỚC 2.1: PARSE LOCATION & XÁC ĐỊNH is_new ──')

# Quy tắc duy nhất
df['is_new'] = df['Location'].fillna('').str.contains(r'\(M[oớ]i\)', regex=True)
log(f'  is_new=True  (địa giới mới 2025): {df["is_new"].sum():,}  ({df["is_new"].mean()*100:.1f}%)')
log(f'  is_new=False (địa giới cũ)       : {(~df["is_new"]).sum():,}  ({(~df["is_new"]).mean()*100:.1f}%)')

# Prefixes nhận diện từng loại phần tử trong Location
WARD_PREFIX     = r'^(Phường|Xã|Thị trấn|Thị Trấn)\s'
DISTRICT_PREFIX = r'^(Quận\s\d|Quận\s[A-Za-zÀ-ỹ]|Huyện\s|TP\.\s(?!Hồ)|Thành phố\s(?!Hồ))'
PROVINCE_SKIP   = r'^TP\.\s*Hồ Chí Minh'

def parse_location(loc_raw):
    """Trả về (ward_raw, district_raw) từ chuỗi Location."""
    loc = re.sub(r'\s*\(M[oớ]i\)\s*', '', str(loc_raw)).strip()
    parts = [p.strip() for p in loc.split(',')]

    ward = None
    district = None
    for p in parts:
        if re.match(PROVINCE_SKIP, p):
            continue
        if re.match(WARD_PREFIX, p, re.IGNORECASE) and ward is None:
            ward = p
        elif re.match(DISTRICT_PREFIX, p) and district is None:
            district = p
    return ward, district

parsed = df['Location'].apply(parse_location)
df['ward_raw']     = parsed.apply(lambda x: x[0])
df['district_raw'] = parsed.apply(lambda x: x[1])

log(f'\n  Có ward_raw     : {df["ward_raw"].notna().sum():,}')
log(f'  Có district_raw : {df["district_raw"].notna().sum():,}')
log(f'  Không có ward   : {df["ward_raw"].isna().sum():,}')

# Thống kê district gốc
log('\n  [Top district trong data]:')
for d, cnt in df['district_raw'].value_counts().head(15).items():
    log(f'    {str(d):<35} {cnt:>6,}')

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 2.2 — Load bảng mapping từ file .md
# ═══════════════════════════════════════════════════════════════════════════
log('\n── BƯỚC 2.2: LOAD BẢNG MAPPING ──')

def load_mapping(md_path):
    """Parse file .md → dict: {district_key: {old_ward_name: new_ward_name}}"""
    mapping = {}          # {district_key → {old_full_name → new_full_name}}
    current_district = None

    with open(md_path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Tiêu đề quận/huyện
            m_head = re.match(r'^##\s+\d+\.\s+(.+)', line)
            if m_head:
                current_district = m_head.group(1).strip()
                mapping[current_district] = {}
                continue
            # Dòng bảng mapping: | Tên cũ | Tên mới |
            m_row = re.match(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$', line)
            if m_row and current_district:
                old_w = m_row.group(1).strip()
                new_w = m_row.group(2).strip()
                if old_w not in ('Tên cũ', '---', ''):
                    mapping[current_district][old_w] = new_w
    return mapping

raw_mapping = load_mapping(MAP_FILE)
total_rules = sum(len(v) for v in raw_mapping.items() if isinstance(v, dict) for _ in v)

# Đếm đúng
total_rules = sum(len(v) for v in raw_mapping.values())
log(f'  Số quận/huyện có rule: {len(raw_mapping)}')
log(f'  Tổng rule thay thế   : {total_rules}')
for dist, rules in raw_mapping.items():
    if rules:
        log(f'    {dist:<25} → {len(rules)} rule(s)')

# Load danh sách 168 ward chuẩn (HCM_CURRENT_WARDS)
def load_current_wards(md_path):
    wards = []
    in_python_block = False
    with open(md_path, encoding='utf-8') as f:
        for line in f:
            if 'HCM_CURRENT_WARDS' in line and '[' in line:
                in_python_block = True
            if in_python_block:
                found = re.findall(r"'([^']+)'", line)
                wards.extend(found)
                if ']' in line:
                    break
    return set(wards)

HCM_CURRENT_WARDS = load_current_wards(MAP_FILE)
log(f'\n  Số ward chuẩn trong HCM_CURRENT_WARDS: {len(HCM_CURRENT_WARDS)}')

# ═══════════════════════════════════════════════════════════════════════════
# Chuẩn bị lookup: bỏ prefix "Quận"/"Huyện"/"TP." để so khớp
# mapping_flat: {district_clean: {old_ward_name_clean: new_ward_full}}
# ═══════════════════════════════════════════════════════════════════════════

def normalize_key(s):
    """Lowercase, bỏ dấu cách thừa, giữ nguyên tiếng Việt."""
    return re.sub(r'\s+', ' ', str(s).strip().lower())

def district_to_key(district_raw):
    """'Quận Thủ Đức' → 'huyện thủ đức' hay 'thủ đức'?
    Trả về key để map vào raw_mapping dict."""
    if not district_raw:
        return None
    # raw_mapping keys là "Huyện Củ Chi", "Quận 7", "Quận Thủ Đức", ...
    d = district_raw.strip()
    # TP. Thủ Đức in data có thể ghi là "Quận Thủ Đức" hoặc "TP. Thủ Đức"
    # Normalize: so sánh bỏ prefix
    d_norm = normalize_key(d)
    for map_key in raw_mapping:
        if normalize_key(map_key) == d_norm:
            return map_key
        # Bỏ prefix quận/huyện/tp. so sánh phần sau
        mk_clean = re.sub(r'^(quận|huyện|tp\.|thành phố)\s+', '', normalize_key(map_key))
        d_clean  = re.sub(r'^(quận|huyện|tp\.|thành phố)\s+', '', d_norm)
        if mk_clean == d_clean:
            return map_key
    return None

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 2.3 — Áp mapping 3 nhánh → tạo cột ward
# ═══════════════════════════════════════════════════════════════════════════
log('\n── BƯỚC 2.3: ÁP MAPPING 3 NHÁNH ──')

def resolve_ward(row):
    """Trả về (ward_final, needs_review, resolve_path)."""
    loc         = row['Location']
    ward_raw    = row['ward_raw']      # e.g. "Phường Linh Chiểu"
    district_raw= row['district_raw']  # e.g. "Quận Thủ Đức"
    is_new      = row['is_new']

    # Không có ward_raw → không xác định được
    if pd.isna(ward_raw):
        return None, True, 'no_ward'

    # ── Nhánh A: địa giới mới → giữ nguyên ward_raw ──
    if is_new:
        return ward_raw, False, 'is_new'

    # ── Nhánh B: địa giới cũ, có district → NQ1685 trước, fallback legacy mapping ──
    if not pd.isna(district_raw):
        # Ưu tiên 1: NQ1685 mapping (toàn diện, override legacy sai)
        nq_result = nq1685.lookup(district_raw, ward_raw)
        if nq_result is not None:
            ward_new, confidence = nq_result
            return ward_new, False, f'nq1685_{confidence}'

        # Ưu tiên 2: Legacy mapping từ file .md
        map_key = district_to_key(district_raw)
        if map_key and map_key in raw_mapping:
            ward_rules = raw_mapping[map_key]
            if ward_raw in ward_rules:
                return ward_rules[ward_raw], False, 'legacy_mapped'
            else:
                # Ward không có rule nào → giữ nguyên (đã đúng)
                return ward_raw, False, 'kept_no_rule'
        else:
            # District không có trong bảng thay thế
            return ward_raw, False, 'kept_no_district_rule'

    # ── Nhánh C: không có district → không chắc ward nào ──
    # Thử xem ward_raw có trong HCM_CURRENT_WARDS không
    if ward_raw in HCM_CURRENT_WARDS:
        return ward_raw, False, 'no_district_but_in_standard'
    return None, True, 'needs_review_no_district'

results = df.apply(resolve_ward, axis=1)
df['ward']          = results.apply(lambda x: x[0])
df['needs_review']  = results.apply(lambda x: x[1])
df['_resolve_path'] = results.apply(lambda x: x[2])

# Thống kê đường giải quyết
log('\n  [Thống kê resolve path]:')
for path, cnt in df['_resolve_path'].value_counts().items():
    log(f'    {path:<40} {cnt:>7,}')

log(f'\n  needs_review=True : {df["needs_review"].sum():,}  ({df["needs_review"].mean()*100:.1f}%)')
log(f'  needs_review=False: {(~df["needs_review"]).sum():,}  ({(~df["needs_review"]).mean()*100:.1f}%)')

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 2.4 — Báo cáo các ward chưa map được trước khi loại
# ═══════════════════════════════════════════════════════════════════════════
log('\n── BƯỚC 2.4: BÁO CÁO WARD CHƯA MAP ĐƯỢC ──')
df_review = df[df['needs_review']].copy()
review_breakdown = df_review['_resolve_path'].value_counts()
for path, cnt in review_breakdown.items():
    log(f'  {path}: {cnt:,} dòng')

if len(df_review) > 0:
    log('\n  [Top ward_raw chưa map được]:')
    top_unmapped = df_review['ward_raw'].value_counts().head(20)
    for w, cnt in top_unmapped.items():
        log(f'    {str(w):<35} {cnt:>5,}')

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 2.5 — Loại bỏ needs_review
# ═══════════════════════════════════════════════════════════════════════════
log('\n── BƯỚC 2.5: LOẠI BỎ needs_review ──')
before = len(df)
df = df[~df['needs_review']].copy()
log(f'  Đã loại: {before - len(df):,} dòng')
log(f'  Còn lại: {len(df):,} dòng')

# Bỏ cột trung gian
df = df.drop(columns=['ward_raw', 'district_raw', '_resolve_path', 'needs_review'], errors='ignore')

# ═══════════════════════════════════════════════════════════════════════════
# BƯỚC 2.6 — Sanity check & gom ward hiếm → "Other"
# ═══════════════════════════════════════════════════════════════════════════
log('\n── BƯỚC 2.6: SANITY CHECK & GOM WARD HIẾM ──')

ward_counts_raw = df['ward'].value_counts()
log(f'  Số ward unique (thô): {len(ward_counts_raw)}')

# Gom ward < 10 dòng → "Other" (bắt buộc)
MIN_WARD_ROWS = 10
rare_wards = ward_counts_raw[ward_counts_raw < MIN_WARD_ROWS].index.tolist()
log(f'  Ward có < {MIN_WARD_ROWS} dòng: {len(rare_wards)} ward  ({ward_counts_raw[ward_counts_raw < MIN_WARD_ROWS].sum():,} dòng)')

df['ward'] = df['ward'].apply(lambda w: 'Other' if w in rare_wards else w)
ward_counts_final = df['ward'].value_counts()
log(f'  Số ward unique sau gom: {len(ward_counts_final)}  (target: 150-250)')

log('\n  [Danh sách ward gộp vào "Other"]:')
for w in sorted(rare_wards):
    log(f'    {w}')

# ═══════════════════════════════════════════════════════════════════════════
# TỔNG HỢP WARD — Số lượng phường xã theo loại BĐS
# ═══════════════════════════════════════════════════════════════════════════
log('\n' + '=' * 70)
log('TỔNG HỢP: SỐ LƯỢNG PHƯỜNG/XÃ TRONG DATA')
log('=' * 70)

log(f'\n  Tổng ward unique (sau gom): {len(ward_counts_final)}')
log(f'  Trong đó "Other"          : {ward_counts_final.get("Other", 0):,} dòng')

# Tách "Phường" vs "Xã" vs "Other"
phuong = [w for w in ward_counts_final.index if w.startswith('Phường')]
xa     = [w for w in ward_counts_final.index if w.startswith('Xã')]
dackhu = [w for w in ward_counts_final.index if w.startswith('Đặc khu')]
other  = [w for w in ward_counts_final.index if w == 'Other']
khac   = [w for w in ward_counts_final.index if w not in phuong + xa + dackhu + other]

log(f'\n  Phân loại ward:')
log(f'    Phường     : {len(phuong):>4}  ward  | {ward_counts_final[phuong].sum():>7,} dòng')
log(f'    Xã         : {len(xa):>4}  ward  | {ward_counts_final[xa].sum():>7,} dòng')
log(f'    Đặc khu    : {len(dackhu):>4}  ward  | {ward_counts_final[dackhu].sum() if dackhu else 0:>7,} dòng')
log(f'    Other      : {len(other):>4}  nhóm  | {ward_counts_final["Other"] if "Other" in ward_counts_final.index else 0:>7,} dòng')
log(f'    Không rõ   : {len(khac):>4}  mục   | {ward_counts_final[khac].sum() if khac else 0:>7,} dòng')
if khac:
    for w in khac[:10]:
        log(f'      • {w}: {ward_counts_final[w]}')

# Theo từng loại BĐS
log(f'\n  Ward unique theo loại BĐS:')
for ptype in ['Đất', 'Căn hộ chung cư', 'Nhà riêng']:
    sub = df[df['Property Type'] == ptype]
    n_ward = sub['ward'].nunique()
    top3 = sub['ward'].value_counts().head(3)
    log(f'    {ptype:<25} {len(sub):>7,} dòng  |  {n_ward} wards')
    for w, cnt in top3.items():
        log(f'      top: {w} ({cnt:,})')

# Top 20 ward nhiều dòng nhất
log(f'\n  [Top 20 ward nhiều BĐS nhất]:')
log(f'  {"Ward":<35} {"Rows":>7}  {"% tổng":>7}')
log(f'  {"-"*35} {"-"*7}  {"-"*7}')
for ward, cnt in ward_counts_final.head(20).items():
    log(f'  {str(ward):<35} {cnt:>7,}  {cnt/len(df)*100:>6.1f}%')

# ═══════════════════════════════════════════════════════════════════════════
# TỔNG KẾT GIAI ĐOẠN 2
# ═══════════════════════════════════════════════════════════════════════════
log('\n' + '=' * 70)
log('TỔNG KẾT GIAI ĐOẠN 2')
log('=' * 70)

in_rows  = pd.read_csv(IN_CSV).shape[0]
out_rows = len(df)
log(f'  Input rows  : {in_rows:,}')
log(f'  Output rows : {out_rows:,}')
log(f'  Đã loại     : {in_rows - out_rows:,} dòng (needs_review)')
log(f'  Cột mới thêm: ward, is_new')
log(f'  Columns ({len(df.columns)}): {list(df.columns)}')

log(f'\n  [Phân bố sau Giai đoạn 2]:')
for pt, cnt in df['Property Type'].value_counts().items():
    log(f'    {pt:<30} {cnt:>7,}  ({cnt/len(df)*100:.1f}%)')

# ═══════════════════════════════════════════════════════════════════════════
# LƯU OUTPUT
# ═══════════════════════════════════════════════════════════════════════════
df.to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
log(f'\n  → Đã lưu: {OUT_CSV}')

with open(REPORT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(log_lines))
log(f'  → Báo cáo: {REPORT}')
log('\nGiai đoạn 2 hoàn tất.\n')
