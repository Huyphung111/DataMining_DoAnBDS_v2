# -*- coding: utf-8 -*-
"""
Bảng mapping phường/xã cũ → mới theo Nghị quyết 1685/NQ-UBTVQH15
Chỉ ghi các trường hợp có rule rõ ràng; trường hợp "một phần" pick
đích chính theo nguyên tắc: ưu tiên "toàn bộ" → nếu toàn partial thì
pick đích nhận "phần còn lại" (remainder = diện tích lớn hơn).

Format: MAPPING[(district_lower, ward_old_full)] = (ward_new_full, confidence)
confidence: 'exact' = toàn bộ, 'partial' = một phần / phần còn lại
"""

MAPPING = {
    # ── QUẬN 1 ────────────────────────────────────────────────────────────
    # Rule 1: Bến Nghé → Sài Gòn
    ('quận 1', 'Phường Bến Nghé')          : ('Phường Sài Gòn',      'exact'),
    # Rule 2: Tân Định → Tân Định (+ phần còn lại Đa Kao)
    ('quận 1', 'Phường Tân Định')           : ('Phường Tân Định',     'exact'),
    ('quận 1', 'Phường Đa Kao')             : ('Phường Tân Định',     'partial'),  # splits Sài Gòn/Tân Định
    # Rule 3: Bến Thành, Phạm Ngũ Lão → Bến Thành
    ('quận 1', 'Phường Bến Thành')          : ('Phường Bến Thành',    'exact'),
    ('quận 1', 'Phường Phạm Ngũ Lão')       : ('Phường Bến Thành',    'exact'),
    ('quận 1', 'Phường Nguyễn Thái Bình')   : ('Phường Bến Thành',    'partial'),  # phần còn lại → Bến Thành
    # Rule 4: Nguyễn Cư Trinh, Cầu Kho, Cô Giang → Cầu Ông Lãnh
    ('quận 1', 'Phường Nguyễn Cư Trinh')    : ('Phường Cầu Ông Lãnh', 'exact'),
    ('quận 1', 'Phường Cầu Kho')            : ('Phường Cầu Ông Lãnh', 'exact'),
    ('quận 1', 'Phường Cô Giang')           : ('Phường Cầu Ông Lãnh', 'exact'),
    ('quận 1', 'Phường Cầu Ông Lãnh')       : ('Phường Cầu Ông Lãnh', 'partial'),

    # ── QUẬN 3 ────────────────────────────────────────────────────────────
    # Rule 5: P1,2,3,5 → Bàn Cờ; P4 một phần → Bàn Cờ
    ('quận 3', 'Phường 1')                  : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 2')                  : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 3')                  : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 5')                  : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 01')                 : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 02')                 : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 03')                 : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 05')                 : ('Phường Bàn Cờ',       'exact'),
    ('quận 3', 'Phường 4')                  : ('Phường Bàn Cờ',       'partial'),
    ('quận 3', 'Phường 04')                 : ('Phường Bàn Cờ',       'partial'),
    # Rule 6: Võ Thị Sáu → Xuân Hòa
    ('quận 3', 'Phường Võ Thị Sáu')         : ('Phường Xuân Hòa',     'exact'),
    # Rule 7: P9,11,12,14 → Nhiêu Lộc
    ('quận 3', 'Phường 9')                  : ('Phường Nhiêu Lộc',    'exact'),
    ('quận 3', 'Phường 11')                 : ('Phường Nhiêu Lộc',    'exact'),
    ('quận 3', 'Phường 12')                 : ('Phường Nhiêu Lộc',    'exact'),
    ('quận 3', 'Phường 14')                 : ('Phường Nhiêu Lộc',    'exact'),
    ('quận 3', 'Phường 09')                 : ('Phường Nhiêu Lộc',    'exact'),

    # ── QUẬN 4 ────────────────────────────────────────────────────────────
    # Rule 8: P13,16,18 → Xóm Chiếu; P15 một phần → Xóm Chiếu
    ('quận 4', 'Phường 13')                 : ('Phường Xóm Chiếu',    'exact'),
    ('quận 4', 'Phường 16')                 : ('Phường Xóm Chiếu',    'exact'),
    ('quận 4', 'Phường 18')                 : ('Phường Xóm Chiếu',    'exact'),
    ('quận 4', 'Phường 15')                 : ('Phường Xóm Chiếu',    'partial'),
    # Rule 9: P8,9 → Khánh Hội; P2,4 một phần → Khánh Hội
    ('quận 4', 'Phường 8')                  : ('Phường Khánh Hội',    'exact'),
    ('quận 4', 'Phường 9')                  : ('Phường Khánh Hội',    'exact'),
    ('quận 4', 'Phường 08')                 : ('Phường Khánh Hội',    'exact'),
    ('quận 4', 'Phường 09')                 : ('Phường Khánh Hội',    'exact'),
    ('quận 4', 'Phường 2')                  : ('Phường Khánh Hội',    'partial'),
    ('quận 4', 'Phường 4')                  : ('Phường Khánh Hội',    'partial'),
    ('quận 4', 'Phường 02')                 : ('Phường Khánh Hội',    'partial'),
    ('quận 4', 'Phường 04')                 : ('Phường Khánh Hội',    'partial'),
    # Rule 10: P1,3 → Vĩnh Hội
    ('quận 4', 'Phường 1')                  : ('Phường Vĩnh Hội',     'exact'),
    ('quận 4', 'Phường 3')                  : ('Phường Vĩnh Hội',     'exact'),
    ('quận 4', 'Phường 01')                 : ('Phường Vĩnh Hội',     'exact'),
    ('quận 4', 'Phường 03')                 : ('Phường Vĩnh Hội',     'exact'),

    # ── QUẬN 5 ────────────────────────────────────────────────────────────
    # Rule 11: P1,2,4 → Chợ Quán
    ('quận 5', 'Phường 1')                  : ('Phường Chợ Quán',     'exact'),
    ('quận 5', 'Phường 2')                  : ('Phường Chợ Quán',     'exact'),
    ('quận 5', 'Phường 4')                  : ('Phường Chợ Quán',     'exact'),
    ('quận 5', 'Phường 01')                 : ('Phường Chợ Quán',     'exact'),
    ('quận 5', 'Phường 02')                 : ('Phường Chợ Quán',     'exact'),
    ('quận 5', 'Phường 04')                 : ('Phường Chợ Quán',     'exact'),
    # Rule 12: P5,7,9 → An Đông
    ('quận 5', 'Phường 5')                  : ('Phường An Đông',      'exact'),
    ('quận 5', 'Phường 7')                  : ('Phường An Đông',      'exact'),
    ('quận 5', 'Phường 9')                  : ('Phường An Đông',      'exact'),
    ('quận 5', 'Phường 05')                 : ('Phường An Đông',      'exact'),
    ('quận 5', 'Phường 07')                 : ('Phường An Đông',      'exact'),
    ('quận 5', 'Phường 09')                 : ('Phường An Đông',      'exact'),
    # Rule 13: P11,12,13,14 → Chợ Lớn
    ('quận 5', 'Phường 11')                 : ('Phường Chợ Lớn',      'exact'),
    ('quận 5', 'Phường 12')                 : ('Phường Chợ Lớn',      'exact'),
    ('quận 5', 'Phường 13')                 : ('Phường Chợ Lớn',      'exact'),
    ('quận 5', 'Phường 14')                 : ('Phường Chợ Lớn',      'exact'),

    # ── QUẬN 6 ────────────────────────────────────────────────────────────
    # Rule 14: P2,9 → Bình Tây
    ('quận 6', 'Phường 2')                  : ('Phường Bình Tây',     'exact'),
    ('quận 6', 'Phường 9')                  : ('Phường Bình Tây',     'exact'),
    ('quận 6', 'Phường 02')                 : ('Phường Bình Tây',     'exact'),
    ('quận 6', 'Phường 09')                 : ('Phường Bình Tây',     'exact'),
    # Rule 15: P1,7,8 → Bình Tiên
    ('quận 6', 'Phường 1')                  : ('Phường Bình Tiên',    'exact'),
    ('quận 6', 'Phường 7')                  : ('Phường Bình Tiên',    'exact'),
    ('quận 6', 'Phường 8')                  : ('Phường Bình Tiên',    'exact'),
    ('quận 6', 'Phường 01')                 : ('Phường Bình Tiên',    'exact'),
    ('quận 6', 'Phường 07')                 : ('Phường Bình Tiên',    'exact'),
    ('quận 6', 'Phường 08')                 : ('Phường Bình Tiên',    'exact'),
    # Rule 16: P10,11 → Bình Phú
    ('quận 6', 'Phường 10')                 : ('Phường Bình Phú',     'exact'),
    ('quận 6', 'Phường 11')                 : ('Phường Bình Phú',     'exact'),
    # Rule 17: P12,13,14 → Phú Lâm
    ('quận 6', 'Phường 12')                 : ('Phường Phú Lâm',      'exact'),
    ('quận 6', 'Phường 13')                 : ('Phường Phú Lâm',      'exact'),
    ('quận 6', 'Phường 14')                 : ('Phường Phú Lâm',      'exact'),

    # ── QUẬN 7 ────────────────────────────────────────────────────────────
    # Rule 18: Bình Thuận, Tân Thuận Đông, Tân Thuận Tây → Tân Thuận
    ('quận 7', 'Phường Bình Thuận')         : ('Phường Tân Thuận',    'exact'),
    ('quận 7', 'Phường Tân Thuận Đông')     : ('Phường Tân Thuận',    'exact'),
    ('quận 7', 'Phường Tân Thuận Tây')      : ('Phường Tân Thuận',    'exact'),
    # Rule 19: Phú Thuận → Phú Thuận; Phú Mỹ một phần → Phú Thuận (phần còn lại → Tân Mỹ)
    ('quận 7', 'Phường Phú Mỹ')             : ('Phường Tân Mỹ',       'partial'),  # phần còn lại → Tân Mỹ
    # Rule 20: Tân Phú Q7 → Tân Mỹ
    ('quận 7', 'Phường Tân Phú')            : ('Phường Tân Mỹ',       'exact'),
    # Rule 21: Tân Phong, Tân Quy, Tân Kiểng → Tân Hưng (mới)
    ('quận 7', 'Phường Tân Phong')          : ('Phường Tân Hưng',     'exact'),
    ('quận 7', 'Phường Tân Quy')            : ('Phường Tân Hưng',     'exact'),
    ('quận 7', 'Phường Tân Kiểng')          : ('Phường Tân Hưng',     'exact'),

    # ── QUẬN 8 ────────────────────────────────────────────────────────────
    # Rule 22: P4, Rạch Ông, Hưng Phú → Chánh Hưng; P5 một phần
    ('quận 8', 'Phường 4')                  : ('Phường Chánh Hưng',   'exact'),
    ('quận 8', 'Phường 04')                 : ('Phường Chánh Hưng',   'exact'),
    ('quận 8', 'Phường Rạch Ông')           : ('Phường Chánh Hưng',   'exact'),
    ('quận 8', 'Phường Hưng Phú')           : ('Phường Chánh Hưng',   'exact'),
    ('quận 8', 'Phường 5')                  : ('Phường Bình Đông',    'partial'),  # phần còn lại → Bình Đông
    ('quận 8', 'Phường 05')                 : ('Phường Bình Đông',    'partial'),
    # Rule 23: P14,15, Xóm Củi → Phú Định
    ('quận 8', 'Phường 14')                 : ('Phường Phú Định',     'exact'),
    ('quận 8', 'Phường 15')                 : ('Phường Phú Định',     'exact'),
    ('quận 8', 'Phường Xóm Củi')            : ('Phường Phú Định',     'exact'),
    # Rule 16: P16 một phần → Bình Phú (primary đích)
    ('quận 8', 'Phường 16')                 : ('Phường Bình Phú',     'partial'),
    # Rule 24: P6 → Bình Đông; P7 một phần → Bình Đông
    ('quận 8', 'Phường 6')                  : ('Phường Bình Đông',    'exact'),
    ('quận 8', 'Phường 06')                 : ('Phường Bình Đông',    'exact'),
    ('quận 8', 'Phường 7')                  : ('Phường Bình Đông',    'partial'),
    ('quận 8', 'Phường 07')                 : ('Phường Bình Đông',    'partial'),

    # ── QUẬN 10 ───────────────────────────────────────────────────────────
    # Rule 25: P6,8 → Diên Hồng; P14 một phần → Diên Hồng
    ('quận 10', 'Phường 6')                 : ('Phường Diên Hồng',    'exact'),
    ('quận 10', 'Phường 8')                 : ('Phường Diên Hồng',    'exact'),
    ('quận 10', 'Phường 06')                : ('Phường Diên Hồng',    'exact'),
    ('quận 10', 'Phường 08')                : ('Phường Diên Hồng',    'exact'),
    ('quận 10', 'Phường 14')                : ('Phường Diên Hồng',    'partial'),
    # Rule 26: P1,2,4,9,10 → Vườn Lài
    ('quận 10', 'Phường 1')                 : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 2')                 : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 4')                 : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 9')                 : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 10')                : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 01')                : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 02')                : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 04')                : ('Phường Vườn Lài',     'exact'),
    ('quận 10', 'Phường 09')                : ('Phường Vườn Lài',     'exact'),
    # Rule 27: P12,13,15 → Hòa Hưng
    ('quận 10', 'Phường 12')                : ('Phường Hòa Hưng',     'exact'),
    ('quận 10', 'Phường 13')                : ('Phường Hòa Hưng',     'exact'),
    ('quận 10', 'Phường 15')                : ('Phường Hòa Hưng',     'exact'),

    # ── QUẬN 11 ───────────────────────────────────────────────────────────
    # Rule 28: P1,7,16 → Minh Phụng
    ('quận 11', 'Phường 1')                 : ('Phường Minh Phụng',   'exact'),
    ('quận 11', 'Phường 7')                 : ('Phường Minh Phụng',   'exact'),
    ('quận 11', 'Phường 16')                : ('Phường Minh Phụng',   'exact'),
    ('quận 11', 'Phường 01')                : ('Phường Minh Phụng',   'exact'),
    ('quận 11', 'Phường 07')                : ('Phường Minh Phụng',   'exact'),
    # Rule 29: P3,10 → Bình Thới; P8 một phần
    ('quận 11', 'Phường 3')                 : ('Phường Bình Thới',    'exact'),
    ('quận 11', 'Phường 10')                : ('Phường Bình Thới',    'exact'),
    ('quận 11', 'Phường 03')                : ('Phường Bình Thới',    'exact'),
    ('quận 11', 'Phường 8')                 : ('Phường Bình Thới',    'partial'),
    ('quận 11', 'Phường 08')                : ('Phường Bình Thới',    'partial'),
    # Rule 30: P5,14 → Hòa Bình
    ('quận 11', 'Phường 5')                 : ('Phường Hòa Bình',     'exact'),
    ('quận 11', 'Phường 14')                : ('Phường Hòa Bình',     'exact'),
    ('quận 11', 'Phường 05')                : ('Phường Hòa Bình',     'exact'),
    # Rule 31: P11,15 → Phú Thọ
    ('quận 11', 'Phường 11')                : ('Phường Phú Thọ',      'exact'),
    ('quận 11', 'Phường 15')                : ('Phường Phú Thọ',      'exact'),
    ('quận 11', 'Phường 02')                : ('Phường Minh Phụng',   'partial'),  # rule 28 context

    # ── QUẬN 12 ───────────────────────────────────────────────────────────
    # Rule 32: Tân Thới Nhất, Tân Hưng Thuận, Đông Hưng Thuận → Đông Hưng Thuận
    ('quận 12', 'Phường Tân Thới Nhất')     : ('Phường Đông Hưng Thuận', 'exact'),
    ('quận 12', 'Phường Tân Hưng Thuận')    : ('Phường Đông Hưng Thuận', 'exact'),
    # Rule 33: Tân Chánh Hiệp + Trung Mỹ Tây → Trung Mỹ Tây
    ('quận 12', 'Phường Tân Chánh Hiệp')    : ('Phường Trung Mỹ Tây', 'exact'),
    # Rule 34: Hiệp Thành Q12 + Tân Thới Hiệp → Tân Thới Hiệp
    ('quận 12', 'Phường Hiệp Thành')        : ('Phường Tân Thới Hiệp', 'exact'),
    # Rule 35: Thạnh Xuân + Thới An → Thới An
    ('quận 12', 'Phường Thạnh Xuân')        : ('Phường Thới An',      'exact'),
    # Rule 36: Thạnh Lộc + An Phú Đông → An Phú Đông
    ('quận 12', 'Phường Thạnh Lộc')         : ('Phường An Phú Đông',  'exact'),

    # ── QUẬN BÌNH THẠNH ───────────────────────────────────────────────────
    # Rule 42: P1,2,7,17 → Gia Định
    ('quận bình thạnh', 'Phường 1')         : ('Phường Gia Định',     'exact'),
    ('quận bình thạnh', 'Phường 2')         : ('Phường Gia Định',     'exact'),
    ('quận bình thạnh', 'Phường 7')         : ('Phường Gia Định',     'exact'),
    ('quận bình thạnh', 'Phường 17')        : ('Phường Gia Định',     'exact'),
    ('quận bình thạnh', 'Phường 01')        : ('Phường Gia Định',     'exact'),
    ('quận bình thạnh', 'Phường 02')        : ('Phường Gia Định',     'exact'),
    ('quận bình thạnh', 'Phường 07')        : ('Phường Gia Định',     'exact'),
    # Rule 43: P12,14,26 → Bình Thạnh
    ('quận bình thạnh', 'Phường 12')        : ('Phường Bình Thạnh',   'exact'),
    ('quận bình thạnh', 'Phường 14')        : ('Phường Bình Thạnh',   'exact'),
    ('quận bình thạnh', 'Phường 26')        : ('Phường Bình Thạnh',   'exact'),
    # Rule 44: P5,11,13 → Bình Lợi Trung
    ('quận bình thạnh', 'Phường 5')         : ('Phường Bình Lợi Trung', 'exact'),
    ('quận bình thạnh', 'Phường 11')        : ('Phường Bình Lợi Trung', 'exact'),
    ('quận bình thạnh', 'Phường 13')        : ('Phường Bình Lợi Trung', 'exact'),
    ('quận bình thạnh', 'Phường 05')        : ('Phường Bình Lợi Trung', 'exact'),
    # Rule 45: P19,22,25 → Thạnh Mỹ Tây
    ('quận bình thạnh', 'Phường 19')        : ('Phường Thạnh Mỹ Tây', 'exact'),
    ('quận bình thạnh', 'Phường 22')        : ('Phường Thạnh Mỹ Tây', 'exact'),
    ('quận bình thạnh', 'Phường 25')        : ('Phường Thạnh Mỹ Tây', 'exact'),
    # Rule 46: P27,28 → Bình Quới
    ('quận bình thạnh', 'Phường 27')        : ('Phường Bình Quới',    'exact'),
    ('quận bình thạnh', 'Phường 28')        : ('Phường Bình Quới',    'exact'),

    # ── QUẬN GÒ VẤP ───────────────────────────────────────────────────────
    # Rule 47: P1,3 → Hạnh Thông
    ('quận gò vấp', 'Phường 1')             : ('Phường Hạnh Thông',   'exact'),
    ('quận gò vấp', 'Phường 3')             : ('Phường Hạnh Thông',   'exact'),
    ('quận gò vấp', 'Phường 01')            : ('Phường Hạnh Thông',   'exact'),
    ('quận gò vấp', 'Phường 03')            : ('Phường Hạnh Thông',   'exact'),
    # Rule 48: P5,6 → An Nhơn
    ('quận gò vấp', 'Phường 5')             : ('Phường An Nhơn',      'exact'),
    ('quận gò vấp', 'Phường 6')             : ('Phường An Nhơn',      'exact'),
    ('quận gò vấp', 'Phường 05')            : ('Phường An Nhơn',      'exact'),
    ('quận gò vấp', 'Phường 06')            : ('Phường An Nhơn',      'exact'),
    # Rule 49: P10,17 → Gò Vấp
    ('quận gò vấp', 'Phường 10')            : ('Phường Gò Vấp',       'exact'),
    ('quận gò vấp', 'Phường 17')            : ('Phường Gò Vấp',       'exact'),
    # Rule 50: P15,16 → An Hội Đông
    ('quận gò vấp', 'Phường 15')            : ('Phường An Hội Đông',  'exact'),
    ('quận gò vấp', 'Phường 16')            : ('Phường An Hội Đông',  'exact'),
    # Rule 51: P8,11 → Thông Tây Hội
    ('quận gò vấp', 'Phường 8')             : ('Phường Thông Tây Hội', 'exact'),
    ('quận gò vấp', 'Phường 11')            : ('Phường Thông Tây Hội', 'exact'),
    ('quận gò vấp', 'Phường 08')            : ('Phường Thông Tây Hội', 'exact'),
    # Rule 52: P12,14 → An Hội Tây
    ('quận gò vấp', 'Phường 12')            : ('Phường An Hội Tây',   'exact'),
    ('quận gò vấp', 'Phường 14')            : ('Phường An Hội Tây',   'exact'),

    # ── QUẬN PHÚ NHUẬN ────────────────────────────────────────────────────
    # Rule 53: P4,5,9 → Đức Nhuận
    ('quận phú nhuận', 'Phường 4')          : ('Phường Đức Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 5')          : ('Phường Đức Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 9')          : ('Phường Đức Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 04')         : ('Phường Đức Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 05')         : ('Phường Đức Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 09')         : ('Phường Đức Nhuận',    'exact'),
    # Rule 54: P1,2,7 → Cầu Kiệu; P15 một phần
    ('quận phú nhuận', 'Phường 1')          : ('Phường Cầu Kiệu',     'exact'),
    ('quận phú nhuận', 'Phường 2')          : ('Phường Cầu Kiệu',     'exact'),
    ('quận phú nhuận', 'Phường 7')          : ('Phường Cầu Kiệu',     'exact'),
    ('quận phú nhuận', 'Phường 01')         : ('Phường Cầu Kiệu',     'exact'),
    ('quận phú nhuận', 'Phường 02')         : ('Phường Cầu Kiệu',     'exact'),
    ('quận phú nhuận', 'Phường 07')         : ('Phường Cầu Kiệu',     'exact'),
    ('quận phú nhuận', 'Phường 15')         : ('Phường Cầu Kiệu',     'partial'),
    # Rule 55: P8,10,11,13 → Phú Nhuận
    ('quận phú nhuận', 'Phường 8')          : ('Phường Phú Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 10')         : ('Phường Phú Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 11')         : ('Phường Phú Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 13')         : ('Phường Phú Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 08')         : ('Phường Phú Nhuận',    'exact'),
    ('quận phú nhuận', 'Phường 12')         : ('Phường Phú Nhuận',    'exact'),  # gần khu Phú Nhuận

    # ── QUẬN TÂN BÌNH ─────────────────────────────────────────────────────
    # Rule 56: P1,2,3 → Tân Sơn Hòa
    ('quận tân bình', 'Phường 1')           : ('Phường Tân Sơn Hòa',  'exact'),
    ('quận tân bình', 'Phường 2')           : ('Phường Tân Sơn Hòa',  'exact'),
    ('quận tân bình', 'Phường 3')           : ('Phường Tân Sơn Hòa',  'exact'),
    ('quận tân bình', 'Phường 01')          : ('Phường Tân Sơn Hòa',  'exact'),
    ('quận tân bình', 'Phường 02')          : ('Phường Tân Sơn Hòa',  'exact'),
    ('quận tân bình', 'Phường 03')          : ('Phường Tân Sơn Hòa',  'exact'),
    # Rule 57: P4,5,7 → Tân Sơn Nhất
    ('quận tân bình', 'Phường 4')           : ('Phường Tân Sơn Nhất', 'exact'),
    ('quận tân bình', 'Phường 5')           : ('Phường Tân Sơn Nhất', 'exact'),
    ('quận tân bình', 'Phường 7')           : ('Phường Tân Sơn Nhất', 'exact'),
    ('quận tân bình', 'Phường 04')          : ('Phường Tân Sơn Nhất', 'exact'),
    ('quận tân bình', 'Phường 05')          : ('Phường Tân Sơn Nhất', 'exact'),
    ('quận tân bình', 'Phường 07')          : ('Phường Tân Sơn Nhất', 'exact'),
    # Rule 58: P6,8,9 → Tân Hòa
    ('quận tân bình', 'Phường 6')           : ('Phường Tân Hòa',      'exact'),
    ('quận tân bình', 'Phường 8')           : ('Phường Tân Hòa',      'exact'),
    ('quận tân bình', 'Phường 9')           : ('Phường Tân Hòa',      'exact'),
    ('quận tân bình', 'Phường 06')          : ('Phường Tân Hòa',      'exact'),
    ('quận tân bình', 'Phường 08')          : ('Phường Tân Hòa',      'exact'),
    ('quận tân bình', 'Phường 09')          : ('Phường Tân Hòa',      'exact'),
    # Rule 59: P10,11,12 → Bảy Hiền
    ('quận tân bình', 'Phường 10')          : ('Phường Bảy Hiền',     'exact'),
    ('quận tân bình', 'Phường 11')          : ('Phường Bảy Hiền',     'exact'),
    ('quận tân bình', 'Phường 12')          : ('Phường Bảy Hiền',     'exact'),
    # Rule 60: P13,14 → Tân Bình; P15 một phần → Tân Bình
    ('quận tân bình', 'Phường 13')          : ('Phường Tân Bình',     'exact'),
    ('quận tân bình', 'Phường 14')          : ('Phường Tân Bình',     'exact'),
    ('quận tân bình', 'Phường 15')          : ('Phường Tân Bình',     'partial'),

    # ── QUẬN TÂN PHÚ ──────────────────────────────────────────────────────
    # Rule 62+63: Sơn Kỳ → phần còn lại vào Tân Sơn Nhì (majority)
    ('quận tân phú', 'Phường Sơn Kỳ')       : ('Phường Tân Sơn Nhì',  'partial'),
    # Rule 63+64: Tân Quý → phần còn lại vào Phú Thọ Hòa
    ('quận tân phú', 'Phường Tân Quý')      : ('Phường Phú Thọ Hòa',  'partial'),
    # Rule 65: Phú Trung, Hòa Thạnh → Tân Phú
    ('quận tân phú', 'Phường Phú Trung')    : ('Phường Tân Phú',      'exact'),
    ('quận tân phú', 'Phường Hòa Thạnh')    : ('Phường Tân Phú',      'exact'),
    ('quận tân phú', 'Phường Tân Thới Hòa') : ('Phường Tân Phú',      'partial'),
    # Rule 66: Hiệp Tân → Phú Thạnh
    ('quận tân phú', 'Phường Hiệp Tân')     : ('Phường Phú Thạnh',    'exact'),

    # ── QUẬN THỦ ĐỨC ──────────────────────────────────────────────────────
    # Rule 67: Linh Đông → Hiệp Bình (một phần) + Thủ Đức (phần còn lại)
    ('quận thủ đức', 'Phường Linh Đông')    : ('Phường Thủ Đức',      'partial'),
    # Rule 68: Trường Thọ → Thủ Đức (toàn bộ); Linh Tây → Linh Xuân (phần còn lại)
    ('quận thủ đức', 'Phường Trường Thọ')   : ('Phường Thủ Đức',      'exact'),
    ('quận thủ đức', 'Phường Linh Tây')     : ('Phường Linh Xuân',    'partial'),

    # ── THÀNH PHỐ THỦ ĐỨC ────────────────────────────────────────────────
    # Rule 67: Hiệp Bình Chánh, Hiệp Bình Phước → Hiệp Bình
    ('thành phố thủ đức', 'Phường Hiệp Bình Chánh') : ('Phường Hiệp Bình',      'exact'),
    ('thành phố thủ đức', 'Phường Hiệp Bình Phước') : ('Phường Hiệp Bình',      'exact'),
    # Rule 68: Bình Thọ, Linh Chiểu, Trường Thọ → Thủ Đức
    ('thành phố thủ đức', 'Phường Bình Thọ')        : ('Phường Thủ Đức',        'exact'),
    ('thành phố thủ đức', 'Phường Linh Chiểu')      : ('Phường Thủ Đức',        'exact'),
    ('thành phố thủ đức', 'Phường Trường Thọ')      : ('Phường Thủ Đức',        'exact'),
    # Rule 69: Bình Chiểu → Tam Bình
    ('thành phố thủ đức', 'Phường Bình Chiểu')      : ('Phường Tam Bình',       'exact'),
    # Rule 70: Linh Trung → Linh Xuân; Linh Tây phần còn lại → Linh Xuân
    ('thành phố thủ đức', 'Phường Linh Trung')      : ('Phường Linh Xuân',      'exact'),
    # Rule 71: Tân Phú TP Thủ Đức, Hiệp Phú, Tăng Nhơn Phú A/B → Tăng Nhơn Phú
    ('thành phố thủ đức', 'Phường Tân Phú')         : ('Phường Tăng Nhơn Phú', 'exact'),
    ('thành phố thủ đức', 'Phường Hiệp Phú')        : ('Phường Tăng Nhơn Phú', 'exact'),
    ('thành phố thủ đức', 'Phường Tăng Nhơn Phú A') : ('Phường Tăng Nhơn Phú', 'exact'),
    ('thành phố thủ đức', 'Phường Tăng Nhơn Phú B') : ('Phường Tăng Nhơn Phú', 'exact'),
    # Rule 72: Long Thạnh Mỹ → Long Bình (phần còn lại sau Tăng Nhơn Phú)
    ('thành phố thủ đức', 'Phường Long Thạnh Mỹ')  : ('Phường Long Bình',      'partial'),
    # Rule 73: Trường Thạnh → Long Phước
    ('thành phố thủ đức', 'Phường Trường Thạnh')   : ('Phường Long Phước',     'exact'),
    # Rule 74: Phú Hữu → Long Trường
    ('thành phố thủ đức', 'Phường Phú Hữu')        : ('Phường Long Trường',    'exact'),
    # Rule 75: Thạnh Mỹ Lợi → Cát Lái
    ('thành phố thủ đức', 'Phường Thạnh Mỹ Lợi')  : ('Phường Cát Lái',        'exact'),
    # Rule 76: Bình Trưng Đông, Bình Trưng Tây → Bình Trưng; An Phú một phần → Bình Trưng
    ('thành phố thủ đức', 'Phường Bình Trưng Đông') : ('Phường Bình Trưng',    'exact'),
    ('thành phố thủ đức', 'Phường Bình Trưng Tây')  : ('Phường Bình Trưng',    'exact'),
    ('thành phố thủ đức', 'Phường An Phú')          : ('Phường Bình Trưng',    'partial'),
    # Rule 77: Phước Bình, Phước Long A, Phước Long B → Phước Long
    ('thành phố thủ đức', 'Phường Phước Bình')      : ('Phường Phước Long',    'exact'),
    ('thành phố thủ đức', 'Phường Phước Long A')    : ('Phường Phước Long',    'exact'),
    ('thành phố thủ đức', 'Phường Phước Long B')    : ('Phường Phước Long',    'exact'),
    # Rule 78: Thảo Điền, An Khánh, Thủ Thiêm, An Lợi Đông → An Khánh
    ('thành phố thủ đức', 'Phường Thảo Điền')      : ('Phường An Khánh',       'exact'),
    ('thành phố thủ đức', 'Phường An Khánh')        : ('Phường An Khánh',       'exact'),
    ('thành phố thủ đức', 'Phường Thủ Thiêm')       : ('Phường An Khánh',       'exact'),
    ('thành phố thủ đức', 'Phường An Lợi Đông')     : ('Phường An Khánh',       'exact'),
    ('thành phố thủ đức', 'Phường Bình Khánh')      : ('Phường An Khánh',       'exact'),

    # ── QUẬN BÌNH TÂN ─────────────────────────────────────────────────────
    # Lỗi khoảng trắng thừa trong parse (Phường  An Lạc → Phường An Lạc)
    ('quận bình tân', 'Phường  An Lạc')     : ('Phường An Lạc',       'exact'),
    # Rule 37: Bình Trị Đông B, An Lạc A → An Lạc (OVERRIDE legacy sai: B→Bình Trị Đông)
    ('quận bình tân', 'Phường Bình Trị Đông B') : ('Phường An Lạc',        'exact'),
    ('quận bình tân', 'Phường An Lạc A')        : ('Phường An Lạc',        'exact'),
    # Rule 38: Bình Hưng Hòa B → Bình Tân (OVERRIDE legacy sai: B→Bình Hưng Hòa)
    ('quận bình tân', 'Phường Bình Hưng Hòa B') : ('Phường Bình Tân',      'exact'),
    ('quận bình tân', 'Phường Bình Hưng Hoà B') : ('Phường Bình Tân',      'exact'),
    # Rule 38: Bình Trị Đông A một phần → Bình Tân (OVERRIDE legacy: A→Bình Trị Đông)
    ('quận bình tân', 'Phường Bình Trị Đông A') : ('Phường Bình Tân',      'partial'),
    # Rule 39: Tân Tạo A một phần → Tân Tạo (legacy cũng đúng, nhưng xác nhận rõ)
    ('quận bình tân', 'Phường Tân Tạo A')       : ('Phường Tân Tạo',       'partial'),
    ('quận bình tân', 'Phường Tân Tạo')         : ('Phường Bình Tân',      'partial'),  # phần → Bình Tân (rule 38)
    # Rule 40: Bình Hưng Hòa A → Bình Trị Đông (OVERRIDE legacy sai: A→Bình Hưng Hòa)
    ('quận bình tân', 'Phường Bình Hưng Hòa A') : ('Phường Bình Trị Đông', 'partial'),
    ('quận bình tân', 'Phường Bình Hưng Hoà A') : ('Phường Bình Trị Đông', 'partial'),

    # ── QUẬN 9 (additional ngoài existing mapping) ───────────────────────
    # Rule 71: Hiệp Phú → Tăng Nhơn Phú
    ('quận 9', 'Phường Hiệp Phú')            : ('Phường Tăng Nhơn Phú', 'exact'),
    # Rule 72: Long Thạnh Mỹ → Long Bình
    ('quận 9', 'Phường Long Thạnh Mỹ')       : ('Phường Long Bình',     'partial'),
    # Rule 73: Trường Thạnh → Long Phước
    ('quận 9', 'Phường Trường Thạnh')        : ('Phường Long Phước',    'exact'),
    # Rule 74: Phú Hữu → Long Trường
    ('quận 9', 'Phường Phú Hữu')             : ('Phường Long Trường',   'exact'),
    # Rule 77: Phước Bình, Phước Long A/B → Phước Long
    ('quận 9', 'Phường Phước Bình')          : ('Phường Phước Long',    'exact'),
    ('quận 9', 'Phường Phước Long A')        : ('Phường Phước Long',    'exact'),
    ('quận 9', 'Phường Phước Long B')        : ('Phường Phước Long',    'exact'),
    # Rule 71: Tăng Nhơn Phú A/B → Tăng Nhơn Phú (Quận 9 context)
    ('quận 9', 'Phường Tăng Nhơn Phú A')    : ('Phường Tăng Nhơn Phú', 'exact'),
    ('quận 9', 'Phường Tăng Nhơn Phú B')    : ('Phường Tăng Nhơn Phú', 'exact'),

    # ── HUYỆN BÌNH CHÁNH ──────────────────────────────────────────────────
    # Rule 113: Vĩnh Lộc A → Vĩnh Lộc; Phạm Văn Hai một phần → Vĩnh Lộc
    ('huyện bình chánh', 'Xã Vĩnh Lộc A')    : ('Xã Vĩnh Lộc',       'exact'),
    ('huyện bình chánh', 'Xã Phạm Văn Hai')  : ('Xã Vĩnh Lộc',       'partial'),
    # Rule 114: Vĩnh Lộc B → Tân Vĩnh Lộc (OVERRIDE legacy sai: B→Vĩnh Lộc)
    ('huyện bình chánh', 'Xã Vĩnh Lộc B')    : ('Xã Tân Vĩnh Lộc',   'exact'),
    # Rule 115: Lê Minh Xuân → Bình Lợi
    ('huyện bình chánh', 'Xã Lê Minh Xuân')  : ('Xã Bình Lợi',        'exact'),
    # Rule 116: Thị trấn Tân Túc → Tân Nhựt (override legacy: Tân Túc)
    ('huyện bình chánh', 'Thị trấn Tân Túc') : ('Xã Tân Nhựt',        'exact'),
    # Rule 117: Tân Quý Tây → Bình Chánh
    ('huyện bình chánh', 'Xã Tân Quý Tây')   : ('Xã Bình Chánh',      'exact'),
    # Rule 116+39: Tân Kiên → Tân Nhựt (phần còn lại)
    ('huyện bình chánh', 'Xã Tân Kiên')      : ('Xã Tân Nhựt',        'partial'),
    # Rule 118: Đa Phước, Qui Đức, Hưng Long → Hưng Long
    ('huyện bình chánh', 'Xã Đa Phước')      : ('Xã Hưng Long',       'exact'),
    ('huyện bình chánh', 'Xã Qui Đức')       : ('Xã Hưng Long',       'exact'),
    # Rule 119: Phong Phú → Bình Hưng
    ('huyện bình chánh', 'Xã Phong Phú')     : ('Xã Bình Hưng',       'exact'),
    # Rule 24+117: An Phú Tây → Bình Chánh (context huyện)
    ('huyện bình chánh', 'Xã An Phú Tây')    : ('Xã Bình Chánh',      'partial'),

    # ── HUYỆN CẦN GIỜ ─────────────────────────────────────────────────────
    # Rule 120: Tam Thôn Hiệp → Bình Khánh
    ('huyện cần giờ', 'Xã Tam Thôn Hiệp')   : ('Xã Bình Khánh',     'exact'),
    # Rule 121: Lý Nhơn → An Thới Đông
    ('huyện cần giờ', 'Xã Lý Nhơn')         : ('Xã An Thới Đông',   'exact'),
    # Rule 122: Xã Long Hòa, TT Cần Thạnh → Xã Cần Giờ
    ('huyện cần giờ', 'Xã Long Hòa')        : ('Xã Cần Giờ',        'exact'),
    ('huyện cần giờ', 'Thị trấn Cần Thạnh') : ('Xã Cần Giờ',        'exact'),

    # ── HUYỆN CỦ CHI ─────────────────────────────────────────────────────
    # Rule 123: Tân Phú Trung, Tân Thông Hội, Phước Vĩnh An → Củ Chi (mới)
    # OVERRIDE legacy sai: Tân Phú Trung→Tân An Hội
    ('huyện củ chi', 'Xã Tân Phú Trung')    : ('Xã Củ Chi',          'exact'),
    ('huyện củ chi', 'Xã Tân Thông Hội')    : ('Xã Củ Chi',          'exact'),
    ('huyện củ chi', 'Xã Phước Vĩnh An')    : ('Xã Củ Chi',          'exact'),
    # Rule 124: TT Củ Chi, Phước Hiệp → Tân An Hội
    ('huyện củ chi', 'Thị trấn Củ Chi')     : ('Xã Tân An Hội',      'exact'),
    ('huyện củ chi', 'Xã Phước Hiệp')       : ('Xã Tân An Hội',      'exact'),
    # Rule 125: Trung Lập Thượng, Phước Thạnh → Thái Mỹ
    # OVERRIDE legacy sai: Trung Lập Thượng→An Nhơn Tây
    ('huyện củ chi', 'Xã Trung Lập Thượng') : ('Xã Thái Mỹ',         'exact'),
    ('huyện củ chi', 'Xã Phước Thạnh')      : ('Xã Thái Mỹ',         'exact'),
    # Rule 126: Phú Mỹ Hưng, An Phú → An Nhơn Tây
    ('huyện củ chi', 'Xã Phú Mỹ Hưng')     : ('Xã An Nhơn Tây',     'exact'),
    ('huyện củ chi', 'Xã An Phú')           : ('Xã An Nhơn Tây',     'exact'),
    # Rule 127: Phạm Văn Cội, Trung Lập Hạ → Nhuận Đức
    ('huyện củ chi', 'Xã Phạm Văn Cội')    : ('Xã Nhuận Đức',       'exact'),
    ('huyện củ chi', 'Xã Trung Lập Hạ')    : ('Xã Nhuận Đức',       'exact'),
    # Rule 128: Tân Thạnh Tây, Tân Thạnh Đông → Phú Hòa Đông
    # OVERRIDE legacy sai: Tân Thạnh Tây/Đông → Bình Mỹ
    ('huyện củ chi', 'Xã Tân Thạnh Tây')   : ('Xã Phú Hòa Đông',    'exact'),
    ('huyện củ chi', 'Xã Tân Thạnh Đông')  : ('Xã Phú Hòa Đông',    'exact'),
    # Rule 129: Hòa Phú, Trung An → Bình Mỹ
    # OVERRIDE legacy sai: Hòa Phú/Trung An → Phú Hòa Đông
    ('huyện củ chi', 'Xã Hòa Phú')         : ('Xã Bình Mỹ',         'exact'),
    ('huyện củ chi', 'Xã Trung An')         : ('Xã Bình Mỹ',         'exact'),

    # ── HUYỆN HÓC MÔN ────────────────────────────────────────────────────
    # Rule 130: Thới Tam Thôn, Nhị Bình, Đông Thạnh → Đông Thạnh
    ('huyện hóc môn', 'Xã Thới Tam Thôn')   : ('Xã Đông Thạnh',      'exact'),
    ('huyện hóc môn', 'Xã Nhị Bình')        : ('Xã Đông Thạnh',      'exact'),
    # Rule 131: TT Hóc Môn, Tân Hiệp, Tân Xuân → Hóc Môn
    ('huyện hóc môn', 'Thị trấn Hóc Môn')  : ('Xã Hóc Môn',         'exact'),
    ('huyện hóc môn', 'Thị Trấn Hóc Môn')  : ('Xã Hóc Môn',         'exact'),
    ('huyện hóc môn', 'Xã Tân Hiệp')        : ('Xã Hóc Môn',         'exact'),
    ('huyện hóc môn', 'Xã Tân Xuân')        : ('Xã Hóc Môn',         'exact'),
    # Rule 132: Tân Thới Nhì, Xuân Thới Đông, Xuân Thới Sơn → Xuân Thới Sơn
    ('huyện hóc môn', 'Xã Tân Thới Nhì')    : ('Xã Xuân Thới Sơn',   'exact'),
    ('huyện hóc môn', 'Xã Xuân Thới Đông')  : ('Xã Xuân Thới Sơn',   'exact'),
    # Rule 133: Xuân Thới Thượng, Trung Chánh, Bà Điểm → Bà Điểm
    ('huyện hóc môn', 'Xã Xuân Thới Thượng') : ('Xã Bà Điểm',        'exact'),
    ('huyện hóc môn', 'Xã Trung Chánh')     : ('Xã Bà Điểm',         'exact'),

    # ── HUYỆN NHÀ BÈ ─────────────────────────────────────────────────────
    # Rule 134: TT Nhà Bè, Phú Xuân, Phước Kiển, Phước Lộc → Nhà Bè
    ('huyện nhà bè', 'Thị trấn Nhà Bè')   : ('Xã Nhà Bè',          'exact'),
    ('huyện nhà bè', 'Xã Phú Xuân')        : ('Xã Nhà Bè',          'exact'),
    ('huyện nhà bè', 'Xã Phước Kiển')      : ('Xã Nhà Bè',          'exact'),
    ('huyện nhà bè', 'Xã Phước Lộc')       : ('Xã Nhà Bè',          'exact'),
    # Rule 135: Nhơn Đức, Long Thới, Hiệp Phước → Hiệp Phước
    ('huyện nhà bè', 'Xã Nhơn Đức')        : ('Xã Hiệp Phước',      'exact'),
    ('huyện nhà bè', 'Xã Long Thới')       : ('Xã Hiệp Phước',      'exact'),
}


def normalize_district(district_raw: str) -> str:
    """Lowercase + strip để làm key tra cứu."""
    if not district_raw:
        return ''
    return district_raw.strip().lower()


def lookup(district_raw: str, ward_raw: str):
    """
    Tra bảng MAPPING. Trả về (ward_new, confidence) hoặc None nếu không có rule.
    """
    key = (normalize_district(district_raw), ward_raw.strip() if ward_raw else '')
    return MAPPING.get(key, None)
