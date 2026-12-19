import random
import time

SLOTS = ["T2S", "T2C", "T3S", "T3C", "T4S", "T4C", "T5S", "T5C", "T6S", "T6C"]
NGAY = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6"]
BUOI = ["Sáng", "Chiều"]


def la_sang(slot):
    return slot.endswith("S") or slot.endswith("-1")


def nhan_slot(slot):
    ngay = NGAY[int(slot[1]) - 2]
    if "-" in slot:
        return ngay, "Ca " + slot.split("-")[1]
    return ngay, "Sáng" if slot[2] == "S" else "Chiều"


def nhan_slot_day_du(slot):
    ngay, buoi = nhan_slot(slot)
    if "-" in slot:
        return f"{ngay} - {buoi} ({'Sáng' if la_sang(slot) else 'Chiều'})"
    return f"{ngay} - {buoi}"


def slots_cua(ds):
    return ds.get("slots", SLOTS)


def suc_chua(ds, phong):
    thong_tin = ds["phong"][phong]
    return thong_tin["suc_chua"] if isinstance(thong_tin, dict) else thong_tin


def loai_phong(ds, phong):
    thong_tin = ds["phong"][phong]
    return thong_tin.get("loai") if isinstance(thong_tin, dict) else None


BO_1 = {
    "ten": "Bộ 1 - Chuẩn (12 lớp, 5 giảng viên, 3 phòng, 24 buổi)",
    "phong": {"P101": 50, "P102": 60, "P201": 35},
    "giang_vien": {
        "GV01": {"ten": "Thầy An", "ban": ["T2C", "T5C"]},
        "GV02": {"ten": "Cô Bình", "ban": ["T4S"]},
        "GV03": {"ten": "Cô Chi", "ban": ["T6S"]},
        "GV04": {"ten": "Thầy Dũng", "ban": ["T6C"]},
        "GV05": {"ten": "Cô Hà", "ban": ["T3C"]},
    },
    "lop": [
        {"ma": "L01", "mon": "Trí tuệ nhân tạo", "sv": 45, "gv": "GV02"},
        {"ma": "L02", "mon": "Trí tuệ nhân tạo", "sv": 38, "gv": "GV05"},
        {"ma": "L03", "mon": "Cấu trúc dữ liệu", "sv": 50, "gv": "GV01"},
        {"ma": "L04", "mon": "Cơ sở dữ liệu", "sv": 30, "gv": "GV03"},
        {"ma": "L05", "mon": "Thiết kế Web", "sv": 42, "gv": "GV03"},
        {"ma": "L06", "mon": "Mạng máy tính", "sv": 35, "gv": "GV04"},
        {"ma": "L07", "mon": "Học máy", "sv": 40, "gv": "GV02"},
        {"ma": "L08", "mon": "Toán rời rạc", "sv": 55, "gv": "GV01"},
        {"ma": "L09", "mon": "Hệ điều hành", "sv": 48, "gv": "GV04"},
        {"ma": "L10", "mon": "An toàn thông tin", "sv": 33, "gv": "GV05"},
        {"ma": "L11", "mon": "Lập trình Python", "sv": 58, "gv": "GV03"},
        {"ma": "L12", "mon": "Toán rời rạc", "sv": 44, "gv": "GV01"},
    ],
    "buoi_moi_lop": 2,
}

