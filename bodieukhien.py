import sqlite3
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "cuahang.db"


def chay_script(ten_file: str, mo_ta: str) -> None:
    duong_dan = BASE_DIR / ten_file
    if not duong_dan.exists():
        print(f"Không tìm thấy file: {duong_dan}")
        return
    if ten_file == "dulieu.py" and not da_co_bang_du_lieu(False):
        return
    if ten_file == "bieudo.py" and not da_co_bang_du_lieu():
        return

    ket_qua = subprocess.run([sys.executable, str(duong_dan)], cwd=BASE_DIR)
    if ket_qua.returncode == 0:
        print(f"Đã thực hiện xong: {mo_ta}.")
    else:
        print(f"Lỗi khi thực hiện '{mo_ta}' (mã thoát: {ket_qua.returncode}).")


def nhap_khong_rong(thong_bao: str) -> str:
    """Yêu cầu người dùng nhập chuỗi không rỗng."""
    while True:
        gia_tri = input(thong_bao).strip()
        if gia_tri:
            return gia_tri
        print("Không được để trống. Vui lòng nhập lại.")


def in_bang(tieu_de: str, cot: list[str], cac_dong: list[list[str]], can_phai: set[int] | None = None) -> None:
    """In dữ liệu dạng bảng. """
    can_phai = can_phai or set()
    do_rong = [
        max([len(cot[i])] + [len(dong[i]) for dong in cac_dong])
        for i in range(len(cot))
    ]

    def dinh_dang_dong(gia_tri: list[str]) -> str:
        o = [
            f"{gia_tri[i]:>{do_rong[i]}}" if i in can_phai else f"{gia_tri[i]:<{do_rong[i]}}"
            for i in range(len(cot))
        ]
        return "  " + " | ".join(o)

    print(f"\n--- {tieu_de} ---")
    print(dinh_dang_dong(cot))
    print("  " + "-+-".join("-" * w for w in do_rong))
    for dong in cac_dong:
        print(dinh_dang_dong(dong))


