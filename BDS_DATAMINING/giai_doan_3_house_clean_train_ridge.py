# -*- coding: utf-8 -*-
"""
Giai đoạn 3B: Làm sạch riêng Nhà riêng và train Ridge Regression

Input:
    data/interim/house_location_normalized.csv

Output:
    data/processed/house_cleaned_stage3.csv
    data/processed/house_train_80.csv
    data/processed/house_test_20.csv
    data/processed/house_ridge_test_predictions.csv
    reports/giai_doan_3_house_cleaning_ridge_report.md
"""

import os
import re
import json
import warnings
import unicodedata

import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
INTERIM = os.path.join(DATA_DIR, "interim")
RAW_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED = os.path.join(DATA_DIR, "processed")
REPORTS = os.path.join(BASE, "reports")

IN_HOUSE = os.path.join(INTERIM, "house_location_normalized.csv")
IN_RAW = os.path.join(RAW_DIR, "data_public.csv")

if not os.path.exists(IN_HOUSE):
    fallback_house = os.path.join(BASE, "house_location_normalized.csv")
    if os.path.exists(fallback_house):
        IN_HOUSE = fallback_house

if not os.path.exists(IN_RAW):
    fallback_raw = os.path.join(BASE, "data_public.csv")
    if os.path.exists(fallback_raw):
        IN_RAW = fallback_raw

os.makedirs(PROCESSED, exist_ok=True)
os.makedirs(REPORTS, exist_ok=True)

OUT_CLEAN = os.path.join(PROCESSED, "house_cleaned_stage3.csv")
OUT_TRAIN = os.path.join(PROCESSED, "house_train_80.csv")
OUT_TEST = os.path.join(PROCESSED, "house_test_20.csv")
OUT_PRED = os.path.join(PROCESSED, "house_ridge_test_predictions.csv")
OUT_REPORT = os.path.join(REPORTS, "giai_doan_3_house_cleaning_ridge_report.md")


def normalize_text(x):
    if pd.isna(x):
        return ""
    x = str(x)
    x = unicodedata.normalize("NFC", x)
    x = re.sub(r"\s+", " ", x).strip().lower()
    return x


def no_accent(x):
    x = normalize_text(x)
    x = unicodedata.normalize("NFD", x)
    x = "".join(ch for ch in x if unicodedata.category(ch) != "Mn")
    return x.replace("đ", "d")


def contains_any(s, keys):
    s = no_accent(s)
    return int(any(k in s for k in keys))


def rmse(y_true, y_pred):
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def mape(y_true, y_pred):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    return float(np.mean(np.abs((y_true - y_pred) / np.maximum(np.abs(y_true), 1e-9))) * 100)


def df_to_markdown(df, index=True):
    tmp = df.copy()
    if index:
        tmp = tmp.reset_index()
        if tmp.columns[0] == "index":
            tmp = tmp.rename(columns={"index": "metric"})
    tmp = tmp.fillna("")
    headers = [str(c) for c in tmp.columns]
    rows = []
    rows.append("| " + " | ".join(headers) + " |")
    rows.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for _, row in tmp.iterrows():
        vals = [str(v).replace("|", "/") for v in row.tolist()]
        rows.append("| " + " | ".join(vals) + " |")
    return "\n".join(rows)


if not os.path.exists(IN_HOUSE):
    raise FileNotFoundError(
        f"Không tìm thấy input nhà riêng: {IN_HOUSE}\n"
        "Hãy đặt file house_location_normalized.csv vào data/interim/ hoặc đặt cùng thư mục với script."
    )

house0 = pd.read_csv(IN_HOUSE, low_memory=False)
raw = pd.read_csv(IN_RAW, low_memory=False) if os.path.exists(IN_RAW) else None

print("=" * 80)
print("GIAI ĐOẠN 3B - CLEAN NHÀ RIÊNG + RIDGE REGRESSION")
print("=" * 80)
print(f"Input nhà riêng: {IN_HOUSE}")
print(f"Input raw      : {IN_RAW if raw is not None else 'Không có, bỏ qua thống kê raw'}")
print(f"Processed      : {PROCESSED}")
print(f"Reports        : {REPORTS}")

