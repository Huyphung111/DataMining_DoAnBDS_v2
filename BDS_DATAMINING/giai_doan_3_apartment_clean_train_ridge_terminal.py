# -*- coding: utf-8 -*-
"""
Giai đoạn 3A: Làm sạch riêng căn hộ/chung cư và train Ridge Regression

Cách đặt file trong project Windows:
    KHAIPHADL_VER5/giaidoan1,2/
    ├── data/interim/apartment_location_normalized.csv
    ├── data/raw/data_public.csv                  # Không bắt buộc
    ├── data/processed/                           # Script tự tạo nếu chưa có
    ├── reports/                                  # Script tự tạo nếu chưa có
    └── giai_doan_3_apartment_clean_train_ridge.py

Input chính:
    data/interim/apartment_location_normalized.csv

Output:
    data/processed/apartment_cleaned_stage3.csv
    data/processed/apartment_train_80.csv
    data/processed/apartment_test_20.csv
    data/processed/apartment_ridge_test_predictions.csv
    reports/giai_doan_3_apartment_cleaning_ridge_report.md
"""
import os, re, json, math, warnings, unicodedata
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

warnings.filterwarnings('ignore')

BASE = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE, 'data')
INTERIM = os.path.join(DATA_DIR, 'interim')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED = os.path.join(DATA_DIR, 'processed')
REPORTS = os.path.join(BASE, 'reports')

IN_APT = os.path.join(INTERIM, 'apartment_location_normalized.csv')
IN_RAW = os.path.join(RAW_DIR, 'data_public.csv')

# Fallback nhẹ nếu bạn để file cùng thư mục script
if not os.path.exists(IN_APT):
    fallback_apt = os.path.join(BASE, 'apartment_location_normalized.csv')
    if os.path.exists(fallback_apt):
        IN_APT = fallback_apt

if not os.path.exists(IN_RAW):
    fallback_raw = os.path.join(BASE, 'data_public.csv')
    if os.path.exists(fallback_raw):
        IN_RAW = fallback_raw
os.makedirs(PROCESSED, exist_ok=True)
os.makedirs(REPORTS, exist_ok=True)

OUT_CLEAN = os.path.join(PROCESSED, 'apartment_cleaned_stage3.csv')
OUT_TRAIN = os.path.join(PROCESSED, 'apartment_train_80.csv')
OUT_TEST = os.path.join(PROCESSED, 'apartment_test_20.csv')
OUT_PRED = os.path.join(PROCESSED, 'apartment_ridge_test_predictions.csv')
OUT_REPORT = os.path.join(REPORTS, 'giai_doan_3_apartment_cleaning_ridge_report.md')


def normalize_text(x):
    if pd.isna(x):
        return ''
    x = str(x)
    x = unicodedata.normalize('NFC', x)
    x = re.sub(r'\s+', ' ', x).strip().lower()
    return x

def no_accent(x):
    x = normalize_text(x)
    x = unicodedata.normalize('NFD', x)
    x = ''.join(ch for ch in x if unicodedata.category(ch) != 'Mn')
    return x.replace('đ','d')

def contains_any(s, keys):
    s = no_accent(s)
    return int(any(k in s for k in keys))

def safe_bool(s):
    if s.dtype == bool:
        return s
    return s.astype(str).str.lower().isin(['true','1','yes'])

# 0. Đọc dữ liệu
if not os.path.exists(IN_APT):
    raise FileNotFoundError(
        f'Không tìm thấy input căn hộ: {IN_APT}\n'
        'Hãy đặt file apartment_location_normalized.csv vào data/interim/ hoặc cùng thư mục script.'
    )

apt0 = pd.read_csv(IN_APT, low_memory=False)
raw = pd.read_csv(IN_RAW, low_memory=False) if os.path.exists(IN_RAW) else None