def da_co_bang_du_lieu(kiem_tra_du_lieu: bool = True) -> bool:
    """Kiểm tra file CSDL, đủ 3 bảng cần thiết và đã có dữ liệu."""
    if not DB_PATH.exists():
        print("Chưa có cơ sở dữ liệu. Vui lòng chọn '1. Tạo bảng' trước.")
        return False

    ket_noi = sqlite3.connect(DB_PATH)
    try:
        but_ghi = ket_noi.cursor()
        but_ghi.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name IN ('khach_hang', 'san_pham', 'hoa_don')
            """
        )
        cac_bang = {dong[0] for dong in but_ghi.fetchall()}
        if cac_bang != {"khach_hang", "san_pham", "hoa_don"}:
            print("Chưa có đủ bảng dữ liệu. Vui lòng chọn '1. Tạo bảng' trước.")
            return False

        if kiem_tra_du_lieu:
            for ten_bang in ("khach_hang", "san_pham", "hoa_don"):
                but_ghi.execute(f"SELECT EXISTS(SELECT 1 FROM {ten_bang})")
                if but_ghi.fetchone()[0] == 0:
                    print("Chưa có dữ liệu. Vui lòng chọn '2. Nhập dữ liệu mẫu' trước.")
                    return False

        return True
    finally:
        ket_noi.close()


def them_hoa_don() -> None:
    """Thêm một hóa đơn mới vào bảng hoa_don trong cuahang.db."""
    if not da_co_bang_du_lieu():
        return

    ket_noi = sqlite3.connect(DB_PATH)
    ket_noi.execute("PRAGMA foreign_keys = ON")
    but_ghi = ket_noi.cursor()

    try:

        but_ghi.execute("SELECT MA_SP, TEN_SP, GIA_BAN FROM san_pham ORDER BY MA_SP")
        ds_san_pham = but_ghi.fetchall()
        if not ds_san_pham:
            print("Chưa có sản phẩm nào. Vui lòng chọn '2. Nhập dữ liệu mẫu' trước.")
            return

        san_pham_map = {
            ma_sp.upper(): (ma_sp, ten_sp, gia_ban)
            for ma_sp, ten_sp, gia_ban in ds_san_pham
        }
        in_bang(
            "Danh sách sản phẩm",
            ["Mã SP", "Tên sản phẩm", "Giá bán"],
            [[ma_sp, ten_sp, f"{gia_ban:,} VNĐ"] for ma_sp, ten_sp, gia_ban in ds_san_pham],
            can_phai={2},
        )

        but_ghi.execute("SELECT MA_KH, HO_TEN, SDT FROM khach_hang ORDER BY MA_KH")
        ds_khach_hang = but_ghi.fetchall()
        khach_hang_map = {dong[0].upper(): dong[0] for dong in ds_khach_hang}
        if ds_khach_hang:
            in_bang(
                "Danh sách khách hàng",
                ["Mã KH", "Họ tên", "SĐT"],
                [[ma_kh, ho_ten, sdt] for ma_kh, ho_ten, sdt in ds_khach_hang],
            )

        print("\n--- Nhập thông tin hóa đơn mới ---")
        while True:
            ma_hd = nhap_khong_rong("Mã hóa đơn (vd: HD7): ")
            but_ghi.execute("SELECT 1 FROM hoa_don WHERE MA_HD = ?", (ma_hd,))
            if but_ghi.fetchone() is None:
                break
            print(f"Mã hóa đơn '{ma_hd}' đã tồn tại. Vui lòng nhập mã khác.")

        ma_kh_nhap = nhap_khong_rong("Mã khách hàng (vd: KH1, hoặc nhập mã mới): ")
        if ma_kh_nhap.upper() in khach_hang_map:
            ma_kh = khach_hang_map[ma_kh_nhap.upper()]
        else:
            ma_kh = ma_kh_nhap
            print(f"Khách hàng '{ma_kh}' chưa có, vui lòng nhập thông tin khách hàng mới:")
            ho_ten = nhap_khong_rong("  Họ tên khách hàng: ")
            sdt = nhap_khong_rong("  Số điện thoại: ")
            but_ghi.execute(
                "INSERT INTO khach_hang (MA_KH, HO_TEN, SDT) VALUES (?, ?, ?)",
                (ma_kh, ho_ten, sdt),
            )

        while True:
            ma_sp_nhap = nhap_khong_rong("Mã sản phẩm: ").upper()
            if ma_sp_nhap in san_pham_map:
                ma_sp, ten_sp, gia_ban = san_pham_map[ma_sp_nhap]
                break
            print("Mã sản phẩm không tồn tại. Vui lòng chọn đúng mã trong danh sách trên.")

        while True:
            sl_str = input("Số lượng: ").strip()
            try:
                so_luong = int(sl_str)
                if so_luong > 0:
                    break
                print("Số lượng phải lớn hơn 0.")
            except ValueError:
                print("Vui lòng nhập một số nguyên hợp lệ.")

        thanh_tien = gia_ban * so_luong
        but_ghi.execute(
            "INSERT INTO hoa_don (MA_HD, MA_KH, MA_SP, SL, THANH_TIEN) VALUES (?, ?, ?, ?, ?)",
            (ma_hd, ma_kh, ma_sp, so_luong, thanh_tien),
        )
        ket_noi.commit()
        print(
            f"Đã thêm hóa đơn {ma_hd}: KH={ma_kh}, SP={ma_sp} ({ten_sp}), "
            f"SL={so_luong}, Thành tiền={thanh_tien:,} VNĐ."
        )
    except sqlite3.Error as loi:
        ket_noi.rollback()
        print(f"Lỗi cơ sở dữ liệu: {loi}")
    finally:
        ket_noi.close()

def hien_thi_menu() -> None:
    """Hiển thị menu điều khiển chính."""
    while True:
        print("\n========== BỘ ĐIỀU KHIỂN CỬA HÀNG ==========")
        print("1. Tạo bảng")
        print("2. Nhập dữ liệu mẫu")
        print("3. Thêm hóa đơn")
        print("4. Tạo biểu đồ doanh thu")
        print("0. Thoát")

        lua_chon = input("Nhập lựa chọn của bạn: ").strip()
        if lua_chon == "1":
            chay_script("tao_bang.py", "Tạo bảng")
        elif lua_chon == "2":
            chay_script("dulieu.py", "Nhập dữ liệu mẫu")
        elif lua_chon == "3":
            them_hoa_don()
        elif lua_chon == "4":
            chay_script("bieudo.py", "Tạo biểu đồ doanh thu")
        elif lua_chon == "0":
            print("Đã thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 0 đến 4.")


if __name__ == "__main__":
    hien_thi_menu()
