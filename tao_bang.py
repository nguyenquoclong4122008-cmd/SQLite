import sqlite3

ket_noi = sqlite3.connect("cuahang.db")
but_ghi = ket_noi.cursor()
# 1. Tạo bảng khách hàng
but_ghi.execute("""
    CREATE TABLE IF NOT EXISTS khach_hang(
        MA_KH TEXT PRIMARY KEY,
        HO_TEN TEXT NOT NULL,
        SDT TEXT NOT NULL
    )
""")
# 2. Tạo bảng sản phẩm
but_ghi.execute("""
    CREATE TABLE IF NOT EXISTS san_pham (
        MA_SP TEXT PRIMARY KEY,
        TEN_SP TEXT NOT NULL,
        GIA_BAN INTEGER NOT NULL
    )
""")
# 3 Tạo bảng hóa đơn
but_ghi.execute("""
    CREATE TABLE IF NOT EXISTS hoa_don (
        MA_HD TEXT PRIMARY KEY,
        MA_KH TEXT NOT NULL,
        MA_SP TEXT NOT NULL,
        SL INTEGER NOT NULL,
        THANH_TIEN INTEGER NOT NULL,
        FOREIGN KEY (MA_KH) REFERENCES khach_hang(MA_KH),
        FOREIGN KEY (MA_SP) REFERENCES san_pham(MA_SP)
    )
""")
ket_noi.commit()
ket_noi.close()