# Thống kê dữ liệu gốc
raw_summary = {}
if raw is not None:
    raw_summary['shape'] = raw.shape
    raw_summary['property_counts'] = raw['Property Type'].value_counts(dropna=False).to_dict() if 'Property Type' in raw.columns else {}
    raw_summary['missing_top'] = (raw.isna().sum().sort_values(ascending=False).head(12)).to_dict()
    if set(['Price','Area']).issubset(raw.columns):
        raw['Price'] = pd.to_numeric(raw['Price'], errors='coerce')
        raw['Area'] = pd.to_numeric(raw['Area'], errors='coerce')
        raw_summary['bad_price_rows'] = int((raw['Price'].isna() | (raw['Price'] <= 0)).sum())
        raw_summary['bad_area_rows'] = int((raw['Area'].isna() | (raw['Area'] <= 0)).sum())
        raw_summary['extreme_price_rows'] = int((raw['Price'] > 1_000_000).sum())
        raw_summary['extreme_area_rows'] = int((raw['Area'] > 100_000).sum())
    if 'Location' in raw.columns:
        raw_summary['location_too_long_rows'] = int((raw['Location'].fillna('').str.split(',').str.len() > 8).sum())
    if 'Listing ID' in raw.columns:
        raw_summary['duplicate_listing_id_rows'] = int(raw.duplicated(['Listing ID'], keep='first').sum())

# 1. Chuẩn hóa kiểu dữ liệu căn hộ
apt = apt0.copy()
for col in ['Price','Area','Bedrooms','Bathrooms','Latitude','Longitude','price_per_m2_audit','log_price','log_area']:
    if col in apt.columns:
        apt[col] = pd.to_numeric(apt[col], errors='coerce')

for col in ['Title','Description','Location','ward','Position','Direction','Property Type']:
    if col in apt.columns:
        apt[col] = apt[col].apply(lambda x: unicodedata.normalize('NFC', str(x)).strip() if not pd.isna(x) else np.nan)

apt['text_all'] = (apt.get('Title','').fillna('') + ' ' + apt.get('Description','').fillna('') + ' ' + apt.get('Property Type Slug','').fillna(''))

# 2. Feature text có kiểm soát, không dùng nguyên văn mô tả để tránh dính giá trong text
apt['has_penthouse'] = apt['text_all'].apply(lambda x: contains_any(x, ['penthouse','penhouse']))
apt['has_duplex'] = apt['text_all'].apply(lambda x: contains_any(x, ['duplex']))
apt['has_studio'] = apt['text_all'].apply(lambda x: contains_any(x, ['studio']))
apt['has_officetel'] = apt['text_all'].apply(lambda x: contains_any(x, ['officetel','office tel']))
apt['has_shophouse'] = apt['text_all'].apply(lambda x: contains_any(x, ['shophouse','shop house']))
apt['has_noi_that'] = apt['text_all'].apply(lambda x: contains_any(x, ['noi that','full nt','full noi that','day du noi that','nt cao cap']))
apt['has_so_hong'] = apt['text_all'].apply(lambda x: contains_any(x, ['so hong','so rieng','phap ly','da co so']))
apt['has_view'] = apt['text_all'].apply(lambda x: contains_any(x, ['view','view song','view cong vien','view landmark','view thanh pho']))
apt['has_vay_ngan_hang'] = apt['text_all'].apply(lambda x: contains_any(x, ['vay ngan hang','ngan hang ho tro','ho tro vay','techcombank','vietcombank']))
apt['has_vinhomes'] = apt['text_all'].apply(lambda x: contains_any(x, ['vinhomes','vinhome','grand park']))
apt['has_masteri_lumiere'] = apt['text_all'].apply(lambda x: contains_any(x, ['masteri','lumiere']))
apt['has_ecopark_celesta'] = apt['text_all'].apply(lambda x: contains_any(x, ['ecopark','celesta']))

# 3. Tạo cột giá/m2 audit lại
apt['price_per_m2_stage3'] = apt['Price'] / apt['Area']
apt['log_price'] = np.log1p(apt['Price'])
apt['log_area'] = np.log1p(apt['Area'])