BO_2 = {
    "ten": "Bộ 2 - Mở rộng (16 lớp, 8 giảng viên, 5 phòng, 48 buổi)",
    "phong": {"P101": 30, "P102": 40, "P201": 50, "P202": 60, "P301": 45},
    "giang_vien": {
        "GV01": {"ten": "Thầy An", "ban": ["T2C"]},
        "GV02": {"ten": "Cô Bình", "ban": ["T4S"]},
        "GV03": {"ten": "Cô Chi", "ban": ["T6S"]},
        "GV04": {"ten": "Thầy Dũng", "ban": ["T3C"]},
        "GV05": {"ten": "Cô Hà", "ban": ["T5S"]},
        "GV06": {"ten": "Thầy Long", "ban": ["T2S"]},
        "GV07": {"ten": "Cô Mai", "ban": ["T5C"]},
        "GV08": {"ten": "Thầy Nam", "ban": ["T3S"]},
    },
    "lop": [
        {"ma": "L01", "mon": "Trí tuệ nhân tạo", "sv": 26, "gv": "GV01"},
        {"ma": "L02", "mon": "Cấu trúc dữ liệu", "sv": 33, "gv": "GV02"},
        {"ma": "L03", "mon": "Cơ sở dữ liệu", "sv": 40, "gv": "GV03"},
        {"ma": "L04", "mon": "Thiết kế Web", "sv": 47, "gv": "GV04"},
        {"ma": "L05", "mon": "Mạng máy tính", "sv": 54, "gv": "GV05"},
        {"ma": "L06", "mon": "Học máy", "sv": 26, "gv": "GV06"},
        {"ma": "L07", "mon": "Toán rời rạc", "sv": 33, "gv": "GV07"},
        {"ma": "L08", "mon": "Hệ điều hành", "sv": 40, "gv": "GV08"},
        {"ma": "L09", "mon": "An toàn thông tin", "sv": 47, "gv": "GV01"},
        {"ma": "L10", "mon": "Lập trình Python", "sv": 54, "gv": "GV02"},
        {"ma": "L11", "mon": "Kiến trúc máy tính", "sv": 26, "gv": "GV03"},
        {"ma": "L12", "mon": "Xác suất thống kê", "sv": 33, "gv": "GV04"},
        {"ma": "L13", "mon": "Trí tuệ nhân tạo", "sv": 40, "gv": "GV05"},
        {"ma": "L14", "mon": "Cấu trúc dữ liệu", "sv": 47, "gv": "GV06"},
        {"ma": "L15", "mon": "Cơ sở dữ liệu", "sv": 54, "gv": "GV07"},
        {"ma": "L16", "mon": "Thiết kế Web", "sv": 26, "gv": "GV08"},
    ],
    "buoi_moi_lop": 3,
}

BO_VD = {
    "ten": "Ví dụ minh họa - Mục 2.1 (3 lớp, 3 giảng viên, 3 phòng, 6 buổi)",
    "slots": ["T2-1", "T2-2", "T3-1", "T3-2", "T4-1", "T4-2"],
    "phong": {
        "P1": {"suc_chua": 80, "loai": "LT"},
        "P2": {"suc_chua": 50, "loai": "LT"},
        "P3": {"suc_chua": 45, "loai": "TH"},
    },
    "giang_vien": {
        "GV1": {"ten": "GV1", "ban": []},
        "GV2": {"ten": "GV2", "ban": []},
        "GV3": {"ten": "GV3", "ban": []},
    },
    "buoi": [
        {"ma": "B1", "lop": "L1", "mon": "Trí tuệ nhân tạo", "sv": 60, "gv": "GV1", "loai": "LT"},
        {"ma": "B2", "lop": "L1", "mon": "Cơ sở dữ liệu", "sv": 60, "gv": "GV2", "loai": "LT"},
        {"ma": "B3", "lop": "L2", "mon": "Trí tuệ nhân tạo", "sv": 40, "gv": "GV1", "loai": "LT"},
        {"ma": "B4", "lop": "L2", "mon": "Lập trình Python", "sv": 40, "gv": "GV3", "loai": "TH"},
        {"ma": "B5", "lop": "L3", "mon": "Cơ sở dữ liệu", "sv": 45, "gv": "GV2", "loai": "LT"},
        {"ma": "B6", "lop": "L3", "mon": "Lập trình Python", "sv": 45, "gv": "GV3", "loai": "TH"},
    ],
}

CAC_BO = {"vd": BO_VD, "bo1": BO_1, "bo2": BO_2}

THUAT_TOAN = {
    "thuan": "Backtracking thuần",
    "mrvfc": "Backtracking + MRV + Forward Checking",
    "minconf": "Min-Conflicts (tìm kiếm cục bộ)",
    "cpsat": "OR-Tools CP-SAT (tối ưu)",
}