house = house0.copy()

numeric_cols = [
    "Price", "Area", "Width", "Length", "Bedrooms", "Bathrooms", "Floors",
    "Alley Width", "Latitude", "Longitude", "price_per_m2_audit", "log_price", "log_area"
]
for col in numeric_cols:
    if col in house.columns:
        house[col] = pd.to_numeric(house[col], errors="coerce")

text_cols = [
    "Title", "Description", "Location", "ward", "Position", "Direction", "Road Type",
    "Property Type", "Property Type Slug"
]
for col in text_cols:
    if col in house.columns:
        house[col] = house[col].apply(lambda x: unicodedata.normalize("NFC", str(x)).strip() if not pd.isna(x) else np.nan)

for col in ["Title", "Description", "Property Type Slug"]:
    if col not in house.columns:
        house[col] = ""

house["text_all"] = (
    house["Title"].fillna("").astype(str) + " " +
    house["Description"].fillna("").astype(str) + " " +
    house["Property Type Slug"].fillna("").astype(str)
)

# Feature text riêng cho nhà riêng
house["has_mat_tien"] = house["text_all"].apply(lambda x: contains_any(x, ["mat tien", "mt", "mat pho"]))
house["has_hem_xe_hoi"] = house["text_all"].apply(lambda x: contains_any(x, ["hem xe hoi", "hxh", "oto vao", "o to vao", "xe hoi vao", "gara", "garage"]))
house["has_kinh_doanh"] = house["text_all"].apply(lambda x: contains_any(x, ["kinh doanh", "cho thue", "van phong", "spa", "cafe", "khach san", "can ho dich vu", "chdv"]))
house["has_so_hong"] = house["text_all"].apply(lambda x: contains_any(x, ["so hong", "so rieng", "phap ly", "cong chung", "hoan cong"]))
house["has_noi_that"] = house["text_all"].apply(lambda x: contains_any(x, ["noi that", "full nt", "full noi that", "day du noi that", "nt cao cap"]))
house["has_san_thuong"] = house["text_all"].apply(lambda x: contains_any(x, ["san thuong", "tum", "mai che", "terrace"]))
house["has_biet_thu"] = house["text_all"].apply(lambda x: contains_any(x, ["biet thu", "villa"]))
house["has_shophouse"] = house["text_all"].apply(lambda x: contains_any(x, ["shophouse", "shop house", "nha pho thuong mai"]))

house["price_per_m2_stage3"] = house["Price"] / house["Area"]
house["log_price"] = np.log1p(house["Price"])
house["log_area"] = np.log1p(house["Area"])

rules = []

def add_rule(name, mask, reason):
    mask = mask.fillna(False) if hasattr(mask, "fillna") else mask
    rules.append({"rule": name, "removed_rows": int(mask.sum()), "reason": reason})
    return mask

remove = pd.Series(False, index=house.index)

remove |= add_rule(
    "R1_not_house_type",
    house["Property Type"].fillna("") != "Nhà riêng",
    "Chỉ giữ đúng prototype nhà riêng"
)

remove |= add_rule(
    "R2_missing_or_nonpositive_target",
    house["Price"].isna() | house["Area"].isna() | (house["Price"] <= 0) | (house["Area"] <= 0),
    "Price và Area là biến cốt lõi để train"
)

if "Listing ID" in house.columns:
    mask_dup_id = house.duplicated(["Listing ID"], keep="first")
else:
    mask_dup_id = pd.Series(False, index=house.index)
remove |= add_rule("R3_duplicate_listing_id", mask_dup_id, "Loại tin trùng Listing ID")

content_cols = [c for c in ["Title", "Price", "Area", "Location"] if c in house.columns]
if len(content_cols) >= 3:
    mask_dup_content = house.duplicated(content_cols, keep="first")
else:
    mask_dup_content = pd.Series(False, index=house.index)
remove |= add_rule("R4_duplicate_content", mask_dup_content, "Loại tin trùng nội dung chính")

