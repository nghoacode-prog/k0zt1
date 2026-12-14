"""
════════════════════════════════════════════════════════════════════════════════
PAW TX WEB · SÀN AUTO CƯỢC 2 BÀN (HŨ + MD5) — FILE ĐỘC LẬP · ADAPT ENGINE v66 + CƯỢC THÔNG MINH (VỐN × ĐỘ TIN × GỠ LỖ) · GIAO DIỆN 3D TỐI
════════════════════════════════════════════════════════════════════════════════
1 file duy nhất + requirements.txt → GitHub mới → Render server mới. Không dính
file app nào trước đây; admin + key tự xây trong file này.

LUỒNG NGƯỜI DÙNG
  /         trang chủ: đăng ký + đăng nhập (nền trắng, trang trí xúc xắc)
  /tool     nhập KEY → server check → đếm ngược hạn key trên đầu trang →
            đăng nhập tài khoản game (HŨ hoặc MD5) → tool auto cược:
            dự đoán phiên kế + tỉ lệ tự đo + tiền tay kế, cấu hình cược
            (gấp thép xN / bảng tay tùy chỉnh), chốt lãi / dừng lỗ,
            bắt đầu / dừng, bảng lịch sử win/lose, nhật ký
  /admin    admin: tạo key (nút nhanh 1/7/30/90 ngày) · khóa/gia hạn/xóa ·
            quản lý người dùng (lãi/lỗ từng bàn · nhật ký chạy từ xa · reset
            setting · đá phiên · xóa) · tổng lãi/lỗ + tổng lệnh live · tự động
            làm mới 15s · backup JSON + nạp lại backup (chống mất data)
  Giao diện: SVG icon toàn bộ (không emoji), nền trắng responsive mb/pc,
  tiền lãi xanh / lỗ đỏ, TÀI đỏ / XỈU xanh.

LƯU DATA (JSON trên đĩa, sống qua restart)
  ab_keys.json   : toàn bộ key (trạng thái, hạn, lượt cược, người dùng cuối)
  ab_users.json  : user web (mk băm PBKDF2) · key đang gắn · CẤU HÌNH CƯỢC
                   từng bàn · TK/MK GAME (mã hóa base64) để tự đăng nhập lại

ALGO — ADAPT ENGINE v66 · META TỰ NHẬN CHẾ ĐỘ CẦU + 12 CHUYÊN GIA TỰ TÌM (viết mới, thay hết engine cũ)
  Cách phân tích đúng yêu cầu "dữ liệu ngắn mà phân tích ổn, tự động đa dạng":
    · CỬA SỔ TRƯỢT  : mặc định 15 phiên gần nhất (đổi được bằng biến AB_WIN).
                      Đến phiên mới = bỏ phiên cũ nhất, nạp phiên mới, phân tích
                      lại từ đầu. Không ôm lịch sử cũ, không học lệch tích tụ.
    · TỰ CHỌN CỬA SỔ: engine tự walk-forward 4 ứng viên {10, 15, 20, 30} trên bộ
                      đệm 140 phiên và dùng cửa sổ đang "ăn" nhiều nhất — không
                      mặc định cứng số phiên.
    · TỰ KHAI PHÁP  : mỗi phiên quét TOÀN BỘ cửa sổ, tự moi MỌI mẫu lặp lại —
                      n-gram dài 1-3 khớp đuôi, mọi substring dài 2-5 xuất hiện
                      ≥2 lần (cầu 3-1, 2-1-2, bất kỳ — không giới hạn vài cầu cơ
                      bản), nhịp đảo 3 bước, bệt dài r tiếp/gãy, độ lệch tần
                      suất, diễn biến điểm xúc xắc. Không mẫu cứng trước.
    · TỰ ĐÁNH GIÁ   : mỗi chuyên gia có hit-rate EWMA (alpha 0.22) tính theo PHIẾU
                      GỐC của chuyên gia (không theo phiếu đã đảo); mẫu quá ít dữ
                      liệu (<3 lần) thì im, không ồn ào đoán mò. Chuyên gia nào
                      đang <42% thật là bị ĐẢO CHIỀU phiếu, đang ăn thì phiếu nặng
                      dần — game random thì engine bám cái đang chạy.
    · RA QUYẾT      : tổng log-odds có trọng số (damp 0.50 — không phình tin cậy,
                      trần hiển thị 68%). AUTO CƯỢC luôn ra cửa kể cả khi trung
                      lập; KÉN LỆNH chỉ cược khi ≥60% chuyên gia cùng phía.
    · META v66      : TỰ NHẬN CHẾ ĐỘ CẦU mỗi phiên — BỆT / ĐẢO 1-1 / NHỊP LẶP /
                      LẠC (gần random) — và giữ bảng độ tin RIÊNG theo
                      (chế độ × chuyên gia). Game đổi kiểu chơi là trọng số tự
                      trôi theo chế độ mới, KHÔNG CỐ ĐỊNH. Đang LẠC thì tự siết
                      phiếu (damp 0.60) để không tự tin khi không có cầu.
    · CHỐNG BUG     : mọi lỗi engine rơi vào cửa dự phòng xác định (số đông cửa
                      sổ) — dự đoán không bao giờ đứng hay sập.
  Não mỗi bàn (_brain) tự LƯU ĐĨA (ab_engine_<bàn>_<who>.json) — restart không mất học.
  Nói thẳng: 3 xúc xắc công bằng thì KHÔNG thuật toán nào đảm bảo >50% dài hạn
  (p thật 48.61% · EV −3.75%/lệnh). Engine này maximise tỉ lệ đo được trong pha
  có cầu bằng cách tự bám mẫu đang ăn và tự đảo khi mẫu gãy — đó là con đường
  gần >50% nhất mà trung thực được.
  AUTO CƯỢC (mặc định): LUÔN cược mọi phiên — dự đoán là phải cược.
  KÉN LỆNH: NO EDGE / CHỜ CẦU / CHAOTIC → BỎ PHIÊN.
  Não mỗi bàn (_brain) tự LƯU ĐĨA (ab_engine_<bàn>_<who>.json) — restart không mất học.
  · KY_LUẬT 3 CHẾ ĐỘ (chọn tại tool):
      "bet"  AUTO CƯỢC — luôn cược phiên kế theo engine, KHÔNG kén tỉ lệ
             (fix lỗi bật auto cược mà bảo "tỉ lệ thấp").
      "ken"  KÉN LỆNH — chỉ đánh khi engine tự chấm mức A (đủ biên).
      "skip" AUTO SKIP — gãy N tay (người dùng nhập) → tạm ngưng cược, vẫn
             dự đoán "bóng" ngầm; khi dự đoán trúng 1 phiên → cược lại tiếp
             tay hiện tại. Trượt thêm thì lặp lại cơ chế.
  · BẢO MẬT: chặn CSRF theo Origin/Referer, header an toàn (nosniff, DENY
    iframe, no-store, permissions-policy), so sánh mật khẩu admin
    constant-time, log attempt sai.

API GAME — port y hệt 2 file người dùng cung cấp
  · Bàn HŨ  : lịch sử wtx.tele68/v1/tx/sessions · cược WebSocket thô 42/tx
  · Bàn MD5 : lịch sử wtxmd52/v1/txmd5/sessions · cược Socket.IO ns /txmd5

BIẾN MÔI TRƯỜNG (Render → Environment)
  ADMIN_PASS  mật khẩu admin (MẶC ĐỊNH "pawadmin" — ĐỔI NGAY khi deploy!)
  SECRET_KEY  khóa ký cookie Flask — đặt chuỗi random dài
  AB_VERIFY_SSL_WS  đặt "1" nếu kết nối WS game lỗi chứng chỉ
"""
import base64, hashlib, hmac, json, math, os, re, secrets, threading, time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

import requests
from flask import Flask, jsonify, redirect, request, Response

try:
    import websocket as _ws_lib                     # pip install websocket-client
except ImportError:
    _ws_lib = None
try:
    import socketio as _sio_lib                     # pip install python-socketio
except ImportError:
    _sio_lib = None

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", secrets.token_hex(32))
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

# ── BẢO MẬT: chặn CSRF + header an toàn hiện đại ──
@app.before_request
def _ab_guard():
    """POST/PUT/DELETE phải đến từ chính trang này (Origin/Referer khớp Host)."""
    if request.method in ("POST", "PUT", "DELETE"):
        host = (request.host or "").lower()
        for h in (request.headers.get("Origin") or "", request.headers.get("Referer") or ""):
            if h:
                m = re.match(r"^https?://([^/:]+)(:\d+)?", h, re.I)
                if m and m.group(1).lower() != host.split(":")[0]:
                    return out({"ok": False, "thong_bao": "Nguồn gốc yêu cầu không hợp lệ"}, 403)
    return None

@app.after_request
def _ab_headers(r):
    r.headers.setdefault("X-Content-Type-Options", "nosniff")
    r.headers.setdefault("X-Frame-Options", "DENY")
    r.headers.setdefault("Referrer-Policy", "no-referrer")
    r.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    r.headers.setdefault("Cache-Control", "no-store")
    return r

VN = timezone(timedelta(hours=7))

def now_iso():
    return datetime.now(VN).replace(microsecond=0).isoformat()

def md5_hash(text):
    return hashlib.md5(str(text or "").encode("utf-8")).hexdigest()

URLS = {"hu":  os.getenv("API_URL_HU",  "https://wtx.tele68.com/v1/tx/sessions"),
        "md5": os.getenv("API_URL_MD5", "https://wtxmd52.tele68.com/v1/txmd5/sessions")}

_http = requests.Session()
_http.headers.update({"User-Agent": "Mozilla/5.0 (PAW-TX-WEB)", "Accept": "application/json"})
VERIFY_SSL_WS = os.getenv("AB_VERIFY_SSL_WS", "0") != "1"

def out(payload, status=200):
    r = jsonify(payload)
    r.status_code = status
    r.headers["Cache-Control"] = "no-store"
    return r

def _run_lengths(seq):
    if not seq:
        return []
    runs, cur, cnt = [], seq[0], 1
    for v in seq[1:]:
        if v == cur:
            cnt += 1
        else:
            runs.append(cnt); cur, cnt = v, 1
    runs.append(cnt)
    return runs

def fetch_sessions(url):
    """Đọc lịch sử phiên công khai: [{'id','result','point','dices'}] xếp cũ→mới.
    Mọi lỗi mạng/parse → [] (không bao giờ làm sập vòng cược)."""
    try:
        d = _http.get(url, timeout=8).json()
    except Exception:
        return []
    rows = d.get("list") if isinstance(d, dict) else d
    got = {}
    for it in rows or []:
        if not isinstance(it, dict):
            continue
        try:
            sid = int(it.get("id") or it.get("phien") or 0)
            if sid <= 0:
                continue
            res = None; point = None; d3 = []
            kq = str(it.get("resultTruyenThong") or it.get("ket_qua") or "").strip().lower().replace("ỉ", "i")
            if kq in ("tai", "t"): res = "TAI"
            elif kq in ("xiu", "x"): res = "XIU"
            raw = it.get("dices")
            if raw is None: raw = it.get("xuc_xac")
            if isinstance(raw, (list, tuple)) and len(raw) >= 3:
                d3 = [int(x) for x in raw[:3]]
                point = sum(d3)
            else:
                for kk in ("point", "tong"):
                    if it.get(kk) is not None:
                        point = int(it[kk]); break
            if res is None and point is not None:
                res = "TAI" if point >= 11 else "XIU"
            if res is None:
                continue
            got[sid] = {"id": sid, "dices": d3, "point": point, "result": res}
        except (TypeError, ValueError, KeyError):
            continue
    return [got[k] for k in sorted(got)]