def build_variables(ds):
    variables = []
    info = {}
    if "buoi" in ds:
        for b in ds["buoi"]:
            v = (b["ma"], 0)
            variables.append(v)
            info[v] = {"ma": b["lop"], "mon": b["mon"], "gv": b["gv"], "sv": b["sv"], "loai": b.get("loai")}
        return variables, info
    for lop in ds["lop"]:
        for s in range(ds["buoi_moi_lop"]):
            v = (lop["ma"], s)
            variables.append(v)
            info[v] = {"ma": lop["ma"], "mon": lop["mon"], "gv": lop["gv"], "sv": lop["sv"], "loai": None}
    return variables, info


def build_domains(ds, variables, info):
    domains = {}
    for v in variables:
        lop = info[v]
        ban = set(ds["giang_vien"][lop["gv"]]["ban"])
        vals = []
        for slot in slots_cua(ds):
            if slot in ban:
                continue
            for room in ds["phong"]:
                if suc_chua(ds, room) < lop["sv"]:
                    continue
                if lop.get("loai") and loai_phong(ds, room) and loai_phong(ds, room) != lop["loai"]:
                    continue
                vals.append((slot, room))
        domains[v] = vals
    return domains


def xung_dot(v1, val1, v2, val2, info):
    if val1[0] != val2[0]:
        return False
    return (info[v1]["gv"] == info[v2]["gv"]
            or val1[1] == val2[1]
            or info[v1]["ma"] == info[v2]["ma"])


class VuotGioiHan(Exception):
    pass


class Solver:
    def __init__(self, variables, info, domains, use_mrv=True, use_fc=True, node_limit=None):
        self.variables = variables
        self.info = info
        self.domains = {v: list(d) for v, d in domains.items()}
        self.use_mrv = use_mrv
        self.use_fc = use_fc
        self.node_limit = node_limit
        self.assignment = {}
        self.nodes = 0
        self.backtracks = 0

    def chon_bien(self):
        chua_gan = [v for v in self.variables if v not in self.assignment]
        if self.use_mrv:
            return min(chua_gan, key=lambda v: len(self.domains[v]))
        return chua_gan[0]

    def nhat_quan(self, v, val):
        for u, uval in self.assignment.items():
            if xung_dot(v, val, u, uval, self.info):
                return False
        return True

    def forward_check(self, v, val):
        da_loai = []
        for u in self.variables:
            if u in self.assignment or u == v:
                continue
            giu_lai = []
            for vi_tri, uval in enumerate(self.domains[u]):
                if xung_dot(v, val, u, uval, self.info):
                    da_loai.append((u, vi_tri, uval))
                else:
                    giu_lai.append(uval)
            # Cập nhật cả miền rỗng trước khi hoàn tác để không chèn trùng giá trị.
            self.domains[u] = giu_lai
            if not giu_lai:
                self.khoi_phuc(da_loai)
                return None
        return da_loai

    def khoi_phuc(self, da_loai):
        theo_bien = {}
        for u, vi_tri, uval in da_loai:
            theo_bien.setdefault(u, []).append((vi_tri, uval))
        for u, muc in theo_bien.items():
            for vi_tri, uval in sorted(muc):
                self.domains[u].insert(vi_tri, uval)

    def backtrack(self):
        self.nodes += 1
        if self.node_limit is not None and self.nodes > self.node_limit:
            raise VuotGioiHan()
        if len(self.assignment) == len(self.variables):
            return True
        v = self.chon_bien()
        for val in list(self.domains[v]):
            if not self.nhat_quan(v, val):
                continue
            self.assignment[v] = val
            da_loai = self.forward_check(v, val) if self.use_fc else []
            if da_loai is not None:
                if self.backtrack():
                    return True
                self.khoi_phuc(da_loai)
            del self.assignment[v]
        self.backtracks += 1
        return False

    def giai(self):
        t0 = time.time()
        try:
            ok = self.backtrack()
        except VuotGioiHan:
            return False, time.time() - t0
        return ok, time.time() - t0


def diem_mem(assignment):
    return sum(1 for (slot, _) in assignment.values() if la_sang(slot))