text = house["text_all"].apply(no_accent)

strong_land = (
    text.str.contains(r"dat nen|lo dat|dat trong|dat vuon|dat nong nghiep|ban nen", regex=True, na=False)
    & ~text.str.contains(r"nha|biet thu|villa|shophouse|can ho dich vu|chdv", regex=True, na=False)
)
strong_apartment = (
    text.str.contains(r"can ho chung cu|chung cu|apartment|officetel|studio", regex=True, na=False)
    & ~text.str.contains(r"nha rieng|nha pho|nha mat tien|biet thu|villa|shophouse|can ho dich vu|chdv", regex=True, na=False)
)
remove |= add_rule(
    "R5_strong_wrong_prototype_text",
    strong_land | strong_apartment,
    "Text nghiêng hẳn về đất hoặc căn hộ, không có dấu hiệu nhà riêng"
)

remove |= add_rule(
    "R6_area_outside_15_800",
    (house["Area"] < 15) | (house["Area"] > 800),
    "Lọc diện tích nhà quá nhỏ hoặc quá lớn để giữ baseline ổn định"
)

remove |= add_rule(
    "R7_unit_price_outside_15_800",
    (house["price_per_m2_stage3"] < 15) | (house["price_per_m2_stage3"] > 800),
    "Lọc giá/m² quá thấp hoặc quá cao so với nhà riêng TP.HCM mở rộng"
)

remove |= add_rule(
    "R8_total_price_outside_500_300000",
    (house["Price"] < 500) | (house["Price"] > 300000),
    "Loại tổng giá quá thấp hoặc quá cao, đơn vị triệu đồng"
)

remove |= add_rule(
    "R9_width_invalid",
    house["Width"].notna() & ((house["Width"] < 2) | (house["Width"] > 40)),
    "Chiều ngang nhà ngoài khoảng hợp lý"
)

remove |= add_rule(
    "R10_length_invalid",
    house["Length"].notna() & ((house["Length"] < 3) | (house["Length"] > 100)),
    "Chiều dài nhà ngoài khoảng hợp lý"
)

remove |= add_rule(
    "R11_bedrooms_invalid",
    house["Bedrooms"].notna() & ((house["Bedrooms"] < 1) | (house["Bedrooms"] > 20)),
    "Số phòng ngủ nhà riêng ngoài khoảng hợp lý"
)

remove |= add_rule(
    "R12_bathrooms_invalid",
    house["Bathrooms"].notna() & ((house["Bathrooms"] < 1) | (house["Bathrooms"] > 20)),
    "Số phòng tắm nhà riêng ngoài khoảng hợp lý"
)

remove |= add_rule(
    "R13_floors_invalid",
    house["Floors"].notna() & ((house["Floors"] < 1) | (house["Floors"] > 10)),
    "Số tầng nhà riêng ngoài khoảng hợp lý"
)

remove |= add_rule(
    "R14_alley_width_invalid",
    house["Alley Width"].notna() & ((house["Alley Width"] < 0.5) | (house["Alley Width"] > 60)),
    "Độ rộng hẻm ngoài khoảng hợp lý"
)

house["stage3_remove"] = remove
clean = house[~remove].copy()
removed = house[remove].copy()

# Missing flags
for col in ["Width", "Length", "Bedrooms", "Bathrooms", "Floors", "Alley Width"]:
    if col not in clean.columns:
        clean[col] = np.nan
    clean[f"{col.replace(' ', '_').lower()}_missing"] = clean[col].isna().astype(int)

for col in ["Position", "Direction", "Road Type", "ward"]:
    if col not in clean.columns:
        clean[col] = np.nan
    clean[col] = clean[col].fillna("Unknown")

clean["position_missing"] = (clean["Position"] == "Unknown").astype(int)
clean["direction_missing"] = (clean["Direction"] == "Unknown").astype(int)
clean["road_type_missing"] = (clean["Road Type"] == "Unknown").astype(int)