# 4. Luật loại dòng bất thường riêng căn hộ
rules = []

def add_rule(name, mask, reason):
    rules.append({'rule': name, 'removed_rows': int(mask.sum()), 'reason': reason})
    return mask

remove = pd.Series(False, index=apt.index)

remove |= add_rule('R1_not_apartment_type', apt['Property Type'].fillna('') != 'Căn hộ chung cư', 'Chỉ giữ đúng prototype căn hộ chung cư')
remove |= add_rule('R2_missing_or_nonpositive_target', apt['Price'].isna() | apt['Area'].isna() | (apt['Price'] <= 0) | (apt['Area'] <= 0), 'Price và Area là biến cốt lõi để train')

# duplicate
mask_dup_id = apt.duplicated(['Listing ID'], keep='first') if 'Listing ID' in apt.columns else pd.Series(False, index=apt.index)
remove |= add_rule('R3_duplicate_listing_id', mask_dup_id, 'Loại tin trùng Listing ID')
mask_dup_content = apt.duplicated([c for c in ['Title','Price','Area','Location'] if c in apt.columns], keep='first')
remove |= add_rule('R4_duplicate_content', mask_dup_content, 'Loại tin trùng nội dung chính')

# sai prototype: chỉ loại dòng đã bị flag nghi ngờ, vì ở căn hộ stage 3 cần tránh nhà/đất/khách sạn lẫn vào
if 'flag_suspect_type' in apt.columns:
    suspect = safe_bool(apt['flag_suspect_type'])
else:
    suspect = pd.Series(False, index=apt.index)
remove |= add_rule('R5_suspect_wrong_prototype', suspect, 'Dòng bị gắn cờ nghi ngờ sai loại căn hộ ở giai đoạn 1')

# keyword mạnh cho nhà đất/khách sạn nếu không có dấu hiệu căn hộ
text = apt['text_all'].apply(no_accent)
strong_non_apartment = (
    text.str.contains(r'khach san|dat nen|lo dat|dat trung tam|nha rieng|nha pho|nha mat tien|nha hem', regex=True, na=False)
    & ~text.str.contains(r'can ho|chung cu|apartment|penthouse|duplex|officetel|studio', regex=True, na=False)
)
remove |= add_rule('R6_strong_non_apartment_text', strong_non_apartment, 'Text nghiêng hẳn về đất/nhà/khách sạn, không có dấu hiệu căn hộ')

# luật vật lý/thị trường riêng căn hộ
remove |= add_rule('R7_area_outside_25_250', (apt['Area'] < 25) | (apt['Area'] > 250), 'Căn hộ phổ biến thường không quá nhỏ/quá lớn; >250 thường là penthouse/shophouse/CHDV đặc biệt gây lệch baseline')
remove |= add_rule('R8_unit_price_outside_20_250', (apt['price_per_m2_stage3'] < 20) | (apt['price_per_m2_stage3'] > 250), 'Lọc giá/m² quá thấp hoặc quá cao so với căn hộ TP.HCM mở rộng hiện nay')
remove |= add_rule('R9_total_price_outside_500_60000', (apt['Price'] < 500) | (apt['Price'] > 60000), 'Loại tổng giá quá thấp/quá cao so với căn hộ bán thông thường, đơn vị triệu đồng')
remove |= add_rule('R10_bedrooms_invalid', apt['Bedrooms'].notna() & ((apt['Bedrooms'] < 1) | (apt['Bedrooms'] > 5)), 'Số phòng ngủ căn hộ thông thường từ 1 đến 5')
remove |= add_rule('R11_bathrooms_invalid', apt['Bathrooms'].notna() & ((apt['Bathrooms'] < 1) | (apt['Bathrooms'] > 5)), 'Số phòng tắm căn hộ thông thường từ 1 đến 5')

