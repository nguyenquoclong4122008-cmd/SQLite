import sqlite3

ket_noi = sqlite3.connect("cuahang.db")
but_ghi = ket_noi.cursor()

du_lieu_san_pham = [
    ("SP1", "Mì tôm", 5000),
    ("SP2", "Kẹo mút", 2000),
    ("SP3", "Bim bim", 10000),
    ("SP4", "Chip Chip", 8000)
]
du_lieu_hoa_don = [
    ("HD1", "KH1", "SP1", 1, 5000),
    ("HD2", "KH2", "SP2", 10, 20000),
    ("HD3", "KH3", "SP3", 2, 20000),
    ("HD4", "KH4", "SP1", 5, 25000),
    ("HD5", "KH5", "SP4", 4, 32000),
    ("HD6", "KH6", "SP2", 1, 2000)
]
du_lieu_khach_hang = [
    ("KH1", "Nguyễn Quốc Long", "0912345678"),
    ("KH2", "Trần Minh Ngọc", "0987654321"),
    ("KH3", "Nguyễn Tuấn Minh", "0904555666"),
    ("KH4", "Tưởng Khải Hoàn", "0933112233"),
    ("KH5", "Trần Sinh Nhật", "0977889900"),
    ("KH6", "Nguyễn Thị Năm Mới", "0966554433")
]
# 1 Thêm dữ liệu sản phẩm
but_ghi.executemany(
    "INSERT OR REPLACE INTO san_pham(MA_SP, TEN_SP, GIA_BAN) VALUES(?,?,?)", 
    du_lieu_san_pham
)
# 2 Thêm dữ liệu khách hàng
but_ghi.executemany(
    "INSERT OR REPLACE INTO khach_hang(MA_KH, HO_TEN, SDT ) VALUES( ?, ?, ?)",
    du_lieu_khach_hang
)
# 3 Thêm dữ liệu hóa đơn
but_ghi.executemany(
    "INSERT OR REPLACE INTO hoa_don( MA_HD, MA_KH, MA_SP, SL, THANH_TIEN ) VALUES( ?, ?, ?, ?, ?)",
    du_lieu_hoa_don
)
ket_noi.commit()
ket_noi.close()