num_features = [
    "Area", "log_area", "Width", "Length", "Bedrooms", "Bathrooms", "Floors", "Alley Width",
    "width_missing", "length_missing", "bedrooms_missing", "bathrooms_missing", "floors_missing", "alley_width_missing",
    "position_missing", "direction_missing", "road_type_missing",
    "has_mat_tien", "has_hem_xe_hoi", "has_kinh_doanh", "has_so_hong", "has_noi_that",
    "has_san_thuong", "has_biet_thu", "has_shophouse"
]
cat_features = ["ward", "Position", "Direction", "Road Type"]
features = num_features + cat_features

train_df, test_df = train_test_split(clean, test_size=0.2, random_state=42)
X_train = train_df[features]
y_train = train_df["log_price"]
X_test = test_df[features]
y_test = test_df["log_price"]

try:
    ohe = OneHotEncoder(handle_unknown="ignore", min_frequency=10, sparse_output=False)
except TypeError:
    ohe = OneHotEncoder(handle_unknown="ignore", min_frequency=10, sparse=False)

preprocess = ColumnTransformer(
    transformers=[
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), num_features),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", ohe)]), cat_features),
    ],
    remainder="drop"
)

alphas = np.array([0.01, 0.1, 1, 3, 10, 30, 100, 300, 1000])
model = Pipeline([
    ("preprocess", preprocess),
    ("ridge", RidgeCV(alphas=alphas, cv=5, scoring="neg_mean_absolute_error"))
])
model.fit(X_train, y_train)

pred_log_train = model.predict(X_train)
pred_log_test = model.predict(X_test)
pred_price_train = np.expm1(pred_log_train)
true_price_train = np.expm1(y_train)
pred_price_test = np.expm1(pred_log_test)
true_price_test = np.expm1(y_test)

metrics = {
    "n_raw_house": int(len(house0)),
    "n_clean": int(len(clean)),
    "n_removed": int(len(removed)),
    "train_rows": int(len(train_df)),
    "test_rows": int(len(test_df)),
    "alpha_selected": float(model.named_steps["ridge"].alpha_),
    "train_r2_log": float(r2_score(y_train, pred_log_train)),
    "test_r2_log": float(r2_score(y_test, pred_log_test)),
    "train_mae_price_million": float(mean_absolute_error(true_price_train, pred_price_train)),
    "test_mae_price_million": float(mean_absolute_error(true_price_test, pred_price_test)),
    "train_rmse_price_million": rmse(true_price_train, pred_price_train),
    "test_rmse_price_million": rmse(true_price_test, pred_price_test),
    "train_mape_percent": mape(true_price_train, pred_price_train),
    "test_mape_percent": mape(true_price_test, pred_price_test),
    "test_r2_price": float(r2_score(true_price_test, pred_price_test))
}

save_clean_cols = [c for c in clean.columns if c not in ["text_all"]]
clean[save_clean_cols].to_csv(OUT_CLEAN, index=False, encoding="utf-8-sig")
train_df[save_clean_cols].to_csv(OUT_TRAIN, index=False, encoding="utf-8-sig")
test_df[save_clean_cols].to_csv(OUT_TEST, index=False, encoding="utf-8-sig")

pred_base_cols = [c for c in [
    "Listing ID", "Title", "ward", "Price", "Area", "Width", "Length", "Bedrooms", "Bathrooms", "Floors", "Position", "Road Type", "price_per_m2_stage3"
] if c in test_df.columns]
pred_out = test_df[pred_base_cols].copy()
pred_out["actual_log_price"] = y_test.values
pred_out["pred_log_price"] = pred_log_test
pred_out["pred_price"] = pred_price_test
pred_out["abs_error_million"] = np.abs(pred_out["Price"] - pred_out["pred_price"])
pred_out["ape_percent"] = pred_out["abs_error_million"] / pred_out["Price"] * 100
pred_out.to_csv(OUT_PRED, index=False, encoding="utf-8-sig")

try:
    feature_names = list(model.named_steps["preprocess"].get_feature_names_out())
except Exception:
    feature_names = [f"f_{i}" for i in range(len(model.named_steps["ridge"].coef_))]