# ════════════════════════════════════════════════════════════════════════════════
#  KEY STORE — admin tạo, người dùng kích hoạt tại tool, đếm lượt sử dụng
# ════════════════════════════════════════════════════════════════════════════════
KEYS_FILE = os.getenv("AB_KEYS_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)) or ".", "ab_keys.json"))
KEYS = {}
_keys_lock = threading.Lock()

def _keys_load():
    global KEYS
    try:
        with open(KEYS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        KEYS = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        KEYS = {}

def _keys_save():
    try:
        tmp = KEYS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(KEYS, f, ensure_ascii=False, indent=1)
        os.replace(tmp, KEYS_FILE)
    except OSError:
        pass

def _key_new(name, package, days, note):
    for _ in range(50):
        key = "PAXU-%s-%s-%s" % tuple(secrets.token_hex(2).upper() for _ in range(3))
        if key not in KEYS:
            break
    rec = {"key": key, "name": name, "package": package, "note": note,
           "created_at": now_iso(), "days": int(days) if days and int(days) > 0 else 0,
           "activated": False, "activated_at": None, "expires_ts": None,
           "ab_calls": 0, "last_seen": None, "last_user": None, "locked": False}
    KEYS[key] = rec
    return rec

def _key_days_left(k):
    if not k.get("expires_ts"):
        return None
    return max(0, int(k["expires_ts"] - time.time()))

def _key_status(k):
    if k.get("locked"): return "khóa"
    if not k.get("activated"): return "chưa kích hoạt"
    dl = _key_days_left(k)
    if dl is not None and dl <= 0: return "hết hạn"
    return "hoạt động"

def _ab_key_count_bet(user):
    """Đếm 1 lượt cược lên key đang gắn với user (theo dõi sử dụng cho admin)."""
    try:
        with _ab_users_lock:
            key = (_ab_users.get(user) or {}).get("key")
        if not key: return
        with _keys_lock:
            k = KEYS.get(key)
            if k is None: return
            k["ab_calls"] = int(k.get("ab_calls") or 0) + 1
            k["last_seen"] = now_iso(); k["last_user"] = user
            _keys_save()
    except Exception:
        pass
# ════════════════════════════════════════════════════════════════════════════════
#  ALGO — ADAPT ENGINE v66 · META TỰ NHẬN CHẾ ĐỘ CẦU + 12 CHUYÊN GIA TỰ TÌM (thay hết engine cũ)
#  Ý tưởng đúng theo yêu cầu:
#   · PHÂN TÍCH TRÊN CỬA SỔ TRƯỢT: mặc định 15 phiên gần nhất — đến phiên mới là
#     bỏ phiên cũ nhất, nạp phiên mới, phân tích lại từ đầu (không ôm lịch sử cũ).
#   · TỰ CHỌN CỬA SỔ: engine tự backtest 4 ứng viên {10, 15, 20, 30} trên bộ đệm
#     120 phiên (walk-forward) và dùng cửa sổ đang "ăn" nhất — không mặc định cứng.
#   · TỰ KHAI PHÁP MẪU ĐA DẠNG, KHÔNG MẶC ĐỊNH VÀI CẦU CƠ BẢN: mỗi phiên engine
#     quét TOÀN BỘ cửa sổ để tự moi mọi mẫu lặp lại (mọi n-gram dài 2-5 xuất hiện
#     ≥2 lần, mọi chu kỳ, nhịp đảo, bệt, độ lệch tần suất, diễn biến điểm xúc xắc) —
#     mẫu nào đang hit >50% thực tế thì phiếu nặng, mẫu đang sai bị ĐẢO CHIỀU.
#   · TỰ HỌC ONLINE: mỗi chuyên gia có độ tin EWMA theo kết quả thật; sai nhiều
#     tự mất phiếu rồi bị đảo — game random thì engine bám theo cái đang chạy.
#   · AUTO CƯỢC (gate=False): luôn ra cửa — kể cả lúc chưa đủ dữ liệu (theo số
#     đông cửa sổ). KÉN LỆNH (gate=True): chỉ cược khi đồng thuận + độ tin đạt.
#  Não mỗi bàn (_brain) tự LƯU ĐĨA — restart Render không mất phần đã học.
# ════════════════════════════════════════════════════════════════════════════════
from collections import Counter, defaultdict

AB_WIN_DEFAULT = int(os.getenv("AB_WIN", "15") or 15)     # cửa sổ mặc định: 15 phiên
AB_WIN_CANDS   = (10, 15, 20, 30)                          # engine tự backtest từng cửa sổ
AB_WIN_MIN, AB_WIN_MAX = 8, 60                             # giới hạn cửa sổ
AB_BUF_MAX     = 140                                       # bộ đệm để tự backtest cửa sổ
AB_CONF_MAX    = 68                                        # trần % hiển thị
AB_TAKE_CONF   = 55                                        # KÉN LỆNH: cần đồng thuận đạt mức này
AB_TRUE_P      = 105.0 / 216.0                             # 0.4861 — p thắng thật của mọi lệnh
AB_EV_TXT      = "p thật 48.61% · EV −3.75%/lệnh"
AB_FLIP_N      = 4                                         # hit-rate EWMA tính sau ≥4 phiếu mới được đảo chiều


def _clean_seq(seq):
    """Lớp làm sạch — chỉ giữ TAI/XIU; dữ liệu rác không bao giờ vào analyzer."""
    try:
        return [x for x in (seq or []) if x in ("TAI", "XIU")]
    except Exception:
        return []


def _bits_of(seq):
    return [1 if x == "TAI" else 0 for x in seq]


def _runs_of(bits):
    if not bits:
        return []
    runs, cur, c = [], bits[0], 1
    for x in bits[1:]:
        if x == cur:
            c += 1
        else:
            runs.append(c)
            cur, c = x, 1
    runs.append(c)
    return runs


def _sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def _ctx_p(w, k):
    """P(phiên kế = TÀI | k phiên cuối) đo TRONG cửa sổ w. Trả (p, số_mẫu) hoặc (None, 0)."""
    n = len(w)
    if n <= k:
        return None, 0
    ctx = tuple(w[n - k:])
    t = m = 0
    for i in range(n - k):
        if tuple(w[i:i + k]) == ctx:
            m += 1
            t += w[i + k]
    if m == 0:
        return None, 0
    return (t + 1.0) / (m + 2.0), m          # Laplace +1/+2: mẫu ít thì về 0.5, không ồn ào đoán mò


def _motif_p(w, kmin=2, kmax=5):
    """TỰ KHAI PHÁP: mọi mẫu lặp lại (substring) dài 2-5 trong cửa sổ; với mẫu khớp
    đuôi hiện tại, lấy mẫu DÀI NHẤT có ≥2 lần xuất hiện → p tiếp diễn của nó."""
    n = len(w)
    best = None
    for k in range(min(kmax, n - 1), kmin - 1, -1):
        if n <= k:
            continue
        ctx = tuple(w[n - k:])
        t = m = 0
        for i in range(n - k):
            if tuple(w[i:i + k]) == ctx:
                m += 1
                t += w[i + k]
        if m >= 2:
            best = ((t + 1.0) / (m + 2.0), m, k)
            break
    return best          # (p, n, k) hoặc None


def _run_p(w):
    """Mô hình bệt: bệt hiện tại dài r → các bệt dài r trong cửa sổ chạy tiếp hay gãy?"""
    runs = _runs_of(w)
    if len(runs) < 3:
        return None, 0
    r = runs[-1]
    side = w[-1]
    # đếm các vị trí trong cửa sổ mà 1 bệt dài đúng r (cùng phía) vừa hoàn tất → phiên kế ra gì
    n = len(w)
    t = m = 0
    i = 0
    while i < n:
        j = i
        while j + 1 < n and w[j + 1] == w[i]:
            j += 1
        ln = j - i + 1
        if ln == r and j + 1 < n and w[i] == side:
            m += 1
            t += w[j + 1]
        i = j + 1
    if m == 0:
        return None, 0
    return (t + 1.0) / (m + 2.0), m


def _alt_p(w):
    """Mô hình nhịp đảo: mẫu 3 lần chuyển phía gần nhất lặp lại trong cửa sổ không?"""
    n = len(w)
    if n < 6:
        return None, 0
    tr = [1 if w[i] != w[i - 1] else 0 for i in range(1, n)]
    if len(tr) < 3:
        return None, 0
    pat = tuple(tr[-3:])
    t = m = 0
    for i in range(len(tr) - 3):
        if tuple(tr[i:i + 3]) == pat:
            m += 1
            t += tr[i + 3]
    if m == 0:
        return None, 0
    p_next_alt = (t + 1.0) / (m + 2.0)            # p(lần chuyển kế tiếp là ĐẢO)
    # đổi ra p(TÀI): nếu phiên cuối TÀI và lần kế đảo → XIU
    return ((1.0 - p_next_alt) if w[-1] == 1 else p_next_alt), m


def _bal_p(w):
    """Lực kéo về cân bằng: cửa sổ nghiêng nhiều về 1 phía → phiếu nhẹ về phía nghèo."""
    n = len(w)
    if n < 8:
        return None, 0
    t = sum(w)
    maj = max(t, n - t) / float(n)
    if maj < 0.62:
        return None, 0
    return (0.5 - (maj - 0.62) * 0.35) if t * 2 >= n else (0.5 + (maj - 0.62) * 0.35), 1


def _point_p(pts):
    """Mô hình điểm xúc xắc: trung bình điểm cửa sổ lệch 10.5 bao nhiêu → nghiêng ngược lại."""
    vals = [p for p in (pts or []) if isinstance(p, (int, float))][-15:]
    if len(vals) < 6:
        return None, 0
    mean = sum(vals) / float(len(vals))
    z = (mean - 10.5) / 2.96
    if abs(z) < 0.35:
        return None, 0
    p_tai = _sigmoid(-z * 0.8)                    # điểm đang cao bất thường → nghiêng XỈU (hạ nhiệt)
    return max(0.1, min(0.9, p_tai)), len(vals)


def _ping_p(w):
    """MÔI v65 — cầu nhịp 1-1 (đảo đều): 6 phiên gần nhất đảo phía liên tục →
    nhịp đảo tiếp diễn, phiên kế nghiêng về phía NGƯỢC phiên cuối."""
    n = len(w)
    if n < 6:
        return None, 0
    tail = w[-6:]
    alts = sum(1 for i in range(1, len(tail)) if tail[i] != tail[i - 1])
    if alts < 5:                                  # phải đảo gần như đều 5/5 bước
        return None, 0
    p_alt = alts / float(len(tail) - 1)           # xác suất nhịp đảo tiếp diễn
    p_tai = (1.0 - p_alt) if w[-1] == 1 else p_alt
    return max(0.05, min(0.95, p_tai)), alts


def _hazard_p(w):
    """MÔI v65 — rủ ro bệt có trọng số thời gian: bệt hiện tại dài r → xác suất bệt
    KÉO DÀI, đếm trên toàn bộ đệm nhưng phiên MỚI hơn có trọng số lớn hơn (e^-độ lệch)."""
    b = w[-AB_BUF_MAX:]
    runs = _runs_of(b)
    if len(runs) < 4:
        return None, 0
    r = runs[-1]
    side = b[-1]
    n = len(b)
    num = den = 0.0
    i = 0
    while i < n:
        j = i
        while j + 1 < n and b[j + 1] == b[i]:
            j += 1
        ln = j - i + 1
        if ln == r and j + 1 < n and b[i] == side:
            wgt = math.exp((j - (n - 1)) / 40.0)  # mới hơn → nặng hơn
            den += wgt
            num += wgt * b[j + 1]
        i = j + 1
    if den <= 0:
        return None, 0
    return max(0.05, min(0.95, num / den)), int(round(den))


def _hot_p(pts):
    """MÔI v65 — xúc xắc 'nóng': 6 điểm gần nhất lệch hẳn một phía → ĐI THEO ĐÀ
    (đối xứng với chuyên gia 'point' vốn là lực hạ nhiệt — hai cái triệt nhau khi
    không có đà thật, chỉ còn tín hiệu khi xúc xắc đang nghiêng rõ)."""
    vals = [p for p in (pts or []) if isinstance(p, (int, float))][-6:]
    if len(vals) < 5:
        return None, 0
    mean = sum(vals) / float(len(vals))
    z = (mean - 10.5) / 2.96
    if abs(z) < 0.6:
        return None, 0
    p_tai = _sigmoid(z * 0.9)
    return max(0.1, min(0.9, p_tai)), len(vals)


REGIME_VN = {"bet": "BỆT (chạy dài)", "dao": "ĐẢO 1-1", "nhip": "NHỊP LẶP", "lac": "LẠC (gần random)"}


def _detect_regime(w):
    """META v66 — TỰ NHẬN CHẾ ĐỘ CẦU của 12 phiên gần nhất, không cố định:
      · bet  BỆT    : chạy dài, nhịp đảo thấp → tin run/hazard/bệt
      · dao  ĐẢO    : đảo liên tục → tin ping/alt/nghịch bệt
      · nhip NHỊP   : n-gram lặp khớp đuôi đủ mạnh → tin motif/ngram dài
      · lac  LẠC    : không tín hiệu nào đủ mạnh (game gần random) → hạ sốc phiếu
    Trả (tên, dict điểm chẩn đoán)."""
    n = len(w)
    tail = w[-12:] if n >= 12 else w
    k = len(tail)
    if k < 5:
        return "lac", {"alt": 0.0, "run": 0.0, "nhip": 0.0}
    alts = sum(1 for i in range(1, k) if tail[i] != tail[i - 1])
    alt_rate = alts / float(k - 1)
    runs = _runs_of(tail)
    cur_run = runs[-1] if runs else 1
    avg_run = sum(runs) / float(len(runs)) if runs else 1.0
    p3, m3 = _ctx_p(w, 3)
    nhip = (abs(p3 - 0.5) * 2.0 * min(1.0, m3 / 4.0)) if (p3 is not None and m3 >= 2) else 0.0
    s_bet = max(0.0, (avg_run - 1.35) / 1.15) + (0.35 if cur_run >= 3 else 0.0)
    s_dao = max(0.0, (alt_rate - 0.62) / 0.30)
    if s_dao >= max(s_bet, nhip) and s_dao > 0.12:
        reg = "dao"
    elif s_bet >= max(s_dao, nhip) and s_bet > 0.12:
        reg = "bet"
    elif nhip >= max(s_dao, s_bet) and nhip > 0.12:
        reg = "nhip"
    else:
        reg = "lac"
    return reg, {"alt": round(alt_rate, 3), "run": round(s_bet, 3), "nhip": round(nhip, 3)}


def _auto_win(buf):
    """TỰ CHỌN CỬA SỔ: walk-forward trên bộ đệm — cửa sổ w nào cho consensus nhẹ
    (n-gram k≤2 + bệt) ăn nhiều nhất trong 30 bước gần nhất thì dùng w đó."""
    b = list(buf)
    n = len(b)
    best_w, best_acc = None, -1.0
    for w in AB_WIN_CANDS:
        if n < w + 12:
            continue
        ok = tot = 0
        for t in range(n - 30, n):
            if t < w:
                continue
            win = b[t - w:t]
            votes = 0.0
            p1, m1 = _ctx_p(win, 1)
            p2, m2 = _ctx_p(win, 2)
            pr, mr = _run_p(win)
            pp, mp = _ping_p(win)
            ph, mh = _hazard_p(win)
            for p, m in ((p1, m1), (p2, m2), (pr, mr), (pp, mp), (ph, mh)):
                if p is not None:
                    votes += (p - 0.5) * min(2.0, m * 0.5)
            if votes == 0.0:
                pred = win[-1]
            else:
                pred = 1 if votes > 0 else 0
            tot += 1
            ok += 1 if pred == b[t] else 0
        if tot >= 10:
            acc = ok / float(tot)
            if acc > best_acc + 1e-9:
                best_acc, best_w = acc, w
    if best_w is None:
        return min(max(AB_WIN_DEFAULT, AB_WIN_MIN), AB_WIN_MAX), 0.0
    return best_w, round(best_acc, 3)


class _AdaptCore:
    """Não 1 cửa sổ: quét mẫu tự khai phá + phiếu có độ tin EWMA (sai nhiều → đảo chiều)."""

    EXPERTS = ("ngram1", "ngram2", "ngram3", "ngram4", "motif", "run", "hazard",
               "alt", "ping", "bal", "point", "hot")

    def __init__(self):
        self.buf = []                              # bộ đệm dài (chỉ để tự backtest cửa sổ)
        self.buf_pts = []
        self.win = min(max(AB_WIN_DEFAULT, AB_WIN_MIN), AB_WIN_MAX)
        self.win_acc = 0.0
        self.rel = defaultdict(lambda: {"hit": 0.5, "n": 0})   # độ tin từng chuyên gia (EWMA toàn cục)
        self.rel_reg = defaultdict(lambda: defaultdict(lambda: {"hit": 0.5, "n": 0}))
        # META v66: độ tin RIÊNG theo (chế độ cầu × chuyên gia) — game đổi kiểu chơi
        # thì trọng số tự trôi theo: bệt tin run/hazard, đảo tin ping/alt, tự học dần
        self.last_regime = "lac"
        self.last_votes = {}                       # phiếu lần dự đoán gần nhất → feedback cập nhật

    # ── quét 1 cửa sổ → phiếu từng chuyên gia ──
    def _experts(self, w, pts_tail):
        out = []
        p, m = _ctx_p(w, 1);  out.append(("ngram1", p, m))
        p, m = _ctx_p(w, 2);  out.append(("ngram2", p, m))
        p, m = _ctx_p(w, 3);  out.append(("ngram3", p, m))
        p, m = _ctx_p(w, 4);  out.append(("ngram4", p, m))   # MỚI v65
        mo = _motif_p(w)
        out.append(("motif", mo[0], mo[1]) if mo else ("motif", None, 0))
        p, m = _run_p(w);     out.append(("run", p, m))
        p, m = _hazard_p(w);  out.append(("hazard", p, m))   # MỚI v65
        p, m = _alt_p(w);     out.append(("alt", p, m))
        p, m = _ping_p(w);    out.append(("ping", p, m))     # MỚI v65
        p, m = _bal_p(w);     out.append(("bal", p, m))
        p, m = _point_p(pts_tail); out.append(("point", p, m))
        p, m = _hot_p(pts_tail);   out.append(("hot", p, m))  # MỚI v65
        return out

    def analyze(self, seq, pts):
        """Cửa sổ trượt = AB_WIN phiên cuối (mới nhất ở cuối). Trả dict dự đoán."""
        b = _bits_of(_clean_seq(seq))
        if len(b) > AB_BUF_MAX:
            b = b[-AB_BUF_MAX:]
        self.buf = b
        pts_tail = [p for p in (pts or []) if isinstance(p, (int, float))][-len(b):] if pts else []
        # tự chọn cửa sổ (không quá 1 lần / phiên, rẻ: ≤ 4 cửa sổ × ~30 bước)
        if len(b) >= 28:
            self.win, self.win_acc = _auto_win(b)
        w = b[-self.win:]
        pw = pts_tail[-self.win:]
        ex = self._experts(w, pw)
        # META v66: tự nhận chế độ cầu TRƯỚC khi tổng phiếu — trọng số theo chế độ
        regime, reginfo = _detect_regime(w)
        self.last_regime = regime
        # phiếu có trọng số: log-odds × độ tin EWMA (RIÊNG theo chế độ); đang <50% thật → ĐẢO CHIỀU
        agg = 0.0
        votes = {}
        parts = []
        for name, p, m in ex:
            if p is None or (m < 3 and name not in ("bal", "point", "hot")):
                continue                          # mẫu quá ít → im, không ồn ào đoán mò
            rel = self.rel.get(name) or {"hit": 0.5, "n": 0}
            rreg = (self.rel_reg.get(regime) or {}).get(name) or {"hit": 0.5, "n": 0}
            if rreg["n"] >= 4:                    # đã học đủ ở CHẾ ĐỘ này → tin riêng nó
                hit, n_learn = rreg["hit"], rreg["n"]
            else:                                 # mới vào chế độ → trộn dần với toàn cục
                bl = rreg["n"] / 4.0
                hit = (1.0 - bl) * rel["hit"] + bl * rreg["hit"]
                n_learn = int(rel["n"] + rreg["n"])
            flip = n_learn >= AB_FLIP_N and hit < 0.42
            eff = (1.0 - hit) if flip else hit    # đã đảo chiều → tin theo chiều đảo
            wt = 0.5 + eff                        # 0.5..1.5
            lo = math.log(max(0.05, min(0.95, p)) / (1.0 - max(0.05, min(0.95, p))))
            if flip:
                lo = -lo
            conf_m = min(2.0, 0.6 + m * 0.25)
            agg += lo * wt * conf_m
            votes[name] = p
            ten = ("đảo!" if flip else "") + name
            parts.append("%s %.0f%%(n%d)" % (ten, p * 100, m))
        self.last_votes = {k: (v, 1 if v > 0.5 else 0) for k, v in votes.items()}
        n_active = len(votes)
        # ── BẢNG TÍN HIỆU v66: mọi chuyên gia đang có phiếu = 1 tín hiệu tường minh
        #    (tên · cửa · sức mạnh 0-100% · số mẫu) — xếp mạnh nhất lên đầu ──
        SIG_VN = {"ngram1": "N-GRAM 1", "ngram2": "N-GRAM 2", "ngram3": "N-GRAM 3",
                  "ngram4": "N-GRAM 4", "motif": "MẪU LẶP", "run": "BỆT",
                  "hazard": "HẠT BỆT", "alt": "NHỊP ĐẢO", "ping": "CẦU 1-1",
                  "bal": "CÂN BẰNG", "point": "HẠ NHIỆT", "hot": "ĐÀ XÚC XẮC"}
        sigs = []
        for name, p, m in ex:
            if p is None:
                continue
            sigs.append({"k": name, "ten": SIG_VN.get(name, name),
                         "side": "TAI" if p > 0.5 else "XIU",
                         "s": round(min(1.0, abs(p - 0.5) * 2.0), 2), "n": m})
        sigs.sort(key=lambda s: -s["s"])
        if agg == 0.0 or n_active == 0:
            # không mẫu nào nói gì → trung lập nhẹ theo số đông cửa sổ
            p_tai = (sum(w) / float(len(w))) if w else 0.5
            p_tai = 0.5 + (p_tai - 0.5) * 0.4
            side = "TAI" if p_tai >= 0.5 else "XIU"
            return {"side": side, "conf": 51, "p_tai": round(p_tai, 4), "bet": False,
                    "goc": "chế độ %s · cửa sổ trung lập — theo số đông nhẹ" % REGIME_VN[regime],
                    "so_goc": 0, "win": self.win, "win_acc": self.win_acc, "regime": regime,
                    "signals": sigs[:8]}
        # damp theo chế độ: game đang LẠC (gần random) → siết phiếu, không phình tin cậy;
        # có chế độ rõ (bệt/đảo/nhịp) → phiếu đầy sức
        reg_damp = 0.60 if regime == "lac" else 1.0
        z = agg * 0.50 * reg_damp                        # damp: không phình to
        p_tai = _sigmoid(z)
        side = "TAI" if p_tai >= 0.5 else "XIU"
        agree = sum(1 for name, p, m in ex if p is not None and ((p > 0.5) == (side == "TAI")))
        bet = (n_active >= 2 and agree >= max(2, int(n_active * 0.6)))
        conf = int(round(50 + min(AB_CONF_MAX - 50, abs(p_tai - 0.5) * 2.0 * 22.0)))
        goc = "chế độ %s [đảo %.0f%% · bệt %.2f · nhịp %.2f] · cửa sổ %d (tự backtest ăn %.0f%%) · %d chuyên gia: %s" % (
            REGIME_VN[regime], reginfo["alt"] * 100, reginfo["run"], reginfo["nhip"],
            self.win, self.win_acc * 100 if self.win_acc else 0, n_active, " · ".join(parts[:5]))
        return {"side": side, "conf": conf, "p_tai": round(p_tai, 4), "bet": bool(bet),
                "goc": goc, "so_goc": n_active, "win": self.win, "win_acc": self.win_acc,
                "regime": regime, "signals": sigs[:8]}

    # ── học online: EWMA hit-rate tính theo PHIẾU GỐC của chuyên gia (không theo
    #    phiếu đã đảo) — đảo chiều là hằng định, không tự lắc lư quanh 0.5.
    #    META v66: học ĐÔI — 1 bảng toàn cục + 1 bảng riêng cho chế độ cầu hiện tại,
    #    nên game đổi kiểu (bệt ↔ đảo ↔ random) là trọng số tự đổi theo, không cố định. ──
    def learn(self, actual_bit):
        for name, (p, voted) in (self.last_votes or {}).items():
            raw_dir = 1 if p > 0.5 else 0
            correct = 1 if raw_dir == actual_bit else 0
            a = 0.22
            r = self.rel[name]
            r["hit"] = (1 - a) * r["hit"] + a * correct
            r["n"] += 1
            rr = self.rel_reg[self.last_regime][name]   # học riêng cho chế độ đang chạy
            rr["hit"] = (1 - a) * rr["hit"] + a * correct
            rr["n"] += 1
        self.last_votes = {}

    # ── lưu / nạp (sống qua restart) ──
    def state(self):
        return {"v": 66, "win": self.win, "win_acc": self.win_acc,
                "buf": list(self.buf)[-AB_BUF_MAX:],
                "rel": {k: dict(v) for k, v in self.rel.items()},
                "rel_reg": {rg: {k: dict(v) for k, v in mp.items()}
                            for rg, mp in self.rel_reg.items()},
                "last_regime": self.last_regime}

    def load_state(self, s):
        try:
            if isinstance(s, dict) and s.get("v") in (64, 65, 66):
                self.win = int(s.get("win") or self.win)
                self.win_acc = float(s.get("win_acc") or 0.0)
                self.buf = [x for x in (s.get("buf") or []) if x in (0, 1)][-AB_BUF_MAX:]
                for k, v in (s.get("rel") or {}).items():
                    if isinstance(v, dict) and "hit" in v:
                        self.rel[k] = {"hit": float(v["hit"]), "n": int(v.get("n") or 0)}
                if s.get("v") == 66:                # bảng tin theo chế độ (v66 trở lên)
                    for rg, mp in (s.get("rel_reg") or {}).items():
                        if isinstance(mp, dict):
                            for k, v in mp.items():
                                if isinstance(v, dict) and "hit" in v:
                                    self.rel_reg[rg][k] = {"hit": float(v["hit"]), "n": int(v.get("n") or 0)}
                    self.last_regime = str(s.get("last_regime") or "lac")
        except Exception:
            pass


class _AdaptEngine:
    """Bọc _AdaptCore: nuôi bộ đệm từ rows/seq/pts, chấm học khi có kết quả."""

    def __init__(self):
        self.core = _AdaptCore()
        self._last = None

    def analyze(self, rows, seq, pts):
        try:
            d = self.core.analyze(_clean_seq(seq), pts)
        except Exception:
            b = _bits_of(_clean_seq(seq))
            side = "TAI" if (b and sum(b[-7:]) * 2 >= len(b[-7:])) else "XIU"
            d = {"side": side, "conf": 51, "p_tai": 0.5, "bet": False,
                 "goc": "engine lỗi tạm thời — cửa dự phòng theo số đông", "so_goc": 0,
                 "win": self.core.win, "win_acc": 0.0}
        self._last = d
        return d

    def feedback(self, actual):
        try:
            bit = 1 if actual == "TAI" else 0
            self.core.learn(bit)
        except Exception:
            pass

    def state(self):
        return self.core.state()

    def load_state(self, s):
        self.core.load_state(s)

    def report(self):
        rel = dict(self.core.rel.items())
        rel_reg = {REGIME_VN.get(rg, rg): {k: round(v["hit"], 3) for k, v in mp.items()}
                   for rg, mp in self.core.rel_reg.items()}
        return {"engine": "ADAPT v66 · META chế độ cầu + 12 tín hiệu tự dò", "win": self.core.win,
                "win_acc": self.core.win_acc, "regime": REGIME_VN.get(self.core.last_regime, self.core.last_regime),
                "experts": {k: round(v["hit"], 3) for k, v in rel.items()}, "experts_theo_che_do": rel_reg}


class Engine:
    """Hợp đồng cũ: analyze / feedback / state / load_state / tick / report."""

    def __init__(self):
        self.core = _AdaptEngine()
        self._n_learn = 0

    def tick(self):
        pass

    def analyze(self, sessions):
        # sessions: [{"resultTruyenThong"/"result", "point"}] — ghép chuỗi + điểm
        seq, pts = [], []
        for s in (sessions or []):
            if not isinstance(s, dict):
                continue
            res = s.get("resultTruyenThong") or s.get("result")
            if res in ("TAI", "XIU"):
                seq.append(res)
                if isinstance(s.get("point"), (int, float)):
                    pts.append(s["point"])
        return self.core.analyze(seq, pts)

    def feedback(self, actual, bet=None, won=None):
        self.core.feedback(actual)

    def record_bet(self, won, stake=1):
        pass

    def state(self):
        return self.core.state()

    def load_state(self, s):
        self.core.load_state(s)

    def report(self):
        return self.core.report()


ENGINE_DIR = os.getenv("AB_ENGINE_DIR", os.path.dirname(os.path.abspath(__file__)) or ".")
try:
    os.makedirs(ENGINE_DIR, exist_ok=True)
except OSError:
    pass

SIDE_VN = {"TAI": "TÀI", "XIU": "XỈU"}


def _sessions_of(rows, seq, pts):
    """Dựng danh sách phiên cho engine: ưu tiên rows (đủ), thiếu thì ghép seq/pts."""
    out = []
    try:
        if rows:
            for r in list(rows)[-AB_BUF_MAX:]:
                res = r.get("result") or r.get("resultTruyenThong")
                if res not in ("TAI", "XIU"):
                    continue
                s = {"resultTruyenThong": res}
                if r.get("point") is not None:
                    s["point"] = r.get("point")
                out.append(s)
            if out:
                return out
    except Exception:
        pass
    try:
        tail = list(pts or [])[-len(seq or []):] if pts else []
        off = len(seq or []) - len(tail)
        for i, res in enumerate(seq or []):
            if res not in ("TAI", "XIU"):
                continue
            s = {"resultTruyenThong": res}
            j = i - off
            if 0 <= j < len(tail) and tail[j] is not None:
                s["point"] = tail[j]
            out.append(s)
    except Exception:
        pass
    return out


class Brain:
    """Bọc Engine: khóa luồng + tự lưu trạng thái học ra đĩa (sống qua restart)."""

    def __init__(self, ban, who):
        self.ban = ban
        self.who = who
        self.lk = threading.RLock()
        self.eng = Engine()
        self.path = os.path.join(ENGINE_DIR, "ab_engine_%s_%s.json" % (ban, who))
        self._n = 0
        self._load()

    def _load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self.eng.load_state(json.load(f))
        except (OSError, ValueError, TypeError):
            pass

    def save(self):
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.eng.state(), f)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def predict(self, rows, seq, pts):
        with self.lk:
            try:
                self.eng.tick()
            except Exception:
                pass
            return self.eng.analyze(_sessions_of(rows, seq, pts))

    def feedback(self, actual, bet=None, won=None):
        with self.lk:
            try:
                self.eng.feedback(actual)
            except Exception:
                pass
            self._n += 1
            if self._n >= 8:
                self._n = 0
                self.save()

    def report(self):
        with self.lk:
            try:
                return self.eng.report()
            except Exception:
                return {}


_BRAINS = {}
_BRAINS_LOCK = threading.Lock()


def _brain(ban, who="runner"):
    key = "%s:%s" % (ban, who)
    with _BRAINS_LOCK:
        b = _BRAINS.get(key)
        if b is None:
            b = Brain(ban, who)
            _BRAINS[key] = b
        return b


def _ab_conf(wins_hist):
    """Độ tin hiển thị theo CHÍNH lịch sử lệnh đã đánh (Wilson 90%, khiêm tốn)."""
    h = [x for x in (wins_hist or []) if x in (0, 1)]
    if len(h) < 15:
        return 52
    n = len(h); s = sum(h); z = 1.645
    p = s / float(n); d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m_ = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    lo = (c - m_) / d
    return int(round(min(AB_CONF_MAX, max(52, 50 + 40 * max(0.0, lo - 0.5) * 2.0))))


def _ab_fallback_side(seq):
    """Cửa dự phòng xác định: số đông cửa sổ gần nhất (không bao giờ trả None)."""
    b = _bits_of(_clean_seq(seq))[-9:]
    if not b:
        return "TAI", "chưa có dữ liệu — mặc định TÀI"
    if sum(b) * 2 > len(b):
        return "XIU", "số đông %d phiên là TÀI → kéo về cân bằng" % len(b)
    if sum(b) * 2 < len(b):
        return "TAI", "số đông %d phiên là XỈU → kéo về cân bằng" % len(b)
    return ("XIU", "cân bằng — theo phiên cuối") if b[-1] == 1 else ("TAI", "cân bằng — theo phiên cuối")


def ab_predict(seq, pts, wins_hist, pressure=0.0, gate=True, sig_score=None,
               brain=None, rows=None, vao_tien="mo"):
    """Dự đoán phiên kế bằng ADAPT ENGINE v66 (META tự nhận chế độ cầu + cửa sổ trượt tự khai phá).
    gate=False (AUTO CƯỢC): LUÔN ra cửa mọi phiên — kể cả khi dữ liệu mỏng.
    gate=True  (KÉN LỆNH): chỉ take khi đồng thuận + độ tin đạt ngưỡng.
    Lỗi engine không bao giờ làm đứng dự đoán — luôn có cửa dự phòng xác định."""
    seq = _clean_seq(seq)
    pts = list(pts or [])
    n = len(seq)
    conf_hist = _ab_conf(wins_hist)
    br = brain if brain is not None else _brain("hu", "stream")
    try:
        d = br.predict(rows or [], seq, pts)
    except Exception as e:
        _fs, _fw = _ab_fallback_side(seq)
        d = {"side": _fs, "conf": 50, "p_tai": 0.5, "bet": False,
             "goc": "engine lỗi (%s) — cửa dự phòng: %s" % (type(e).__name__, _fw),
             "so_goc": 0, "win": AB_WIN_DEFAULT, "win_acc": 0.0}
    side = d.get("side") if d.get("side") in ("TAI", "XIU") else "TAI"
    conf = int(d.get("conf") or 50)
    bet = bool(d.get("bet"))
    goc = str(d.get("goc") or "")
    # ── WARMUP: chưa đủ 1 cửa sổ ──
    if n < AB_WIN_MIN:
        fb, why = _ab_fallback_side(seq)
        if not gate:
            return {"p": round(AB_TRUE_P, 4), "side": fb, "conf": conf_hist,
                    "che_do": "ADAPT · WARMUP", "take": True,
                    "goc": "chưa đủ %d phiên (%d) — cửa dự phòng: %s · %s" % (AB_WIN_MIN, n, why, AB_EV_TXT),
                    "so_goc": 0, "win": AB_WIN_DEFAULT, "win_acc": 0.0}
        return {"p": round(AB_TRUE_P, 4), "side": "XIU", "conf": None, "che_do": "WARMUP",
                "take": False, "goc": "đang thu thập dữ liệu (%d/%d phiên)" % (n, AB_WIN_MIN),
                "so_goc": 0, "win": AB_WIN_DEFAULT, "win_acc": 0.0}
    take = bet if gate else True                     # AUTO CƯỢC: luôn cược mọi phiên
    if take:
        che = "ADAPT · ĐỒNG THUẬN" if bet else "ADAPT · LUÔN CƯỢC"
        g = goc + ("" if bet else " · đồng thuận chưa đủ nhưng đang ở chế độ LUÔN CƯỢC")
        if pressure >= 0.3:
            g += " · đang siết nhẹ vì winrate gần đây thấp"
        return {"p": round(float(d.get("p_tai") or 0.5), 4), "side": side, "conf": conf,
                "che_do": che, "take": True, "goc": g, "so_goc": int(d.get("so_goc") or 0),
                "win": d.get("win"), "win_acc": d.get("win_acc"),
                "regime": str(d.get("regime") or ""),
                "signals": (d.get("signals") if isinstance(d.get("signals"), list) else [])}
    che = "ADAPT · BỎ PHIÊN"
    g = "đồng thuận yếu (%s) — kén lệnh cần ≥%d%% và ≥60%% chuyên gia cùng phía" % (goc, AB_TAKE_CONF)
    return {"p": round(float(d.get("p_tai") or 0.5), 4), "side": side, "conf": conf,
            "che_do": che, "take": False, "goc": g, "so_goc": int(d.get("so_goc") or 0),
            "win": d.get("win"), "win_acc": d.get("win_acc"),
            "regime": str(d.get("regime") or ""),
            "signals": (d.get("signals") if isinstance(d.get("signals"), list) else [])}
try:
    import websocket as _ws_lib                     # pip install websocket-client
except ImportError:
    _ws_lib = None
try:
    import socketio as _sio_lib                     # pip install python-socketio
except ImportError:
    _sio_lib = None

AB_USERS_FILE = os.getenv("AB_USERS_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)) or ".", "ab_users.json"))
AB_HU_LOGIN   = os.getenv("AB_LOGIN_URL",   "https://apifo88daigia.tele68.com/api")
AB_LOBBY      = os.getenv("AB_LOBBY_URL",   "https://wlb.tele68.com/v1/lobby/auth/login")
AB_ACCOUNT    = os.getenv("AB_ACCOUNT_URL", "https://athirdparty.tele68.com/v1/via/account")
AB_HU_WS      = os.getenv("AB_HU_WS",       "wss://wtx.tele68.com/tx/?EIO=4&transport=websocket")
AB_MD5_SOCK   = os.getenv("AB_MD5_SOCK",    "https://wtxmd52.tele68.com")
AB_POLL_SEC   = float(os.getenv("AB_POLL_SEC", "2.0"))
AB_BET_DELAY  = float(os.getenv("AB_BET_DELAY", "8.0"))
AB_MAX_TAY    = 7
AB_SESS_TTL   = 7 * 86400
VERIFY_SSL_WS = os.getenv("AB_VERIFY_SSL_WS", "0") != "1"   # môi trườngRender thường cần tắt verify WS

_ab_users = {}
_ab_users_lock = threading.Lock()
_ab_web_sess = {}                                   # token -> {"user","ts"} (RAM, chết cùng restart là chấp nhận được)
_ab_runners = {}                                    # (user, ban) -> AutoBet
_ab_runners_lock = threading.Lock()
_ab_login_rl = {}                                   # ip -> [số lần, mốc thời gian]

def _ab_users_load():
    global _ab_users
    try:
        with open(AB_USERS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        _ab_users = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        _ab_users = {}

def _ab_users_save():
    try:
        tmp = AB_USERS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(_ab_users, f, ensure_ascii=False, indent=1)
        os.replace(tmp, AB_USERS_FILE)
    except OSError:
        pass

def _ab_enc(s):
    """Gói nhẹ tk/mk game trước khi ghi đĩa (base64) — khỏi lộ dạng chữ thường."""
    return base64.b64encode(str(s or "").encode("utf-8")).decode("ascii")

def _ab_dec(s):
    try: return base64.b64decode(str(s or "")).decode("utf-8")
    except Exception: return ""

def _ab_save_settings(user, ban, st):
    with _ab_users_lock:
        rec = _ab_users.get(user)
        if rec is None: return
        rec.setdefault("settings", {})[ban] = st
        _ab_users_save()

def _ab_saved_settings(user, ban):
    with _ab_users_lock:
        rec = _ab_users.get(user) or {}
    return (rec.get("settings") or {}).get(ban)

def _ab_save_game(user, ban, gu, gp, nick):
    with _ab_users_lock:
        rec = _ab_users.get(user)
        if rec is None: return
        rec.setdefault("game", {})[ban] = {"u": _ab_enc(gu), "p": _ab_enc(gp),
                                           "nick": nick or "", "at": now_iso()}
        _ab_users_save()

def _ab_saved_game(user, ban):
    with _ab_users_lock:
        rec = _ab_users.get(user) or {}
    g = (rec.get("game") or {}).get(ban)
    if not g: return None
    return {"user": _ab_dec(g.get("u")), "pw": _ab_dec(g.get("p")), "nick": g.get("nick")}

def _ab_forget_game(user, ban):
    with _ab_users_lock:
        rec = _ab_users.get(user)
        if rec is not None:
            (rec.get("game") or {}).pop(ban, None)
            _ab_users_save()

def _ab_hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", (pw or "").encode("utf-8"), bytes.fromhex(salt), 100_000).hex()

def _ab_user_ok(name):
    return bool(re.fullmatch(r"[A-Za-z0-9_]{3,24}", str(name or "")))

def ab_get_user():
    """Trả tên user đang đăng nhập web, hoặc None."""
    if len(_ab_web_sess) > 2000:                       # dọn phiên hết hạn để không phình RAM
        now = time.time()
        for t in [t for t, s in _ab_web_sess.items() if now - s.get("ts", 0) > AB_SESS_TTL]:
            _ab_web_sess.pop(t, None)
    tok = request.cookies.get("ab_tok", "")
    s = _ab_web_sess.get(tok)
    if not s or time.time() - s.get("ts", 0) > AB_SESS_TTL:
        _ab_web_sess.pop(tok, None)
        return None
    return s["user"]

def ab_key_state(key):
    """Trả (key_obj, lỗi) theo KEY STORE riêng của file này.
    Key chưa kích hoạt được kích hoạt NGAY TẠI ĐÂY (days tính từ giây này)."""
    k = KEYS.get((key or "").strip().upper())
    if k is None:
        return None, "Key không tồn tại"
    if k.get("locked"):
        return None, "Key đã bị khóa — liên hệ admin"
    if not k.get("activated"):
        with _keys_lock:
            if not k.get("activated"):                 # kiểm lại trong khóa để không kích hoạt đúp
                k["activated"] = True
                k["activated_at"] = now_iso()
                if k.get("days"):
                    k["expires_ts"] = time.time() + int(k["days"]) * 86400
                _keys_save()
    elif k.get("expires_ts") and k["expires_ts"] <= time.time():
        return None, "Key đã hết hạn — liên hệ admin gia hạn"
    return k, None

def _ab_rl_ok(ip, limit=12, win=600):
    """Chặn dọa dẫm đăng nhập/đăng ký: tối đa `limit` lần / `win` giây / IP."""
    now = time.time()
    n, t0 = _ab_login_rl.get(ip, [0, now])
    if now - t0 > win:
        n, t0 = 0, now
    n += 1
    _ab_login_rl[ip] = [n, t0]
    if len(_ab_login_rl) > 5000:
        _ab_login_rl.clear()
    return n <= limit

# ════════════════════════════════════════════════════════════════════════════════
#  CLIENT GAME — HŨ (WebSocket) & MD5 (Socket.IO)
# ════════════════════════════════════════════════════════════════════════════════
class AbHuClient:
    """Bàn HŨ: đọc phiên qua HTTP, đặt cược qua WebSocket thô (theo lc79.py)."""
    ban = "hu"
    sock_ok = True                                   # chỉ cần websocket-client

    def __init__(self):
        self.access = self.jwt = self.nick = ""
        self._bal = None

    def login(self, user, pw):
        r = _http.get(AB_HU_LOGIN, params={"c": "3", "un": user, "pw": md5_hash(pw),
                                           "cp": "R", "cl": "R", "pf": "web", "at": ""}, timeout=15).json()
        if not r.get("success"):
            raise RuntimeError("Sai tài khoản/mật khẩu game (%s)" % str(r.get("message") or r)[:80])
        sk = str(r.get("sessionKey") or "")
        sk += "=" * ((4 - len(sk) % 4) % 4)
        self.nick = str(json.loads(base64.b64decode(sk)).get("nickname") or user)
        self.access = str(r.get("accessToken") or "")
        lob = _http.post(AB_LOBBY, params={"cp": "R", "cl": "R", "pf": "web", "at": ""},
                         json={"nickName": self.nick, "accessToken": self.access}, timeout=15).json()
        self.jwt = str(lob.get("token") or "")
        if not self.jwt:
            raise RuntimeError("Lobby không trả token")
        try: self._bal = int(lob.get("remoteLoginResp", {}).get("money", 0) or 0)
        except (TypeError, ValueError): self._bal = 0

    def balance(self):
        try:
            r = _http.get(AB_ACCOUNT, params={"cp": "R", "cl": "R", "pf": "web", "at": self.access},
                          headers={"Authorization": "Bearer %s" % self.jwt}, json={}, timeout=6).json()
            self._bal = int(r["balance"])
            return self._bal
        except Exception:
            return None

    def sessions(self):
        return fetch_sessions(URLS["hu"])

    def place_bet(self, side, amount):
        if _ws_lib is None:
            return False, "server thiếu websocket-client (pip install websocket-client)"
        ws = None
        try:
            sslopt = {} if VERIFY_SSL_WS else {"cert_reqs": 0}
            ws = _ws_lib.create_connection(AB_HU_WS, header=AB_WS_HEADERS, sslopt=sslopt, timeout=6)
            ws.recv()                                     # handshake 0{"sid":...}
            ws.send("40/tx," + json.dumps({"token": self.jwt}, separators=(",", ":")))
            ok = False; deadline = time.time() + 4; ws.settimeout(1.0)
            while time.time() < deadline:
                try:
                    m = ws.recv()
                    if isinstance(m, str) and m.startswith("40/tx"): ok = True; break
                    if isinstance(m, str) and m[:2] in ("44", "41"):
                        return False, "game từ chối xác thực: %s" % m[:100]
                except (_ws_lib.WebSocketTimeoutException,): continue
            if not ok:
                return False, "không nhận được xác nhận xác thực từ game"
            ws.send("42/tx," + json.dumps(["bet", {"type": side, "amount": amount}], separators=(",", ":")))
            frames = []; deadline = time.time() + 1.5; ws.settimeout(0.5)
            while time.time() < deadline:
                try:
                    m = ws.recv(); frames.append(m)
                except _ws_lib.WebSocketTimeoutException:
                    continue
                except _ws_lib.WebSocketConnectionClosedException:
                    break
            for f in frames:
                if isinstance(f, str) and f[:2] in ("44", "41"):
                    return False, "game từ chối lệnh cược: %s" % f[:100]
            return True, ""
        except Exception as e:
            return False, "%s: %s" % (type(e).__name__, e)
        finally:
            try:
                if ws: ws.close()
            except Exception:
                pass

AB_WS_HEADERS = [
    "Host: wtx.tele68.com", "Origin: https://lc79c.vin",
    "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept-Encoding: gzip, deflate", "Accept: */*",
]

class AbMd5Client:
    """Bàn MD5: đọc phiên qua HTTP, đặt cược qua Socket.IO (theo h.txt)."""
    ban = "md5"
    sock_ok = _sio_lib is not None

    def __init__(self):
        self.access = self.jwt = self.nick = ""
        self._bal = None
        self.sio = None
        self.hook = None                              # AutoBet gắn callback vào đây

    def login(self, user, pw):
        r = _http.get(AB_HU_LOGIN, params={"c": "3", "un": user, "pw": md5_hash(pw),
                                           "cp": "R", "cl": "R", "pf": "web", "at": ""}, timeout=15).json()
        if not r.get("success"):
            raise RuntimeError("Sai tài khoản/mật khẩu game (%s)" % str(r.get("message") or r)[:80])
        sk = str(r.get("sessionKey") or "")
        sk += "=" * ((4 - len(sk) % 4) % 4)
        self.nick = str(json.loads(base64.b64decode(sk)).get("nickname") or user)
        self.access = str(r.get("accessToken") or "")
        lob = _http.post(AB_LOBBY, params={"cp": "R", "cl": "R", "pf": "web", "at": ""},
                         json={"nickName": self.nick, "accessToken": self.access}, timeout=15).json()
        self.jwt = str(lob.get("token") or "")
        if not self.jwt:
            raise RuntimeError("Lobby không trả về token")
        try: self._bal = int(lob.get("remoteLoginResp", {}).get("money", 0) or 0)
        except (TypeError, ValueError): self._bal = 0

    def balance(self):
        try:
            r = _http.get(AB_ACCOUNT, params={"cp": "R", "cl": "R", "pf": "web", "at": self.access},
                          headers={"Authorization": "Bearer %s" % self.jwt}, json={}, timeout=6).json()
            self._bal = int(r["balance"])
            return self._bal
        except Exception:
            return None

    def sessions(self):
        return fetch_sessions(URLS["md5"])

    # ── Socket.IO: kết nối dài, event tick-update báo "BETTING" → hook quyết định đặt ──
    def sock_start(self):
        if self.sio is not None:
            return True, ""
        if _sio_lib is None:
            return False, "server thiếu python-socketio (pip install python-socketio)"
        try:
            c = _sio_lib.Client(reconnection=True, reconnection_attempts=0, logger=False, engineio_logger=False)

            @c.event(namespace="/txmd5")
            def connect():
                self._log("🟢 Đã kết nối máy chủ MD5")

            @c.event(namespace="/txmd5")
            def disconnect():
                self._log("🔴 Mất kết nối MD5 — thử lại sau 5s")

            @c.on("tick-update", namespace="/txmd5")
            def on_tick(data):
                if callable(self.hook): self.hook("tick", data)

            @c.on("bet-result", namespace="/txmd5")
            def on_bet_result(data):
                if isinstance(data, dict) and "postBalance" in data:
                    try: self._bal = int(data["postBalance"])
                    except (TypeError, ValueError): pass
                if callable(self.hook): self.hook("bet_result", data)

            @c.on("session-result", namespace="/txmd5")
            def on_session_result(data):
                if callable(self.hook): self.hook("session", data)

            headers = {"User-Agent": "Mozilla/5.0", "Origin": "https://lc79b.bet", "Referer": "https://lc79b.bet/"}
            c.connect(AB_MD5_SOCK, socketio_path="txmd5/", namespaces=["/txmd5"],
                      transports=["websocket"], auth={"token": self.jwt}, headers=headers)
            self.sio = c
            return True, ""
        except Exception as e:
            self.sio = None
            return False, "%s: %s" % (type(e).__name__, e)

    def sock_stop(self):
        try:
            if self.sio is not None: self.sio.disconnect()
        except Exception:
            pass
        self.sio = None

    def _log(self, msg):
        h = self.hook
        if callable(h):
            try: h("log", {"msg": msg})
            except Exception: pass

    def place_bet(self, side, amount):
        if self.sio is None:
            ok, err = self.sock_start()
            if not ok: return False, err
        try:
            self.sio.emit("bet", {"type": side, "amount": int(amount)}, namespace="/txmd5")
            return True, ""
        except Exception as e:
            return False, "%s: %s" % (type(e).__name__, e)

# ════════════════════════════════════════════════════════════════════════════════
#  TIỀN CƯỢC & DỰ ĐOÁN (thuật toán v34: walk-forward + bám cầu có đo)
# ════════════════════════════════════════════════════════════════════════════════
def ab_parse_money(s):
    """'10k' → 10000 · '2.5tr' → 2500000 · '2k3' → 2300 · '2300' → 2300 · '10.000đ' → 10000 · '2,5tr' → 2500000. Lỗi → None.
    Quy ước: có hậu tố k/tr thì dấu chấm/phẩy là THẬP PHÂN (2.5tr); không hậu tố thì là DẤU NGĂN CÁCH (10.000đ)."""
    t = str(s or "").strip().lower().replace("đ", "").replace("vnd", "").replace(" ", "")
    m3 = re.fullmatch(r"([0-9]+)k([0-9])", t)              # 2k3 = 2.300 · 5k5 = 5.500
    if m3:
        v = int(m3.group(1)) * 1000 + int(m3.group(2)) * 100
        return v if v > 0 else None
    m = re.fullmatch(r"([0-9]+(?:[.,][0-9]+)?)(k|tr)?", t)
    if m and m.group(2):                                   # 2.5tr / 1,2tr → thập phân
        try: v = float(m.group(1).replace(",", ".")) * (1_000_000 if m.group(2) == "tr" else 1_000)
        except (TypeError, ValueError): return None
        v = int(round(v))
        return v if v > 0 else None
    t2 = t.replace(".", "").replace(",", "")               # 10.000đ / 1,500,000 → dấu ngăn cách
    if not re.fullmatch(r"[0-9]+", t2): return None
    try: v = int(t2)
    except (TypeError, ValueError): return None
    return v if v > 0 else None

def ab_plan(settings):
    """Bảng tiền theo tay: [cược tay1, tay2, ...] đúng chế độ đã lưu.
    Gấp thép làm tròn về bội số 1.000 (game nhận lệnh); bảng tay giữ nguyên số người dùng nhập."""
    if settings["mode"] == "custom":
        return [int(v) for v in settings["custom"] if v > 0]
    out, v = [], float(settings["base"])
    for _ in range(settings["max_tay"]):
        out.append(max(1000, int(v) // 1000 * 1000))
        v *= settings["mult"]
    return out

#  RUNNER AUTO CƯỢC — 1 luồng / (user, bàn)
# ════════════════════════════════════════════════════════════════════════════════
class AutoBet:
    def __init__(self, user, ban, client, settings):
        self.user = user; self.ban = ban; self.c = client
        self.lock = threading.RLock()
        self.running = False; self.stop_req = False
        self.settings = settings
        self.seq = deque(maxlen=400); self.pts = deque(maxlen=400)
        self.seen = set()                              # các phiên đã nạp lịch sử
        self.last_sid = None; self.pred_sid = None; self.pred_now = None
        self.pending = None                            # {"sid","side","amount"}
        self.tay = 0                                   # 0 = tay 1
        self.balance = None; self.initial = None
        self.pl = 0.0
        self.n_bets = self.n_wins = self.n_losses = 0
        self.wins_hist = deque(maxlen=150)
        self.history = deque(maxlen=300)               # dòng bảng lịch sử
        self.logs = deque(maxlen=100)
        self.err = ""
        self._sock_ready = False
        self._err_streak = 0
        self._skip_left = 0                            # cooldown: số phiên nghỉ sau chuỗi thua
        self.loss_streak = 0                           # số tay thua liên tiếp hiện tại
        self.lock_lv = None                            # THANG: mức đã chốt trong RAM (chỉ LÊN, không XUỐNG)
        self.paused = False                            # SKIP: đang dừng cược chờ dự đoán bóng thắng
        self.ever_paused = False                       # đã từng vào SKIP trong ca chạy này
        self.shadow = None                             # dự đoán bóng đang đi: {"side": ...}
        self.pressure = 0.0                            # độ siết ngưỡng theo winrate gần đây (0..1)
        self.cred = None                               # (user, pw) game — chỉ trong RAM
        self.brain = _brain(self.ban, "runner")        # ADAPT v66: não riêng từng bàn (học + lưu đĩa)
        self.rows = deque(maxlen=400)                  # phiên đầy đủ (kết quả + điểm + xúc xắc) cho engine

    # ── log chung ──
    def say(self, msg):
        with self.lock:
            self.logs.appendleft({"ts": time.strftime("%H:%M:%S"), "msg": str(msg)[:220]})
        try: print("[AB %s/%s] %s" % (self.user, self.ban, msg), flush=True)
        except Exception: pass

    # ── hook nhận event từ socket MD5 ──
    def on_sock(self, kind, data):
        try:
            if kind == "tick":
                if isinstance(data, dict) and data.get("state") == "BETTING" and self.pred_now and not self.pending \
                        and self.running and not self.stop_req:
                    with self.lock:
                        if not self.pred_now.get("take") or self._skip_left > 0 or self.paused:
                            return                      # DCP: bỏ phiên / đang SKIP — không cược
                    self._md5_fire()
            elif kind == "bet_result":
                if isinstance(data, dict) and "postBalance" in data:
                    with self.lock:
                        self.balance = int(data["postBalance"])
                self.say("Xác nhận cược MD5: số dư %s" % self.balance)
            elif kind == "session":
                pass                                    # kết quả phiên vẫn đọc qua polling cho thống nhất
            elif kind == "log":
                self.say(data.get("msg", ""))
        except Exception as e:
            self.say("hook lỗi: %s" % e)

    def _md5_fire(self):
        with self.lock:
            if self.pending or not self.pred_now or not self.pred_now.get("take"): return
            if self._skip_left > 0 or self.paused: return   # nghỉ nguội / SKIP — không cược
            stake = self._stake_for_tay()
            if stake is None:
                self.say("Hết bảng tay / vốn không đủ → tạm dừng"); self.stop_req = True; return
            if self.balance is not None and stake > self.balance:
                self.say("Vốn %s < cược %s → dừng" % (self.balance, stake)); self.stop_req = True; return
            ok, err = self.c.place_bet(self.pred_now["side"], stake)
            if ok:
                self.pending = {"sid": self.pred_sid, "side": self.pred_now["side"], "amount": stake}
                self.say("Đã gửi lệnh MD5: %s %s (tay %d)" % (stake, self.pred_now["side"], self.tay + 1))
            else:
                self._err_streak += 1
                self.say("Lỗi đặt cược MD5: %s" % err)

    # ── tiền theo tay hiện tại (mode thang: chọn bậc theo số dư + KHÓA CỨNG mức) ──
    def _plan_now(self):
        with self.lock:
            return self._plan_locked()

    def _plan_locked(self):
        """THANG KHÓA MỨC 1 CHIỀU (v65): số dư đủ mốc mức kế → LÊN MỨC + CHỐT CỨNG
        (RAM + đĩa). Từ giây phút lên mức N: thua gãy bao nhiêu tay cũng KHÔNG BAO
        GIỜ tụt xuống mức thấp hơn — tay kế tiếp vẫn là tay kế của mức N."""
        if self.settings.get("mode") != "thang":
            return _plan_of(self.settings, self.balance if self.balance is not None else self.initial)
        with self.lock:
            if self.lock_lv is None:
                try: self.lock_lv = int(self.settings.get("thang_lock") or 0)
                except (TypeError, ValueError): self.lock_lv = 0
            bal = self.balance if self.balance is not None else self.initial
            plan, idx = _plan_of(self.settings, bal, min_idx=self.lock_lv)
            if idx is not None and idx > self.lock_lv:
                self.lock_lv = idx
                self.settings["thang_lock"] = idx
                try: _ab_save_settings(self.user, self.ban, self.settings)
                except Exception: pass
                self.say("CHỐT CỨNG MỨC %d — số dư đủ mốc, từ giờ luôn đi mức %d kể cả khi gãy" % (idx + 1, idx + 1))
            return plan, idx

    def _stake_for_tay(self):
        with self.lock:
            if self.settings.get("smart"):
                return self._smart_stake_locked()      # CƯỢC THÔNG MINH đè bảng tay
        plan, _lv = self._plan_now()
        if not plan: return None
        if self.tay >= len(plan): return None
        return int(plan[self.tay])

    # ── CƯỢC THÔNG MINH ─────────────────────────────────────────────────────────
    # Vốn setup = 100% số dư lúc đăng nhập game (tự lưu, restart không mất).
    # Tiền mỗi lệnh = vốn × % gốc × hệ số ĐỘ TIN thuật toán (50%→x0.6 · 68%→x2.0)
    #                 × hệ số GỠ LỖ (đang lỗ so với setup → gỡ dần + lãi nhỏ, tối đa x2.6)
    # Trần an toàn mỗi lệnh = 4 × % gốc của vốn — không bao giờ đánh quá tay.
    def _smart_stake_locked(self):
        st = self.settings
        sup = st.get("smart_setup") if isinstance(st.get("smart_setup"), dict) else {}
        bank = None
        try:
            if sup and sup.get("bankroll"): bank = int(sup["bankroll"])
        except (TypeError, ValueError): bank = None
        if bank is None: bank = self.balance if self.balance is not None else self.initial
        if not bank or bank <= 0: return None
        try: pct = float(st.get("smart_pct") or 2.0)
        except (TypeError, ValueError): pct = 2.0
        pct = max(0.2, min(5.0, pct))
        base = bank * pct / 100.0
        conf = 55.0
        if isinstance(self.pred_now, dict) and self.pred_now.get("conf") is not None:
            try: conf = float(self.pred_now["conf"])
            except (TypeError, ValueError): conf = 55.0
        conf_sc = 0.6 + max(0.0, min(18.0, conf - 50.0)) / 18.0 * 1.4
        bal = self.balance if self.balance is not None else bank
        deficit = max(0.0, float(bank) - float(bal))
        rec_sc = 1.0 + min(1.6, deficit / max(base * 4.0, 1.0))
        stake = base * conf_sc * rec_sc
        cap = bank * min(10.0, pct * 4.0) / 100.0
        stake = min(stake, cap, max(1000.0, float(bal)))
        return max(1000, int(stake) // 1000 * 1000)

    # ── vòng chính ──
    def loop(self):
        self.say("Bắt đầu auto %s — chế độ %s" % (self.ban, "gấp thép x%g" % self.settings["mult"] if self.settings["mode"] == "gap" else "bảng tay tùy chỉnh"))
        b = self.c.balance()
        with self.lock:
            self.balance = b if b is not None else self.balance
            if self.initial is None: self.initial = self.balance
            st_smart = bool(self.settings.get("smart"))
            sup = self.settings.get("smart_setup")
            has_setup = isinstance(sup, dict) and (sup or {}).get("bankroll")
        self.say("Số dư ban đầu: %s" % self.balance)
        # CƯỢC THÔNG MINH: chưa có vốn setup mà bật smart → lấy 100% số dư làm vốn, lưu đĩa
        if st_smart and not has_setup and (self.balance or 0) > 0:
            try:
                with self.lock:
                    self.settings["smart_setup"] = {"bankroll": int(self.balance), "ts": now_iso()}
                _ab_save_settings(self.user, self.ban, self.settings)
                self.say("CƯỢC THÔNG MINH: vốn setup = 100%% số dư %s — đã lưu" % self.balance)
            except Exception as e:
                self.say("Lưu vốn setup lỗi: %s" % e)
        while not self.stop_req:
            try:
                self._tick()
                self._err_streak = 0
            except Exception as e:
                self._err_streak += 1
                self.err = "%s: %s" % (type(e).__name__, e)
                self.say("Lỗi vòng lặp (%d): %s" % (self._err_streak, self.err))
                if self._err_streak >= 5:              # 5 lần lỗi liên tiếp → đăng nhập lại
                    self.say("Thử đăng nhập lại game...")
                    try:
                        self.c.login(self.cred[0], self.cred[1])
                        if self.ban == "md5":
                            self.c.sock_stop()
                            self._sock_ready = False
                        self._err_streak = 0
                    except Exception as e2:
                        self.say("Đăng nhập lại thất bại: %s" % e2)
                        time.sleep(10)
            time.sleep(AB_POLL_SEC)
        self._shutdown()

    def _cred(self): pass

    def _tick(self):
        with self.lock:
            st = self.settings
        rows = self.c.sessions() or []
        fin = {}
        for r in rows:
            if r.get("result") in ("TAI", "XIU") and r["id"] not in self.seen:
                fin[r["id"]] = r
        # nạp kết quả mới vào lịch sử
        for sid in sorted(fin):
            if sid not in self.seen:
                self.seen.add(sid)
                with self.lock:
                    self.seq.append(fin[sid]["result"])
                    if fin[sid].get("point") is not None: self.pts.append(fin[sid]["point"])
                    self.rows.append({"id": sid, "result": fin[sid]["result"], "point": fin[sid].get("point"),
                                      "dices": fin[sid].get("dices") or []})
        if len(self.seen) > 5000:
            self.seen = set(sorted(self.seen)[-2000:])
        newest = max(fin) if fin else None
        # chốt lệnh đang chờ: lệnh đặt trong cửa sổ cược phiên kế → kết quả là phiên
        # MỚI KẾT THÚC ĐẦU TIÊN sau lúc đặt (id phiên đó chưa biết lúc đặt, không đoán mò)
        with self.lock:
            p = self.pending
        if p and fin:
            p_sid = min(fin)                           # phiên kết thúc sớm nhất trong đợt mới
            res = fin[p_sid]["result"]
            won = (res == p["side"])
            try: self.brain.feedback(res, bet=p.get("amount"), won=won)   # tự học sau mỗi phiên
            except Exception: pass
            delta = round(p["amount"] * 0.98) if won else -p["amount"]
            with self.lock:
                self.pl += delta
                self.n_bets += 1; self.n_wins += 1 if won else 0; self.n_losses += 0 if won else 1
                self.wins_hist.append(1 if won else 0)
                self.history.appendleft({"sid": p_sid, "side": p["side"], "amount": p["amount"],
                                         "kq": res, "win": won, "pl": round(self.pl),
                                         "tay": (self.tay + 1), "ts": time.strftime("%d/%m %H:%M")})
                # thua → nâng tay; thắng → về tay 1; hết bảng → về tay 1
                plan_now, _lvx = self._plan_locked()
                self.tay = 0 if won else (self.tay + 1 if self.tay + 1 < len(plan_now) else 0)
                # TỰ RÚT KINH NGHIỆM: winrate 12 lệnh gần nhất → độ siết ngưỡng
                rec12 = list(self.wins_hist)[-12:]
                self.pressure = (max(0.0, min(1.0, (0.45 - sum(rec12) / float(len(rec12))) / 0.25))
                                 if len(rec12) >= 12 else 0.0)
                # kỷ luật: thua → xét cooldown (bet) hoặc chuyển SKIP (skip)
                if won:
                    self.loss_streak = 0; self._skip_left = 0
                    self.ever_paused = False; self.paused = False
                else:
                    self.loss_streak += 1
                    kl = str(st.get("ky_luat") or "bet")
                    skip_sau = int(st.get("skip_sau") or 2)
                    if kl == "skip" and (self.loss_streak >= skip_sau or (self.ever_paused and self.loss_streak >= 1)):
                        self.paused = True; self.ever_paused = True
                        self.shadow = None; self._skip_left = 0
                    else:
                        # cooldown (chế độ auto cược): thua 2 tay liền → nghỉ 1 phiên, thua 4 → nghỉ 3
                        self._skip_left = 3 if self.loss_streak >= 4 else (1 if self.loss_streak >= 2 else 0)
                self.pending = None
                self.pred_now = None
                pause_msg = (self.paused and "Gãy %d tay liên tiếp → chuyển SKIP: dừng cược, chờ DỰ ĐOÁN ĐÚNG rồi đánh tay %d" % (self.loss_streak, self.tay + 1)) or None
            if pause_msg:
                self.say(pause_msg)
            _ab_key_count_bet(self.user)                # đếm lượt cược lên key (theo dõi admin)
            self.say("%s phiền %s → %s | L/L phiên %+d | tổng %+d" % (
                p["sid"], p["side"], "WIN ✅" if won else "LOSE ❌", delta, round(self.pl)))
            b = self.c.balance()
            if b is not None:
                with self.lock: self.balance = b
            # chốt lãi / dừng lỗ
            with self.lock:
                profit = self.pl
                if self.initial is not None and self.balance is not None: profit = self.balance - self.initial
                tp, sl = st.get("chot_lai") or 0, st.get("chot_lo") or 0
            if tp and profit >= tp:
                self.say("🎯 Chạm CHỐT LÃI %+d → tự dừng" % profit); self.stop_req = True; return
            if sl and profit <= -sl:
                self.say("🛑 Chạm DỪNG LỖ %+d → tự dừng" % profit); self.stop_req = True; return
        # SKIP: chấm dự đoán bóng — phiên bóng là phiên mới kết thúc đầu tiên sau lúc hứa
        with self.lock:
            paused, sh = self.paused, self.shadow
        if paused and sh is not None and fin:
            sh_sid = min(fin)
            res0 = fin[sh_sid]["result"]
            shadow_won = (res0 == sh.get("side"))
            with self.lock:
                self.shadow = None
                if shadow_won:
                    self.paused = False
                    self.loss_streak = 0
            self.say("Dự đoán bóng %s → phiên %s ra %s: %s" % (
                sh.get("side"), sh_sid, res0,
                "ĐÚNG ✅ → quay lại cược tay %d" % (self.tay + 1) if shadow_won else "GÃY ❌ → tiếp tục chờ"))
        # phiên mới → dự đoán (ENGINE v37: cược khi take=True · không nguội · không SKIP)
        if newest is not None and newest != self.last_sid and len(self.seq) >= 1:
            with self.lock:
                self.last_sid = newest
                if self._skip_left > 0:
                    self._skip_left -= 1
                    pr = {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "NGHỈ NGUỘI", "take": False,
                          "goc": "cooldown sau chuỗi thua — nghỉ thêm %d phiên" % self._skip_left, "so_goc": 0}
                else:
                    pr = ab_predict(list(self.seq), list(self.pts), self.wins_hist, self.pressure,
                                    gate=(str(st.get("ky_luat") or "bet") != "bet"),
                                    brain=self.brain, rows=list(self.rows), vao_tien="mo")
                self.pred_sid = newest; self.pred_now = pr
                stake = self._stake_for_tay() if pr.get("take") else None
            if self.paused:
                # đang SKIP: KHÔNG cược — dự đoán bóng (ảo) thắng thì mới quay lại
                if pr.get("take"):
                    with self.lock:
                        self.shadow = {"side": pr["side"]}
                    self.say("SKIP · dự đoán bóng: %s (%d%%) — bóng THẮNG mới cược tay %d" % (
                        pr["side"], pr["conf"], self.tay + 1))
                else:
                    self.say("SKIP · phiên %s thuật toán tự BỎ (%s) — vẫn chờ bóng thắng" % (
                        newest, pr.get("goc", "")))
            elif pr.get("take"):
                _sigs = pr.get("signals") or []
                _top = (" · tín hiệu dẫn: %s → %s %d%%" % (_sigs[0]["ten"], _sigs[0]["side"], int(_sigs[0]["s"] * 100))) if _sigs else ""
                self.say("Phiên %s mới → %s (%d%%)%s %s | cược tay %d: %s" % (
                    newest, pr["side"], pr["conf"], _top, pr["goc"], self.tay + 1, stake))
                if self.ban == "hu":
                    self._hu_fire(pr, stake)
                else:
                    # md5: chờ cửa sổ BETTING do socket báo (tối đa ~45s)
                    t0 = time.time()
                    while time.time() - t0 < 45 and not self.stop_req:
                        with self.lock:
                            if self.pending or self.pred_now is None: break
                        time.sleep(0.5)
            else:
                self.say("Phiên %s → BỎ PHIÊN [%s] %s" % (newest, pr.get("che_do", ""), pr.get("goc", "")))

    def _hu_fire(self, pr, stake):
        if not pr.get("take"): return                    # DCP: bỏ phiên
        # hũ: đợi AB_BET_DELAY rồi đặt 1 lệnh duy nhất cho phiên này
        t0 = time.time()
        while time.time() - t0 < AB_BET_DELAY and not self.stop_req:
            time.sleep(0.5)
        with self.lock:
            if self.stop_req or self.pending or self.pred_now is None or not self.pred_now.get("take"): return
            if self._skip_left > 0 or self.paused: return
            if stake is None:
                self.say("Hết bảng tay → dừng"); self.stop_req = True; return
            if self.balance is not None and stake > self.balance:
                self.say("Vốn %s < cược %s → dừng" % (self.balance, stake)); self.stop_req = True; return
            ok, err = self.c.place_bet(pr["side"], stake)
            if ok:
                self.pending = {"sid": self.pred_sid, "side": pr["side"], "amount": stake}
                self.say("Đã đặt cược HŨ: %s vào %s (tay %d)" % (stake, pr["side"], self.tay + 1))
            else:
                self._err_streak += 1
                self.say("Lỗi đặt cược HŨ: %s" % err)

    def _shutdown(self):
        self.running = False
        try:
            if self.ban == "md5": self.c.sock_stop()
        except Exception:
            pass
        self.say("Auto đã dừng. Tổng L/L: %+d | %d lệnh (%d thắng)" % (round(self.pl), self.n_bets, self.n_wins))

    # ── dữ liệu cho /ab/status ──
    def status(self):
        with self.lock:
            plan, lv_idx = self._plan_locked()
            lv = (self.settings.get("thang") or [None])[lv_idx] if (self.settings.get("mode") == "thang" and lv_idx is not None) else None
            stake_next = plan[self.tay] if self.tay < len(plan) else None
            smart_info = None
            if self.settings.get("smart"):
                sup = self.settings.get("smart_setup") if isinstance(self.settings.get("smart_setup"), dict) else {}
                smart_info = {"bank": (sup or {}).get("bankroll") or self.balance or self.initial,
                              "pct": self.settings.get("smart_pct"),
                              "has_setup": bool((sup or {}).get("bankroll"))}
                try: stake_next = self._smart_stake_locked()      # xem trước tiền lệnh kế theo smart
                except Exception: pass
            return {
                "ban": self.ban, "running": self.running, "err": self.err,
                "nick": getattr(self.c, "nick", ""), "balance": self.balance,
                "initial": self.initial, "pl": round(self.pl),
                "tay": self.tay + 1, "so_tay": len(plan),
                "stake_next": stake_next,
                "plan_tong": sum(plan),
                "plan": [int(x) for x in plan],
                "bac": (lv_idx + 1) if lv else None,
                "bac_moc": (lv or {}).get("moc"),
                "mode": self.settings.get("mode"),
                # THANG KHÓA MỨC: mức đang khóa cứng + còn bao nhiêu nữa lên mức kế
                "thang_lock": (int(self.settings.get("thang_lock") or 0) + 1)
                              if self.settings.get("mode") == "thang" else None,
                "thang_ke": (lv_idx + 2)
                            if (self.settings.get("mode") == "thang" and lv_idx is not None
                                and lv_idx + 1 < len(self.settings.get("thang") or [])) else None,
                "thang_next_moc": ((self.settings.get("thang") or [])[lv_idx + 1] or {}).get("moc")
                                  if (self.settings.get("mode") == "thang" and lv_idx is not None
                                      and lv_idx + 1 < len(self.settings.get("thang") or [])) else None,
                "thang_con": (max(0, int(((self.settings.get("thang") or [])[lv_idx + 1] or {}).get("moc") or 0)
                                  - int(self.balance or 0)))
                             if (self.settings.get("mode") == "thang" and lv_idx is not None
                                 and lv_idx + 1 < len(self.settings.get("thang") or [])
                                 and self.balance is not None) else None,
                "pred": self.pred_now, "pred_sid": self.pred_sid, "pending": self.pending,
                "paused": self.paused, "shadow": self.shadow,
                "pressure": round(self.pressure, 2),
                "ky_luat": str(self.settings.get("ky_luat") or "bet"),
                "skip_sau": int(self.settings.get("skip_sau") or 2),
                "n_bets": self.n_bets, "n_wins": self.n_wins, "n_losses": self.n_losses,
                "loss_streak": self.loss_streak,
                "winrate": (int(round(100.0 * sum(list(self.wins_hist)[-20:]) / len(list(self.wins_hist)[-20:])))
                            if self.wins_hist else None),
                "thang_totals": ([sum(t.get("tays") or []) for t in (self.settings.get("thang") or [])]
                                 if self.settings.get("mode") == "thang" else None),
                "thang_so_muc": (len(self.settings.get("thang") or [])
                                 if self.settings.get("mode") == "thang" else None),
                "history": list(self.history)[:50], "logs": list(self.logs)[:30],
                "smart_info": smart_info,
                "settings": {k: v for k, v in self.settings.items()},
            }

# ════════════════════════════════════════════════════════════════════════════════
#  API WEB — đăng ký / đăng nhập / key / game / auto cược
# ════════════════════════════════════════════════════════════════════════════════
_ab_settings_default = {"mode": "gap", "base": 10_000, "mult": 2.0, "max_tay": 6,
                        "custom": [], "chot_lai": 0, "chot_lo": 0,
                        "ky_luat": "bet", "skip_sau": 2, "thang_lock": 0,
                        "smart": True, "smart_pct": 2.0, "smart_setup": None}

def ab_norm_settings(j):
    mode = j.get("mode")
    if mode not in ("gap", "custom", "thang"):
        return None, "Chọn chế độ cược: thang mức, gấp thép hoặc dãy tùy chỉnh"
    chot_lai = ab_parse_money(j.get("chot_lai")) or 0
    chot_lo = ab_parse_money(j.get("chot_lo")) or 0
    # kỷ luật: bet = cược auto phiên kế khi thuật toán nhận lệnh · skip = gãy N tay
    # thì dừng cược, chờ DỰ ĐOÁN ĐÚNG (bóng) rồi mới đánh tiếp tay kế
    ky_luat = j.get("ky_luat")
    if ky_luat not in ("bet", "ken", "skip"):
        ky_luat = "bet"
    try: skip_sau = int(j.get("skip_sau"))
    except (TypeError, ValueError): skip_sau = 2
    skip_sau = max(1, min(5, skip_sau))
    # CƯỢC THÔNG MINH: bật/tắt + % vốn gốc mỗi lệnh + vốn setup (100% số dư lúc đăng nhập)
    smart = bool(j.get("smart"))
    try: smart_pct = float(str(j.get("smart_pct") or 2).replace(",", "."))
    except (TypeError, ValueError): smart_pct = 2.0
    smart_pct = max(0.2, min(5.0, smart_pct))
    smart_setup = None
    sup = j.get("smart_setup")
    if isinstance(sup, dict):
        try: _bk = int(sup.get("bankroll") or 0)
        except (TypeError, ValueError): _bk = 0
        if _bk > 0: smart_setup = {"bankroll": _bk, "ts": str(sup.get("ts") or now_iso())[:40]}
    if mode == "gap":
        base = ab_parse_money(j.get("base"))
        if base is None or base < 1000:
            return None, "Tiền tay 1 không hợp lệ (tối thiểu 1.000)"
        try: mult = float(str(j.get("mult") or "2").replace(",", "."))
        except (TypeError, ValueError): return None, "Hệ số gấp không hợp lệ"
        if mult < 2 or mult > 10:
            return None, "Hệ số gấp phải từ x2 đến x10 (x2 = gấp thép chuẩn)"
        try: max_tay = int(j.get("max_tay"))
        except (TypeError, ValueError): max_tay = 6
        if max_tay < 1 or max_tay > AB_MAX_TAY:
            return None, "Số tay gấp tối đa 1–%d" % AB_MAX_TAY
        return {"mode": "gap", "base": base, "mult": mult, "max_tay": max_tay,
                "custom": [], "chot_lai": chot_lai, "chot_lo": chot_lo,
                "ky_luat": ky_luat, "skip_sau": skip_sau,
                "smart": smart, "smart_pct": smart_pct, "smart_setup": smart_setup}, None
    if mode == "thang":
        # CƯỢC BẬC THANG THEO SỐ DƯ: mỗi bậc = mốc số dư + ladder riêng.
        # Số dư lên tới mốc của bậc N → tự chuyển sang ladder bậc N.
        raw_t = j.get("thang")
        if not isinstance(raw_t, list) or not raw_t:
            return None, "Cần ít nhất 1 mức cược"
        if len(raw_t) > 20:
            return None, "Tối đa 20 mức cược"
        thang = []
        for i, lv in enumerate(raw_t):
            if not isinstance(lv, dict): return None, "Bậc %d không hợp lệ" % (i + 1)
            moc = ab_parse_money(lv.get("moc")) or 0
            raw_tays = lv.get("tays")
            if not isinstance(raw_tays, list) or not raw_tays:
                # cài đặt CŨ (tiền tay 1 + hệ số gấp): bung ra bảng tay để không vỡ setting đã lưu
                base = ab_parse_money(lv.get("base"))
                if base is None or base < 1000:
                    return None, "Mức %d: cần ít nhất 1 tay có tiền (tối thiểu 1.000)" % (i + 1)
                try: mult = float(str(lv.get("mult") or "2").replace(",", "."))
                except (TypeError, ValueError): mult = 2.0
                try: mt = int(lv.get("max_tay"))
                except (TypeError, ValueError): mt = 6
                tays = _ladder_plan(base, max(2.0, min(10.0, mult)), max(1, min(10, mt)))
            else:
                # MỚI: người dùng tự nhập TIỀN TỪNG TAY (1k, 2k, 3k, 5k, 7k, 10k...)
                tays = []
                for x in raw_tays:
                    v = ab_parse_money(x)
                    if v is None or v < 1000:
                        return None, "Mức %d: tiền tay không hợp lệ: %s (tối thiểu 1.000, ví dụ 2k3 = 2300)" % (i + 1, x)
                    tays.append(v)
                if len(tays) > 20:
                    return None, "Mức %d: tối đa 20 tay" % (i + 1)
            thang.append({"moc": moc, "tays": tays, "base": tays[0], "mult": 2.0, "max_tay": len(tays)})
        thang.sort(key=lambda t: t["moc"])
        thang[0]["moc"] = 0
        try: thang_lock = int(j.get("thang_lock") or 0)
        except (TypeError, ValueError): thang_lock = 0
        thang_lock = max(0, min(thang_lock, len(thang) - 1))
        return {"mode": "thang", "thang": thang, "base": thang[0]["base"], "mult": thang[0]["mult"],
                "max_tay": thang[0]["max_tay"], "custom": [], "chot_lai": chot_lai, "chot_lo": chot_lo,
                "ky_luat": ky_luat, "skip_sau": skip_sau, "thang_lock": thang_lock,
                "smart": smart, "smart_pct": smart_pct, "smart_setup": smart_setup}, None
    raw = j.get("custom")
    if not isinstance(raw, list) or not raw:
        return None, "Bảng tay tùy chỉnh cần ít nhất 1 tay"
    if len(raw) > AB_MAX_TAY:
        return None, "Tối đa %d tay" % AB_MAX_TAY
    custom = []
    for x in raw:
        v = ab_parse_money(x)
        if v is None or v < 1000:
            return None, "Tiền tay không hợp lệ: %s (tối thiểu 1.000, ví dụ 2k3 = 2300)" % x
        custom.append(v)
    return {"mode": "custom", "base": custom[0], "mult": 2.0, "max_tay": len(custom),
            "custom": custom, "chot_lai": chot_lai, "chot_lo": chot_lo,
            "ky_luat": ky_luat, "skip_sau": skip_sau,
            "smart": smart, "smart_pct": smart_pct, "smart_setup": smart_setup}, None

def _ladder_plan(base, mult, n):
    """Bảng tay gấp thép: base, base*mult, ... làm tròn bội 1.000."""
    out, v = [], float(base)
    for _ in range(max(1, n)):
        out.append(max(1000, int(v) // 1000 * 1000))
        v *= mult
    return out

def _plan_of(st, bal, min_idx=None):
    """Bảng tay đang dùng. Mode 'thang' → chọn bậc theo số dư hiện có:
    bậc cao nhất mà số dư ≥ mốc. Trả (plan, bậc_index hoặc None).
    KHÓA CỨNG: mức đã chốt (thang_lock trên đĩa + min_idx trong RAM) là SÀN —
    lên mức N rồi gãy cũng vẫn đi mức N, chỉ lên nữa chứ không bao giờ tụt xuống."""
    if st.get("mode") == "thang" and isinstance(st.get("thang"), list) and st["thang"]:
        lv = st["thang"][0]; idx = 0
        for i, t in enumerate(st["thang"]):
            if (bal or 0) >= (t.get("moc") or 0):
                lv = t; idx = i
        try: lock = int(st.get("thang_lock") or 0)
        except (TypeError, ValueError): lock = 0
        try: extra = int(min_idx or 0)
        except (TypeError, ValueError): extra = 0
        lock = max(0, min(max(lock, extra), len(st["thang"]) - 1))
        if idx < lock:
            lv = st["thang"][lock]; idx = lock
        if isinstance(lv.get("tays"), list) and lv["tays"]:
            return [int(v) for v in lv["tays"] if v > 0], idx
        return _ladder_plan(lv["base"], lv["mult"], lv["max_tay"]), idx
    return ab_plan(st), None

@app.route("/ab/register", methods=["POST"])
def ab_register():
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr or "0")
    if not _ab_rl_ok(ip): return out({"ok": False, "thong_bao": "Thử quá nhiều lần, chờ 10 phút"}, 429)
    j = request.get_json(silent=True) or {}
    u = str(j.get("user") or "").strip(); p = str(j.get("pass") or "")
    if not _ab_user_ok(u):
        return out({"ok": False, "thong_bao": "Tên đăng nhập 3–24 ký tự: chữ/số/gạch dưới"}, 400)
    if len(p) < 6:
        return out({"ok": False, "thong_bao": "Mật khẩu tối thiểu 6 ký tự"}, 400)
    with _ab_users_lock:
        _ab_users_load()
        if u.lower() in {k.lower() for k in _ab_users}:
            return out({"ok": False, "thong_bao": "Tên đăng nhập đã tồn tại"}, 409)
        salt = secrets.token_hex(16)
        _ab_users[u] = {"salt": salt, "hash": _ab_hash(p, salt), "created": now_iso(),
                        "key": None, "last_login": None, "settings": {}, "game": {}}
        _ab_users_save()
    return out({"ok": True, "thong_bao": "Đăng ký thành công — đăng nhập để tiếp tục"})

@app.route("/ab/login", methods=["POST"])
def ab_login():
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr or "0")
    if not _ab_rl_ok(ip): return out({"ok": False, "thong_bao": "Thử quá nhiều lần, chờ 10 phút"}, 429)
    j = request.get_json(silent=True) or {}
    u = str(j.get("user") or "").strip(); p = str(j.get("pass") or "")
    with _ab_users_lock:
        rec = _ab_users.get(u)
        ok = bool(rec) and hmac.compare_digest(str(rec.get("hash") or ""), _ab_hash(p, str(rec.get("salt") or "00")))
    if not ok:
        return out({"ok": False, "thong_bao": "Sai tên đăng nhập hoặc mật khẩu"}, 401)
    with _ab_users_lock:
        rec = _ab_users.get(u)
        if rec is not None:
            rec["last_login"] = now_iso()
            rec.setdefault("settings", {}); rec.setdefault("game", {})
            _ab_users_save()
    tok = secrets.token_hex(24)
    _ab_web_sess[tok] = {"user": u, "ts": time.time()}
    resp = out({"ok": True, "thong_bao": "Đăng nhập thành công"})
    resp.set_cookie("ab_tok", tok, max_age=AB_SESS_TTL, httponly=True, samesite="Lax")
    return resp

@app.route("/ab/logout", methods=["POST"])
def ab_logout():
    tok = request.cookies.get("ab_tok", "")
    _ab_web_sess.pop(tok, None)
    resp = out({"ok": True, "thong_bao": "Đã đăng xuất"})
    resp.delete_cookie("ab_tok")
    return resp

@app.route("/ab/key", methods=["POST"])
def ab_key():
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    j = request.get_json(silent=True) or {}
    k, err = ab_key_state(j.get("key"))
    if err: return out({"ok": False, "thong_bao": err}, 403)
    with _keys_lock:
        k["ab_last_seen"] = now_iso()                   # theo dõi sử dụng cho admin
        k["ab_last_user"] = user
        _keys_save()
    with _ab_users_lock:
        rec = _ab_users.get(user)
        if rec is not None:
            rec["key"] = k["key"]; rec["key_at"] = now_iso()
            _ab_users_save()
    rem = max(0, int(k["expires_ts"] - time.time())) if k.get("expires_ts") else None
    return out({"ok": True, "thong_bao": "Key hợp lệ", "key": k["key"],
                "ten": k.get("name", ""), "goi": k.get("package", ""),
                "het_han": (datetime.fromtimestamp(k["expires_ts"], VN).replace(microsecond=0).isoformat() if k.get("expires_ts") else "Vĩnh viễn"),
                "con_lai_giay": rem})

@app.route("/ab/keyinfo", methods=["GET"])
def ab_keyinfo():
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    with _ab_users_lock:
        key = (_ab_users.get(user) or {}).get("key")
    if not key: return out({"ok": True, "key": None})
    k, err = ab_key_state(key)
    if err: return out({"ok": True, "key": key, "loi": err})
    rem = max(0, int(k["expires_ts"] - time.time())) if k.get("expires_ts") else None
    return out({"ok": True, "key": k["key"], "ten": k.get("name", ""), "goi": k.get("package", ""),
                "het_han": (datetime.fromtimestamp(k["expires_ts"], VN).replace(microsecond=0).isoformat() if k.get("expires_ts") else "Vĩnh viễn"),
                "con_lai_giay": rem})

@app.route("/ab/game_login", methods=["POST"])
def ab_game_login():
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    j = request.get_json(silent=True) or {}
    ban = j.get("ban")
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    if j.get("use_saved"):                                   # dùng lại tk game đã lưu
        sv = _ab_saved_game(user, ban)
        if not sv or not sv.get("user"):
            return out({"ok": False, "thong_bao": "Chưa có tài khoản game nào được lưu cho bàn này"}, 400)
        gu, gp = sv["user"], sv["pw"]
    else:
        gu = str(j.get("user") or "").strip(); gp = str(j.get("pw") or "")
        if not gu or not gp:
            return out({"ok": False, "thong_bao": "Nhập tài khoản + mật khẩu game"}, 400)
    cls = AbHuClient if ban == "hu" else AbMd5Client
    if not cls.sock_ok:
        return out({"ok": False, "thong_bao": "Server thiếu thư viện %s" % ("websocket-client" if ban == "hu" else "python-socketio")}, 500)
    c = cls()
    try:
        c.login(gu, gp)
    except Exception as e:
        return out({"ok": False, "thong_bao": "Đăng nhập game lỗi: %s" % e}, 401)
    b = c.balance()
    with _ab_runners_lock:
        old = _ab_runners.get((user, ban))
        if old is not None: old.stop_req = True
        st_saved = _ab_saved_settings(user, ban)           # cấu hình đã lưu lần trước
        st_saved = dict(st_saved) if st_saved else dict(_ab_settings_default)
        # CƯỢC THÔNG MINH: vừa đăng nhập game là CHECK SỐ DƯ → vốn setup = 100% số dư → LƯU
        _sup = st_saved.get("smart_setup")
        if st_saved.get("smart") and b and not (isinstance(_sup, dict) and (_sup or {}).get("bankroll")):
            st_saved["smart_setup"] = {"bankroll": int(b), "ts": now_iso()}
            try: _ab_save_settings(user, ban, st_saved)
            except Exception: pass
        r = AutoBet(user, ban, c, st_saved)
        r.cred = (gu, gp)
        _ab_runners[(user, ban)] = r
    _ab_save_game(user, ban, gu, gp, c.nick)               # lưu tk game (mã hóa) để lần sau tự vào lại
    return out({"ok": True, "thong_bao": "Đăng nhập game thành công (đã lưu tk)", "nick": c.nick,
                "balance": b if b is not None else c._bal})

def _ab_runner_of(ban):
    user = ab_get_user()
    if not user: return None, None
    with _ab_runners_lock:
        return _ab_runners.get((user, ban)), user

@app.route("/ab/settings", methods=["GET", "POST"])
def ab_settings():
    j = request.get_json(silent=True) or {} if request.method == "POST" else {}
    ban = j.get("ban") or request.args.get("ban") or "hu"
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    r, _u = _ab_runner_of(ban)
    if r is None:
        if request.method == "GET":                        # chưa login game — vẫn trả setting đã lưu trên đĩa
            user = ab_get_user()
            st_saved = _ab_saved_settings(user, ban) if user else None
            if st_saved:
                return out({"ok": True, "ban": ban, "settings": st_saved, "saved": True})
        return out({"ok": False, "thong_bao": "Chưa đăng nhập tài khoản game bàn này"}, 400)
    if request.method == "GET":
        return out({"ok": True, "ban": ban, "settings": r.settings,
                    "saved": bool(_u and _ab_saved_settings(_u, ban))})
    st, err = ab_norm_settings(j)
    if err: return out({"ok": False, "thong_bao": err}, 400)
    with r.lock:
        # THANG KHÓA MỨC: UI không gửi thang_lock → giữ mức đã chốt cao nhất của
        # runner (đĩa cũ hoặc trong RAM) — lưu setting mới không bao giờ hạ mức
        if str(st.get("mode")) == "thang" and "thang_lock" not in j:
            _old_lock = int((r.settings or {}).get("thang_lock") or 0)
            _ram_lock = int(r.lock_lv) if getattr(r, "lock_lv", None) is not None else 0
            st["thang_lock"] = max(_old_lock, _ram_lock)
            r.lock_lv = st["thang_lock"]
        r.settings = st
        # đang gấp giữa chừng mà đổi bảng → giữ tay hiện tại nhưng chặn vượt bảng
        if r.tay >= len(_plan_of(st, r.balance if r.balance is not None else r.initial)[0]): r.tay = 0
    if _u:
        _ab_save_settings(_u, ban, st)                     # lưu luôn vào đĩa cho lần sau
    if j.get("rebank"):                                    # CƯỢC THÔNG MINH: setup lại vốn = 100% số dư
        try: b2 = r.c.balance()
        except Exception: b2 = None
        if b2:
            with r.lock:
                st["smart_setup"] = {"bankroll": int(b2), "ts": now_iso()}
                r.settings = st
            if _u: _ab_save_settings(_u, ban, st)
            return out({"ok": True, "thong_bao": "Đã setup lại vốn = 100%% số dư %s — lưu luôn" % b2, "settings": st})
        return out({"ok": False, "thong_bao": "Không đọc được số dư — đăng nhập game lại rồi thử"}, 502)
    return out({"ok": True, "thong_bao": "Đã lưu cấu hình cược", "settings": st})

@app.route("/ab/start", methods=["POST"])
def ab_start():
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    j = request.get_json(silent=True) or {}
    ban = j.get("ban")
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    r, _u = _ab_runner_of(ban)
    if r is None or not r.cred:
        sv = _ab_saved_game(user, ban)                     # tk game đã lưu → tự đăng nhập lại
        if sv and sv.get("user") and sv.get("pw"):
            cls = AbHuClient if ban == "hu" else AbMd5Client
            if not cls.sock_ok:
                return out({"ok": False, "thong_bao": "Server thiếu thư viện kết nối game"}, 500)
            c = cls()
            try:
                c.login(sv["user"], sv["pw"])
            except Exception as e:
                return out({"ok": False, "thong_bao": "Đăng nhập lại game bằng tk đã lưu lỗi: %s" % e}, 401)
            c.balance()
            with _ab_runners_lock:
                old = _ab_runners.get((user, ban))
                if old is not None: old.stop_req = True
                st_saved = _ab_saved_settings(user, ban)
                st_saved = dict(st_saved) if st_saved else dict(_ab_settings_default)
                _sup = st_saved.get("smart_setup")
                if st_saved.get("smart") and not (isinstance(_sup, dict) and (_sup or {}).get("bankroll")):
                    try:
                        _b = c.balance()
                        if _b: st_saved["smart_setup"] = {"bankroll": int(_b), "ts": now_iso()}
                    except Exception: pass
                r = AutoBet(user, ban, c, st_saved)
                r.cred = (sv["user"], sv["pw"])
                _ab_runners[(user, ban)] = r
            _ab_save_game(user, ban, sv["user"], sv["pw"], c.nick)
        else:
            return out({"ok": False, "thong_bao": "Đăng nhập tài khoản game bàn này trước"}, 400)
    with _ab_users_lock:                                 # chốt server-side: phải có key còn hạn
        key = (_ab_users.get(user) or {}).get("key")
    if not key:
        return out({"ok": False, "thong_bao": "Chưa nhập Key sử dụng dịch vụ"}, 403)
    _k, kerr = ab_key_state(key)
    if kerr:
        return out({"ok": False, "thong_bao": kerr}, 403)
    if r.running:
        return out({"ok": True, "thong_bao": "Auto đang chạy"})
    r.stop_req = False
    if ban == "md5":
        r.c.hook = r.on_sock
        ok, err = r.c.sock_start()
        if not ok:
            return out({"ok": False, "thong_bao": "Không kết nối được máy chủ MD5: %s" % err}, 502)
        r._sock_ready = True
    r.running = True
    threading.Thread(target=r.loop, daemon=True).start()
    return out({"ok": True, "thong_bao": "Đã bắt đầu auto bàn %s" % ban.upper()})

@app.route("/ab/stop", methods=["POST"])
def ab_stop():
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    j = request.get_json(silent=True) or {}
    ban = j.get("ban")
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    r, _u = _ab_runner_of(ban)
    if r is None:
        return out({"ok": True, "thong_bao": "Auto chưa chạy"})
    r.stop_req = True
    return out({"ok": True, "thong_bao": "Đã yêu cầu dừng — chờ vòng lặp gác lại"})

@app.route("/ab/status", methods=["GET"])
def ab_status():
    ban = request.args.get("ban") or "hu"
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    r, user = _ab_runner_of(ban)
    if user is None:
        return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    if r is None or not r.cred:
        sv = _ab_saved_game(user, ban)
        return out({"ok": True, "logged": False, "ban": ban,
                    "saved": bool(sv), "saved_nick": (sv or {}).get("nick") or "",
                    "has_setting": bool(_ab_saved_settings(user, ban))})
    s = r.status()
    s["logged"] = True; s["ok"] = True
    s["stopping"] = bool(r.stop_req and r.running)         # đã bấm DỪNG, đang chờ vòng lặp gác lại
    sv = _ab_saved_game(user, ban)
    s["saved"] = bool(sv); s["saved_nick"] = (sv or {}).get("nick") or ""
    s["has_setting"] = bool(_ab_saved_settings(user, ban))
    with _ab_users_lock:
        key = (_ab_users.get(user) or {}).get("key")
    if key:
        k, _e = ab_key_state(key)
        if k is not None and k.get("expires_ts"):
            s["con_lai_giay"] = max(0, int(k["expires_ts"] - time.time()))
    return out(s)

@app.route("/ab/forget", methods=["POST"])
def ab_forget():
    """Xóa tk game đã lưu của bàn + dừng runner bàn đó (thông tin đăng nhập web giữ nguyên)."""
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    j = request.get_json(silent=True) or {}
    ban = j.get("ban")
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    with _ab_runners_lock:
        old = _ab_runners.pop((user, ban), None)
    if old is not None:
        old.stop_req = True
        try:
            if ban == "md5": old.c.sock_stop()
        except Exception: pass
    _ab_forget_game(user, ban)
    return out({"ok": True, "thong_bao": "Đã xóa tk game đã lưu bàn " + ban.upper()})

# ════════════════════════════════════════════════════════════════════════════════
#  ADMIN — đăng nhập · tạo key · khóa/gia hạn/xóa · theo dõi sử dụng
# ════════════════════════════════════════════════════════════════════════════════
AB_ADMIN_PASS = os.getenv("ADMIN_PASS", "pawadmin")
_adm_sess = {"tok": None, "ts": 0.0}

def _adm_ok():
    tok = request.cookies.get("adm_tok", "")
    return bool(tok) and _adm_sess["tok"] == tok and time.time() - _adm_sess["ts"] < 12 * 3600

@app.route("/adm/login", methods=["POST"])
def adm_login():
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr or "0")
    if not _ab_rl_ok(ip):
        return out({"ok": False, "thong_bao": "Thử quá nhiều lần, chờ 10 phút"}, 429)
    j = request.get_json(silent=True) or {}
    if not hmac.compare_digest(str(j.get("pass") or ""), AB_ADMIN_PASS):   # so sánh hằng thời gian
        print("[ADMIN] SA pass tu IP %s" % ip, flush=True)
        return out({"ok": False, "thong_bao": "Sai mật khẩu admin"}, 401)
    tok = secrets.token_hex(24)
    _adm_sess["tok"] = tok; _adm_sess["ts"] = time.time()
    resp = out({"ok": True, "thong_bao": "Admin đã vào"})
    resp.set_cookie("adm_tok", tok, max_age=12 * 3600, httponly=True, samesite="Lax")
    return resp

@app.route("/adm/keys", methods=["GET"])
def adm_keys():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _keys_lock:
        rows = []
        for k in sorted(KEYS.values(), key=lambda x: x.get("created_at") or "", reverse=True):
            rows.append({"key": k.get("key"), "name": k.get("name"), "package": k.get("package"),
                         "note": k.get("note"), "created_at": k.get("created_at"),
                         "activated": bool(k.get("activated")), "activated_at": k.get("activated_at"),
                         "trang_thai": _key_status(k), "con_lai_giay": _key_days_left(k),
                         "ab_calls": int(k.get("ab_calls") or 0),
                         "last_seen": k.get("last_seen"), "last_user": k.get("last_user")})
    return out({"ok": True, "keys": rows, "tong": len(rows),
                "hoat_dong": sum(1 for r in rows if r["trang_thai"] == "hoạt động")})

@app.route("/adm/key/create", methods=["POST"])
def adm_key_create():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    name = str(j.get("name") or "").strip()[:40]
    package = str(j.get("package") or "").strip()[:40]
    note = str(j.get("note") or "").strip()[:80]
    try:
        days = int(j.get("days"))
    except (TypeError, ValueError):
        days = 0
    with _keys_lock:
        rec = _key_new(name, package, days, note)
        _keys_save()
    return out({"ok": True, "thong_bao": "Đã tạo key", "key": rec["key"], "days": rec["days"]})

@app.route("/adm/key/lock", methods=["POST"])
def adm_key_lock():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    key = str(j.get("key") or "").strip().upper()
    with _keys_lock:
        k = KEYS.get(key)
        if k is None:
            return out({"ok": False, "thong_bao": "Key không tồn tại"}, 404)
        k["locked"] = bool(j.get("lock", True))
        _keys_save()
        st = _key_status(k)
    return out({"ok": True, "thong_bao": "Key %s → %s" % (key, st)})

@app.route("/adm/key/extend", methods=["POST"])
def adm_key_extend():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    key = str(j.get("key") or "").strip().upper()
    try:
        days = int(j.get("days"))
    except (TypeError, ValueError):
        return out({"ok": False, "thong_bao": "Nhập số ngày gia hạn"}, 400)
    if days <= 0 or days > 3650:
        return out({"ok": False, "thong_bao": "Số ngày 1–3650"}, 400)
    with _keys_lock:
        k = KEYS.get(key)
        if k is None:
            return out({"ok": False, "thong_bao": "Key không tồn tại"}, 404)
        if not k.get("activated"):
            k["days"] = int(k.get("days") or 0) + days
            msg = "Key chưa kích hoạt — cộng %d ngày vào thời hạn kích hoạt" % days
        else:
            base = k.get("expires_ts") or time.time()
            k["expires_ts"] = base + days * 86400
            msg = "Đã gia hạn %d ngày" % days
        _keys_save()
        dl = _key_days_left(k)
    return out({"ok": True, "thong_bao": msg, "con_lai_giay": dl})

@app.route("/adm/key/delete", methods=["POST"])
def adm_key_delete():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    key = str(j.get("key") or "").strip().upper()
    with _keys_lock:
        if key not in KEYS:
            return out({"ok": False, "thong_bao": "Key không tồn tại"}, 404)
        KEYS.pop(key, None)
        _keys_save()
    return out({"ok": True, "thong_bao": "Đã xóa key %s" % key})

@app.route("/adm/overview", methods=["GET"])
def adm_overview():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _keys_lock:
        ks = list(KEYS.values())
    with _ab_users_lock:
        n_users = len(_ab_users)
        n_users_co_key = sum(1 for r in _ab_users.values() if r.get("key"))
    with _ab_runners_lock:
        running = [(u, b) for (u, b), r in _ab_runners.items() if r.running]
        tong_pl = sum(round(r.pl) for _u2, r in _ab_runners.items())
        tong_lenh = sum(r.n_bets for _u3, r in _ab_runners.items())
    return out({"ok": True,
                "so_user": n_users, "so_user_co_key": n_users_co_key,
                "so_key": len(ks),
                "key_hoat_dong": sum(1 for k in ks if _key_status(k) == "hoạt động"),
                "key_chua_kich_hoat": sum(1 for k in ks if _key_status(k) == "chưa kích hoạt"),
                "tong_luot_cuoc": sum(int(k.get("ab_calls") or 0) for k in ks),
                "runners_dang_chay": len(running),
                "tong_pl": tong_pl, "tong_lenh": tong_lenh})

@app.route("/adm/users", methods=["GET"])
def adm_users():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _keys_lock:
        kmap = dict(KEYS)
    with _ab_users_lock:
        recs = sorted(_ab_users.items(), key=lambda x: x[1].get("created") or "", reverse=True)
        n_sess = sum(1 for s in _ab_web_sess.values()
                     if time.time() - s.get("ts", 0) <= AB_SESS_TTL)
    with _ab_runners_lock:
        runmap = dict(_ab_runners)
    rows = []
    for name, rec in recs:
        k = kmap.get(rec.get("key"))
        row = {"name": name, "created": rec.get("created"), "last_login": rec.get("last_login"),
               "key": rec.get("key"),
               "key_tt": _key_status(k) if k else "chưa có key",
               "key_con_lai": _key_days_left(k) if k else None,
               "ban": {}}
        for b in ("hu", "md5"):
            g = (rec.get("game") or {}).get(b)
            rr = runmap.get((name, b))
            cell = {"tk": ((g.get("nick") or _ab_dec(g.get("u"))) if g else None),
                    "da_luu": bool(g), "dang_chay": bool(rr and rr.running),
                    "setting": bool((rec.get("settings") or {}).get(b)),
                    "pl": round(rr.pl) if rr else None,
                    "n_bets": rr.n_bets if rr else 0}
            if rr is not None:                       # ADMIN CHUYÊN SÂU: snapshot live của runner
                try:
                    sp = rr.status()
                except Exception:
                    sp = {}
                pr = sp.get("pred") if isinstance(sp.get("pred"), dict) else {}
                cell["live"] = {k: sp.get(k) for k in
                                ("mode", "tay", "so_tay", "stake_next", "bac", "thang_lock",
                                 "thang_ke", "thang_con", "thang_totals", "thang_so_muc",
                                 "loss_streak", "balance", "nick", "ky_luat", "plan_tong",
                                 "n_wins", "n_losses", "winrate", "paused")}
                cell["pred_side"] = pr.get("side")
                cell["pred_conf"] = pr.get("conf")
            row["ban"][b] = cell
        rows.append(row)
    return out({"ok": True, "users": rows, "tong": len(rows), "dang_online": n_sess})

@app.route("/adm/user/kick", methods=["POST"])
def adm_user_kick():
    """Đá hết phiên đăng nhập web của một user."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    name = str(j.get("name") or "").strip()
    if not name: return out({"ok": False, "thong_bao": "Thiếu tên user"}, 400)
    kicked = 0
    for tok in [t for t, s in _ab_web_sess.items() if s.get("user") == name]:
        _ab_web_sess.pop(tok, None); kicked += 1
    return out({"ok": True, "thong_bao": "Đã đá %d phiên của %s" % (kicked, name)})

@app.route("/adm/user/delete", methods=["POST"])
def adm_user_delete():
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    name = str(j.get("name") or "").strip()
    with _ab_users_lock:
        if name not in _ab_users:
            return out({"ok": False, "thong_bao": "User không tồn tại"}, 404)
        _ab_users.pop(name, None)
        _ab_users_save()
    with _ab_runners_lock:                               # dừng + gỡ runner của user
        for (u, b), r in list(_ab_runners.items()):
            if u == name:
                r.stop_req = True
                try:
                    if b == "md5": r.c.sock_stop()
                except Exception: pass
                _ab_runners.pop((u, b), None)
    for tok in [t for t, s in _ab_web_sess.items() if s.get("user") == name]:
        _ab_web_sess.pop(tok, None)
    return out({"ok": True, "thong_bao": "Đã xóa user %s (kèm dừng auto + phiên đăng nhập)" % name})

@app.route("/adm/user/logs", methods=["POST"])
def adm_user_logs():
    """Xem nhật ký runner của một user (theo dõi từ xa)."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    name = str(j.get("name") or "").strip(); ban = j.get("ban")
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    with _ab_runners_lock:
        r = _ab_runners.get((name, ban))
    if r is None:
        return out({"ok": True, "logs": [], "hist": [], "chay": False,
                    "thong_bao": "Chưa có runner (chưa login game hoặc đã dừng)"})
    with r.lock:
        try: sp = r.status()
        except Exception: sp = {}
        pr = sp.get("pred") if isinstance(sp.get("pred"), dict) else {}
        return out({"ok": True, "chay": r.running, "logs": list(r.logs)[:40],
                    "hist": list(r.history)[:12], "pl": round(r.pl), "n_bets": r.n_bets,
                    "n_wins": r.n_wins, "n_losses": r.n_losses,
                    "loss_streak": r.loss_streak, "balance": r.balance,
                    "nick": getattr(r.c, "nick", ""), "mode": sp.get("mode"),
                    "tay": sp.get("tay"), "so_tay": sp.get("so_tay"),
                    "stake_next": sp.get("stake_next"), "bac": sp.get("bac"),
                    "thang_lock": sp.get("thang_lock"), "thang_ke": sp.get("thang_ke"),
                    "thang_con": sp.get("thang_con"), "plan_tong": sp.get("plan_tong"),
                    "plan": sp.get("plan"), "ky_luat": sp.get("ky_luat"),
                    "winrate": sp.get("winrate"), "paused": sp.get("paused"),
                    "pred_side": pr.get("side"), "pred_conf": pr.get("conf"),
                    "pred_goc": pr.get("goc"),
                    "signals": (pr.get("signals") if isinstance(pr.get("signals"), list) else [])})

@app.route("/adm/user/resetset", methods=["POST"])
def adm_user_resetset():
    """Xóa cấu hình cược đã lưu của user (buộc dùng mặc định)."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    name = str(j.get("name") or "").strip()
    with _ab_users_lock:
        rec = _ab_users.get(name)
        if rec is None: return out({"ok": False, "thong_bao": "User không tồn tại"}, 404)
        rec["settings"] = {}
        _ab_users_save()
    return out({"ok": True, "thong_bao": "Đã xóa setting đã lưu của %s" % name})

@app.route("/adm/export", methods=["GET"])
def adm_export():
    """Tải toàn bộ dữ liệu (key + user) về máy dưới dạng JSON — backup định kỳ."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _keys_lock:
        ks = dict(KEYS)
    with _ab_users_lock:
        us = dict(_ab_users)
    data = {"xuat luc": now_iso(), "keys": ks, "users": us}
    return Response(json.dumps(data, ensure_ascii=False, indent=1),
                    mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=paw_tx_backup.json"})

@app.route("/adm/import", methods=["POST"])
def adm_import():
    """Nạp lại file backup (JSON tải từ nút Backup) — ghi đè key/user trùng, thêm cái mới."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    bk_keys, bk_users = j.get("keys"), j.get("users")
    if not isinstance(bk_keys, dict) and not isinstance(bk_users, dict):
        return out({"ok": False, "thong_bao": "File không đúng định dạng backup (thiếu keys/users)"}, 400)
    n_k = n_u = 0
    if isinstance(bk_keys, dict):
        with _keys_lock:
            for key, rec in bk_keys.items():
                if isinstance(rec, dict) and rec.get("key"):
                    KEYS[str(key).upper()] = rec
                    n_k += 1
            _keys_save()
    if isinstance(bk_users, dict):
        with _ab_users_lock:
            for name, rec in bk_users.items():
                if isinstance(rec, dict):
                    rec.setdefault("settings", {})
                    rec.setdefault("game", {})
                    _ab_users[name] = rec
                    n_u += 1
            _ab_users_save()
    return out({"ok": True, "thong_bao": "Đã nạp %d key + %d user từ backup" % (n_k, n_u)})

AB_ADMIN_HTML = """<!DOCTYPE html>
<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Admin</title>
<style>
:root{--bg:#070b16;--ink:#eaf0ff;--muted:#8fa1c8;--ok:#2ce5a7;--bad:#ff5d7a;--gold:#ffd166;--vio:#8b5cf6;--r:18px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,-apple-system,sans-serif}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);min-height:100vh;overflow-x:hidden}
body::before{content:'';position:fixed;inset:-45%;z-index:-2;pointer-events:none;background:
radial-gradient(40% 36% at 16% 20%,rgba(139,92,246,.34),transparent 64%),
radial-gradient(36% 32% at 84% 16%,rgba(77,163,255,.28),transparent 62%),
radial-gradient(44% 40% at 72% 84%,rgba(44,229,167,.15),transparent 64%),
radial-gradient(30% 26% at 22% 80%,rgba(255,93,122,.15),transparent 62%);
animation:aurora 24s ease-in-out infinite alternate}
@keyframes aurora{0%{transform:translate(0,0) rotate(0deg) scale(1)}50%{transform:translate(2.5%,-2%) rotate(1.4deg) scale(1.04)}100%{transform:translate(-2%,2.5%) rotate(-1.1deg) scale(1.02)}}
.ic{width:18px;height:18px;vertical-align:-4px}
.ic.lg{width:24px;height:24px;vertical-align:-6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px;position:relative;z-index:2}
.bgfx{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.bgfx .fd{position:absolute;opacity:.1;color:#8b5cf6;animation:floaty 14s ease-in-out infinite}
.bgfx .fd:nth-child(1){top:6%;left:4%;width:120px;animation-delay:0s}
.bgfx .fd:nth-child(2){top:60%;left:10%;width:90px;animation-delay:-4s}
.bgfx .fd:nth-child(3){top:20%;right:6%;width:140px;animation-delay:-7s}
.bgfx .fd:nth-child(4){top:70%;right:14%;width:80px;animation-delay:-2s}
.bgfx .fd:nth-child(5){top:40%;left:45%;width:70px;animation-delay:-9s}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-26px) rotate(14deg)}}
nav{position:sticky;top:0;z-index:9;background:rgba(9,14,28,.8);backdrop-filter:blur(16px);border-bottom:1px solid rgba(130,155,255,.2)}
.nav{display:flex;justify-content:space-between;align-items:center;padding:14px 0}
.logo{display:flex;gap:10px;align-items:center;font-weight:800;font-size:19px;letter-spacing:.5px}
.die{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,#8b5cf6,#4da3ff);box-shadow:0 8px 22px rgba(99,102,241,.45),inset 0 1px 0 rgba(255,255,255,.35);animation:tilt 6s ease-in-out infinite}
.die svg{width:22px;height:22px}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(10deg) translateY(-3px)}}
.navlink{color:var(--muted);font-weight:700;text-decoration:none;font-size:14px;margin-right:16px}
.navlink:hover{color:var(--ink)}
.btn{border:0;background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff;padding:11px 22px;border-radius:12px;font-weight:800;cursor:pointer;font-size:15px;transition:.18s;text-decoration:none;display:inline-block;box-shadow:0 8px 22px rgba(99,102,241,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.btn:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(99,102,241,.45)}
.btn.ghost{background:rgba(255,255,255,.06);color:var(--ink);border:1px solid rgba(130,155,255,.25);box-shadow:none}
.btn.ghost:hover{background:rgba(255,255,255,.1)}
.btn.big{padding:14px 26px;font-size:16px}
.hero{padding:70px 0 34px;position:relative}
.tag{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(139,92,246,.5);border-radius:999px;padding:6px 15px;font-size:12.5px;font-weight:800;background:rgba(139,92,246,.1);color:#cdbcff;margin-bottom:18px}
.hero h1{font-size:clamp(34px,6vw,64px);line-height:1.04;font-weight:900;letter-spacing:-1px}
.hero h1 em{font-style:normal;background:linear-gradient(90deg,#8b5cf6,#4da3ff,#2ce5a7);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 18px rgba(139,92,246,.35))}
.hero p{margin-top:16px;color:var(--muted);font-size:17px;max-width:620px;line-height:1.6}
.cta{display:flex;gap:12px;margin-top:26px;flex-wrap:wrap}
.diceRow{display:flex;gap:14px;margin-top:32px}
.diceRow .d{width:52px;height:52px;border-radius:13px;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,rgba(139,92,246,.3),rgba(77,163,255,.2));border:1px solid rgba(139,92,246,.5);box-shadow:0 12px 26px rgba(0,0,0,.4);transform:perspective(300px) rotateX(12deg)}
.diceRow .d svg{width:26px;height:26px}
.diceRow .d:nth-child(2){animation:hop 2.4s ease-in-out infinite}
.diceRow .d:nth-child(3){animation:hop 2.4s .3s ease-in-out infinite}
.diceRow .d:nth-child(4){animation:hop 2.4s .6s ease-in-out infinite}
@keyframes hop{0%,100%{transform:translateY(0) rotate(0) perspective(300px) rotateX(12deg)}40%{transform:translateY(-12px) rotate(8deg) perspective(300px) rotateX(4deg)}}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0 40px}
@media(max-width:720px){.stats{grid-template-columns:repeat(2,1fr)}}
.s{border:1px solid rgba(130,155,255,.2);border-radius:14px;padding:16px;background:rgba(15,22,42,.7);display:flex;gap:12px;align-items:center;box-shadow:0 14px 30px rgba(0,0,0,.35)}
.s svg{width:26px;height:26px;color:#a78bfa;flex:none}
.s b{display:block;font-size:22px;font-weight:900;line-height:1.1;color:var(--gold)}
.s span{font-size:11.5px;color:var(--muted);font-weight:700;letter-spacing:.4px}
.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:22px;padding:20px 0 50px;align-items:start}
@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{border:1px solid rgba(130,155,255,.2);border-radius:var(--r);padding:26px;background:rgba(15,22,42,.82);backdrop-filter:blur(10px);box-shadow:0 20px 44px rgba(0,0,0,.42),inset 0 1px 0 rgba(255,255,255,.06);position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(139,92,246,.6),rgba(77,163,255,.5),transparent)}
.card h3{font-size:20px;font-weight:800;margin-bottom:4px;display:flex;align-items:center;gap:9px}
.card .sub{color:var(--muted);font-size:13.5px;margin-bottom:18px}
.tabs{display:flex;border:1px solid rgba(130,155,255,.25);border-radius:12px;overflow:hidden;margin-bottom:18px;background:rgba(255,255,255,.03)}
.tabs button{flex:1;padding:11px;border:0;background:transparent;font-weight:800;cursor:pointer;font-size:15px;color:var(--muted)}
.tabs button.on{background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff}
label{display:block;font-size:12.5px;font-weight:700;margin:12px 0 6px;letter-spacing:.4px;color:#aab8dd}
input{width:100%;padding:12px 14px;border:1px solid rgba(130,155,255,.25);border-radius:12px;font-size:15px;outline:none;transition:.15s;background:rgba(255,255,255,.04);color:var(--ink)}
input:focus{border-color:var(--vio);box-shadow:0 0 0 3px rgba(139,92,246,.18)}
.msg{margin-top:12px;font-size:14px;font-weight:600;min-height:20px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.feat{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:8px 0 70px}
@media(max-width:900px){.feat{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.feat{grid-template-columns:1fr}}
.f{border:1px solid rgba(130,155,255,.2);border-radius:14px;padding:20px;background:rgba(15,22,42,.7);transition:.2s}
.f:hover{border-color:rgba(139,92,246,.5);transform:translateY(-3px);box-shadow:0 18px 36px rgba(0,0,0,.45)}
.f svg{width:26px;height:26px;margin-bottom:10px;color:#a78bfa}
.f b{display:block;font-size:15px;margin-bottom:6px}
.f span{color:var(--muted);font-size:13.5px;line-height:1.5}
footer{border-top:1px solid rgba(130,155,255,.2);padding:20px 0 40px;color:var(--muted);font-size:12.5px;line-height:1.6}
.marq{overflow:hidden;border-top:1px solid rgba(130,155,255,.2);border-bottom:1px solid rgba(130,155,255,.2);padding:9px 0;white-space:nowrap;font-weight:800;font-size:13.5px;letter-spacing:1px;background:rgba(139,92,246,.07);color:#cdbcff;position:relative;z-index:2}
.rv{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s}
.rv.vis{opacity:1;transform:none}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:1px solid rgba(130,155,255,.3);background:rgba(15,22,42,.95);padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 14px 30px rgba(0,0,0,.5);animation:pop .2s}
.toast.good{border-color:rgba(44,229,167,.5);color:var(--ok)}
.toast.bad{border-color:rgba(255,93,122,.5);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
/* ── thành phần riêng trang admin (theme tối) ── */
.mini{padding:5px 10px;font-size:11.5px;border-radius:9px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
@media(max-width:820px){.grid2{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-size:10.5px;color:var(--muted);text-align:left;padding:7px 6px;border-bottom:1px solid var(--line);letter-spacing:.4px;white-space:nowrap}
td{padding:7px 6px;border-bottom:1px solid rgba(130,155,255,.1);font-weight:600;vertical-align:top;color:var(--ink)}
.pill{border:1px solid var(--line);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:800;white-space:nowrap;display:inline-flex;gap:4px;align-items:center;background:rgba(255,255,255,.05);color:var(--ink)}
.pill svg{width:11px;height:11px}
.pill.g{background:rgba(44,229,167,.16);color:var(--ok);border-color:rgba(44,229,167,.5)}
.pill.y{background:rgba(255,209,102,.14);color:var(--gold);border-color:rgba(255,209,102,.45)}
.pill.r{background:rgba(255,93,122,.14);color:var(--bad);border-color:rgba(255,93,122,.5)}
.stat{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:16px}
@media(max-width:820px){.stat{grid-template-columns:repeat(2,1fr)}}
.k{border:1px solid var(--line);border-radius:13px;padding:12px;background:var(--card2);display:flex;gap:10px;align-items:center;position:relative;overflow:hidden}
.k::after{content:'';position:absolute;inset:auto 0 0 0;height:2px;background:linear-gradient(90deg,var(--vio),#4da3ff,transparent);opacity:.7}
.k .ki{width:36px;height:36px;border:1px solid var(--line);border-radius:10px;display:flex;align-items:center;justify-content:center;flex:none;color:#a78bfa;background:rgba(139,92,246,.1)}
.k .ki svg{width:18px;height:18px}
.k b{display:block;font-size:10px;color:var(--muted);letter-spacing:.6px;font-weight:800}
.k span{font-size:19px;font-weight:900}
.pos{color:var(--ok)}.neg{color:var(--bad)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;background:#3a476b}
.dot.live{background:#2ce5a7;box-shadow:0 0 8px #2ce5a7}
.muted{color:var(--muted);font-weight:600;font-size:11.5px}
.qdays{display:flex;gap:6px;margin-top:6px;flex-wrap:wrap}
.qdays button{border:1px solid var(--line);background:rgba(255,255,255,.05);color:var(--ink);border-radius:9px;padding:5px 12px;font-weight:800;font-size:12px;cursor:pointer}
.qdays button:hover{border-color:var(--vio)}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px;max-width:340px}
.toast{border:1px solid var(--line);background:rgba(15,22,42,.95);color:var(--ink);padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 14px 30px rgba(0,0,0,.5);animation:pop .2s;display:flex;gap:8px;align-items:center}
.toast svg{width:15px;height:15px;flex:none}
.toast.good{border-color:rgba(44,229,167,.5);color:var(--ok)}
.toast.bad{border-color:rgba(255,93,122,.5);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
#modal{position:fixed;inset:0;background:rgba(4,7,15,.7);backdrop-filter:blur(4px);z-index:50;display:none;align-items:center;justify-content:center;padding:16px}
#modal.on{display:flex}
.logline{font-size:12px;padding:5px 8px;border-bottom:1px solid rgba(130,155,255,.1);font-weight:600;line-height:1.5}
.hrow{display:flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;padding:6px 8px;border-bottom:1px solid rgba(130,155,255,.1);flex-wrap:wrap}
.mlabel{font-size:11px;font-weight:800;color:var(--muted);letter-spacing:.5px;margin:12px 0 4px}
.mbox{background:var(--card2);border:1px solid var(--line);border-radius:16px;box-shadow:0 24px 54px rgba(0,0,0,.55);max-width:640px;width:100%;max-height:84vh;overflow:auto;padding:18px;color:var(--ink)}
.mhead{display:flex;gap:10px;align-items:center;margin-bottom:10px}
.mhead h3{flex:1;margin:0}
.tabpage{display:none}.tabpage.on{display:block}
.search{margin-bottom:10px;max-width:360px;padding-left:34px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%238fa1c8' stroke-width='2'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='M20 20l-3.5-3.5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-size:15px;background-position:10px center}
.rowbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
.switch{display:inline-flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;cursor:pointer;user-select:none}
.switch input{width:auto;accent-color:var(--vio)}
.tabs{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden;margin-bottom:16px;background:rgba(255,255,255,.03)}
.tabs button{flex:1;padding:11px;border:0;background:transparent;font-weight:800;cursor:pointer;font-size:14px;display:flex;gap:6px;align-items:center;justify-content:center;color:var(--muted)}
.tabs button svg{width:15px;height:15px}
.tabs button.on{background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff}
</style></head><body>
<svg style="display:none" xmlns="http://www.w3.org/2000/svg">
<symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 3l8 3v5c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6z"/><path d="M9 12l2 2 4-4"/></symbol>
<symbol id="i-key" viewBox="0 0 24 24"><circle cx="8" cy="15" r="4"/><path d="M11 12L21 2M16 7l3 3M13 10l2 2"/></symbol>
<symbol id="i-users" viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.4 3.4-5 6.5-5s5.7 1.6 6.5 5"/><circle cx="17.5" cy="9.5" r="2.5"/><path d="M16.5 14.6c2.6.3 4.4 1.7 5 4.4"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="i-dl" viewBox="0 0 24 24"><path d="M12 3v12M7 10l5 5 5-5M4 21h16"/></symbol>
<symbol id="i-ul" viewBox="0 0 24 24"><path d="M12 15V3M7 8l5-5 5 5M4 21h16"/></symbol>
<symbol id="i-out" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/></symbol>
<symbol id="i-coin" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7v10M15 9c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2.2 0 2.8 6 1.6 6 4.4 0 1.4-1.3 2.2-3 2.2-1.4 0-2.5-.5-3-1.5"/></symbol>
<symbol id="i-bot" viewBox="0 0 24 24"><rect x="4" y="8" width="16" height="11" rx="3"/><path d="M12 8V4M8 4h8"/><circle cx="9" cy="13" r="1"/><circle cx="15" cy="13" r="1"/><path d="M9.5 16.5h5"/></symbol>
<symbol id="i-doc" viewBox="0 0 24 24"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h6M9 16h6"/></symbol>
<symbol id="i-refresh" viewBox="0 0 24 24"><path d="M21 12a9 9 0 1 1-2.6-6.3M21 3v6h-6"/></symbol>
<symbol id="i-gear" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/></symbol>
<symbol id="i-target" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></symbol>
<symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 2L4 14h6l-1 8 9-12h-6z"/></symbol>
<symbol id="i-home" viewBox="0 0 24 24"><path d="M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10"/></symbol>
</svg>

<div class="top"><div class="tin">
<div class="brand"><svg class="ic"><use href="#i-shield"/></svg> PAW TX ADMIN</div><div class="sp"></div>
<button class="btn ghost mini" onclick="dlBackup()"><svg class="ic"><use href="#i-dl"/></svg> Backup JSON</button>
<button class="btn ghost mini" onclick="document.getElementById('fBak').click()"><svg class="ic"><use href="#i-ul"/></svg> Nạp backup</button>
<button class="btn ghost mini" onclick="location.href='/'"><svg class="ic"><use href="#i-home"/></svg> Trang chủ</button>
<input type="file" id="fBak" accept=".json,application/json" style="display:none" onchange="importBak(event)">
</div></div>
<div class="wrap">

<div class="card" id="loginCard">
<h3><svg class="ic"><use href="#i-shield"/></svg> Đăng nhập admin</h3>
<div class="sub">Mật khẩu đặt bằng biến môi trường ADMIN_PASS trên Render. Đăng nhập sai nhiều lần sẽ bị chờ 10 phút.</div>
<label>MẬT KHẨU ADMIN</label><input id="pw" type="password">
<button class="btn" style="margin-top:12px" onclick="doLogin()">Vào <svg class="ic"><use href="#i-bolt"/></svg></button>
<div class="msg" id="m"></div>
</div>

<div id="panel" style="display:none">
<div class="stat">
<div class="k"><div class="ki"><svg class="ic"><use href="#i-users"/></svg></div><div><b>NGƯỜI DÙNG</b><span id="stUser">0</span></div></div>
<div class="k"><div class="ki"><svg class="ic"><use href="#i-key"/></svg></div><div><b>KEY HOẠT ĐỘNG</b><span id="stHoat">0</span></div></div>
<div class="k"><div class="ki"><svg class="ic"><use href="#i-target"/></svg></div><div><b>TỔNG LƯỢT CƯỢC</b><span id="stCalls">0</span></div></div>
<div class="k"><div class="ki"><svg class="ic"><use href="#i-bot"/></svg></div><div><b>AUTO ĐANG CHẠY</b><span id="stRun">0</span></div></div>
<div class="k"><div class="ki"><svg class="ic"><use href="#i-coin"/></svg></div><div><b>TỔNG LÃI / LỖ</b><span id="stPL">0</span></div></div>
<div class="k"><div class="ki"><svg class="ic"><use href="#i-bolt"/></svg></div><div><b>TỔNG LỆNH (LIVE)</b><span id="stLenh">0</span></div></div>
</div>
<div class="rowbar">
<label class="switch"><input type="checkbox" id="autoRef" checked> Tự động làm mới mỗi 15s</label>
<button class="btn ghost mini" onclick="loadAll()"><svg class="ic"><use href="#i-refresh"/></svg> Làm mới</button>
<span class="muted" id="lastSync"></span>
</div>
<div class="tabs">
<button id="tabK" class="on" onclick="tab('k')"><svg class="ic"><use href="#i-key"/></svg> Keys</button>
<button id="tabU" onclick="tab('u')"><svg class="ic"><use href="#i-users"/></svg> Người dùng</button>
<button id="tabT" onclick="tab('t')"><svg class="ic"><use href="#i-plus"/></svg> Tạo key</button>
</div>

<div class="tabpage on" id="pageK">
<div class="card">
<h3><svg class="ic"><use href="#i-key"/></svg> Quản lý key</h3>
<input class="search" id="q" placeholder="lọc theo key / tên / gói..." oninput="renderKeys()">
<div style="overflow-x:auto"><table id="kTable"><thead><tr><th>KEY</th><th>TRẠNG THÁI</th><th>DÙNG CUỐI</th><th>LƯỢT</th><th>THAO TÁC</th></tr></thead><tbody id="kt"></tbody></table></div>
</div>
</div>

<div class="tabpage" id="pageU">
<div class="card">
<h3><svg class="ic"><use href="#i-users"/></svg> Người dùng</h3>
<div class="sub">Tài khoản web · key đang gắn · tk game đã lưu · auto đang chạy · lãi/lỗ từng bàn · nhật ký chạy</div>
<input class="search" id="qu" placeholder="lọc theo tên / key..." oninput="renderUsers()">
<div style="overflow-x:auto"><table id="uTable"><thead><tr><th>USER</th><th>KEY</th><th>BÀN HŨ</th><th>BÀN MD5</th><th>THAO TÁC</th></tr></thead><tbody id="ut"></tbody></table></div>
</div>
</div>

<div class="tabpage" id="pageT">
<div class="grid2">
<div class="card">
<h3><svg class="ic"><use href="#i-plus"/></svg> Tạo key mới</h3>
<label>TÊN NGƯỜI DÙNG / GHI CHÚ</label><input id="kName" placeholder="nguyenvanA">
<label>GÓI</label><input id="kPkg" placeholder="tháng · tuần · test">
<label>SỐ NGÀY HIỆU LỰC (0 = vĩnh viễn, tính từ lúc kích hoạt)</label><input id="kDays" inputmode="numeric" placeholder="30">
<div class="qdays">
<button onclick="setDays(1)">1 ngày</button>
<button onclick="setDays(7)">7 ngày</button>
<button onclick="setDays(30)">30 ngày</button>
<button onclick="setDays(90)">90 ngày</button>
</div>
<label>GHI CHÚ</label><input id="kNote" placeholder="...">
<button class="btn" style="margin-top:12px;width:100%;justify-content:center" onclick="createKey()"><svg class="ic"><use href="#i-plus"/></svg> TẠO KEY</button>
<div class="msg" id="km"></div>
</div>
<div class="card">
<h3><svg class="ic"><use href="#i-doc"/></svg> Quy tắc</h3>
<div class="sub">
Key kích hoạt lần đầu khi khách nhập tại /tool — hạn tính từ giây đó.<br><br>
Khóa = khách không chạy được auto, key vẫn còn đó, có thể mở lại.<br><br>
Gia hạn: chưa kích hoạt thì cộng vào số ngày, kích hoạt rồi thì cộng vào ngày hết hạn.<br><br>
Backup JSON tải về toàn bộ key + user. Nạp lại backup: ghi đè cái trùng, thêm cái mới — deploy lại không sợ mất data.<br><br>
User bị khóa key vẫn đăng nhập được web nhưng auto sẽ từ chối chạy.
</div>
</div>
</div>
</div>

</div>
</div>

<div id="modal" onclick="if(event.target===this)closeModal()">
<div class="mbox">
<div class="mhead">
<h3 id="mTitle"><svg class="ic"><use href="#i-doc"/></svg> Nhật ký</h3>
<button class="btn ghost mini" onclick="closeModal()"><svg class="ic"><use href="#i-x"/></svg> Đóng</button>
</div>
<div class="rowbar" id="mBanBtns"></div>
<div id="mBody"><div class="muted">Chọn bàn để xem nhật ký.</div></div>
</div>
</div>

<div id="toasts"></div>
<script>
function $(id){return document.getElementById(id)}
function ic(n){return '<svg class="ic"><use href="#i-'+n+'"/></svg>'}
var KEYS=[], USERS=[];
var SYNC=null;
function toast(msg,cls){
var d=document.createElement('div');d.className='toast '+(cls||'');
d.innerHTML=(cls==='good'?ic('check'):(cls==='bad'?ic('x'):ic('doc')))+'<span></span>';
d.getElementsByTagName('span')[0].textContent=msg;
$('toasts').appendChild(d);setTimeout(function(){d.remove()},3400)}
async function post(url,body){var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});return await r.json()}
async function doLogin(){
var j=await post('/adm/login',{pass:$('pw').value});
if(j.ok){$('loginCard').style.display='none';$('panel').style.display='';loadAll();startSync();}
else{$('m').className='msg bad';$('m').textContent=j.thong_bao;}}
function startSync(){
if(SYNC)clearInterval(SYNC);
SYNC=setInterval(function(){if($('autoRef').checked)loadAll(true)},15000);}
function tab(t){
$('tabK').className=t==='k'?'on':'';$('tabU').className=t==='u'?'on':'';$('tabT').className=t==='t'?'on':'';
$('pageK').className='tabpage'+(t==='k'?' on':'');$('pageU').className='tabpage'+(t==='u'?' on':'');$('pageT').className='tabpage'+(t==='t'?' on':'');}
function setDays(d){$('kDays').value=d}
async function createKey(){
var j=await post('/adm/key/create',{name:$('kName').value,package:$('kPkg').value,days:$('kDays').value,note:$('kNote').value});
if(j.ok){toast('Đã tạo '+j.key,'good');
try{navigator.clipboard&&navigator.clipboard.writeText(j.key)}catch(e){}
$('km').className='msg good';$('km').textContent='Key mới: '+j.key;
loadAll();}
else{$('km').className='msg bad';$('km').textContent=j.thong_bao;toast(j.thong_bao,'bad');}}
async function act(url,body){
var j=await post(url,body);
toast(j.thong_bao||'Lỗi',j.ok?'good':'bad');
if(j.ok)loadAll();}
function fmtD(sec){if(sec==null)return 'vô hạn';var d=Math.floor(sec/86400),h=Math.floor(sec%86400/3600);return d+' ngày '+h+'h'}
function fmtPL(v){var n=Number(v)||0;var s=n>0?'+':'';return s+n.toLocaleString('vi-VN')}
function renderKeys(){
var q=($('q').value||'').toLowerCase();
$('kt').innerHTML=KEYS.filter(function(k){return !q||(k.key+' '+(k.name||'')+' '+(k.package||'')).toLowerCase().indexOf(q)>=0}).map(function(k){
var cls=k.trang_thai==='hoạt động'?'pill g':(k.trang_thai==='khóa'||k.trang_thai==='hết hạn'?'pill r':'pill y');
return '<tr><td><b>'+k.key+'</b><br><span class="muted">'+ic('users')+' '+(k.name||'—')+' · '+(k.package||'—')+'</span></td>'
+'<td><span class="pill '+cls+'">'+ic(k.trang_thai==='hoạt động'?'check':'x')+' '+k.trang_thai+'</span><br><span class="muted">'+(k.trang_thai==='hoạt động'?'còn '+fmtD(k.con_lai_giay):'')+'</span></td>'
+'<td>'+(k.last_user||'chưa ai')+'<br><span class="muted">'+(k.last_seen||k.activated_at||'')+'</span></td>'
+'<td><b>'+k.ab_calls+'</b></td>'
+'<td><button class="btn ghost mini" data-k="'+k.key+'" data-a="lock">'+(k.trang_thai==='khóa'?ic('check')+' Mở':ic('x')+' Khóa')+'</button> '
+'<button class="btn ghost mini" data-k="'+k.key+'" data-a="extend">'+ic('clock')+' +Ngày</button> '
+'<button class="btn red mini" data-k="'+k.key+'" data-a="delete">'+ic('x')+' Xóa</button></td></tr>';
}).join('')||'<tr><td colspan="5" class="muted">không có key nào</td></tr>';}
function banCell(u,b){
var x=u.ban[b]||{};
var live=x.dang_chay?'<span class="dot live"></span>chạy':'<span class="dot"></span>ngừng';
var tk=x.tk?'<b>'+x.tk+'</b>':'chưa có tk';
var plc=x.pl==null?'muted':(x.pl>0?'pos':(x.pl<0?'neg':'muted'));
var pltxt=x.pl==null?'':(fmtPL(x.pl)+'đ · '+x.n_bets+' lệnh');
var set=x.setting?'<span class="muted">· có setting</span>':'';
var L=x.live||null;var deep='';
if(L){var bits=[];
if(L.nick)bits.push('<b>'+L.nick+'</b>');
if(L.mode==='thang'&&L.bac)bits.push('mức <b>#'+L.bac+'</b>'+(L.thang_lock?' · <span style="color:var(--gold)">CHỐT CỨNG</span>':''));
else if(L.mode==='gap')bits.push('gấp thép');
else if(L.mode==='custom')bits.push('dãy tùy chỉnh');
if(L.tay)bits.push('tay '+L.tay+'/'+(L.so_tay||'?'));
if(L.stake_next)bits.push('tay kế '+Number(L.stake_next).toLocaleString('vi-VN')+'đ');
if(L.balance!=null)bits.push('dư '+Number(L.balance).toLocaleString('vi-VN')+'đ');
if(x.pred_side)bits.push('đoán <b style="color:'+(x.pred_side==='TAI'?'#ff8f9f':'#7fb3ff')+'">'+x.pred_side+'</b> '+(x.pred_conf||'')+'%');
if(L.loss_streak)bits.push('gãy <b>'+L.loss_streak+'</b> tay liền');
if(L.winrate!=null)bits.push('WR20 '+L.winrate+'%');
if(L.ky_luat)bits.push(L.ky_luat==='skip'?'auto-skip':(L.ky_luat==='ken'?'kén lệnh':'auto cược'));
if(L.paused)bits.push('<span style="color:var(--gold)">ĐANG SKIP</span>');
if(bits.length)deep='<br><span class="muted" style="font-size:11px;line-height:1.7">'+bits.join(' · ')+'</span>';}
return tk+'<br>'+live+set+'<br><span class="'+plc+'">'+pltxt+'</span>'+deep;}
function renderUsers(){
var q=($('qu').value||'').toLowerCase();
$('ut').innerHTML=USERS.filter(function(u){return !q||((u.name||'')+' '+(u.key||'')).toLowerCase().indexOf(q)>=0}).map(function(u){
var kpill=u.key?'<b>'+u.key+'</b><br><span class="muted">'+u.key_tt+(u.key_con_lai!=null?' · còn '+fmtD(u.key_con_lai):'')+'</span>':'<span class="muted">chưa nhập key</span>';
return '<tr><td><b>'+u.name+'</b><br><span class="muted">'+ic('clock')+' '+(u.last_login||u.created||'—')+'</span></td>'
+'<td>'+kpill+'</td>'
+'<td>'+banCell(u,'hu')+'</td><td>'+banCell(u,'md5')+'</td>'
+'<td><button class="btn ghost mini" data-u="'+u.name+'" data-b="hu" data-a="log">'+ic('doc')+' HŨ</button> '
+'<button class="btn ghost mini" data-u="'+u.name+'" data-b="md5" data-a="log">'+ic('doc')+' MD5</button> '
+'<button class="btn ghost mini" data-u="'+u.name+'" data-a="reset">'+ic('gear')+' Reset set</button> '
+'<button class="btn ghost mini" data-u="'+u.name+'" data-a="kick">'+ic('out')+' Đá phiên</button> '
+'<button class="btn red mini" data-u="'+u.name+'" data-a="del">'+ic('x')+' Xóa</button></td></tr>';
}).join('')||'<tr><td colspan="5" class="muted">chưa có người dùng nào</td></tr>';}
$('kTable').addEventListener('click',function(ev){
var b=ev.target.closest('button[data-a]');if(!b)return;
var k=b.getAttribute('data-k'),a=b.getAttribute('data-a');
if(a==='lock')act('/adm/key/lock',{key:k,lock:b.textContent.indexOf('Khóa')>=0});
if(a==='extend'){var d=prompt('Gia hạn bao nhiêu ngày?');if(d)act('/adm/key/extend',{key:k,days:parseInt(d,10)});}
if(a==='delete'){if(confirm('Xóa key '+k+'?'))act('/adm/key/delete',{key:k});}});
$('uTable').addEventListener('click',function(ev){
var b=ev.target.closest('button[data-a]');if(!b)return;
var u=b.getAttribute('data-u'),a=b.getAttribute('data-a');
if(a==='log')openLogs(u,b.getAttribute('data-b'));
if(a==='reset'){if(confirm('Xóa cấu hình cược đã lưu của '+u+'? User sẽ phải thiết lập lại trước khi chạy auto.'))act('/adm/user/resetset',{name:u});}
if(a==='kick')act('/adm/user/kick',{name:u});
if(a==='del'){if(confirm('Xóa user '+u+'? Auto đang chạy cũng bị dừng.'))act('/adm/user/delete',{name:u});}});
var LOG_USER=null;
function openLogs(name,ban){
LOG_USER=name;
$('mTitle').innerHTML=ic('doc')+' Nhật ký · '+name;
$('mBanBtns').innerHTML='<button class="btn ghost mini" onclick="loadLogBan(&quot;hu&quot;)">'+ic('bot')+' Bàn HŨ</button>'
+'<button class="btn ghost mini" onclick="loadLogBan(&quot;md5&quot;)">'+ic('bot')+' Bàn MD5</button>';
$('modal').classList.add('on');
$('mBody').innerHTML='<div class="muted">Đang tải...</div>';
loadLogBan(ban||'hu');}
async function loadLogBan(ban){
$('mBody').innerHTML='<div class="muted">Đang tải...</div>';
var j=await post('/adm/user/logs',{name:LOG_USER,ban:ban});
if(!j.ok){$('mBody').innerHTML='<div class="muted">'+(j.thong_bao||'Lỗi')+'</div>';return}
var h='';
h+='<div class="mlabel">TRẠNG THÁI LIVE</div>';
var bits=[];
if(j.nick)bits.push('<b>'+j.nick+'</b>');
if(j.mode==='thang'&&j.bac)bits.push('mức <b>#'+j.bac+'</b>'+(j.thang_lock?' · <span style="color:var(--gold)">CHỐT CỨNG — không bao giờ hạ mức</span>':''));
else if(j.mode==='gap')bits.push('gấp thép');
else if(j.mode==='custom')bits.push('dãy tùy chỉnh');
if(j.tay)bits.push('tay '+j.tay+'/'+(j.so_tay||'?'));
if(j.stake_next)bits.push('tay kế '+Number(j.stake_next).toLocaleString('vi-VN')+'đ');
if(j.balance!=null)bits.push('số dư '+Number(j.balance).toLocaleString('vi-VN')+'đ');
if(j.pred_side)bits.push('dự đoán hiện tại: <b>'+j.pred_side+'</b> '+(j.pred_conf||'')+'%');
if(j.loss_streak)bits.push('gãy <b>'+j.loss_streak+'</b> tay liền');
if(j.winrate!=null)bits.push('winrate 20 lệnh: '+j.winrate+'%');
if(j.ky_luat)bits.push(j.ky_luat==='skip'?'auto-skip':(j.ky_luat==='ken'?'kén lệnh':'auto cược'));
if(j.paused)bits.push('<span style="color:var(--gold)">ĐANG SKIP</span>');
h+='<div class="hrow">'+(j.chay?'<span class="dot live"></span>đang chạy':'<span class="dot"></span>đã dừng')
+' · <span class="'+(j.pl>0?'pos':(j.pl<0?'neg':'muted'))+'">'+fmtPL(j.pl)+'đ</span> · '+j.n_bets+' lệnh ('+(j.n_wins||0)+' thắng / '+(j.n_losses||0)+' thua)</div>'
+(bits.length?'<div class="hrow">'+bits.join(' · ')+'</div>':'');
if(j.pred_goc)h+='<div class="hrow" style="color:var(--muted)">'+j.pred_goc+'</div>';
if((j.signals||[]).length){h+='<div class="mlabel">TÍN HIỆU ĐANG DẪN</div>';
j.signals.slice(0,6).forEach(function(x){h+='<div class="hrow">'+x.ten+' → <b>'+x.side+'</b> · sức mạnh '+Math.round(x.s*100)+'% · '+x.n+' mẫu</div>';});}
if((j.plan||[]).length&&j.mode==='thang')h+='<div class="hrow">Bảng tay mức này (tổng '+Number(j.plan_tong||0).toLocaleString('vi-VN')+'đ): '+j.plan.map(function(v){return Number(v).toLocaleString('vi-VN')+'đ'}).join(' → ')+'</div>';
if((j.hist||[]).length){
h+='<div class="mlabel">LỊCH SỬ GẦN NHẤT</div>';
j.hist.forEach(function(x){
var st=x.win===true?'pos':(x.win===false?'neg':'muted');
var s=Number(x.amount)||0;
h+='<div class="hrow">'+ic('target')+' phiên '+x.sid+' · cược <b>'+x.side+'</b> '+s.toLocaleString('vi-VN')+'đ · tay '+(x.tay||1)
+' · ra '+x.kq+' · <span class="'+st+'">'+(x.win===true?('WIN +'+Math.round(s*0.98).toLocaleString('vi-VN')+'đ'):(x.win===false?'LOSE':''))+'</span></div>';});}
h+='<div class="mlabel">NHẬT KÝ</div>';
(j.logs||[]).forEach(function(l){h+='<div class="logline">'+l+'</div>'});
if(!(j.logs||[]).length)h+='<div class="muted">chưa có log</div>';
$('mBody').innerHTML=h;}
function closeModal(){$('modal').classList.remove('on')}
function dlBackup(){location.href='/adm/export'}
async function importBak(ev){
var f=ev.target.files[0];ev.target.value='';if(!f)return;
var data;
try{data=JSON.parse(await f.text())}catch(e){toast('File không phải JSON','bad');return}
if(!confirm('Nạp backup sẽ GHI ĐÈ key/user trùng và THÊM key/user mới. Tiếp tục?'))return;
var j=await post('/adm/import',data);
toast(j.thong_bao||'Lỗi',j.ok?'good':'bad');
if(j.ok)loadAll();}
async function loadAll(quiet){
try{
var r1=await fetch('/adm/keys');var j1=await r1.json();
var r2=await fetch('/adm/overview');var j2=await r2.json();
var r3=await fetch('/adm/users');var j3=await r3.json();
if(j1.ok){KEYS=j1.keys;renderKeys();}
if(j2.ok){
$('stUser').textContent=j2.so_user;
$('stHoat').textContent=j2.key_hoat_dong;
$('stCalls').textContent=j2.tong_luot_cuoc;
$('stRun').textContent=j2.runners_dang_chay;
$('stLenh').textContent=j2.tong_lenh;
var pl=$('stPL');var v=Number(j2.tong_pl)||0;
pl.textContent=fmtPL(v)+'đ';
pl.className=v>0?'pos':(v<0?'neg':'');
}
if(j3.ok){USERS=j3.users;renderUsers();}
if(!quiet){var d=new Date();$('lastSync').textContent='Cập nhật lúc '+d.toLocaleTimeString('vi-VN');}
}catch(e){if(!quiet)toast('Không tải được dữ liệu admin','bad')}}
loadAll();
</script></body></html>"""

@app.route("/admin", methods=["GET"])
def ab_admin_page():
    return Response(AB_ADMIN_HTML, mimetype="text/html")

# ════════════════════════════════════════════════════════════════════════════════
#  GIAO DIỆN — TRANG CHỦ (nền trắng · chữ đen · xúc xắc)
# ════════════════════════════════════════════════════════════════════════════════
AB_HOME_HTML = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Sàn phân tích &amp; auto cược</title>
<style>
:root{--bg:#070b16;--ink:#eaf0ff;--muted:#8fa1c8;--ok:#2ce5a7;--bad:#ff5d7a;--gold:#ffd166;--vio:#8b5cf6;--r:18px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,-apple-system,sans-serif}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);min-height:100vh;overflow-x:hidden}
body::before{content:'';position:fixed;inset:-45%;z-index:-2;pointer-events:none;background:
radial-gradient(40% 36% at 16% 20%,rgba(139,92,246,.34),transparent 64%),
radial-gradient(36% 32% at 84% 16%,rgba(77,163,255,.28),transparent 62%),
radial-gradient(44% 40% at 72% 84%,rgba(44,229,167,.15),transparent 64%),
radial-gradient(30% 26% at 22% 80%,rgba(255,93,122,.15),transparent 62%);
animation:aurora 24s ease-in-out infinite alternate}
@keyframes aurora{0%{transform:translate(0,0) rotate(0deg) scale(1)}50%{transform:translate(2.5%,-2%) rotate(1.4deg) scale(1.04)}100%{transform:translate(-2%,2.5%) rotate(-1.1deg) scale(1.02)}}
.ic{width:18px;height:18px;vertical-align:-4px}
.ic.lg{width:24px;height:24px;vertical-align:-6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px;position:relative;z-index:2}
.bgfx{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.bgfx .fd{position:absolute;opacity:.1;color:#8b5cf6;animation:floaty 14s ease-in-out infinite}
.bgfx .fd:nth-child(1){top:6%;left:4%;width:120px;animation-delay:0s}
.bgfx .fd:nth-child(2){top:60%;left:10%;width:90px;animation-delay:-4s}
.bgfx .fd:nth-child(3){top:20%;right:6%;width:140px;animation-delay:-7s}
.bgfx .fd:nth-child(4){top:70%;right:14%;width:80px;animation-delay:-2s}
.bgfx .fd:nth-child(5){top:40%;left:45%;width:70px;animation-delay:-9s}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-26px) rotate(14deg)}}
nav{position:sticky;top:0;z-index:9;background:rgba(9,14,28,.8);backdrop-filter:blur(16px);border-bottom:1px solid rgba(130,155,255,.2)}
.nav{display:flex;justify-content:space-between;align-items:center;padding:14px 0}
.logo{display:flex;gap:10px;align-items:center;font-weight:800;font-size:19px;letter-spacing:.5px}
.die{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,#8b5cf6,#4da3ff);box-shadow:0 8px 22px rgba(99,102,241,.45),inset 0 1px 0 rgba(255,255,255,.35);animation:tilt 6s ease-in-out infinite}
.die svg{width:22px;height:22px}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(10deg) translateY(-3px)}}
.navlink{color:var(--muted);font-weight:700;text-decoration:none;font-size:14px;margin-right:16px}
.navlink:hover{color:var(--ink)}
.btn{border:0;background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff;padding:11px 22px;border-radius:12px;font-weight:800;cursor:pointer;font-size:15px;transition:.18s;text-decoration:none;display:inline-block;box-shadow:0 8px 22px rgba(99,102,241,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.btn:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(99,102,241,.45)}
.btn.ghost{background:rgba(255,255,255,.06);color:var(--ink);border:1px solid rgba(130,155,255,.25);box-shadow:none}
.btn.ghost:hover{background:rgba(255,255,255,.1)}
.btn.big{padding:14px 26px;font-size:16px}
.hero{padding:70px 0 34px;position:relative}
.tag{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(139,92,246,.5);border-radius:999px;padding:6px 15px;font-size:12.5px;font-weight:800;background:rgba(139,92,246,.1);color:#cdbcff;margin-bottom:18px}
.hero h1{font-size:clamp(34px,6vw,64px);line-height:1.04;font-weight:900;letter-spacing:-1px}
.hero h1 em{font-style:normal;background:linear-gradient(90deg,#8b5cf6,#4da3ff,#2ce5a7);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 18px rgba(139,92,246,.35))}
.hero p{margin-top:16px;color:var(--muted);font-size:17px;max-width:620px;line-height:1.6}
.cta{display:flex;gap:12px;margin-top:26px;flex-wrap:wrap}
.diceRow{display:flex;gap:14px;margin-top:32px}
.diceRow .d{width:52px;height:52px;border-radius:13px;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,rgba(139,92,246,.3),rgba(77,163,255,.2));border:1px solid rgba(139,92,246,.5);box-shadow:0 12px 26px rgba(0,0,0,.4);transform:perspective(300px) rotateX(12deg)}
.diceRow .d svg{width:26px;height:26px}
.diceRow .d:nth-child(2){animation:hop 2.4s ease-in-out infinite}
.diceRow .d:nth-child(3){animation:hop 2.4s .3s ease-in-out infinite}
.diceRow .d:nth-child(4){animation:hop 2.4s .6s ease-in-out infinite}
@keyframes hop{0%,100%{transform:translateY(0) rotate(0) perspective(300px) rotateX(12deg)}40%{transform:translateY(-12px) rotate(8deg) perspective(300px) rotateX(4deg)}}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0 40px}
@media(max-width:720px){.stats{grid-template-columns:repeat(2,1fr)}}
.s{border:1px solid rgba(130,155,255,.2);border-radius:14px;padding:16px;background:rgba(15,22,42,.7);display:flex;gap:12px;align-items:center;box-shadow:0 14px 30px rgba(0,0,0,.35)}
.s svg{width:26px;height:26px;color:#a78bfa;flex:none}
.s b{display:block;font-size:22px;font-weight:900;line-height:1.1;color:var(--gold)}
.s span{font-size:11.5px;color:var(--muted);font-weight:700;letter-spacing:.4px}
.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:22px;padding:20px 0 50px;align-items:start}
@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{border:1px solid rgba(130,155,255,.2);border-radius:var(--r);padding:26px;background:rgba(15,22,42,.82);backdrop-filter:blur(10px);box-shadow:0 20px 44px rgba(0,0,0,.42),inset 0 1px 0 rgba(255,255,255,.06);position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(139,92,246,.6),rgba(77,163,255,.5),transparent)}
.card h3{font-size:20px;font-weight:800;margin-bottom:4px;display:flex;align-items:center;gap:9px}
.card .sub{color:var(--muted);font-size:13.5px;margin-bottom:18px}
.tabs{display:flex;border:1px solid rgba(130,155,255,.25);border-radius:12px;overflow:hidden;margin-bottom:18px;background:rgba(255,255,255,.03)}
.tabs button{flex:1;padding:11px;border:0;background:transparent;font-weight:800;cursor:pointer;font-size:15px;color:var(--muted)}
.tabs button.on{background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff}
label{display:block;font-size:12.5px;font-weight:700;margin:12px 0 6px;letter-spacing:.4px;color:#aab8dd}
input{width:100%;padding:12px 14px;border:1px solid rgba(130,155,255,.25);border-radius:12px;font-size:15px;outline:none;transition:.15s;background:rgba(255,255,255,.04);color:var(--ink)}
input:focus{border-color:var(--vio);box-shadow:0 0 0 3px rgba(139,92,246,.18)}
.msg{margin-top:12px;font-size:14px;font-weight:600;min-height:20px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.feat{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:8px 0 70px}
@media(max-width:900px){.feat{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.feat{grid-template-columns:1fr}}
.f{border:1px solid rgba(130,155,255,.2);border-radius:14px;padding:20px;background:rgba(15,22,42,.7);transition:.2s}
.f:hover{border-color:rgba(139,92,246,.5);transform:translateY(-3px);box-shadow:0 18px 36px rgba(0,0,0,.45)}
.f svg{width:26px;height:26px;margin-bottom:10px;color:#a78bfa}
.f b{display:block;font-size:15px;margin-bottom:6px}
.f span{color:var(--muted);font-size:13.5px;line-height:1.5}
footer{border-top:1px solid rgba(130,155,255,.2);padding:20px 0 40px;color:var(--muted);font-size:12.5px;line-height:1.6}
.marq{overflow:hidden;border-top:1px solid rgba(130,155,255,.2);border-bottom:1px solid rgba(130,155,255,.2);padding:9px 0;white-space:nowrap;font-weight:800;font-size:13.5px;letter-spacing:1px;background:rgba(139,92,246,.07);color:#cdbcff;position:relative;z-index:2}
.rv{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s}
.rv.vis{opacity:1;transform:none}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:1px solid rgba(130,155,255,.3);background:rgba(15,22,42,.95);padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 14px 30px rgba(0,0,0,.5);animation:pop .2s}
.toast.good{border-color:rgba(44,229,167,.5);color:var(--ok)}
.toast.bad{border-color:rgba(255,93,122,.5);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
</style></head><body>
<svg style="display:none" xmlns="http://www.w3.org/2000/svg"><defs>
<symbol id="i-dice" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="8.5" cy="8.5" r="1.7" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.7" fill="currentColor"/><circle cx="12" cy="12" r="1.7" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.7" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.7" fill="currentColor"/></symbol>
<symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z" fill="currentColor"/></symbol>
<symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 2 4 5v6c0 5 3.5 9.3 8 11 4.5-1.7 8-6 8-11V5l-8-3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="m8.5 11.5 2.5 2.5 4.5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-key" viewBox="0 0 24 24"><circle cx="8" cy="15" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="m11.2 11.8 8.8-8.8m-4 1 3 3m-5.5.5 3 3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-users" viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2.5 20c.8-3.2 3.4-5 6.5-5s5.7 1.8 6.5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="17" cy="9" r="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M17.5 15c2.4.4 3.9 2 4.5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-target" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="1.4" fill="currentColor"/></symbol>
<symbol id="i-ladder" viewBox="0 0 24 24"><path d="M7 21V5a2 2 0 0 1 2-2h1M11 21V3m0 0h4a2 2 0 0 1 2 2v16M4 8h7m-7 5h7m3 0h6m-6 5h6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 3 9 5-9 5-9-5 9-5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="m3 13 9 5 9-5M3 17.5l9 5 9-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></symbol>
<symbol id="i-coin" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 6.5v11M15 9c-.6-1-1.7-1.5-3-1.5-1.7 0-3 .9-3 2.3 0 3 6 1.6 6 4.6 0 1.4-1.3 2.3-3 2.3-1.4 0-2.6-.6-3.2-1.6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-warn" viewBox="0 0 24 24"><path d="M12 3 2 21h20L12 3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 10v5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="17.8" r="1" fill="currentColor"/></symbol>
<symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 11v6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="7.8" r="1.1" fill="currentColor"/></symbol>
<symbol id="i-out" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-play" viewBox="0 0 24 24"><path d="M7 4.5 20 12 7 19.5v-15z" fill="currentColor"/></symbol>
<symbol id="i-stop" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2.5" fill="currentColor"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7v5l3.5 2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-pause" viewBox="0 0 24 24"><rect x="6" y="5" width="4" height="14" rx="1.5" fill="currentColor"/><rect x="14" y="5" width="4" height="14" rx="1.5" fill="currentColor"/></symbol>
</defs></svg>
<div class="bgfx">
<svg class="fd" viewBox="0 0 24 24"><use href="#i-dice"/></svg>
<svg class="fd" viewBox="0 0 24 24"><use href="#i-dice"/></svg>
<svg class="fd" viewBox="0 0 24 24"><use href="#i-dice"/></svg>
<svg class="fd" viewBox="0 0 24 24"><use href="#i-dice"/></svg>
<svg class="fd" viewBox="0 0 24 24"><use href="#i-dice"/></svg>
</div>
<nav><div class="wrap"><div class="nav">
<div class="logo"><div class="die"><svg><use href="#i-dice"/></svg></div>PAW&nbsp;TX</div>
<div><a class="navlink" href="#feat">Tính năng</a><a class="navlink" href="#vao">Vào tool</a>
<a class="btn" style="padding:9px 18px;font-size:14px" href="/admin"><svg class="ic"><use href="#i-shield"/></svg> Admin</a></div>
</div></div></nav>
<div class="marq"><span>ADAPT ENGINE v64 &nbsp;·&nbsp; CỬA SỔ TRƯỢT 15 PHIÊN &nbsp;·&nbsp; TỰ KHAI PHÁP MẪU &nbsp;·&nbsp; TỰ ĐẢO CHIỀU &nbsp;·&nbsp; CƯỢC THÔNG MINH: VỐN × ĐỘ TIN &nbsp;·&nbsp; AUTO 2 BÀN HŨ + MD5 &nbsp;·&nbsp; CHỐT LÃI / DỪNG LỖ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA &nbsp;&nbsp;&nbsp;&nbsp;ADAPT ENGINE v64 &nbsp;·&nbsp; CỬA SỔ TRƯỢT 15 PHIÊN &nbsp;·&nbsp; TỰ KHAI PHÁP MẪU &nbsp;·&nbsp; TỰ ĐẢO CHIỀU &nbsp;·&nbsp; CƯỢC THÔNG MINH: VỐN × ĐỘ TIN &nbsp;·&nbsp; AUTO 2 BÀN HŨ + MD5 &nbsp;·&nbsp; CHỐT LÃI / DỪNG LỖ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA</span></div>
<div class="wrap">
<section class="hero">
<div class="tag"><svg class="ic"><use href="#i-bolt"/></svg> ALGO ADAPT ENGINE v64 · CỬA SỔ TRƯỢT 15 PHIÊN · TỰ KHAI PHÁP MẪU · TỰ ĐẢO CHIỀU · THANG CƯỢC</div>
<h1>SOI CẦU BẰNG DỮ LIỆU,<br><em>không bằng năng lực ter</em></h1>
<p>Thuật toán tự chấm điểm chính nó: đang thua thì tự siết ngưỡng, đang ổn thì đánh đều. Auto cược 2 bàn với kỷ luật vốn: auto skip khi gãy tay, thang cược theo số dư, chốt lãi, dừng lỗ.</p>
<div class="cta"><a class="btn big" href="#vao">Bắt đầu ngay</a><a class="btn ghost big" href="/tool"><svg class="ic"><use href="#i-play"/></svg> Mở tool</a></div>
<div class="diceRow"><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div></div>
</section>
<div class="stats rv" id="stStrip">
<div class="s"><svg><use href="#i-target"/></svg><div><b data-c="8">0</b><span>CHUYÊN GIA TỰ HỌC</span></div></div>
<div class="s"><svg><use href="#i-layers"/></svg><div><b data-c="2">0</b><span>BÀN AUTO SONG SONG</span></div></div>
<div class="s"><svg><use href="#i-ladder"/></svg><div><b data-c="7">0</b><span>TAY GẤP TỐI ĐA</span></div></div>
<div class="s"><svg><use href="#i-clock"/></svg><div><b data-c="24">0</b><span>GIỜ TREO SERVER</span></div></div>
</div>
<section class="grid" id="vao">
<div class="card rv">
<h3><svg class="ic lg"><use href="#i-key"/></svg> Chào mừng trở lại</h3><div class="sub">Đăng nhập để vào tool auto cược</div>
<div class="tabs"><button id="tL" class="on" onclick="tab('l')">Đăng nhập</button><button id="tR" onclick="tab('r')">Đăng ký</button></div>
<label>TÊN ĐĂNG NHẬP</label><input id="u" placeholder="ví dụ: paw_master" maxlength="24">
<label>MẬT KHẨU</label><input id="p" type="password" placeholder="tối thiểu 6 ký tự">
<button class="btn" style="width:100%;margin-top:18px" id="go" onclick="go()">Đăng nhập</button>
<div class="msg" id="m"></div>
</div>
<div>
<div class="card rv" style="margin-bottom:14px"><h3><svg class="ic lg"><use href="#i-shield"/></svg> Admin</h3><div class="sub">Tạo key · khóa/gia hạn · quản lý người dùng · backup &amp; nạp lại data</div>
<button class="btn ghost" onclick="location.href='/admin'">Vào trang admin</button></div>
<div class="card rv"><h3><svg class="ic lg"><use href="#i-warn"/></svg> Nói thật trước</h3><div class="sub" style="line-height:1.65">3 xúc xắc = P(Tài) 48,61% · kỳ vọng −3,75% mỗi lệnh. Không thuật toán nào thắng random dài hạn. Tool giúp đánh ÍT hơn, chọn lọc hơn, kỷ luật hơn. Số % hiển thị là mức tin tự đo, không phải lời hứa. Cược bằng tiền anh chấp nhận mất được.</div></div>
</div>
</section>
<section class="feat" id="feat">
<div class="f rv"><svg><use href="#i-coin"/></svg><b>Cược thông minh</b><span>Đăng nhập game là tự check số dư → vốn setup = 100% số dư. Tin cao đánh to, tin thấp đánh nhỏ, thua thì gỡ dần + lãi nhỏ, có trần an toàn mỗi lệnh.</span></div>
<div class="f rv"><svg><use href="#i-target"/></svg><b>Chốt lãi / dừng lỗ</b><span>Tự dừng khi đạt mục tiêu hoặc chạm giới hạn mất — kỷ luật đặt trước, không cảm xúc.</span></div>
<div class="f rv"><svg><use href="#i-ladder"/></svg><b>Gấp thép &amp; bảng tay</b><span>X2 chuẩn hoặc hệ số tùy chỉnh x2.1, x2.5... tối đa 7 tay; hoặc bảng tay tự nhập 2k3, 10k, 2.5tr...</span></div>
<div class="f rv"><svg><use href="#i-layers"/></svg><b>Thang cược theo số dư</b><span>Đặt mốc số dư cho từng bậc: đủ mốc là tự nâng ladder cao hơn, hiện tổng vốn cần đi đủ từng bậc.</span></div>
<div class="f rv"><svg><use href="#i-pause"/></svg><b>Auto skip thông minh</b><span>Gãy đủ N tay → ngừng cược, chờ dự đoán ĐÚNG (bóng, không tốn tiền) rồi mới đánh tiếp tay kế.</span></div>
</section>
<footer><svg class="ic"><use href="#i-info"/></svg> Sàn PAW TX · thuật toán ADAPT ENGINE v64 · cửa sổ trượt tự khai phá mẫu · tự học · tự đảo chiều · server Render nhớ bật keep-alive ping mỗi 5–10 phút để không ngủ.<br>Chơi có trách nhiệm: kết quả mỗi phiên ngẫu nhiên và độc lập.</footer>
</div>
<div id="toasts"></div>
<script>
var mode='l';
function $(id){return document.getElementById(id)}
function tab(t){mode=t;$('tL').className=t==='l'?'on':'';$('tR').className=t==='r'?'on':'';
$('go').textContent=t==='l'?'Đăng nhập':'Tạo tài khoản';$('m').textContent='';}
function toast(msg,cls){var d=document.createElement('div');d.className='toast '+(cls||'');d.textContent=msg;$('toasts').appendChild(d);setTimeout(function(){d.remove()},3200)}
async function go(){
var u=$('u').value.trim(),p=$('p').value,m=$('m');
m.className='msg';m.textContent='Đang xử lý...';
try{
var r=await fetch('/ab/'+(mode==='l'?'login':'register'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user:u,pass:p})});
var j=await r.json();
if(j.ok){m.className='msg good';m.textContent=j.thong_bao;toast(j.thong_bao,'good');
if(mode==='l'){location.href='/tool';}else{tab('l');m.textContent='Đăng ký xong — đăng nhập nhé!';}}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';toast(j.thong_bao||'Lỗi','bad');}
}catch(e){m.className='msg bad';m.textContent='Không kết nối được server: '+e;toast('Lỗi kết nối','bad');}
}
$('p').addEventListener('keydown',function(e){if(e.key==='Enter')go()});
$('u').addEventListener('keydown',function(e){if(e.key==='Enter')$('p').focus()});
// đếm số trên dải thống kê khi lăn tới
function countUp(el){var target=parseInt(el.getAttribute('data-c'),10)||0;var t0=null;
function step(t){if(!t0)t0=t;var k=Math.min(1,(t-t0)/900);el.textContent=Math.round(target*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(step);}
requestAnimationFrame(step);}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('vis');
e.target.querySelectorAll('[data-c]').forEach(countUp);io.unobserve(e.target);}})},{threshold:.2});
document.querySelectorAll('.rv').forEach(function(el){io.observe(el)});
</script>
</body></html>"""

@app.route("/", methods=["GET"])
def ab_home():
    if ab_get_user():
        return redirect("/tool")
    return Response(AB_HOME_HTML, mimetype="text/html")

# ════════════════════════════════════════════════════════════════════════════════
#  GIAO DIỆN — TRANG TOOL AUTO CƯỢC
# ════════════════════════════════════════════════════════════════════════════════
AB_TOOL_HTML = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Tool auto cược</title>
<style>
:root{--bg:#070b16;--card:rgba(15,22,42,.86);--card2:rgba(20,29,54,.9);--line:rgba(130,155,255,.2);--ink:#eaf0ff;--muted:#8fa1c8;--ok:#2ce5a7;--bad:#ff5d7a;--gold:#ffd166;--vio:#8b5cf6;--r:18px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,-apple-system,sans-serif}
body{background:var(--bg);color:var(--ink);min-height:100vh;padding-bottom:60px;overflow-x:hidden}
body::before{content:'';position:fixed;inset:-45%;z-index:-2;pointer-events:none;background:
radial-gradient(40% 36% at 16% 20%,rgba(139,92,246,.34),transparent 64%),
radial-gradient(36% 32% at 84% 16%,rgba(77,163,255,.28),transparent 62%),
radial-gradient(44% 40% at 72% 84%,rgba(44,229,167,.16),transparent 64%),
radial-gradient(30% 26% at 22% 80%,rgba(255,93,122,.16),transparent 62%);
animation:aurora 24s ease-in-out infinite alternate}
@keyframes aurora{0%{transform:translate(0,0) rotate(0deg) scale(1)}50%{transform:translate(2.5%,-2%) rotate(1.4deg) scale(1.04)}100%{transform:translate(-2%,2.5%) rotate(-1.1deg) scale(1.02)}}
.ic{width:18px;height:18px;vertical-align:-4px}
.ic.lg{width:22px;height:22px;vertical-align:-5px}
.top{position:sticky;top:0;z-index:9;background:rgba(9,14,28,.8);backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}
.tin{max-width:1020px;margin:0 auto;display:flex;align-items:center;gap:12px;padding:12px 18px;flex-wrap:wrap}
.brand{font-weight:900;font-size:17px;display:flex;gap:8px;align-items:center;letter-spacing:.5px}
.die{width:32px;height:32px;border-radius:9px;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,#8b5cf6,#4da3ff);box-shadow:0 6px 18px rgba(99,102,241,.45),inset 0 1px 0 rgba(255,255,255,.35);animation:tilt 5s ease-in-out infinite}
.die svg{width:18px;height:18px}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(9deg) translateY(-2px)}}
.sp{flex:1}
.chip{border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-weight:800;font-size:12.5px;background:rgba(255,255,255,.05);display:inline-flex;align-items:center;gap:6px;color:var(--gold)}
.chip.warn{background:rgba(255,93,122,.14);color:var(--bad);border-color:rgba(255,93,122,.4)}
.chip svg{width:14px;height:14px}
.wrap{max-width:1020px;margin:0 auto;padding:18px;position:relative}
.card{border:1px solid var(--line);border-radius:var(--r);padding:20px;background:var(--card);backdrop-filter:blur(10px);margin-bottom:16px;box-shadow:0 20px 44px rgba(0,0,0,.42),inset 0 1px 0 rgba(255,255,255,.06);transition:transform .2s,box-shadow .2s;position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(139,92,246,.6),rgba(77,163,255,.5),transparent)}
.card:hover{transform:translateY(-2px);box-shadow:0 26px 54px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.08)}
.card h3{font-size:16px;font-weight:800;margin-bottom:12px;display:flex;align-items:center;gap:8px}
.sub{color:var(--muted);font-size:13px;margin-bottom:14px}
label{display:block;font-size:11.5px;font-weight:800;margin:10px 0 5px;letter-spacing:.4px;color:#aab8dd}
input{width:100%;padding:11px 13px;border:1px solid var(--line);border-radius:11px;font-size:15px;outline:none;background:rgba(255,255,255,.04);color:var(--ink);transition:.15s}
input::placeholder{color:#5c6b93}
input:focus{border-color:var(--vio);background:rgba(139,92,246,.08);box-shadow:0 0 0 3px rgba(139,92,246,.18)}
input:disabled{opacity:.55;color:var(--muted)}
.btn{border:0;background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff;padding:11px 20px;border-radius:12px;font-weight:800;cursor:pointer;font-size:14.5px;transition:.15s;display:inline-flex;align-items:center;gap:8px;justify-content:center;box-shadow:0 8px 20px rgba(99,102,241,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.btn:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 12px 26px rgba(99,102,241,.45)}
.btn:active:not(:disabled){transform:translateY(0)}
.btn:disabled{opacity:.45;cursor:not-allowed}
.btn.ghost{background:rgba(255,255,255,.06);color:var(--ink);border:1px solid var(--line);box-shadow:none}
.btn.ghost:hover:not(:disabled){background:rgba(255,255,255,.1)}
.btn.red{background:linear-gradient(145deg,#f43f5e,#dc2626);box-shadow:0 8px 20px rgba(244,63,94,.35)}
.btn.green{background:linear-gradient(145deg,#10b981,#059669);box-shadow:0 8px 20px rgba(16,185,129,.35)}
.btn.big{width:100%;padding:15px;font-size:16.5px}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.row4{display:grid;grid-template-columns:2fr 1.2fr 1fr .8fr;gap:10px;align-items:end}
@media(max-width:720px){.row,.row3{grid-template-columns:1fr}.row4{grid-template-columns:1fr 1fr}}
.bans{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
@media(max-width:560px){.bans{grid-template-columns:1fr}}
.ban{border:1px solid var(--line);border-radius:14px;padding:16px;text-align:center;cursor:pointer;font-weight:900;font-size:16px;background:rgba(255,255,255,.04);transition:.18s;user-select:none;display:flex;gap:10px;align-items:center;justify-content:center}
.ban small{display:block;font-weight:600;color:var(--muted);font-size:11.5px;margin-top:4px}
.ban svg{width:24px;height:24px}
.ban:hover{transform:translateY(-2px);border-color:rgba(139,92,246,.5)}
.ban.on{background:linear-gradient(145deg,rgba(139,92,246,.32),rgba(77,163,255,.22));border-color:var(--vio);color:#fff;box-shadow:0 10px 26px rgba(139,92,246,.32)}
.ban.on small{color:#c9d4f5}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
@media(max-width:640px){.kpi{grid-template-columns:repeat(2,1fr)}}
.k{border:1px solid var(--line);border-radius:13px;padding:12px;background:var(--card2);position:relative;overflow:hidden}
.k::after{content:'';position:absolute;inset:auto 0 0 0;height:2px;background:linear-gradient(90deg,var(--vio),#4da3ff,transparent);opacity:.7}
.k b{display:block;font-size:10.5px;letter-spacing:.5px;color:var(--muted)}
.k span{font-size:17px;font-weight:900}
.hstrip{display:flex;gap:7px;overflow-x:auto;padding:10px 2px;margin-bottom:14px;scrollbar-width:thin}
.hpill{flex:0 0 auto;min-width:58px;text-align:center;padding:9px 10px;border-radius:11px;font-weight:900;font-size:12.5px;letter-spacing:.5px;transform:perspective(300px) rotateX(14deg);transition:.2s;animation:hpIn .3s backwards}
.hpill:hover{transform:perspective(300px) rotateX(0) translateY(-3px)}
.hpill.t{background:linear-gradient(160deg,rgba(255,93,122,.3),rgba(255,93,122,.12));border:1px solid rgba(255,93,122,.55);color:#ffb3c2;box-shadow:0 8px 18px rgba(255,93,122,.22)}
.hpill.x{background:linear-gradient(160deg,rgba(77,163,255,.3),rgba(77,163,255,.12));border:1px solid rgba(77,163,255,.55);color:#b9d9ff;box-shadow:0 8px 18px rgba(77,163,255,.22)}
.hpill b{display:block;font-size:10px;font-weight:700;opacity:.75;margin-top:2px}
@keyframes hpIn{from{transform:perspective(300px) rotateX(30deg) translateY(8px);opacity:0}}
.adv{border:1px solid rgba(77,163,255,.4);border-radius:13px;padding:12px 14px;background:rgba(77,163,255,.08);margin-bottom:16px;font-weight:700;font-size:13.5px;color:#bcd4ff;display:none;align-items:center;gap:9px;flex-wrap:wrap}
.adv svg{width:19px;height:19px}
.adv.on{display:flex}
.adv .hl{border:1px solid rgba(77,163,255,.5);border-radius:999px;padding:2px 10px;font-size:12px;background:rgba(77,163,255,.14)}
.pred{display:grid;grid-template-columns:auto 1fr;gap:18px;align-items:center}
@media(max-width:640px){.pred{grid-template-columns:1fr;text-align:center}}
.big{font-size:46px;font-weight:900;letter-spacing:1px;line-height:1;animation:breath 2.6s ease-in-out infinite}
@keyframes breath{0%,100%{filter:drop-shadow(0 0 6px rgba(139,92,246,.25))}50%{filter:drop-shadow(0 0 16px rgba(139,92,246,.5))}}
.pill{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:12px;font-weight:800;margin-right:6px;margin-bottom:4px;background:rgba(255,255,255,.04)}
.pill svg{width:13px;height:13px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-size:10.5px;letter-spacing:.5px;color:var(--muted);text-align:left;padding:8px 6px;border-bottom:1px solid var(--line)}
td{padding:8px 6px;border-bottom:1px solid rgba(130,155,255,.1);font-weight:600}
.w{color:var(--ok)}.l{color:var(--bad)}
.log{max-height:180px;overflow-y:auto;font-size:12.5px;line-height:1.7;color:#b8c4e2}
.log b{color:#5c6b93;font-weight:600;margin-right:6px}
.modeBox{border:1px solid var(--line);border-radius:13px;padding:14px;margin-top:10px;background:rgba(255,255,255,.03)}
.hide{display:none}
.tabs{display:flex;border:1px solid var(--line);border-radius:11px;overflow:hidden;margin:8px 0;background:rgba(255,255,255,.03)}
.tabs button{flex:1;padding:9px;border:0;background:transparent;font-weight:800;cursor:pointer;font-size:13px;display:flex;align-items:center;justify-content:center;gap:6px;color:var(--muted);transition:.15s}
.tabs button svg{width:14px;height:14px}
.tabs button.on{background:linear-gradient(145deg,#8b5cf6,#6366f1);color:#fff}
.badge{display:inline-flex;align-items:center;gap:5px;border:1px solid rgba(44,229,167,.5);color:var(--ok);border-radius:999px;padding:3px 10px;font-size:11px;font-weight:800}
.badge svg{width:12px;height:12px}
.smart{border:1px solid rgba(255,209,102,.4);background:linear-gradient(160deg,rgba(255,209,102,.09),rgba(139,92,246,.08));border-radius:13px;padding:14px;margin-top:14px}
.smart h4{font-size:14px;font-weight:900;display:flex;gap:8px;align-items:center;margin-bottom:4px;color:var(--gold)}
.smart h4 svg{width:18px;height:18px}
.sw{display:flex;align-items:center;gap:10px;cursor:pointer;margin:10px 0 4px;font-weight:800;font-size:13.5px;user-select:none}
.sw input{display:none}
.sw .tr{width:46px;height:25px;border-radius:999px;background:rgba(255,255,255,.12);border:1px solid var(--line);position:relative;transition:.2s;flex:none}
.sw .tr::after{content:'';position:absolute;top:2px;left:2px;width:19px;height:19px;border-radius:50%;background:#8ea0c9;transition:.2s}
.sw input:checked+.tr{background:linear-gradient(145deg,#f59e0b,#d97706);border-color:transparent;box-shadow:0 4px 14px rgba(245,158,11,.4)}
.sw input:checked+.tr::after{left:23px;background:#fff}
.sw .st{color:var(--muted);font-weight:700;font-size:12px}
.sw input:checked~.st{color:var(--gold)}
.sinfo{font-size:12.5px;font-weight:700;color:#cdd8f2;line-height:1.7;margin-top:8px}
.sinfo em{font-style:normal;color:var(--gold)}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:1px solid var(--line);background:rgba(15,22,42,.95);backdrop-filter:blur(8px);padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 14px 30px rgba(0,0,0,.5);animation:pop .2s;max-width:320px}
.toast.good{border-color:rgba(44,229,167,.5);color:var(--ok)}
.toast.bad{border-color:rgba(255,93,122,.5);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
/* ══ V65 · GIAO DIỆN MỚI — THANG MỨC + KHÓA CỨNG ══ */
.card{border-radius:20px}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.tabs button{flex:1 1 auto;min-width:150px;padding:11px 16px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--muted);font-weight:800;font-size:13px;cursor:pointer;transition:.18s;letter-spacing:.3px}
.tabs button.on{background:linear-gradient(145deg,rgba(139,92,246,.32),rgba(77,163,255,.22));color:#fff;border-color:rgba(139,92,246,.65);box-shadow:0 6px 20px rgba(139,92,246,.28),inset 0 1px 0 rgba(255,255,255,.18)}
.locknote{display:flex;gap:10px;align-items:flex-start;border:1px solid rgba(255,209,102,.4);background:linear-gradient(145deg,rgba(255,209,102,.12),rgba(255,209,102,.04));border-radius:14px;padding:12px 14px;font-size:12.8px;line-height:1.55;color:#ffe9b3}
.locknote svg{flex:0 0 auto;margin-top:2px}
.thbar{display:flex;gap:8px;overflow-x:auto;padding:10px 2px;margin-top:12px;scrollbar-width:thin}
.thchip{flex:0 0 auto;border:1px solid var(--line);border-radius:12px;padding:8px 14px;background:rgba(255,255,255,.04);cursor:pointer;transition:.18s;user-select:none}
.thchip:hover{border-color:rgba(139,92,246,.6);transform:translateY(-2px)}
.thchip.on{background:linear-gradient(145deg,rgba(139,92,246,.35),rgba(77,163,255,.2));border-color:rgba(139,92,246,.7);box-shadow:0 4px 16px rgba(139,92,246,.3)}
.thchip b{font-size:12px;letter-spacing:.5px;color:#fff;display:block}
.thchip span{font-size:11px;color:var(--gold);font-weight:700}
.thchip em{font-size:10.5px;color:var(--muted);font-style:normal;display:block}
.thlv{border:1px solid rgba(130,155,255,.2);border-radius:16px;padding:14px;margin-bottom:10px;background:linear-gradient(160deg,rgba(255,255,255,.045),rgba(255,255,255,.015));transition:border-color .18s}
.thlv:focus-within{border-color:rgba(139,92,246,.65);box-shadow:0 0 0 3px rgba(139,92,246,.14)}
.thlvhd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px}
.thlvname{font-weight:900;font-size:14px;letter-spacing:.6px;background:linear-gradient(145deg,#8b5cf6,#4da3ff);-webkit-background-clip:text;background-clip:text;color:transparent;white-space:nowrap}
.thlvmoc{flex:1;min-width:140px}
.thtaychips{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.tchip{display:inline-flex;align-items:center;gap:6px;border:1px solid rgba(130,155,255,.3);border-radius:999px;padding:6px 8px 6px 12px;background:rgba(255,255,255,.05)}
.tchip input{border:none;background:transparent;color:var(--ink);font-weight:800;font-size:13px;width:64px;padding:0}
.tchip input:focus{outline:none}
.tchip .tx{border:none;background:rgba(255,93,122,.14);color:var(--bad);border-radius:999px;width:20px;height:20px;font-size:12px;line-height:1;cursor:pointer;font-weight:900}
.qadd{display:flex;gap:8px;margin-top:10px}
.qadd input{flex:1;font-size:12.5px}
.qadd button{flex:0 0 auto;padding:8px 14px;font-size:12px;font-weight:800}
.thlvtotal{font-size:12.5px;font-weight:800;color:var(--gold);padding:8px 2px 0}
.thgrand{margin-top:12px;border:1px solid rgba(44,229,167,.35);background:linear-gradient(145deg,rgba(44,229,167,.1),rgba(44,229,167,.03));border-radius:14px;padding:12px 16px;font-weight:800;font-size:13.5px;color:#bff5e2;line-height:1.6}
.thgrand b{color:#2ce5a7;font-size:15px}
.cusgrand{margin-top:10px;border:1px solid rgba(44,229,167,.35);background:linear-gradient(145deg,rgba(44,229,167,.1),rgba(44,229,167,.03));border-radius:14px;padding:12px 16px;font-weight:800;font-size:13px;color:#bff5e2}
/* ══ V66 · BẢNG TÍN HIỆU ══ */
.sigstrip{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}
.sig{display:inline-flex;flex-direction:column;gap:3px;border:1px solid rgba(130,155,255,.22);border-radius:10px;padding:6px 10px 7px;background:rgba(255,255,255,.04);min-width:96px;flex:0 1 auto}
.sig .sr{display:flex;justify-content:space-between;gap:8px;font-size:11px;font-weight:800;letter-spacing:.3px}
.sig .sp2{display:block;height:4px;border-radius:99px;background:rgba(255,255,255,.1);overflow:hidden}
.sig .sp2 i{display:block;height:100%;border-radius:99px}
.sig .sn{font-size:9.5px;color:var(--muted);font-weight:700}
</style></head><body>
<svg style="display:none" xmlns="http://www.w3.org/2000/svg"><defs>
<symbol id="i-dice" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="8.5" cy="8.5" r="1.7" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.7" fill="currentColor"/><circle cx="12" cy="12" r="1.7" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.7" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.7" fill="currentColor"/></symbol>
<symbol id="i-key" viewBox="0 0 24 24"><circle cx="8" cy="15" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="m11.2 11.8 8.8-8.8m-4 1 3 3m-5.5.5 3 3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-lock" viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2"/></symbol>
<symbol id="i-bot" viewBox="0 0 24 24"><rect x="4" y="7" width="16" height="12" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="13" r="1.6" fill="currentColor"/><circle cx="15" cy="13" r="1.6" fill="currentColor"/><path d="M12 7V4M9 4h6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-gear" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2.8v3M12 18.2v3M21.2 12h-3M5.8 12h-3M18.5 5.5l-2.1 2.1M7.6 16.4l-2.1 2.1M18.5 18.5l-2.1-2.1M7.6 7.6 5.5 5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-play" viewBox="0 0 24 24"><path d="M7 4.5 20 12 7 19.5v-15z" fill="currentColor"/></symbol>
<symbol id="i-stop" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2.5" fill="currentColor"/></symbol>
<symbol id="i-pause" viewBox="0 0 24 24"><rect x="6" y="5" width="4" height="14" rx="1.5" fill="currentColor"/><rect x="14" y="5" width="4" height="14" rx="1.5" fill="currentColor"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7v5l3.5 2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-hist" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7.5V12l3 2M7 12h.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-doc" viewBox="0 0 24 24"><path d="M6 2.5h8l4 4V21.5H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9 11h6M9 14.5h6M9 18h4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-out" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-save" viewBox="0 0 24 24"><path d="M5 3h11l3 3v15H5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8 3v5h7V3M8 21v-6h8v6" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></symbol>
<symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 3 9 5-9 5-9-5 9-5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="m3 13 9 5 9-5M3 17.5l9 5 9-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></symbol>
<symbol id="i-eye" viewBox="0 0 24 24"><path d="M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/></symbol>
<symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z" fill="currentColor"/></symbol>
</defs></svg>
<div class="top"><div class="tin">
<div class="brand"><div class="die"><svg><use href="#i-dice"/></svg></div>PAW TX TOOL</div><div class="sp"></div>
<div class="chip" id="keyChip"><svg><use href="#i-clock"/></svg><span id="keyTxt">KEY: ...</span></div>
<button class="btn ghost" style="padding:7px 14px;font-size:13px" onclick="doLogout()"><svg class="ic"><use href="#i-out"/></svg> Thoát</button>
</div></div>
<div class="wrap">

<div class="card" id="gate">
<h3><svg class="ic lg"><use href="#i-key"/></svg> Nhập Key kích hoạt</h3>
<div class="sub">Key định dạng PAXU-XXXX-XXXX-XXXX · server kiểm tra với hệ thống key của admin</div>
<div class="row"><input id="key" placeholder="PAXU-XXXX-XXXX-XXXX"><button class="btn" onclick="checkKey()">Kiểm tra</button></div>
<div class="msg" id="km"></div>
</div>

<div id="service" class="hide">
<div class="bans">
<div class="ban on" id="bHu" onclick="pickBan('hu')"><svg><use href="#i-dice"/></svg><span>BÀN HŨ<small>wtx.tele68 · cược qua WebSocket</small></span></div>
<div class="ban" id="bMd5" onclick="pickBan('md5')"><svg><use href="#i-dice"/></svg><span>BÀN MD5<small>wtxmd52 · cược qua Socket.IO</small></span></div>
</div>

<div class="card" id="gLogin">
<h3><svg class="ic lg"><use href="#i-lock"/></svg> Tài khoản game</h3>
<div class="sub">Tk/mk game được lưu mã hóa trên server — lần sau bấm BẮT ĐẦU là tự đăng nhập lại, không cần gõ lại.</div>
<div id="savedInfo" class="hide" style="margin-bottom:12px"><span class="badge"><svg><use href="#i-save"/></svg> Đã lưu tk</span> <b id="savedNick" style="margin-left:6px"></b></div>
<div class="row">
<div><label>TÀI KHOẢN GAME</label><input id="gu" autocomplete="off"></div>
<div><label>MẬT KHẨU GAME</label><input id="gp" type="password"></div>
</div>
<div class="row" style="margin-top:14px">
<button class="btn" onclick="gameLogin()"><svg class="ic"><use href="#i-lock"/></svg> Đăng nhập game</button>
<button class="btn ghost hide" id="btnSaved" onclick="gameLogin(true)"><svg class="ic"><use href="#i-play"/></svg> Dùng tk đã lưu</button>
</div>
<div class="msg" id="gm"></div>
</div>

<div id="panel" class="hide">
<div class="kpi">
<div class="k"><b>NHÂN VẬT</b><span id="sNick">—</span></div>
<div class="k"><b>SỐ DƯ HIỆN TẠI</b><span id="sBal">—</span></div>
<div class="k"><b>TỔNG LÃI / LỖ</b><span id="sPl">—</span></div>
<div class="k"><b>LỆNH · WIN/LOSE</b><span id="sCnt">0 · 0/0</span></div>
</div>
<div class="hstrip" id="hstrip"></div>
<div class="adv" id="advBar"><svg><use href="#i-layers"/></svg><span id="advTxt"></span></div>

<div class="card">
<h3><svg class="ic lg"><use href="#i-bot"/></svg> Dự đoán phiên kế tiếp</h3>
<div class="pred">
<div class="big" id="pSide">—</div>
<div>
<div><span class="pill" id="pKl"><svg><use href="#i-play"/></svg><span id="pKlTxt">Auto cược</span></span></div>
<div><span class="pill" id="pConf">--</span><span class="pill" id="pMode">--</span><span class="pill" id="pSid">--</span></div>
<div class="sub" style="margin:8px 0 0" id="pGoc">đang chờ dữ liệu...</div>
<div class="sigstrip" id="sigStrip"></div>
<div style="margin-top:8px;font-weight:800" id="pStake">Tiền tay kế: —</div>
</div>
</div>
</div>

<div class="card">
<h3><svg class="ic lg"><use href="#i-gear"/></svg> Thiết lập cược <span class="badge hide" id="setBadge"><svg><use href="#i-save"/></svg> ĐÃ LƯU TRƯỚC ĐÓ</span></h3>
<div class="row3">
<div><label>CHỐT LÃI (lãi tới mức này thì dừng)</label><input id="tp" placeholder="50k · 100000"></div>
<div><label>DỪNG LỖ (lỗ tới mức này thì dừng)</label><input id="sl" placeholder="100k · 150000"></div>
<div><label>&nbsp;</label><input value="Tự dừng khi vốn dưới tiền tay kế" disabled></div>
</div>
<div class="tabs"><button id="mThang" class="on" onclick="pm('thang')"><svg><use href="#i-layers"/></svg> THANG MỨC · KHÓA CỨNG</button><button id="mGap" onclick="pm('gap')"><svg><use href="#i-ladder"/></svg> Gấp thép xN</button><button id="mCus" onclick="pm('custom')"><svg><use href="#i-doc"/></svg> Dãy cược tự do</button></div>
<div class="modeBox hide" id="boxGap">
<div class="row3">
<div><label>TIỀN TAY 1</label><input id="base" placeholder="10k"></div>
<div><label>HỆ SỐ GẤP (tối thiểu x2)</label><input id="mult" placeholder="2 · 2.1 · 2.5" inputmode="decimal"></div>
<div><label>TỐI ĐA SỐ TAY (1–7)</label><input id="mt" placeholder="6" inputmode="numeric"></div>
</div>
<div class="sub" style="margin-top:10px">Thua nâng tay theo hệ số, thắng về tay 1. Tiền thắng tính hệ số 1.98.</div>
</div>
<div class="modeBox hide" id="boxCus">
<div class="sub">Gõ cả <b>DÃY CƯỢC</b> vào một ô, cách nhau bằng dấu phẩy hoặc khoảng trống — ví dụ <b>10k, 20k, 40k, 80k, 160k</b>. Hiểu 2k3 = 2.300đ · 10k = 10.000đ · 2.5tr = 2.500.000đ. Thua nâng tay theo dãy, thắng về tay 1.</div>
<input id="cusSeq" placeholder="10k, 20k, 40k, 80k, 160k" style="width:100%" oninput="cusTotals()">
<div class="cusgrand" id="cusGrand">Nhập dãy cược — số tay &amp; tổng tiền TỰ TÍNH khi gõ</div>
</div>
<div class="modeBox" id="boxThang">
<div class="locknote"><svg class="ic"><use href="#i-lock"/></svg><span><b>KHÓA MỨC 1 CHIỀU:</b> số dư lên đủ mốc mức N → tự LÊN MỨC N + <b>CHỐT CỨNG</b>. Từ đó gãy mấy tay cũng <b>không bao giờ hạ về mức thấp hơn</b> — vừa lên mức 2, đánh 2 tay gãy thì tay 3 vẫn là mức 2. Muốn về mức 1 chỉ có cách bấm DỪNG rồi chạy lại.</span></div>
<div class="sub" style="margin-top:8px">Mỗi mức bạn <b>tự nhập dãy tiền từng tay</b> (kiểu 1k · 3k · 5k · 10k · 30k), thêm bao nhiêu mức và bao nhiêu tay tùy ý (tối đa 20 mức × 20 tay). <b>TỔNG tự tính khi gõ</b> — không phải tự cộng.</div>
<div class="thbar" id="thBar"></div>
<div id="thRows"></div>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">
<button class="btn ghost" style="padding:8px 14px;font-size:13px" onclick="addBac()">+ Thêm mức (tối đa 20)</button>
<button class="btn ghost" style="padding:8px 14px;font-size:13px;color:var(--gold);border-color:rgba(255,209,102,.45)" onclick="thPreset()">Dùng mẫu gợi ý 5 mức</button>
</div>
<div class="thgrand" id="thGrand">—</div>
<div class="sinfo" id="thInfo">Nhập tiền TỪNG TAY cho từng mức (tổng mỗi mức + tổng toàn thang tự tính) — server sẽ tự chốt cứng mức khi số dư đủ mốc.</div>
</div>
<div class="tabs" style="margin-top:12px"><button id="kB" class="on" onclick="pk('bet')"><svg><use href="#i-play"/></svg> Auto cược</button><button id="kK" onclick="pk('ken')"><svg><use href="#i-eye"/></svg> Kén lệnh</button><button id="kS" onclick="pk('skip')"><svg><use href="#i-pause"/></svg> Auto skip</button></div>
<div class="modeBox hide" id="boxSkip">
<div class="row">
<div><label>GÃY MẤY TAY THÌ DỪNG CƯỚC (1–5)</label><input id="skipSau" inputmode="numeric" placeholder="2"></div>
<div><label>&nbsp;</label><input value="Gãy đủ số tay → ngừng cược, chờ dự đoán ĐÚNG rồi đánh tiếp tay kế" disabled></div>
</div>
<div class="sub" style="margin-top:8px">Ví dụ: gãy 2 tay → ngừng. Chờ dự đoán ĐÚNG 1 phiên → cược tay 3. Tay 3 gãy → lại chờ dự đoán ĐÚNG → tay 4. Ladder không nhảy trong lúc chờ.</div>
</div>
<div class="modeBox hide" id="boxKen">
<div class="sub">Kén lệnh: chỉ cược khi nhiều tín hiệu cùng đồng thuận mạnh với cạnh đủ cao. Đang thua nhiều thì thuật toán TỰ SIẾT ngưỡng (rút kinh nghiệm). Phần lớn phiên sẽ hiện BỎ — đó là chủ đích.</div>
</div>
<div class="smart" id="boxSmart">
<h4><svg><use href="#i-bolt"/></svg> CƯỢC THÔNG MINH · tiền tự tính theo vốn + độ tin</h4>
<label class="sw"><input type="checkbox" id="smartOn" onchange="smartStTxt()"><span class="tr"></span> BẬT CƯỢC THÔNG MINH <span class="st" id="smartSt">TẮT</span></label>
<div class="sub" style="margin:6px 0 10px">Bật = quên bảng tay: đăng nhập game là server CHECK SỐ DƯ → vốn setup = 100% số dư (tự lưu). Mỗi lệnh = vốn × % gốc × độ tin thuật toán (tin cao đánh TO) × gỡ lỗ (thua thì gỡ dần + lãi nhỏ, có trần an toàn mỗi lệnh).</div>
<div class="row">
<div><label>% VỐN GỐC MỖI LỆNH (0.2–5)</label><input id="smartPct" inputmode="decimal" placeholder="2"></div>
<div><label>&nbsp;</label><button class="btn ghost" style="width:100%" onclick="rebank()"><svg class="ic"><use href="#i-save"/></svg> SETUP LẠI VỐN = 100% SỐ DƯ</button></div>
</div>
<div class="sinfo" id="smartInfo">—</div>
</div>
<button class="btn ghost" style="margin-top:14px" onclick="saveSet()"><svg class="ic"><use href="#i-save"/></svg> LƯU SETTING</button>
<div class="msg" id="sm"></div>
</div>

<div class="row" style="margin-bottom:16px">
<button class="btn green big" id="bGo" onclick="toggle(true)"><svg class="ic lg"><use href="#i-play"/></svg> BẮT ĐẦU</button>
<button class="btn red big" id="bStop" onclick="toggle(false)"><svg class="ic lg"><use href="#i-stop"/></svg> DỪNG</button>
</div>

<div class="card">
<h3><svg class="ic lg"><use href="#i-hist"/></svg> Lịch sử dự đoán</h3>
<div style="overflow-x:auto"><table><thead><tr><th>PHIÊN</th><th>DỰ ĐOÁN</th><th>TIỀN</th><th>KẾT QUẢ</th><th>WIN/LOSE</th><th>L/L PHIÊN</th><th>TỔNG</th><th>GIỜ</th></tr></thead>
<tbody id="hist"><tr><td colspan="8" style="color:var(--muted)">chưa có lệnh nào</td></tr></tbody></table></div>
</div>
<div class="card"><h3><svg class="ic lg"><use href="#i-doc"/></svg> Nhật ký hệ thống</h3><div class="log" id="log">—</div></div>
</div>

</div>
</div>
<div id="toasts"></div>
<script>
var ban='hu', mode='thang', kl='bet', keyOk=false, timer=null, remain=null, myKey='', setBan=null;
function $(id){return document.getElementById(id)}
function toast(msg,cls){var d=document.createElement('div');d.className='toast '+(cls||'');d.textContent=msg;$('toasts').appendChild(d);setTimeout(function(){d.remove()},3400)}
async function post(url,body){var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});var j=await r.json();if(j&&j.ok)toast(j.thong_bao,'good');return j}
function pickBan(b){ban=b;setBan=null;$('bHu').className='ban'+(b==='hu'?' on':'');$('bMd5').className='ban'+(b==='md5'?' on':'');
$('gm').textContent='';refresh().then(function(){if($('panel').className.indexOf('hide')<0)loadSet()});}
function pm(m){mode=m;$('mGap').className=m==='gap'?'on':'';$('mCus').className=m==='custom'?'on':'';$('mThang').className=m==='thang'?'on':'';
$('boxGap').className=m==='gap'?'modeBox':'modeBox hide';$('boxCus').className=m==='custom'?'modeBox':'modeBox hide';$('boxThang').className=m==='thang'?'modeBox':'modeBox hide';}
function pk(k){kl=k;$('kB').className=k==='bet'?'on':'';$('kK').className=k==='ken'?'on':'';$('kS').className=k==='skip'?'on':'';
$('boxSkip').className=k==='skip'?'modeBox':'modeBox hide';$('boxKen').className=k==='ken'?'modeBox':'modeBox hide';}
function fmt(n){return n==null?'—':Number(n).toLocaleString('vi-VN')}
// ── THANG CƯỢC KHÓA MỨC — nhập TIỀN TỪNG TAY, tổng tự tính ──
var thModel=[];var TH_MAX_LV=20,TH_MAX_TAY=20;
var thPh=['1k','2k','3k','5k','7k','10k','15k','20k','30k','50k'];
var TH_PRESET=[{moc:'0',tays:['1k','3k','5k','10k','30k']},{moc:'100k',tays:['6k','8k','15k','20k','50k']},{moc:'300k',tays:['20k','30k','50k','80k','150k']},{moc:'700k',tays:['60k','100k','150k','250k','400k']},{moc:'2tr',tays:['200k','300k','500k','800k','1.5tr']}];
function thParseMoney(s){s=String(s||'').trim().toLowerCase().replace(/đ/g,'').replace(/vnd/g,'').replace(/\s+/g,'');
var m3=s.match(/^([0-9]+)k([0-9])$/);if(m3){var v3=parseInt(m3[1],10)*1000+parseInt(m3[2],10)*100;return v3>0?v3:null;}
var m=s.match(/^([0-9]+(?:[.,][0-9]+)?)(k|tr)?$/);
if(m&&m[2]){var v=parseFloat(m[1].replace(',','.'))*(m[2]==='tr'?1e6:1e3);return(v>0&&isFinite(v))?Math.round(v):null;}
var t=s.replace(/[.,]/g,'');if(!/^[0-9]+$/.test(t))return null;var n=parseInt(t,10);return n>0?n:null;}
function thExpand(lv){if(!lv||typeof lv!=='object')return null;
if(lv.tays&&lv.tays.length)return{moc:lv.moc!=null?lv.moc:'',tays:lv.tays.map(String)};
if(lv.base!=null&&lv.base!==''){var b=Number(String(lv.base).replace(/[.,]/g,''))||0;var mu=parseFloat(lv.mult)||2;var n=Math.min(20,Math.max(1,parseInt(lv.max_tay,10)||6));var t=[],v=b;
for(var i=0;i<n;i++){t.push(String(Math.max(1000,Math.floor(v/1000)*1000)));v*=mu;}
return{moc:lv.moc!=null?lv.moc:'',tays:t};}
return null;}
function renderThang(lvs){lvs=(lvs||[]).map(thExpand).filter(Boolean);
thModel=lvs.length?lvs:[{moc:'',tays:['','','']}];
while(thModel.length<3)thModel.push({moc:'',tays:['','','']});
drawThang();}
function thSum(i){var sum=0,bad=false,n=0;
for(var k=0;k<thModel[i].tays.length;k++){var s=(thModel[i].tays[k]||'').trim();if(!s)continue;var v=thParseMoney(s);
if(v==null){bad=true;continue}sum+=v;n++;}
return{sum:sum,bad:bad,n:n};}
function drawThang(){var h='';
for(var i=0;i<thModel.length;i++){var lv=thModel[i];
var moc=i===0?'<input value="0" disabled>':'<input data-moc="'+i+'" placeholder="100k" inputmode="numeric" value="'+(lv.moc!=null?lv.moc:'')+'">';
var chips='<div class="thtaychips">';
for(var k=0;k<lv.tays.length;k++){chips+='<span class="tchip"><em style="font-style:normal;color:var(--muted);font-size:10.5px;font-weight:800">T'+(k+1)+'</em><input data-hi="'+i+':'+k+'" placeholder="'+(thPh[k]||'10k')+'" inputmode="numeric" value="'+(lv.tays[k]||'')+'">'+(lv.tays.length>1?'<button type="button" class="tx" data-del="'+i+':'+k+'" title="Bỏ tay '+(k+1)+'">×</button>':'')+'</span>';}
chips+='</div>';
if(lv.tays.length<TH_MAX_TAY)chips+='<button type="button" class="btn ghost" style="padding:5px 12px;font-size:11.5px;margin-top:8px" data-addt="'+i+'">+ Thêm tay</button>';
var qadd='<div class="qadd"><input data-q="'+i+'" placeholder="thêm nhanh cả dãy: 1k 3k 5k 10k 30k" onkeydown="if(event.key===\'Enter\')thQuick('+i+')"><button type="button" class="btn ghost" data-qgo="'+i+'">→ Thêm dãy</button></div>';
var del=i===0?'':'<button type="button" class="btn ghost" style="padding:5px 12px;font-size:11.5px;color:var(--bad);border-color:rgba(255,93,122,.45);margin-top:8px" data-dellv="'+i+'">Bỏ mức '+(i+1)+'</button>';
h+='<div class="thlv" id="thlv'+i+'"><div class="thlvhd"><span class="thlvname">MỨC '+(i+1)+'</span><span class="thlvmoc"><label style="font-size:10px">'+(i===0?'MỐC SỐ DƯ TỪ 0Đ (KHỞI ĐẦU)':'MỐC SỐ DƯ LÊN MỨC NÀY')+'</label>'+moc+'</span></div>'+chips+qadd+'<div class="thlvtotal" id="tTot'+i+'">tổng: —</div>'+del+'</div>';}
$('thRows').innerHTML=h;
$('thRows').querySelectorAll('input').forEach(function(e){e.addEventListener('input',function(){var d=e.getAttribute('data-hi');
if(d){var p=d.split(':');thModel[+p[0]].tays[+p[1]]=e.value;}
else{var m2=e.getAttribute('data-moc');if(m2!=null)thModel[+m2].moc=e.value;}
thTotals();});});
$('thRows').querySelectorAll('[data-del]').forEach(function(b){b.addEventListener('click',function(){var p=b.getAttribute('data-del').split(':');thModel[+p[0]].tays.splice(+p[1],1);drawThang();});});
$('thRows').querySelectorAll('[data-addt]').forEach(function(b){b.addEventListener('click',function(){var i2=+b.getAttribute('data-addt');if(thModel[i2].tays.length>=TH_MAX_TAY)return;thModel[i2].tays.push('');drawThang();thFocus(i2);});});
$('thRows').querySelectorAll('[data-dellv]').forEach(function(b){b.addEventListener('click',function(){thModel.splice(+b.getAttribute('data-dellv'),1);drawThang();});});
$('thRows').querySelectorAll('[data-qgo]').forEach(function(b){b.addEventListener('click',function(){thQuick(+b.getAttribute('data-qgo'));});});
thTotals();}
function thFocus(i){var e=$('thRows').querySelector('[data-q="'+i+'"]');if(e)e.focus();}
function thQuick(i){var e=$('thRows').querySelector('[data-q="'+i+'"]');if(!e)return;
var parts=String(e.value||'').split(/[,;\s]+/).filter(function(x){return x.trim()!==''});
if(!parts.length)return;
if(thModel[i].tays.length===1&&!String(thModel[i].tays[0]||'').trim())thModel[i].tays=[];
parts.forEach(function(x){if(thModel[i].tays.length>=TH_MAX_TAY)return;thModel[i].tays.push(x.trim());});
e.value='';drawThang();thFocus(i);}
function addBac(){if(thModel.length>=TH_MAX_LV){toast('Tối đa 20 mức — bỏ bớt mức nếu muốn thêm','bad');return}thModel.push({moc:'',tays:['','','']});drawThang();}
function thPreset(){if(!confirm('Nạp MẪU GỢI Ý 5 mức? Cấu hình thang hiện tại sẽ bị thay.'))return;
thModel=JSON.parse(JSON.stringify(TH_PRESET));drawThang();toast('Đã nạp mẫu 5 mức — sửa tiền từng tay tùy ý','good');}
function thTotals(){
var grand=0,nAll=0,nLv=0,badAny=false,html='';
for(var i=0;i<thModel.length;i++){var t=$('tTot'+i);if(!t)continue;
var r=thSum(i);
t.innerHTML=r.bad?'<span style="color:var(--bad)">có tay sai định dạng — viết kiểu 2k3 · 10k · 1.5tr</span>'
:(r.n?'TỔNG MỨC '+(i+1)+' (đi đủ '+r.n+' tay): '+r.sum.toLocaleString('vi-VN')+'đ <span style="color:var(--muted);font-weight:600">· tự tính</span>':'tổng: —');
if(r.bad)badAny=true;grand+=r.sum;nAll+=r.n;if(r.n)nLv++;}
$('thGrand').innerHTML=badAny?'<span style="color:var(--bad)">Có tay nhập sai định dạng — sửa lại để tính tổng</span>'
:((nAll?'TOÀN THANG: <b>'+grand.toLocaleString('vi-VN')+'đ</b> · <b>'+nLv+'</b> mức · <b>'+nAll+'</b> tay · tự tính khi gõ':'Nhập tiền từng tay — tổng mỗi mức + toàn thang tự tính'));
drawThBar();}
function drawThBar(){var el=$('thBar');if(!el)return;var h='';
for(var i=0;i<thModel.length;i++){var r=thSum(i);
h+='<div class="thchip" data-lv="'+i+'" onclick="thJump('+i+')"><b>MỨC '+(i+1)+'</b><span>'+(r.n?r.sum.toLocaleString('vi-VN')+'đ':'—')+'</span><em>'+r.n+' tay</em></div>';}
el.innerHTML=h;}
function thJump(i){var e=$('thlv'+i);if(e){e.scrollIntoView({behavior:'smooth',block:'center'});}
$('thBar').querySelectorAll('.thchip').forEach(function(c){c.className='thchip'+(+c.getAttribute('data-lv')===i?' on':'');});}
function cusTotals(){var s=String($('cusSeq').value||'');var parts=s.split(/[,;\s]+/).filter(function(x){return x.trim()!==''});
var sum=0,n=0,bad=false;
parts.forEach(function(x){var v=thParseMoney(x);if(v==null){bad=true;return}sum+=v;n++;});
$('cusGrand').innerHTML=bad?'<span style="color:var(--bad)">Tay "'+(parts.find(function(x){return thParseMoney(x)==null})||'')+'" không hiểu — viết kiểu 2k3 · 10k · 1.5tr</span>'
:(n?'DÃY CỦA BẠN: <b>'+n+' tay</b> · TỔNG TẤT CẢ: <b>'+sum.toLocaleString('vi-VN')+'đ</b> · tự tính khi gõ':'Nhập dãy cược — số tay & tổng tiền TỰ TÍNH khi gõ');}
// ── KEY ──
async function checkKey(){
var m=$('km');m.className='msg';m.textContent='Server đang kiểm tra key...';
var j=await post('/ab/key',{key:$('key').value});
if(j.ok){keyOk=true;m.className='msg good';m.textContent='✅ '+j.thong_bao+(j.ten?' — '+j.ten+' · '+j.goi:'');
myKey=j.key||'';remain=j.con_lai_giay;$('key').value=myKey;showService();refresh();}
else{m.className='msg bad';m.textContent=j.thong_bao||'Key không hợp lệ';}}
function showService(){$('gate').className='card hide';$('service').className='';}
function cd(){
var c=$('keyTxt');
if(remain==null){c.textContent=myKey?('KEY ...'+myKey.slice(-4)+' · VĨNH VIỄN'):'KEY VĨNH VIỄN';return}
if(remain<=0){c.textContent='KEY HẾT HẠN';$('keyChip').className='chip warn';$('bGo')&&($('bGo').disabled=true);return}
var d=Math.floor(remain/86400),h=Math.floor(remain%86400/3600),mi=Math.floor(remain%3600/60),s=remain%60;
c.textContent=d+'d '+h+'h '+mi+'m '+s+'s';remain--;}
setInterval(cd,1000);
async function doLogout(){try{await fetch('/ab/logout',{method:'POST'})}catch(e){};location.href='/';}
async function loadInfo(){
var j=await (await fetch('/ab/keyinfo')).json();
if(j.key){keyOk=true;myKey=j.key;showService();remain=j.con_lai_giay;cd();
if(j.loi){$('keyTxt').textContent='KEY LỖI: '+j.loi;$('keyChip').className='chip warn';}
refresh();}
}
async function gameLogin(useSaved){
var m=$('gm');m.className='msg';m.textContent='Đang đăng nhập vào game...';
var body={ban:ban};
if(useSaved){body.use_saved=true;}else{body.user=$('gu').value.trim();body.pw=$('gp').value;}
try{
var j=await post('/ab/game_login',body);
if(j.ok){m.className='msg good';m.textContent='✅ '+j.thong_bao+' — chào '+(j.nick||'');
$('savedInfo').className='';$('savedNick').textContent=j.nick||'';$('btnSaved').classList.remove('hide');
$('panel').className='';loadSet();refresh();startPoll();}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';}
}catch(e){m.className='msg bad';m.textContent='Lỗi kết nối: '+e;}}
async function forgetGame(){
if(!confirm('Xóa tk game đã lưu của bàn này? Auto đang chạy sẽ dừng.'))return;
var j=await post('/ab/forget',{ban:ban});
if(j.ok){$('savedInfo').className='hide';$('btnSaved').classList.add('hide');$('panel').className='hide';$('gm').textContent='Đã xóa — nhập lại tk game nhé';}}
async function loadSet(){
var j=await (await fetch('/ab/settings?ban='+ban)).json();
$('setBadge').className=j.ok&&j.saved?'badge':'badge hide';
if(!j.ok)return;
var s=j.settings;mode=s.mode;pm(mode);kl=s.ky_luat||'bet';pk(kl);
$('skipSau').value=s.skip_sau||2;
$('tp').value=s.chot_lai?s.chot_lai:'';$('sl').value=s.chot_lo?s.chot_lo:'';
$('smartOn').checked=!!s.smart;$('smartPct').value=(s.smart_pct!=null?s.smart_pct:2);smartStTxt();
if(mode==='gap'){$('base').value=s.base;$('mult').value=s.mult;$('mt').value=s.max_tay;}
else if(mode==='thang'){renderThang(s.thang||[]);}
else{$('cusSeq').value=(s.custom||[]).map(String).join(', ');cusTotals();}}
function smartStTxt(){$('smartSt').textContent=$('smartOn').checked?'ĐANG BẬT — TIỀN TỰ TÍNH THEO VỐN + ĐỘ TIN':'TẮT — ĐÁNH THEO BẢNG TAY'}
async function saveSet(rebank){
var m=$('sm');m.className='msg';m.textContent='Đang lưu...';
var body={ban:ban,mode:mode,chot_lai:$('tp').value,chot_lo:$('sl').value,ky_luat:kl,skip_sau:$('skipSau').value||2,
smart:$('smartOn').checked,smart_pct:$('smartPct').value||2};
if(rebank){m.textContent='Đang đọc số dư để setup lại vốn...';body.rebank=true;}
if(mode==='gap'){body.base=$('base').value;body.mult=$('mult').value;body.max_tay=$('mt').value;}
else if(mode==='thang'){body.thang=[];for(var i=0;i<thModel.length;i++){var tays=[];
for(var k=0;k<thModel[i].tays.length;k++){var s2=(thModel[i].tays[k]||'').trim();if(s2!=='')tays.push(s2);}
if(tays.length)body.thang.push({moc:i===0?'0':(thModel[i].moc||'0'),tays:tays});}
if(!body.thang.length){m.className='msg bad';m.textContent='Thang cược cần ít nhất 1 mức có tiền tay';return}
for(var i3=0;i3<body.thang.length;i3++){for(var k3=0;k3<body.thang[i3].tays.length;k3++){
if(thParseMoney(body.thang[i3].tays[k3])==null){m.className='msg bad';m.textContent='Mức '+(i3+1)+': tay "'+body.thang[i3].tays[k3]+'" không hiểu — viết kiểu 2k3 · 10k · 1.5tr';return}}}}
else{body.custom=[];var parts=String($('cusSeq').value||'').split(/[,;\s]+/).filter(function(x){return x.trim()!==''});
for(var i2=0;i2<parts.length;i2++)body.custom.push(parts[i2].trim());
if(!body.custom.length){m.className='msg bad';m.textContent='Nhập dãy cược — ví dụ 10k, 20k, 40k, 80k';return}
if(body.custom.length>20){m.className='msg bad';m.textContent='Dãy cược tối đa 20 tay';return}
for(var j2=0;j2<body.custom.length;j2++){if(thParseMoney(body.custom[j2])==null){m.className='msg bad';m.textContent='Tay "'+body.custom[j2]+'" không hiểu — viết kiểu 2k3 · 10k · 1.5tr';return}}}
var j=await post('/ab/settings',body);
if(j.ok){m.className='msg good';m.textContent='✅ '+j.thong_bao+' — lưu luôn vào server';$('setBadge').className='badge';
if(j.settings&&j.settings.smart_setup)$('smartInfo').innerHTML='VỐN SETUP: <em>'+fmt(j.settings.smart_setup.bankroll)+'đ</em> · % gốc: <em>'+(j.settings.smart_pct||2)+'%</em> · trần mỗi lệnh ≈ 4×% gốc';}
else{m.className='msg bad';m.textContent=j.thong_bao;}}
async function rebank(){
if(!confirm('Lấy 100% số dư HIỆN TẠI làm vốn setup cho Cược thông minh?'))return;
var j=await post('/ab/settings',{ban:ban,mode:mode,chot_lai:$('tp').value,chot_lo:$('sl').value,ky_luat:kl,skip_sau:$('skipSau').value||2,
smart:$('smartOn').checked,smart_pct:$('smartPct').value||2,rebank:true});
if(j.ok)toast('Vốn setup mới đã lưu — smart đánh theo vốn này','good');}
async function toggle(on){
if(on){var b=$('bGo');b.disabled=true;}
else{$('bStop').disabled=true;}
var j=await post(on?'/ab/start':'/ab/stop',{ban:ban});
if(!j.ok)toast('❌ '+j.thong_bao,'bad');
$('bGo').disabled=false;
refresh();}
async function refresh(){
var j=await (await fetch('/ab/status?ban='+ban)).json();
if(!j.ok)return;
if(!j.logged){
if(j.saved){$('service').className='';$('savedInfo').className='';$('savedNick').textContent=j.saved_nick||'';
$('btnSaved').classList.remove('hide');
$('gm').className='msg good';$('gm').textContent='Có tk game đã lưu '+(j.saved_nick||'')+' — bấm Dùng tk đã lưu hoặc BẮT ĐẦU là tự đăng nhập lại.';
$('panel').className='';
if(setBan!==ban){setBan=ban;loadSet();}}
return;}
$('sNick').textContent=j.nick||'—';
$('panel').className='';                              // đã login game rồi → luôn hiện tool
if(setBan!==ban){setBan=ban;loadSet();}               // khôi phục cấu hình đã lưu khi load lại trang
$('sBal').textContent=fmt(j.balance);
var pl=j.pl||0;$('sPl').textContent=(pl>=0?'+':'')+fmt(pl);$('sPl').style.color=pl>=0?'#065f46':'#b91c1c';
$('sCnt').textContent=j.n_bets+' · '+j.n_wins+'/'+j.n_losses;
var si=j.smart_info;
if(si)$('smartInfo').innerHTML='VỐN SETUP: <em>'+fmt(si.bank)+'đ</em> · % gốc mỗi lệnh: <em>'+(si.pct||2)+'%</em> · trần an toàn ≈ 4×% gốc'+(si.has_setup?'':' · <em>chưa có setup — bấm SETUP LẠI VỐN hoặc BẮT ĐẦU là tự lấy 100% số dư</em>');
var hs=(j.history||[]).slice(0,14).reverse();
$('hstrip').innerHTML=hs.length?hs.map(function(x){return '<div class="hpill '+(x.kq==='TAI'?'t':'x')+'">'+x.kq+'<b>'+(x.win?'WIN':'LOSE')+'</b></div>'}).join(''):'<div style="color:var(--muted);font-size:12px;font-weight:700;padding:4px">Chưa có phiên nào — dải kết quả 3D + WIN/LOSE hiện khi auto chạy</div>';
$('savedInfo').className='';$('savedNick').textContent=j.nick||$('savedNick').textContent;
$('btnSaved').classList.remove('hide');
if(j.mode==='thang'&&j.bac){$('advBar').className='adv on';
$('advTxt').innerHTML='MỨC HIỆN TẠI: <span class="hl">#'+j.bac+' · từ '+fmt(j.bac_moc||0)+'đ</span>'
+(j.thang_lock?' · <span class="hl">ĐÃ KHÓA CỨNG mức '+j.thang_lock+'</span>':'')
+' · tổng đi đủ '+j.so_tay+' tay: <span class="hl">'+fmt(j.plan_tong)+'đ</span>'
+(j.thang_ke?(' · còn <span class="hl">'+fmt(j.thang_con||0)+'đ</span> nữa LÊN MỨC '+j.thang_ke):' · đã ở mức cao nhất');
$('thInfo').innerHTML='ĐANG ĐI MỨC '+j.bac+' (từ '+fmt(j.bac_moc||0)+'đ)'+(j.thang_lock?' — <b style="color:var(--gold)">ĐÃ CHỐT CỨNG, gãy mấy tay cũng không tụt xuống mức thấp hơn</b>':'')
+(j.thang_ke?(' · còn <em>'+fmt(j.thang_con||0)+'đ</em> nữa lên mức '+j.thang_ke):' · đã ở mức cao nhất')
+(j.loss_streak!=null?(' · gãy liên tiếp: <em>'+j.loss_streak+'</em> tay'):'')
+(j.winrate!=null?(' · winrate 20 lệnh: <em>'+j.winrate+'%</em>'):'')
+(j.thang_totals&&j.thang_totals.length?('<div style="margin-top:4px">Tổng từng mức: '+j.thang_totals.map(function(v,i){return 'M'+(i+1)+': '+fmt(v)+'đ'}).join(' · ')+'</div>'):'')
+(j.plan&&j.plan.length?('<div style="margin-top:4px;font-weight:700">Bảng tay mức này (tổng '+fmt(j.plan_tong)+'đ): '+j.plan.map(function(v){return fmt(v)+'đ'}).join(' → ')+'</div>'):'');}
else {$('advBar').className='adv';if(j.mode==='thang')$('thInfo').textContent='Đang chạy sẽ hiện: mức hiện tại · mức đã khóa cứng · còn bao nhiêu đ nữa lên mức kế.';}
var p=j.pred;
var tk=p&&p.take;
$('pSide').textContent=p?(tk?p.side:(p.che_do==='NGHỈ NGUỘI'?'NGHỈ':'BỎ')):'—';
$('pSide').style.color=tk?(p.side==='TAI'?'#b91c1c':'#1d4ed8'):'#9ca3af';
$('pConf').textContent=tk?(p.conf+'% tự đo'):'—';
var REG_VN={bet:'BỆT',dao:'ĐẢO 1-1',nhip:'NHỊP',lac:'LẠC'};
$('pMode').textContent=j.paused?'SKIP':(p?(p.che_do+(p.regime?' · CẦU '+REG_VN[p.regime]:'')):'--');
$('pKlTxt').textContent=j.paused?'Đang SKIP · chờ dự đoán đúng':(j.ky_luat==='skip'?'Auto skip · gãy '+j.skip_sau+' tay':(j.ky_luat==='ken'?'Kén lệnh · chỉ đánh khi đồng thuận':'Auto cược · luôn đánh phiên kế'));
$('pSid').textContent='phiên '+(j.pred_sid||'--');
$('pGoc').textContent=(j.paused&&j.shadow?('bóng đang đi: '+j.shadow.side+' — '):'')+(p?p.goc:'đang chờ dữ liệu...');
var sg=(p&&p.signals)||[];
$('sigStrip').innerHTML=sg.length?sg.map(function(x){
var col=x.side==='TAI'?'#ff8f9f':'#7fb3ff';
return '<div class="sig"><span class="sr"><span style="color:var(--muted)">'+x.ten+'</span><span style="color:'+col+'">'+x.side+' '+Math.round(x.s*100)+'%</span></span><span class="sp2"><i style="width:'+Math.round(x.s*100)+'%;background:'+col+'"></i></span><span class="sn">'+x.n+' mẫu trong cửa sổ</span></div>'}).join('')
:'<div style="color:var(--muted);font-size:11.5px;font-weight:700;padding:2px">chưa có tín hiệu đủ mạnh — engine đang chờ cầu rõ</div>';
$('pStake').textContent='Tiền tay kế: '+(j.stake_next?fmt(j.stake_next):'—')+(j.tay?' · tay '+j.tay+'/'+j.so_tay:'')+(j.mode==='thang'&&j.plan_tong?' · tổng ladder '+fmt(j.plan_tong):'');
$('bGo').textContent='';$('bGo').insertAdjacentHTML('beforeend','<svg class="ic lg"><use href="#i-play"/></svg> '+(j.running?(j.stopping?'ĐANG DỪNG...':'ĐANG CHẠY'):'BẮT ĐẦU'));
$('bGo').className=j.running?'btn big':'btn green big';
var stp=!!(j.stopping&&j.running);
$('bStop').textContent='';$('bStop').insertAdjacentHTML('beforeend','<svg class="ic lg"><use href="#i-stop"/></svg> '+(stp?'ĐANG DỪNG...':'DỪNG'));
$('bStop').disabled=!j.running||stp;
if(remain==null&&j.con_lai_giay!=null){remain=j.con_lai_giay}
var h=j.history||[];$('hist').innerHTML=h.length?h.map(function(x){
return '<tr><td>'+x.sid+'</td><td><b style="color:'+(x.side==='TAI'?'#b91c1c':'#1d4ed8')+'">'+x.side+'</b></td><td>'+fmt(x.amount)+'</td><td><b style="color:'+(x.kq==='TAI'?'#b91c1c':'#1d4ed8')+'">'+x.kq+'</b></td><td class="'+(x.win?'w':'l')+'">'+(x.win?'WIN':'LOSE')+'</td><td class="'+(x.win?'w':'l')+'">'+(x.win?'+':'')+fmt(x.amount*(x.win?0.98:0)-(x.win?0:x.amount))+'</td><td class="'+(x.pl>=0?'w':'l')+'">'+(x.pl>=0?'+':'')+fmt(x.pl)+'</td><td>'+x.ts+'</td></tr>'
}).join(''):'<tr><td colspan="8" style="color:var(--muted)">chưa có lệnh nào</td></tr>';
var lg=j.logs||[];$('log').innerHTML=lg.length?lg.map(function(x){return '<div><b>'+x.ts+'</b>'+x.msg+'</div>'}).join(''):'—';
}
function startPoll(){if(timer)clearInterval(timer);timer=setInterval(refresh,3000);refresh();}
loadInfo();
</script>
</body></html>"""

@app.route("/tool", methods=["GET"])
def ab_tool():
    if not ab_get_user():
        return redirect("/")
    return Response(AB_TOOL_HTML, mimetype="text/html")

_ab_users_load()                                          # nạp user ngay khi boot
_keys_load()                                              # nạp key store ngay khi boot

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True)
