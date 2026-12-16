# -*- coding: utf-8 -*-
# Demo xếp thời khóa biểu bằng CSP - Nhóm 7, môn Trí tuệ nhân tạo (IT6094)
# Chạy: python demo.py   (chỉ cần Python 3, CP-SAT cần thêm: pip install ortools)

import engine

CAC_BO = [
    ("vd", "Ví dụ minh họa (6 buổi)"),
    ("bo1", "Bộ 1 - Chuẩn (24 buổi)"),
    ("bo2", "Bộ 2 - Mở rộng (48 buổi)"),
]

THUAT_TOAN = [
    ("thuan", "Backtracking thuần"),
    ("mrvfc", "MRV + Forward Checking"),
    ("minconf", "Min-Conflicts"),
    ("cpsat", "CP-SAT (OR-Tools)"),
]


def in_lich(bo_key, ket_qua):
    ds = engine.CAC_BO[bo_key]
    bang = engine.bang_lich(ds, ket_qua["assignment"])
    for slot in engine.slots_cua(ds):
        entries = bang.get(slot, [])
        if not entries:
            print(f"    {engine.nhan_slot_day_du(slot)}: (trống)")
        for e in entries:
            print(f"    {engine.nhan_slot_day_du(slot)} | {e['phong']} | {e['ma']} - {e['mon']} ({e['gv']})")


def chay_mot(bo_key, tt_key, ten_tt):
    try:
        kq = engine.giai(bo_key, tt_key)
    except Exception as e:
        print(f"  {ten_tt}: lỗi ({e})")
        return None
    if kq.get("vuot_gioi_han"):
        print(f"  {ten_tt}: vượt giới hạn {engine.GIOI_HAN_NUT:,} nút, không tìm được lịch"
              f" ({kq['time'] * 1000:.1f} ms)")
    elif kq["ok"]:
        print(f"  {ten_tt}: xếp thành công, điểm ca sáng S = {kq['diem']}/{kq['tong']},"
              f" {kq['time'] * 1000:.1f} ms, {kq.get('nodes') or 0:,} nút/bước")
    else:
        print(f"  {ten_tt}: chưa xếp được lịch hợp lệ, S = {kq['diem']}/{kq['tong']},"
              f" {kq['time'] * 1000:.1f} ms")
    return kq


def main():
    print("=" * 64)
    print("DEMO XẾP THỜI KHÓA BIỂU BẰNG CSP - NHÓM 7 (IT6094)")
    print("4 thuật toán: Backtracking, MRV + Forward Checking,")
    print("Min-Conflicts, CP-SAT. Ràng buộc cứng C1-C6, điểm mềm S = số buổi ca sáng.")
    print("=" * 64)

    while True:
        print("\nChọn bộ dữ liệu:")
        for i, (_, ten) in enumerate(CAC_BO, 1):
            print(f"  {i}. {ten}")
        print("  0. Thoát")
        try:
            chon = input("Nhập số: ").strip()
        except EOFError:
            print("\nTạm biệt!")
            break
        if chon == "0":
            print("Tạm biệt!")
            break
        if chon not in ("1", "2", "3"):
            print("Nhập lại nhé, chỉ chọn 0-3 thôi.")
            continue
        bo_key, ten_bo = CAC_BO[int(chon) - 1]

        print(f"\n--- {ten_bo} ---")
        ket_qua = {}
        for tt_key, ten_tt in THUAT_TOAN:
            ket_qua[tt_key] = chay_mot(bo_key, tt_key, ten_tt)

        try:
            xem = input("\nXem lưới thời khóa biểu của thuật toán nào?"
                        " (1 Backtracking, 2 MRV+FC, 3 Min-Conflicts, 4 CP-SAT, Enter bỏ qua): ").strip()
        except EOFError:
            print("\nTạm biệt!")
            break
        if xem in ("1", "2", "3", "4"):
            tt_key, ten_tt = THUAT_TOAN[int(xem) - 1]
            kq = ket_qua.get(tt_key)
            if kq and kq.get("assignment"):
                print(f"\nThời khóa biểu theo {ten_tt}:")
                in_lich(bo_key, kq)
                vi_pham = engine.kiem_tra(engine.CAC_BO[bo_key], kq["assignment"])
                if vi_pham:
                    print("  Kiểm tra C1-C6: còn vi phạm", vi_pham)
                else:
                    print("  Kiểm tra C1-C6: đạt, 0 vi phạm.")
            else:
                print(f"  {ten_tt} không có lịch để hiển thị.")


if __name__ == "__main__":
    main()
