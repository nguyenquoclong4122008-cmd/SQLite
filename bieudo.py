import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt

db_path = Path("cuahang.db")
if not db_path.exists():
    print("Chưa có cơ sở dữ liệu để vẽ biểu đồ. Vui lòng chạy tao_bang.py trước.")
    raise SystemExit(1)

ket_noi = sqlite3.connect(db_path)
but_ghi = ket_noi.cursor()

tinh_doanh_thu = """
    SELECT 
        san_pham.TEN_SP,
        SUM(hoa_don.THANH_TIEN) AS DOANH_THU
    FROM hoa_don
    JOIN san_pham ON hoa_don.MA_SP = san_pham.MA_SP
    GROUP BY san_pham.MA_SP, san_pham.TEN_SP
    ORDER BY DOANH_THU DESC
"""

try:
    but_ghi.execute(tinh_doanh_thu)
    ket_qua = but_ghi.fetchall()
except sqlite3.OperationalError:
    print("Chưa có đủ bảng dữ liệu để vẽ biểu đồ. Vui lòng chạy tao_bang.py trước.")
    ket_noi.close()
    raise SystemExit(1)
ket_noi.close()

# Kiểm tra dữ liệu đầu vào
if not ket_qua:
    print("Chưa có dữ liệu doanh thu để vẽ biểu đồ.")
else:
    # 1. Tách dữ liệu thành 2 danh sách cho trục X (tên hàng) và trục Y (tiền)
    ten_san_pham = [dong[0] for dong in ket_qua]
    doanh_thu = [dong[1] for dong in ket_qua]

    # 2. Vẽ biểu đồ tròn bằng Matplotlib
    plt.figure(figsize=(7, 7))
    plt.pie(doanh_thu, labels=ten_san_pham, autopct="%1.1f%%", startangle=90)
    plt.title("TỶ TRỌNG DOANH THU THEO SẢN PHẨM", fontsize=20, fontweight="bold")
    plt.show()