def kiem_tra(ds, assignment):
    variables, info = build_variables(ds)
    domains = build_domains(ds, variables, info)
    loi = []
    if len(assignment) != len(variables):
        loi.append(f"Mới xếp {len(assignment)}/{len(variables)} buổi học")
    for v in variables:
        if v in assignment and assignment[v] not in domains[v]:
            loi.append(f"{v[0]} buổi {v[1] + 1}: giá trị {assignment[v]} ngoài miền (phòng không đủ chỗ hoặc giảng viên bận)")
    vals = [(v, assignment[v]) for v in variables if v in assignment]
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            if xung_dot(vals[i][0], vals[i][1], vals[j][0], vals[j][1], info):
                loi.append(f"Xung đột giữa {vals[i][0][0]} và {vals[j][0][0]} tại {vals[i][1][0]}")
    return loi


def bang_lich(ds, assignment):
    _, info = build_variables(ds)
    lich = {slot: [] for slot in slots_cua(ds)}
    for (ma, s), (slot, room) in assignment.items():
        lop = info[(ma, s)]
        lich[slot].append({
            "phong": room, "ma": ma, "khoa": f"{ma}|{s}", "lop": lop["ma"], "mon": lop["mon"],
            "gv": ds["giang_vien"][lop["gv"]]["ten"], "gv_ma": lop["gv"],
            "sv": lop["sv"], "loai": lop.get("loai"),
        })
    for slot in lich:
        lich[slot].sort(key=lambda e: e["phong"])
    return lich


def chi_tiet_xung_dot(ds, assignment):
    variables, info = build_variables(ds)
    vals = [(v, assignment[v]) for v in variables if v in assignment]
    ket_qua = {}
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            v1, val1 = vals[i]
            v2, val2 = vals[j]
            if not xung_dot(v1, val1, v2, val2, info):
                continue
            ly_do = []
            if info[v1]["gv"] == info[v2]["gv"]:
                ly_do.append(f"Trùng giảng viên {info[v1]['gv']}")
            if val1[1] == val2[1]:
                ly_do.append(f"Trùng phòng {val1[1]}")
            if info[v1]["ma"] == info[v2]["ma"]:
                ly_do.append(f"Trùng lớp {info[v1]['ma']}")
            for v in (v1, v2):
                ket_qua.setdefault(v, [])
                for ld in ly_do:
                    if ld not in ket_qua[v]:
                        ket_qua[v].append(ld)
    return ket_qua


def kiem_tra_chi_tiet(ds, assignment):
    variables, info = build_variables(ds)
    vals = [(v, assignment[v]) for v in variables if v in assignment]
    dem = {"C1": 0, "C2": 0, "C3": 0, "C5": 0, "C6": 0}
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            v1, val1 = vals[i]
            v2, val2 = vals[j]
            if val1[0] != val2[0]:
                continue
            if info[v1]["gv"] == info[v2]["gv"]:
                dem["C1"] += 1
            if val1[1] == val2[1]:
                dem["C2"] += 1
            if info[v1]["ma"] == info[v2]["ma"]:
                dem["C3"] += 1
    for v, (slot, room) in vals:
        lop = info[v]
        if suc_chua(ds, room) < lop["sv"] or (lop.get("loai") and loai_phong(ds, room) and loai_phong(ds, room) != lop["loai"]):
            dem["C5"] += 1
        if slot in ds["giang_vien"][lop["gv"]]["ban"]:
            dem["C6"] += 1
    thieu = len(variables) - len(assignment)
    return [
        {"ma": "C1", "ten": "Không trùng giảng viên", "ok": dem["C1"] == 0,
         "chi_tiet": f"{dem['C1']} cặp buổi trùng giảng viên trong cùng khung giờ"},
        {"ma": "C2", "ten": "Không trùng phòng học", "ok": dem["C2"] == 0,
         "chi_tiet": f"{dem['C2']} cặp buổi trùng phòng trong cùng khung giờ"},
        {"ma": "C3", "ten": "Không trùng lớp học", "ok": dem["C3"] == 0,
         "chi_tiet": f"{dem['C3']} cặp buổi trùng lớp trong cùng khung giờ"},
        {"ma": "C4", "ten": "Xếp đủ số buổi", "ok": thieu == 0,
         "chi_tiet": f"Đã xếp {len(assignment)}/{len(variables)} buổi"},
        {"ma": "C5", "ten": "Phòng phù hợp (sức chứa và loại phòng)", "ok": dem["C5"] == 0,
         "chi_tiet": f"{dem['C5']} buổi xếp vào phòng không đủ chỗ hoặc sai loại phòng"},
        {"ma": "C6", "ten": "Không xếp vào giờ bận của giảng viên", "ok": dem["C6"] == 0,
         "chi_tiet": f"{dem['C6']} buổi rơi vào khung giờ giảng viên đã khai báo bận"},
    ]