# Tạo lý do bị loại cho audit
apt['stage3_remove'] = remove
reason_cols = []
# recompute sequential reasons for readable audit
for r in rules:
    pass

clean = apt[~remove].copy()
removed = apt[remove].copy()

# 5. Xử lý missing và cột phụ cho train
clean['bedrooms_missing'] = clean['Bedrooms'].isna().astype(int)
clean['bathrooms_missing'] = clean['Bathrooms'].isna().astype(int)
clean['position_missing'] = clean['Position'].isna().astype(int)
clean['direction_missing'] = clean['Direction'].isna().astype(int)
clean['ward'] = clean['ward'].fillna('Unknown')
clean['Position'] = clean['Position'].fillna('Unknown')
clean['Direction'] = clean['Direction'].fillna('Unknown')

# lat/lon thiếu gần như toàn bộ, không dùng cho Ridge baseline
# không dùng price_per_m2_stage3 / price_per_m2_audit làm X để tránh leakage
num_features = [
    'Area','log_area','Bedrooms','Bathrooms',
    'bedrooms_missing','bathrooms_missing','position_missing','direction_missing',
    'has_penthouse','has_duplex','has_studio','has_officetel','has_shophouse','has_noi_that','has_so_hong','has_view',
    'has_vay_ngan_hang','has_vinhomes','has_masteri_lumiere','has_ecopark_celesta'
]
cat_features = ['ward','Position','Direction']
features = num_features + cat_features

# 6. Chia train/test 80/20
train_df, test_df = train_test_split(clean, test_size=0.2, random_state=42)

X_train = train_df[features]
y_train = train_df['log_price']
X_test = test_df[features]
y_test = test_df['log_price']

# sklearn compatibility for OneHotEncoder sparse param
try:
    ohe = OneHotEncoder(handle_unknown='ignore', min_frequency=10, sparse_output=False)
except TypeError:
    ohe = OneHotEncoder(handle_unknown='ignore', min_frequency=10, sparse=False)

preprocess = ColumnTransformer([
    ('num', Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ]), num_features),
    ('cat', Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', ohe)
    ]), cat_features)
], remainder='drop')

alphas = np.array([0.01, 0.1, 1, 3, 10, 30, 100, 300, 1000])
model = Pipeline([
    ('preprocess', preprocess),
    ('ridge', RidgeCV(alphas=alphas, cv=5, scoring='neg_mean_absolute_error'))
])
model.fit(X_train, y_train)

pred_log_train = model.predict(X_train)
pred_log_test = model.predict(X_test)
pred_price_test = np.expm1(pred_log_test)
true_price_test = np.expm1(y_test)
pred_price_train = np.expm1(pred_log_train)
true_price_train = np.expm1(y_train)

def rmse(y_true, y_pred):
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))

def mape(y_true, y_pred):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    return float(np.mean(np.abs((y_true - y_pred) / np.maximum(np.abs(y_true), 1e-9))) * 100)


def df_to_markdown(df, index=True):
    """Tạo bảng Markdown không phụ thuộc thư viện tabulate."""
    tmp = df.copy()
    if index:
        tmp = tmp.reset_index()
        if tmp.columns[0] == 'index':
            tmp = tmp.rename(columns={'index': 'metric'})
    tmp = tmp.fillna('')
    headers = [str(c) for c in tmp.columns]
    rows = []
    rows.append('| ' + ' | '.join(headers) + ' |')
    rows.append('| ' + ' | '.join(['---'] * len(headers)) + ' |')
    for _, row in tmp.iterrows():
        vals = [str(v).replace('|', '/') for v in row.tolist()]
        rows.append('| ' + ' | '.join(vals) + ' |')
    return '\n'.join(rows)