coef = pd.DataFrame({"feature": feature_names, "coef": model.named_steps["ridge"].coef_})
coef["abs_coef"] = coef["coef"].abs()
coef_top = coef.sort_values("abs_coef", ascending=False).head(25)

before_stat_cols = [c for c in ["Price", "Area", "price_per_m2_audit", "Width", "Length", "Bedrooms", "Bathrooms", "Floors", "Alley Width"] if c in house0.columns]
clean_stat_cols = [c for c in ["Price", "Area", "price_per_m2_stage3", "Width", "Length", "Bedrooms", "Bathrooms", "Floors", "Alley Width"] if c in clean.columns]
before_stats = house0[before_stat_cols].apply(pd.to_numeric, errors="coerce").describe(percentiles=[0.01,0.05,0.25,0.5,0.75,0.95,0.99]).T
clean_stats = clean[clean_stat_cols].describe(percentiles=[0.01,0.05,0.25,0.5,0.75,0.95,0.99]).T
ward_top = clean["ward"].value_counts().head(15)
rules_df = pd.DataFrame(rules)

lines = []
lines.append("# Báo cáo giai đoạn 3B - Làm sạch nhà riêng và Ridge Regression")
lines.append("")
lines.append("## 1. Đầu vào")
lines.append("- File nhà riêng sau giai đoạn 2: `house_location_normalized.csv`")
lines.append(f"- Số dòng ban đầu: **{len(house0):,}**")
lines.append(f"- Số cột ban đầu: **{house0.shape[1]}**")
lines.append("")
lines.append("## 2. Nguyên tắc làm sạch riêng nhà riêng")
lines.append("- Không dùng `price_per_m2_audit` hoặc `price_per_m2_stage3` làm feature đầu vào vì được tính trực tiếp từ Price")
lines.append("- Vẫn dùng giá/m² làm biến audit để phát hiện outlier")
lines.append("- Không xóa toàn bộ `flag_suspect_type` vì nhà riêng dễ bị flag nhầm do text có ký hiệu PN/WC hoặc từ khóa chung")
lines.append("- Chỉ loại dòng có text nghiêng hẳn sang đất/căn hộ mà không có dấu hiệu nhà riêng")
lines.append("- Giữ các biến quan trọng cho nhà riêng: Area, Width, Length, Bedrooms, Bathrooms, Floors, Alley Width, Position, Road Type, ward")
lines.append("")
lines.append("## 3. Rule làm sạch đã áp dụng")
lines.append("| Rule | Số dòng match | Lý do |")
lines.append("|---|---:|---|")
for _, r in rules_df.iterrows():
    lines.append(f"| `{r['rule']}` | {int(r['removed_rows']):,} | {r['reason']} |")