GIOI_HAN_NUT = 300000


def giai_backtracking(ds, use_mrv, use_fc, node_limit=GIOI_HAN_NUT):
    variables, info = build_variables(ds)
    domains = build_domains(ds, variables, info)
    solver = Solver(variables, info, domains, use_mrv, use_fc, node_limit=node_limit)
    ok, dt = solver.giai()
    vuot = (not ok) and solver.nodes > (node_limit or 0)
    return {
        "ok": ok,
        "vuot_gioi_han": vuot,
        "assignment": solver.assignment if ok else {},
        "nodes": solver.nodes,
        "backtracks": solver.backtracks,
        "time": dt,
        "diem": diem_mem(solver.assignment) if ok else 0,
        "tong": len(variables),
    }


def giai_cpsat(ds):
    from ortools.sat.python import cp_model
    variables, info = build_variables(ds)
    domains = build_domains(ds, variables, info)
    model = cp_model.CpModel()
    x = {}
    for v in variables:
        for val in domains[v]:
            x[(v, val)] = model.new_bool_var(f"x_{v[0]}_{v[1]}_{val[0]}_{val[1]}")
        model.Add(sum(x[(v, val)] for val in domains[v]) == 1)
    theo_slot = {}
    for v in variables:
        for val in domains[v]:
            theo_slot.setdefault(val[0], []).append((v, val))
    for slot, muc in theo_slot.items():
        gv_vars = {}
        room_vars = {}
        for v, val in muc:
            gv_vars.setdefault(info[v]["gv"], []).append(x[(v, val)])
            room_vars.setdefault(val[1], []).append(x[(v, val)])
        for lst in gv_vars.values():
            model.Add(sum(lst) <= 1)
        for lst in room_vars.values():
            model.Add(sum(lst) <= 1)
    nhom_lop = {}
    for v in variables:
        nhom_lop.setdefault(info[v]["ma"], []).append(v)
    for vs in nhom_lop.values():
        for slot in slots_cua(ds):
            model.AddAtMostOne([x[(v, val)] for v in vs for val in domains[v] if val[0] == slot])
    model.Maximize(sum(x[(v, val)] for v in variables for val in domains[v] if la_sang(val[0])))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 30.0
    solver.parameters.num_search_workers = 8
    t0 = time.time()
    status = solver.Solve(model)
    dt = time.time() - t0
    assignment = {}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        for v in variables:
            for val in domains[v]:
                if solver.Value(x[(v, val)]) == 1:
                    assignment[v] = val
    return {
        "ok": bool(assignment),
        "vuot_gioi_han": False,
        "assignment": assignment,
        "nodes": None,
        "backtracks": None,
        "time": dt,
        "diem": diem_mem(assignment) if assignment else 0,
        "tong": len(variables),
        "trang_thai": "OPTIMAL" if status == cp_model.OPTIMAL else "FEASIBLE",
    }


def so_xung_dot(v, val, assignment, info):
    dem = 0
    for u, uval in assignment.items():
        if u != v and xung_dot(v, val, u, uval, info):
            dem += 1
    return dem


def tong_so_cap_xung_dot(assignment, info):
    vals = list(assignment.items())
    dem = 0
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            if xung_dot(vals[i][0], vals[i][1], vals[j][0], vals[j][1], info):
                dem += 1
    return dem