metrics = {
    'n_raw_apartment': int(len(apt0)),
    'n_clean': int(len(clean)),
    'n_removed': int(len(removed)),
    'train_rows': int(len(train_df)),
    'test_rows': int(len(test_df)),
    'alpha_selected': float(model.named_steps['ridge'].alpha_),
    'train_r2_log': float(r2_score(y_train, pred_log_train)),
    'test_r2_log': float(r2_score(y_test, pred_log_test)),
    'train_mae_price_million': float(mean_absolute_error(true_price_train, pred_price_train)),
    'test_mae_price_million': float(mean_absolute_error(true_price_test, pred_price_test)),
    'train_rmse_price_million': rmse(true_price_train, pred_price_train),
    'test_rmse_price_million': rmse(true_price_test, pred_price_test),
    'train_mape_percent': mape(true_price_train, pred_price_train),
    'test_mape_percent': mape(true_price_test, pred_price_test),
    'test_r2_price': float(r2_score(true_price_test, pred_price_test)),
}

# 7. Lưu files
# Bỏ text_all cho file clean để nhẹ hơn, giữ các feature đã trích xuất
save_clean_cols = [c for c in clean.columns if c not in ['text_all']]
clean[save_clean_cols].to_csv(OUT_CLEAN, index=False, encoding='utf-8-sig')
train_df[save_clean_cols].to_csv(OUT_TRAIN, index=False, encoding='utf-8-sig')
test_df[save_clean_cols].to_csv(OUT_TEST, index=False, encoding='utf-8-sig')

pred_out = test_df[['Listing ID','Title','ward','Price','Area','Bedrooms','Bathrooms','price_per_m2_stage3']].copy()
pred_out['actual_log_price'] = y_test.values
pred_out['pred_log_price'] = pred_log_test
pred_out['pred_price'] = pred_price_test
pred_out['abs_error_million'] = np.abs(pred_out['Price'] - pred_out['pred_price'])
pred_out['ape_percent'] = pred_out['abs_error_million'] / pred_out['Price'] * 100
pred_out.to_csv(OUT_PRED, index=False, encoding='utf-8-sig')

# 8. Top hệ số để giải thích mô hình
feature_names = []
try:
    feature_names = list(model.named_steps['preprocess'].get_feature_names_out())
except Exception:
    feature_names = [f'f_{i}' for i in range(len(model.named_steps['ridge'].coef_))]
coef = pd.DataFrame({'feature': feature_names, 'coef': model.named_steps['ridge'].coef_})
coef['abs_coef'] = coef['coef'].abs()
coef_top = coef.sort_values('abs_coef', ascending=False).head(25)

# 9. Thống kê trước/sau
before_stats = apt0[['Price','Area','price_per_m2_audit','Bedrooms','Bathrooms']].describe(percentiles=[.01,.05,.25,.5,.75,.95,.99]).T
clean_stats = clean[['Price','Area','price_per_m2_stage3','Bedrooms','Bathrooms']].describe(percentiles=[.01,.05,.25,.5,.75,.95,.99]).T
ward_top = clean['ward'].value_counts().head(15)

rules_df = pd.DataFrame(rules)
# removed counts in rules overlap; add actual final removal total separately

# 10. Viết báo cáo Markdown
lines = []
lines.append('# Báo cáo giai đoạn 3A - Làm sạch căn hộ/chung cư và Ridge Regression')
lines.append('')
lines.append('## 1. Đầu vào')
lines.append(f'- File căn hộ sau giai đoạn 2: `apartment_location_normalized.csv`')
lines.append(f'- Số dòng ban đầu của file căn hộ: **{len(apt0):,}**')
lines.append(f'- Số cột ban đầu: **{apt0.shape[1]}**')
if raw is not None:
    lines.append(f'- Dữ liệu gốc `data_public.csv`: **{raw.shape[0]:,} dòng, {raw.shape[1]} cột**')