lines.append("")
lines.append(f"- Do các rule có thể chồng lặp nhau, tổng dòng bị loại thực tế là: **{len(removed):,} dòng**")
lines.append(f"- Dữ liệu sạch cuối cùng còn: **{len(clean):,} dòng**")
lines.append("")
lines.append("## 4. Thống kê trước làm sạch")
lines.append(df_to_markdown(before_stats.round(3), index=True))
lines.append("")
lines.append("## 5. Thống kê sau làm sạch")
lines.append(df_to_markdown(clean_stats.round(3), index=True))
lines.append("")
lines.append("## 6. Chia dữ liệu")
lines.append(f"- Train 80%: **{len(train_df):,} dòng**")
lines.append(f"- Test 20%: **{len(test_df):,} dòng**")
lines.append("")
lines.append("## 7. Feature dùng cho Ridge Regression")
lines.append("### Numeric")
lines.append(", ".join(f"`{x}`" for x in num_features))
lines.append("")
lines.append("### Categorical")
lines.append(", ".join(f"`{x}`" for x in cat_features))
lines.append("")
lines.append("### Target")
lines.append("- Target train: `log_price = log1p(Price)`")
lines.append("- Khi đánh giá, dự đoán được chuyển ngược về đơn vị triệu đồng bằng `expm1`")
lines.append("")
lines.append("## 8. Kết quả Ridge Regression")
lines.append("| Chỉ số | Train | Test |")
lines.append("|---|---:|---:|")
lines.append(f"| R² trên log_price | {metrics['train_r2_log']:.4f} | {metrics['test_r2_log']:.4f} |")
lines.append(f"| MAE giá, triệu đồng | {metrics['train_mae_price_million']:,.1f} | {metrics['test_mae_price_million']:,.1f} |")
lines.append(f"| RMSE giá, triệu đồng | {metrics['train_rmse_price_million']:,.1f} | {metrics['test_rmse_price_million']:,.1f} |")
lines.append(f"| MAPE | {metrics['train_mape_percent']:.2f}% | {metrics['test_mape_percent']:.2f}% |")
lines.append(f"| R² trên giá gốc | - | {metrics['test_r2_price']:.4f} |")
lines.append("")
lines.append(f"- Alpha Ridge được chọn bằng RidgeCV: **{metrics['alpha_selected']}**")
lines.append("")
lines.append("## 9. Top hệ số ảnh hưởng mạnh nhất")
lines.append(df_to_markdown(coef_top[["feature", "coef"]].round(5), index=False))
lines.append("")
lines.append("## 10. Top ward còn lại sau làm sạch")
lines.append(df_to_markdown(ward_top.to_frame("rows"), index=True))
lines.append("")
lines.append("## 11. File đã xuất")
for p in [OUT_CLEAN, OUT_TRAIN, OUT_TEST, OUT_PRED, OUT_REPORT]:
    lines.append(f"- `{p}`")
lines.append("")
lines.append("## 12. Đánh giá ngắn")
lines.append("- Bộ nhà riêng sau làm sạch đã phù hợp hơn để làm baseline Ridge Regression")
lines.append("- Kết quả chịu ảnh hưởng mạnh bởi ward, diện tích, vị trí đường/hẻm, mặt tiền/hẻm xe hơi và cấu trúc nhà")
lines.append("- MAPE vẫn có thể cao vì dữ liệu tin đăng thiếu pháp lý chi tiết, tình trạng nhà, số mặt tiền, chiều rộng đường thật và khoảng cách đến tiện ích")

with open(OUT_REPORT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

summary = {
    "input_house": IN_HOUSE,
    "outputs": [OUT_CLEAN, OUT_TRAIN, OUT_TEST, OUT_PRED, OUT_REPORT],
    "metrics": metrics,
    "rules": rules,
    "clean_shape": clean.shape,
    "train_shape": train_df.shape,
    "test_shape": test_df.shape
}

print("")
print("=" * 80)
print("HOÀN TẤT GIAI ĐOẠN 3B - NHÀ RIÊNG")
print("=" * 80)
print("")
print("KẾT QUẢ LÀM SẠCH NHÀ RIÊNG")
print("-" * 80)
print(f"Nhà riêng ban đầu : {metrics['n_raw_house']:,} dòng")
print(f"Sau làm sạch      : {metrics['n_clean']:,} dòng")
print(f"Bị loại           : {metrics['n_removed']:,} dòng")
print(f"Train 80%         : {metrics['train_rows']:,} dòng")
print(f"Test 20%          : {metrics['test_rows']:,} dòng")
print("")
print("KẾT QUẢ RIDGE REGRESSION")
print("-" * 80)
print(f"Train R² log_price : {metrics['train_r2_log']:.4f}")
print(f"Test R² log_price  : {metrics['test_r2_log']:.4f}")
print("")
print(f"Test MAE  : khoảng {metrics['test_mae_price_million'] / 1000:.3f} tỷ")
print(f"Test RMSE : khoảng {metrics['test_rmse_price_million'] / 1000:.3f} tỷ")
print(f"Test MAPE : {metrics['test_mape_percent']:.2f}%")
print(f"Test R² giá gốc: {metrics['test_r2_price']:.4f}")
print("")
print("FILE ĐÃ XUẤT")
print("-" * 80)
for output_path in summary["outputs"]:
    print(output_path)
print("")