def giai_min_conflicts(ds, max_steps=10000, so_lan_khoi_dong=20):
    variables, info = build_variables(ds)
    domains = build_domains(ds, variables, info)
    rng = random.Random(42)
    t0 = time.time()
    tong_buoc = 0
    tot_nhat = None
    it_xung_dot_nhat = None
    for lan in range(so_lan_khoi_dong):
        assignment = {v: rng.choice(domains[v]) for v in variables}
        for buoc in range(max_steps):
            bien_xung_dot = [v for v in variables
                             if so_xung_dot(v, assignment[v], assignment, info) > 0]
            if not bien_xung_dot:
                if not kiem_tra(ds, assignment):
                    return {
                        "ok": True,
                        "vuot_gioi_han": False,
                        "assignment": assignment,
                        "nodes": tong_buoc,
                        "backtracks": lan,
                        "time": time.time() - t0,
                        "diem": diem_mem(assignment),
                        "tong": len(variables),
                    }
                break
            v = rng.choice(bien_xung_dot)
            it_nhat = None
            gia_tri_tot = []
            for val in domains[v]:
                dem = so_xung_dot(v, val, assignment, info)
                if it_nhat is None or dem < it_nhat:
                    it_nhat = dem
                    gia_tri_tot = [val]
                elif dem == it_nhat:
                    gia_tri_tot.append(val)
            assignment[v] = rng.choice(gia_tri_tot)
            tong_buoc += 1
        so_cap = tong_so_cap_xung_dot(assignment, info)
        if it_xung_dot_nhat is None or so_cap < it_xung_dot_nhat:
            it_xung_dot_nhat = so_cap
            tot_nhat = dict(assignment)
    return {
        "ok": False,
        "vuot_gioi_han": False,
        "assignment": tot_nhat or {},
        "nodes": tong_buoc,
        "backtracks": so_lan_khoi_dong - 1,
        "time": time.time() - t0,
        "diem": diem_mem(tot_nhat) if tot_nhat else 0,
        "tong": len(variables),
    }


def giai(bo_key, thuat_toan_key):
    ds = CAC_BO[bo_key]
    if thuat_toan_key == "thuan":
        return giai_backtracking(ds, False, False)
    if thuat_toan_key == "mrvfc":
        return giai_backtracking(ds, True, True)
    if thuat_toan_key == "minconf":
        return giai_min_conflicts(ds)
    if thuat_toan_key == "cpsat":
        return giai_cpsat(ds)
    raise ValueError(thuat_toan_key)


def xuat_html(ds, ket_qua, thuat_toan_ten, duong_dan):
    lich = bang_lich(ds, ket_qua["assignment"])
    phong_ds = list(ds["phong"].keys())
    dong = []
    for slot in slots_cua(ds):
        entries = {e["phong"]: e for e in lich.get(slot, [])}
        o_html = []
        for phong in phong_ds:
            e = entries.get(phong)
            if e:
                noi_dung = f'<div class="buoi-hoc"><b>{e["ma"]}</b> · {e["mon"]}<br>{e["gv"]}</div>'
            else:
                noi_dung = '<span class="trong">—</span>'
            o_html.append(f"<td>{noi_dung}</td>")
        dong.append(f'<tr><th class="cot-buoi">{nhan_slot_day_du(slot)}</th>{"".join(o_html)}</tr>')
    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Thời khóa biểu - {ds['ten']}</title>
<style>
body {{ font-family: "Times New Roman", serif; margin: 32px; color: #1a1a2e; }}
h1 {{ font-size: 22px; text-align: center; margin-bottom: 4px; }}
p.thong-tin {{ text-align: center; color: #444; margin-top: 0; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #666; padding: 8px; vertical-align: top; }}
th {{ background: #dbe4f0; }}
.cot-buoi {{ width: 60px; text-align: center; }}
.buoi-hoc {{ background: #eef4fb; border: 1px solid #b9cde8; border-radius: 6px; padding: 5px 7px; margin-bottom: 5px; font-size: 14px; }}
.trong {{ color: #999; }}
</style>
</head>
<body>
<h1>THỜI KHÓA BIỂU</h1>
<p class="thong-tin">{ds['ten']} · Thuật toán: {thuat_toan_ten} · Điểm ràng buộc mềm (buổi sáng): {ket_qua['diem']}/{ket_qua['tong']} · Thời gian giải: {ket_qua['time']:.4f} giây</p>
<table>
<tr><th>Khung giờ</th>{''.join(f'<th>{p} ({suc_chua(ds, p)} chỗ)</th>' for p in phong_ds)}</tr>
{''.join(dong)}
</table>
</body>
</html>"""
    with open(duong_dan, "w", encoding="utf-8") as f:
        f.write(html)
    return duong_dan