lines.append('')
lines.append('## 2. Nhận xét bất thường từ dữ liệu gốc')
if raw is not None:
    lines.append(f'- Dữ liệu gốc có nhiều loại BĐS, trong đó 3 prototype chính cần giữ là Đất, Căn hộ chung cư, Nhà riêng')
    lines.append(f'- Duplicate theo Listing ID trong dữ liệu gốc: **{raw_summary.get("duplicate_listing_id_rows",0):,} dòng**')
    lines.append(f'- Price thiếu hoặc <= 0: **{raw_summary.get("bad_price_rows",0):,} dòng**')
    lines.append(f'- Area thiếu hoặc <= 0: **{raw_summary.get("bad_area_rows",0):,} dòng**')
    lines.append(f'- Location có số phần tử quá dài, nghi lỗi crawl: **{raw_summary.get("location_too_long_rows",0):,} dòng**')
    lines.append(f'- Một số cột như Latitude/Longitude/Direction/Position thiếu nhiều, nên không thể dùng bừa làm feature chính')
lines.append('')
lines.append('## 3. Nguyên tắc làm sạch riêng căn hộ')
lines.append('- Không dùng `price_per_m2_audit` hoặc `price_per_m2_stage3` làm feature đầu vào vì biến này được tính trực tiếp từ Price')
lines.append('- Vẫn dùng giá/m² làm biến audit để phát hiện outlier')
lines.append('- Không dùng nguyên văn Title/Description để train vì trong text có thể chứa giá bán, gây rò rỉ thông tin')
lines.append('- Chỉ trích xuất các cờ đơn giản như penthouse, duplex, nội thất, sổ hồng, view, tên cụm dự án phổ biến')
lines.append('- Loại các dòng nghi sai prototype, căn hộ quá nhỏ/quá lớn, giá/m² quá thấp/quá cao, phòng ngủ/WC vô lý')
lines.append('')
lines.append('## 4. Rule làm sạch đã áp dụng')
lines.append('| Rule | Số dòng match | Lý do |')
lines.append('|---|---:|---|')
for _, r in rules_df.iterrows():
    lines.append(f'| `{r["rule"]}` | {int(r["removed_rows"]):,} | {r["reason"]} |')
lines.append('')
lines.append(f'- Do các rule có thể chồng lặp nhau, tổng dòng bị loại thực tế là: **{len(removed):,} dòng**')
lines.append(f'- Dữ liệu sạch cuối cùng còn: **{len(clean):,} dòng**')
lines.append('')
lines.append('## 5. Thống kê trước làm sạch')
lines.append(df_to_markdown(before_stats.round(3), index=True))
lines.append('')
lines.append('## 6. Thống kê sau làm sạch')
lines.append(df_to_markdown(clean_stats.round(3), index=True))
lines.append('')
lines.append('## 7. Chia dữ liệu')
lines.append(f'- Train 80%: **{len(train_df):,} dòng**')
lines.append(f'- Test 20%: **{len(test_df):,} dòng**')
lines.append('- `random_state=42` để kết quả có thể tái lập')
lines.append('')
lines.append('## 8. Feature dùng cho Ridge Regression')
lines.append('### Numeric')
lines.append(', '.join(f'`{x}`' for x in num_features))
lines.append('')
lines.append('### Categorical')
lines.append(', '.join(f'`{x}`' for x in cat_features))
lines.append('')
lines.append('### Target')
lines.append('- Target train: `log_price = log1p(Price)`')
lines.append('- Khi đánh giá, dự đoán được chuyển ngược về đơn vị triệu đồng bằng `expm1`')
lines.append('')
lines.append('## 9. Kết quả Ridge Regression')
lines.append('| Chỉ số | Train | Test |')
lines.append('|---|---:|---:|')
lines.append(f'| R² trên log_price | {metrics["train_r2_log"]:.4f} | {metrics["test_r2_log"]:.4f} |')
lines.append(f'| MAE giá, triệu đồng | {metrics["train_mae_price_million"]:,.1f} | {metrics["test_mae_price_million"]:,.1f} |')
lines.append(f'| RMSE giá, triệu đồng | {metrics["train_rmse_price_million"]:,.1f} | {metrics["test_rmse_price_million"]:,.1f} |')
lines.append(f'| MAPE | {metrics["train_mape_percent"]:.2f}% | {metrics["test_mape_percent"]:.2f}% |')
lines.append(f'| R² trên giá gốc | - | {metrics["test_r2_price"]:.4f} |')
lines.append('')
lines.append(f'- Alpha Ridge được chọn bằng RidgeCV: **{metrics["alpha_selected"]}**')
lines.append('')
lines.append('## 10. Top hệ số ảnh hưởng mạnh nhất trong mô hình')
lines.append(df_to_markdown(coef_top[['feature','coef']].round(5), index=False))
lines.append('')
lines.append('## 11. Top ward còn lại sau làm sạch')
lines.append(df_to_markdown(ward_top.to_frame('rows'), index=True))
lines.append('')
lines.append('## 12. File đã xuất')
for p in [OUT_CLEAN, OUT_TRAIN, OUT_TEST, OUT_PRED, OUT_REPORT]:
    lines.append(f'- `{p}`')
lines.append('')
lines.append('## 13. Đánh giá ngắn')
lines.append('- Bộ căn hộ sau làm sạch đã phù hợp hơn để làm baseline mô hình tuyến tính')
lines.append('- R² trên log_price phản ánh mô hình học được xu hướng giá tương đối theo diện tích, ward và một số đặc trưng căn hộ')
lines.append('- MAPE vẫn còn tương đối cao vì dữ liệu tin đăng thiếu nhiều yếu tố quan trọng như tên dự án chuẩn, tầng căn hộ, block, pháp lý, nội thất chi tiết, tình trạng bàn giao')
lines.append('- Bước cải tiến sau nên chuẩn hóa tên dự án từ Title/Description và thử thêm mô hình phi tuyến như Random Forest, XGBoost để so sánh')

with open(OUT_REPORT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

# 11. Print summary ra terminal theo dạng dễ chụp màn hình
summary = {
    'outputs': [OUT_CLEAN, OUT_TRAIN, OUT_TEST, OUT_PRED, OUT_REPORT],
    'metrics': metrics,
    'rules': rules,
    'clean_shape': clean.shape,
    'train_shape': train_df.shape,
    'test_shape': test_df.shape
}

print('')
print('=' * 80)
print('HOÀN TẤT GIAI ĐOẠN 3A - CĂN HỘ/CHUNG CƯ')
print('=' * 80)

print('')
print('KẾT QUẢ LÀM SẠCH CĂN HỘ')
print('-' * 80)
print(f"Căn hộ ban đầu : {metrics['n_raw_apartment']:,} dòng")
print(f"Sau làm sạch   : {metrics['n_clean']:,} dòng")
print(f"Bị loại        : {metrics['n_removed']:,} dòng")
print(f"Train 80%      : {metrics['train_rows']:,} dòng")
print(f"Test 20%       : {metrics['test_rows']:,} dòng")

print('')
print('KẾT QUẢ RIDGE REGRESSION')
print('-' * 80)
print(f"Train R² log_price : {metrics['train_r2_log']:.4f}")
print(f"Test R² log_price  : {metrics['test_r2_log']:.4f}")
print('')
print(f"Test MAE  : khoảng {metrics['test_mae_price_million'] / 1000:.3f} tỷ")
print(f"Test RMSE : khoảng {metrics['test_rmse_price_million'] / 1000:.3f} tỷ")
print(f"Test MAPE : {metrics['test_mape_percent']:.2f}%")
print(f"Test R² giá gốc: {metrics['test_r2_price']:.4f}")

print('')
print('FILE ĐÃ XUẤT')
print('-' * 80)
for output_path in summary['outputs']:
    print(output_path)

print('')
print('Ghi chú: nếu cần debug chi tiết, mở file báo cáo Markdown trong thư mục reports')
print('')
