"""
════════════════════════════════════════════════════════════════════════════════
PAW TX WEB · SÀN AUTO CƯỢC 2 BÀN (HŨ + MD5) — FILE ĐỘC LẬP · ADAPT ENGINE v71 + CƯỢC THÔNG MINH (VỐN × ĐỘ TIN × GỠ LỖ) · GIAO DIỆN MỚI TOÀN BỘ v72
════════════════════════════════════════════════════════════════════════════════
MỚI Ở BẢN v72
  · Engine v71: ENSEMBLE CỬA SỔ — fit đồng thời mọi cửa sổ ứng viên (12/16/20/30/45),
    gộp xác suất theo điểm walk-forward (không bỏ phiếu cửa sổ nào); thêm Markov bậc 3;
    HIỆU CHUẨN LIVE — winrate live <45% sau 40 lệnh thì tự siết niềm tin 25%.
  · Giao diện mới 100%: trang chủ · tool · admin (theme tím/Xanh dương, không dính theme cũ).
  · ADMIN KHÔNG LỘ: bỏ nút/link admin khỏi trang chủ. Khu vực admin chỉ hiện nội dung
    (kể cả Backup) SAU KHI đăng nhập đúng mật khẩu; sai nhiều lần bị rate-limit 10 phút.
  · Admin chuyên sâu: tab Tổng quan (bảng não engine live từng bàn) · tạo key LẺ + HÀNG
    LOẠT (tới 100 key/lần) · tab Backup riêng (tải + nạp JSON) · tab Bảo mật (ĐỔI MẬT
    KHẨU ADMIN lưu hash PBKDF2 + đăng xuất). API mới: /adm/engine /adm/key/bulk
    /adm/pass /adm/logout.
1 file duy nhất + requirements.txt → GitHub mới → Render server mới. Không dính
file app nào trước đây; admin + key tự xây trong file này.

LUỒNG NGƯỜI DÙNG
  /         trang chủ: đăng ký + đăng nhập (nền trắng, trang trí xúc xắc)
  /tool     nhập KEY → server check → đếm ngược hạn key trên đầu trang →
            đăng nhập tài khoản game (HŨ hoặc MD5) → tool auto cược:
            dự đoán phiên kế + tỉ lệ tự đo + tiền tay kế, cấu hình cược
            (gấp thép xN / bảng tay tùy chỉnh), chốt lãi / dừng lỗ,
            bắt đầu / dừng, bảng lịch sử win/lose, nhật ký
  /admin    KHÔNG có link công khai — bạn tự nhớ đường dẫn (khuyến nghị đổi đường dẫn
            khi deploy nếu muốn kín hơn). Trang chỉ hiện form đăng nhập; SAU KHI ĐĂNG
            NHẬP mới có: tổng quan · não engine live · key (lẻ + hàng loạt) · người dùng
            (lãi/lỗ từng bàn · nhật ký chạy từ xa · reset setting · đá phiên · xóa) ·
            backup JSON tải/nạp · bảo mật (đổi mật khẩu admin · đăng xuất) ·
            tổng lãi/lỗ + tổng lệnh live · tự động làm mới 15s ·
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
app.secret_key = os.getenv("SECRET_KEY", "paw-tx-fixed-secret-change-me")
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

# ════════════════════════════════════════════════════════════════════════════════
#  ENGINE v71 — PHÂN TÍCH THỐNG KÊ THẬT TRÊN CỬA SỔ NGẮN (Bayes + ENSEMBLE cửa sổ)
#   1. Mỗi phiên fit đồng thời MỌI cửa sổ ứng viên (12/16/20/30/45 phiên) và GỘP
#      xác suất theo điểm walk-forward của từng cửa sổ — không bỏ phiếu cửa sổ nào.
#   2. Trên cửa sổ đó FIT nhiều mô hình cầu thật: tung xu công bằng · lệch tần suất ·
#      bệt/đảo (Markov 1 tham số) · Markov bậc 1 · bậc 2 · theo điểm xúc xắc.
#   3. So sánh mô hình bằng marginal likelihood (Bayes, tự phạt mô hình rườm rà) →
#      xác suất hậu nghiệm từng mô hình → dự đoán = trung bình có trọng số.
#   4. Kiểm định độc lập: runs test, z tần suất, hệ số tự tương quan, z điểm xúc xắc.
#   5. Walk-forward: engine tự chấm xem cách phân tích có thật sự ăn hơn tung xu
#      không. Chưa đủ bằng chứng → xác suất thu về 50% và nói thẳng "KHÔNG CÓ CẦU".
#  Không bịa độ tin cậy: % hiển thị = xác suất mô hình ước lượng được.
# ════════════════════════════════════════════════════════════════════════════════
AB_WIN_DEFAULT = int(os.getenv("AB_WIN", "24") or 24)
AB_WIN_CANDS   = (12, 16, 20, 30, 45)
AB_WIN_MIN, AB_WIN_MAX = 8, 80
AB_BUF_MAX     = 160
AB_CONF_MAX    = 68
AB_TAKE_CONF   = 55
AB_TRUE_P      = 105.0 / 216.0
AB_EV_TXT      = "xúc xắc công bằng: không cầu nào thắng được nhà cái dài hạn"
AB_FLIP_N      = 4
_PRIOR_A       = 1.5

REGIME_VN = {"bet": "BỆT", "dao": "ĐẢO 1-1", "nhip": "NHỊP LẶP", "lac": "KHÔNG CÓ CẦU"}


def _clean_seq(seq):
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
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def _lb(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def _ml(t, f, a=_PRIOR_A):
    """log marginal likelihood Beta-Bernoulli (t thành công, f thất bại)."""
    return _lb(a + t, a + f) - _lb(a, a)


def _pp(t, f, a=_PRIOR_A):
    return (t + a) / (t + f + 2.0 * a)


def _band(p):
    return 0 if p <= 7 else (1 if p <= 9 else (2 if p <= 11 else (3 if p <= 13 else 4)))


def _markov(w, state_of, k):
    c = {}
    for i in range(k, len(w)):
        cc = c.setdefault(state_of(i), [0, 0])
        cc[w[i]] += 1
    ll = k * math.log(0.5) + sum(_ml(v[1], v[0]) for v in c.values())
    v = c.get(state_of(len(w)), [0, 0])
    return ll, _pp(v[1], v[0])


# tên hiển thị + prior của từng mô hình (tổng prior = 1, tung xu giữ phần lớn)
_MODELS = (("coin", "Tung xu công bằng", 0.36), ("freq", "Lệch tần suất", 0.05),
           ("persist", "Bệt/Đảo", 0.12), ("ord1", "Markov bậc 1", 0.08),
           ("ord2", "Markov bậc 2", 0.06), ("ord3", "Markov bậc 3", 0.03),
           ("pts", "Theo điểm xúc xắc", 0.07),
           ("cycle", "Chu kỳ lặp", 0.08), ("haz", "Tuổi thọ cầu bệt", 0.07),
           ("alt", "Tuổi thọ cầu 1-1", 0.04), ("rl", "Nhịp cầu 2-2 / 3-3 / 1-2-3", 0.04))


def _ages(w):
    """age[i] = độ dài đoạn bệt kết thúc tại w[i-1]; alt[i] = độ dài đoạn đảo 1-1 kết thúc tại w[i-1]."""
    n = len(w)
    age, alt = [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        if i >= 2 and w[i - 1] == w[i - 2]:
            age[i] = age[i - 1] + 1
            alt[i] = 0
        else:
            age[i] = 1
            alt[i] = (alt[i - 1] + 1) if i >= 2 else 0
    return age, alt


def _hazard_fit(w, cap=5):
    """Đo tuổi thọ cầu: theo (cửa đang bệt, tuổi cầu) xem lịch sử gãy ở đâu → xác suất cầu TIẾP TỤC.
    Trả (loglik, p_tai_next, p_same, age, last)."""
    n = len(w)
    age, _ = _ages(w)
    c = {}
    for i in range(1, n):
        k = (w[i - 1], min(age[i], cap))
        v = c.setdefault(k, [0, 0])           # [khác, giống]
        v[1 if w[i] == w[i - 1] else 0] += 1
    ll = math.log(0.5) + sum(_ml(v[1], v[0]) for v in c.values())
    v = c.get((w[-1], min(age[n], cap)), [0, 0])
    p_same = _pp(v[1], v[0])
    return ll, (p_same if w[-1] == 1 else 1.0 - p_same), p_same, age[n], w[-1]


def _alt_fit(w, cap=5):
    """Tuổi thọ cầu đảo 1-1: đã đảo liên tiếp bao nhiêu nhịp thì thường gãy."""
    n = len(w)
    _, alt = _ages(w)
    c = {}
    for i in range(2, n):
        v = c.setdefault(min(alt[i], cap), [0, 0])      # [giống(gãy đảo), khác(đảo tiếp)]
        v[1 if w[i] != w[i - 1] else 0] += 1
    ll = 2 * math.log(0.5) + sum(_ml(v[1], v[0]) for v in c.values())
    v = c.get(min(alt[n], cap), [0, 0])
    p_diff = _pp(v[1], v[0])
    return ll, (p_diff if w[-1] == 0 else 1.0 - p_diff)


def _rl_fit(w):
    """Nhịp độ dài đoạn: ngữ cảnh = (tuổi đoạn hiện tại, độ dài đoạn TRƯỚC) → cầu 2-2, 3-3, 1-2-1, 1-2-3..."""
    n = len(w)
    age, _ = _ages(w)
    prev = [0] * (n + 1)
    for i in range(1, n + 1):
        if i >= 2 and w[i - 1] == w[i - 2]:
            prev[i] = prev[i - 1]
        else:
            prev[i] = age[i - 1] if i >= 2 else 0
    c = {}
    for i in range(2, n):
        v = c.setdefault((min(age[i], 4), min(prev[i], 4)), [0, 0])
        v[1 if w[i] == w[i - 1] else 0] += 1
    ll = 2 * math.log(0.5) + sum(_ml(v[1], v[0]) for v in c.values())
    v = c.get((min(age[n], 4), min(prev[n], 4)), [0, 0])
    p_same = _pp(v[1], v[0])
    return ll, (p_same if w[-1] == 1 else 1.0 - p_same)


def _fit_window(w, pb=None, adj=None):
    """Fit mọi mô hình trên cửa sổ w → (p_tai_hỗn_hợp, [(key, tên, hậu_nghiệm, p_tai)])."""
    n = len(w)
    if n < 4:
        return 0.5, []
    ll, pr = {}, {}
    ll["coin"], pr["coin"] = n * math.log(0.5), 0.5
    t = sum(w)
    ll["freq"], pr["freq"] = _ml(t, n - t), _pp(t, n - t)
    same = sum(1 for i in range(1, n) if w[i] == w[i - 1])
    diff = (n - 1) - same
    ll["persist"] = math.log(0.5) + _ml(same, diff)
    q = _pp(same, diff)
    pr["persist"] = q if w[-1] == 1 else 1.0 - q
    ll["ord1"], pr["ord1"] = _markov(w, lambda i: w[i - 1], 1)
    if n >= 10:
        ll["ord2"], pr["ord2"] = _markov(w, lambda i: (w[i - 2], w[i - 1]), 2)
    if n >= 48:                            # v71: bậc 3 — chỉ mở khi đủ dữ liệu, Bayes tự phạt nếu vô ích
        ll["ord3"], pr["ord3"] = _markov(w, lambda i: (w[i - 3], w[i - 2], w[i - 1]), 3)
    if pb and len(pb) == n:
        ll["pts"], pr["pts"] = _markov(w, lambda i: pb[i - 1], 1)
    if n >= 8:
        ll["haz"], pr["haz"] = _hazard_fit(w)[:2]
        ll["alt"], pr["alt"] = _alt_fit(w)
    if n >= 10:
        ll["rl"], pr["rl"] = _rl_fit(w)
    # chu kỳ lặp: kết quả giống k phiên trước (k=2..5), chọn k tốt nhất (phạt vì phải chọn k)
    if n >= 10:
        bestc = None
        for kk in (2, 3, 4, 5):
            m_ = sum(1 for i in range(kk, n) if w[i] == w[i - kk])
            lc = _ml(m_, (n - kk) - m_) + kk * math.log(0.5)
            if bestc is None or lc > bestc[0]:
                bestc = (lc, kk, _pp(m_, (n - kk) - m_))
        ll["cycle"] = bestc[0] - math.log(4)
        pr["cycle"] = bestc[2] if w[-bestc[1]] == 1 else 1.0 - bestc[2]
    # TÁCH tần suất khỏi mô hình cầu: mô hình theo ngữ cảnh chỉ được dự đoán phần LỆCH so với tần suất chung,
    # nếu không cửa sổ nào hơi nhiều TÀI là mọi mô hình cùng ra TÀI (lỗi "full TÀI")
    pfreq = pr["freq"]
    for k_ in ("ord1", "ord2", "pts"):
        if k_ in pr:
            pr[k_] = max(0.02, min(0.98, pr[k_] - pfreq + 0.5))
    keys = [k for k, _, _ in _MODELS if k in ll]
    pri = {k: pw for k, _, pw in _MODELS}
    mx = max(math.log(pri[k]) + ll[k] for k in keys)
    wts = {k: math.exp(math.log(pri[k]) + ll[k] - mx) * ((adj or {}).get(k, 1.0)) for k in keys}
    z = sum(wts.values())
    names = {k: nm for k, nm, _ in _MODELS}
    comps = [(k, names[k], wts[k] / z, pr[k]) for k in keys]
    p = sum(c[2] * c[3] for c in comps)
    return max(0.02, min(0.98, p)), comps


def _runs_test(w):
    """Wald–Wolfowitz: z<0 → nhiều bệt hơn ngẫu nhiên, z>0 → nhiều đảo hơn."""
    n = len(w)
    n1 = sum(w)
    n0 = n - n1
    if n < 8 or n1 == 0 or n0 == 0:
        return 0.0
    R = len(_runs_of(w))
    mu = 2.0 * n1 * n0 / n + 1.0
    var = (mu - 1.0) * (mu - 2.0) / (n - 1.0)
    return (R - mu) / math.sqrt(var) if var > 0 else 0.0


def _eval_window(b, pbuf, W, span=60, per_model=False):
    """Walk-forward cửa sổ W. Trả (gain, cnt, hit, điểm_ưu_tiên_phiên_mới[, gain từng mô hình])."""
    n = len(b)
    gain, cnt, hit, sd = 0.0, 0, 0, 0.0
    mg = {}
    for t in range(max(W, n - span), n):
        win = b[t - W:t]
        pb = pbuf[t - W:t] if pbuf else None
        p, comps = _fit_window(win, pb)
        pa = p if b[t] == 1 else 1.0 - p
        term = math.log(max(pa, 1e-6) / 0.5)
        dsc = 0.93 ** (n - 1 - t)                      # phiên càng mới càng nặng → bắt cầu đổi nhịp sớm
        gain += term
        sd += dsc * term
        cnt += 1
        if abs(p - 0.5) > 1e-9 and ((p > 0.5) == (b[t] == 1)):
            hit += 1
        if per_model:
            for k, _, _, pm in comps:
                pk = pm if b[t] == 1 else 1.0 - pm
                mg[k] = mg.get(k, 0.0) + dsc * math.log(max(pk, 1e-6) / 0.5)
    return (gain, cnt, hit, sd, mg) if per_model else (gain, cnt, hit, sd)


def _auto_win(b, pbuf):
    """Tự chọn cửa sổ theo walk-forward (ưu tiên hiệu quả phiên GẦN). Trả (W, gain, cnt, hit)."""
    n = len(b)
    elig = [W for W in AB_WIN_CANDS if n >= W + 14]
    if not elig:
        return max(AB_WIN_MIN, min(n, AB_WIN_DEFAULT)), 0.0, 0, 0
    best = None
    for W in elig:
        g, c, h, sd = _eval_window(b, pbuf, W)
        if best is None or sd > best[4]:
            best = (W, g, c, h, sd)
    W, g, c, h, _ = best
    return W, g - math.log(len(elig)), c, h


def _model_adj(b, pbuf, W):
    """Hedge: mô hình nào GẦN ĐÂY đang đoán đúng thì tăng trọng số, đang sai thì hạ — theo từng lúc."""
    n = len(b)
    if n < W + 10:
        return None
    mg = _eval_window(b, pbuf, W, span=24, per_model=True)[4]
    return {k: math.exp(max(-2.0, min(2.0, 0.6 * g))) for k, g in mg.items() if k != "coin"}


class _AdaptCore:
    def __init__(self):
        self.win, self.win_acc = AB_WIN_DEFAULT, 0.0
        self.last_regime = "lac"
        self.live_n = 0
        self.live_hit = 0
        self.last_side = None
        self.rel, self.rel_reg = {}, {}

    def analyze(self, seq, pts):
        b = _bits_of(_clean_seq(seq))[-AB_BUF_MAX:]
        n = len(b)
        pbuf = None
        if pts and len(pts) >= n:
            pbuf = [_band(p) for p in list(pts)[-n:]] if n else None
        # v71: ENSEMBLE CỬA SỔ — fit TẤT CẢ cửa sổ ứng viên, gộp xác suất theo điểm
        # walk-forward (cửa sổ đang "ăn" nặng phiếu nhất nhưng không loại bỏ cửa sổ khác;
        # cầu đổi nhịp thì các cửa sổ khác tự nâng trọng số lên → chuyển mạch mượt, không giật)
        cand = []
        for Wc in ([Wx for Wx in AB_WIN_CANDS if n >= Wx + 14]
                   or [max(AB_WIN_MIN, min(n, AB_WIN_DEFAULT))]):
            g, c, h, sd = _eval_window(b, pbuf, Wc)
            cand.append((Wc, g, c, h, sd))
        W = max(cand, key=lambda x: x[4])[0]
        gain = max(c[1] for c in cand)
        cnt = max(c[2] for c in cand)
        hit = max(cand, key=lambda x: x[4])[3]
        w_sum, p_mix, comps = 0.0, 0.0, []
        for Wc, _g, _c, _h, sd in cand:
            wt = math.exp(max(-2.0, min(2.0, 0.5 * sd)))
            wi = b[-Wc:]
            pbi = pbuf[-Wc:] if pbuf else None
            pi, ci = _fit_window(wi, pbi, _model_adj(b, pbuf, Wc))
            p_mix += wt * pi
            w_sum += wt
            if Wc == W:
                comps = ci
        p_mix = p_mix / w_sum if w_sum else 0.5
        w = b[-W:]
        edge_ok = cnt >= 25 and gain >= 1.5
        shrink = min(1.0, gain / 4.0) if edge_ok else 0.0
        # hậu nghiệm của hỗn hợp mô hình, co về 50% khi cửa sổ còn ngắn (ít mẫu thì không được tự tin)
        p_fin = 0.5 + (p_mix - 0.5) * min(1.0, len(w) / 30.0)
        # v71: HIỆU CHUẨN LIVE — ăn thua thật trên lệnh đang chạy là thước cuối:
        # winrate live thấp (<45% sau 40 lệnh) → tự siết niềm tin 25% để không phình to
        if self.live_n >= 40 and (self.live_hit / float(self.live_n)) < 0.45:
            p_fin = 0.5 + (p_fin - 0.5) * 0.75
        if abs(p_fin - 0.5) >= 0.012:
            side_bit = 1 if p_fin > 0.5 else 0
        else:                                   # gần như tung xu: không để thiên về 1 cửa — đánh ngược cửa vừa đoán
            ls = self.last_side
            side_bit = (0 if ls == "TAI" else 1) if ls in ("TAI", "XIU") else (0 if (w and w[-1] == 1) else 1)
        side = "TAI" if side_bit else "XIU"
        pside = p_fin if side_bit else 1.0 - p_fin
        conf = int(round(min(AB_CONF_MAX, max(50.0, pside * 100.0))))
        z_run = _runs_test(w)
        t1 = sum(w)
        z_freq = (t1 - len(w) / 2.0) / math.sqrt(len(w) / 4.0) if w else 0.0
        zp = 0.0
        if pts:
            v = [x for x in list(pts)[-W:] if isinstance(x, (int, float))]
            if len(v) >= 6:
                zp = (sum(v) / len(v) - 10.5) / (2.96 / math.sqrt(len(v)))
        if z_run <= -1.64:
            reg = "bet"
        elif z_run >= 1.64:
            reg = "dao"
        elif edge_ok and comps and max(c[2] for c in comps if c[0] in ("ord1", "ord2")) > 0.5:
            reg = "nhip"
        else:
            reg = "lac"
        cau = ""
        if len(w) >= 8:
            _, _, p_same, age_now, last_b = _hazard_fit(w)
            rl = []
            cur, c0 = w[0], 1
            for x in w[1:]:
                if x == cur:
                    c0 += 1
                else:
                    rl.append((cur, c0)); cur, c0 = x, 1
            same_side = [L for s_, L in rl if s_ == last_b]
            tb = (sum(same_side) / len(same_side)) if same_side else 0.0
            mx = max(same_side) if same_side else 0
            nm = "TÀI" if last_b == 1 else "XỈU"
            if age_now >= 2:
                cau = "cầu BỆT %s tuổi %d (TB cầu %s %.1f · dài nhất %d) → xác suất GÃY ~%d%%" % (
                    nm, age_now, nm, tb, mx, int(round((1.0 - p_same) * 100)))
            else:
                cau = "đang đảo/đổi cầu (phiên cuối %s) · TB bệt %s %.1f phiên" % (nm, nm, tb)
        self.win, self.win_acc, self.last_regime, self.last_side = W, (hit / cnt if cnt else 0.0), reg, side
        post_struct = 1.0 - next((c[2] for c in comps if c[0] == "coin"), 1.0)
        sig = sorted(comps, key=lambda c: -(c[2] * abs(c[3] - 0.5)))
        signals = [{"ten": c[1], "side": ("TAI" if c[3] > 0.5 else "XIU"),
                    "s": round(max(c[3], 1.0 - c[3]), 3)} for c in sig if c[0] != "coin"][:4]
        ev_ok = cnt >= 12 and gain >= 1.5
        lvl = "RÕ" if (ev_ok and gain >= 3.0) else ("VỪA" if ev_ok else "YẾU")
        verdict = ("bằng chứng cầu: %s (%+.1f nat)" % (lvl, gain)) if cnt else \
                  ("dữ liệu còn ít (%d phiên) — phân tích trên toàn bộ phiên đang có" % n)
        goc = (((cau.replace("%", "%%") + " · ") if cau else "") + "cửa sổ %d phiên · runs z=%+.1f · lệch tần suất z=%+.1f · điểm z=%+.1f · "
               "P(cấu trúc)=%d%% · mô hình trúng walk-forward %d/%d · %s") % (
            W, z_run, z_freq, zp, int(round(post_struct * 100)), hit, cnt, verdict)
        return {"side": side, "conf": conf, "p_tai": round(p_fin, 4), "bet": True, "evid": lvl,
                "goc": goc, "so_goc": cnt, "win": W, "win_acc": round(hit / cnt, 3) if cnt else 0.0,
                "regime": REGIME_VN[reg], "signals": signals, "edge_ok": edge_ok,
                "tests": {"runs_z": round(z_run, 2), "freq_z": round(z_freq, 2), "point_z": round(zp, 2),
                          "p_struct": round(post_struct, 3), "gain_nat": round(gain, 2), "wf": [hit, cnt]}}

    def learn(self, bit):
        if self.last_side in ("TAI", "XIU"):
            self.live_n += 1
            self.live_hit += 1 if (self.last_side == "TAI") == (bit == 1) else 0
        self.last_side = None

    def state(self):
        return {"live_n": self.live_n, "live_hit": self.live_hit}

    def load_state(self, s):
        try:
            self.live_n = int(s.get("live_n") or 0)
            self.live_hit = int(s.get("live_hit") or 0)
        except Exception:
            pass


class _AdaptEngine:
    def __init__(self):
        self.core = _AdaptCore()

    def analyze(self, rows, seq, pts):
        try:
            return self.core.analyze(_clean_seq(seq), pts)
        except Exception as e:
            b = _bits_of(_clean_seq(seq))
            side = "XIU" if (b and sum(b[-7:]) * 2 > len(b[-7:])) else "TAI"
            return {"side": side, "conf": 50, "p_tai": 0.5, "bet": False,
                    "goc": "engine lỗi tạm (%s) — cửa dự phòng" % type(e).__name__, "so_goc": 0,
                    "win": self.core.win, "win_acc": 0.0, "regime": REGIME_VN["lac"], "signals": []}

    def feedback(self, actual):
        try:
            self.core.learn(1 if actual == "TAI" else 0)
        except Exception:
            pass

    def state(self):
        return self.core.state()

    def load_state(self, s):
        self.core.load_state(s or {})

    def report(self):
        c = self.core
        return {"engine": "ENGINE v71 · Bayes so sánh mô hình + ENSEMBLE cửa sổ + hiệu chuẩn live",
                "win": c.win, "win_acc": round(c.win_acc, 3), "regime": REGIME_VN.get(c.last_regime, c.last_regime),
                "live": "%d/%d" % (c.live_hit, c.live_n)}


class Engine:
    def __init__(self):
        self.core = _AdaptEngine()

    def tick(self):
        pass

    def analyze(self, sessions):
        seq, pts = [], []
        for s in (sessions or []):
            if not isinstance(s, dict):
                continue
            res = s.get("resultTruyenThong") or s.get("result")
            if res in ("TAI", "XIU"):
                seq.append(res)
                if isinstance(s.get("point"), (int, float)):
                    pts.append(s["point"])
        if len(pts) != len(seq):
            pts = []                              # điểm không khớp chuỗi → bỏ mô hình điểm
        return self.core.analyze(None, seq, pts)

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
    out = []
    try:
        for r in list(rows or [])[-AB_BUF_MAX:]:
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
        out = []
    try:
        tail = list(pts or [])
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
    def __init__(self, ban, who):
        self.ban, self.who = ban, who
        self.lk = threading.RLock()
        self.eng = Engine()
        self.path = os.path.join(ENGINE_DIR, "ab_engine71_%s_%s.json" % (ban, who))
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
    """Độ tin theo lịch sử lệnh thật (Wilson 90%) — mặc định 50 khi chưa đủ mẫu."""
    h = [x for x in (wins_hist or []) if x in (0, 1)]
    if len(h) < 15:
        return 50
    n = len(h); s = sum(h); z = 1.645
    p = s / float(n); d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m_ = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return int(round(min(AB_CONF_MAX, max(45, 100 * (c - m_) / d))))


def _ab_fallback_side(seq):
    b = _bits_of(_clean_seq(seq))[-9:]
    if not b:
        return "TAI", "chưa có dữ liệu"
    return ("XIU", "phiên cuối TÀI") if b[-1] == 1 else ("TAI", "phiên cuối XỈU")


def ab_predict(seq, pts, wins_hist, pressure=0.0, gate=True, sig_score=None,
               brain=None, rows=None, vao_tien="mo"):
    """Luôn phân tích và ra cửa TÀI/XỈU mọi phiên (tham số gate bị bỏ qua)."""
    seq = _clean_seq(seq)
    pts = list(pts or [])
    n = len(seq)
    br = brain if brain is not None else _brain("hu", "stream")
    try:
        d = br.predict(rows or [], seq, pts)
    except Exception as e:
        fb, why = _ab_fallback_side(seq)
        d = {"side": fb, "conf": 50, "p_tai": 0.5, "bet": False,
             "goc": "engine lỗi (%s) — %s" % (type(e).__name__, why), "so_goc": 0,
             "win": AB_WIN_DEFAULT, "win_acc": 0.0, "regime": REGIME_VN["lac"], "signals": []}
    side = d.get("side") if d.get("side") in ("TAI", "XIU") else "TAI"
    take = True                                      # luôn ra cửa mọi phiên — không bỏ, không chờ, không nghỉ
    che = "PHÂN TÍCH · CẦU %s" % (d.get("evid") or "YẾU")
    return {"p": round(float(d.get("p_tai") or 0.5), 4), "side": side, "conf": int(d.get("conf") or 50),
            "che_do": che, "take": take, "goc": str(d.get("goc") or ""), "so_goc": int(d.get("so_goc") or 0),
            "win": d.get("win"), "win_acc": d.get("win_acc"), "regime": str(d.get("regime") or ""),
            "signals": d.get("signals") if isinstance(d.get("signals"), list) else [],
            "phan_tich": d.get("tests") or {}}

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
class _PDict(dict):
    """dict tự lưu đĩa mỗi lần đổi → nhiều worker / restart vẫn giữ phiên đăng nhập."""
    def __init__(self, path):
        dict.__init__(self); self.path = path; self.reload()
    def reload(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict):
                dict.clear(self); dict.update(self, d)
        except (OSError, ValueError):
            pass
    def _save(self):
        try:
            tmp = self.path + ".%d.tmp" % os.getpid()
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(dict(self), f)
            os.replace(tmp, self.path)
        except OSError:
            pass
    def __setitem__(self, k, v):
        dict.__setitem__(self, k, v); self._save()
    def pop(self, k, *a):
        r = dict.pop(self, k, *a); self._save(); return r

_SESS_DIR = os.path.dirname(os.path.abspath(__file__)) or "."
_ab_web_sess = _PDict(os.getenv("AB_SESS_FILE", os.path.join(_SESS_DIR, "ab_sessions.json")))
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
    if s is None and tok:
        _ab_web_sess.reload(); s = _ab_web_sess.get(tok)       # worker khác vừa tạo phiên
    if not s or time.time() - s.get("ts", 0) > AB_SESS_TTL:
        _ab_web_sess.pop(tok, None)
        return None
    return s["user"]

def ab_key_state(key):
    """Trả (key_obj, lỗi) theo KEY STORE riêng của file này.
    Key chưa kích hoạt được kích hoạt NGAY TẠI ĐÂY (days tính từ giây này)."""
    kk = (key or "").strip().upper()
    k = KEYS.get(kk)
    if k is None:
        with _keys_lock:
            _keys_load()                                # admin (worker khác) có thể vừa tạo key
        k = KEYS.get(kk)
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
                    kl = "bet"
                    skip_sau = int(st.get("skip_sau") or 2)
                    if kl == "skip" and (self.loss_streak >= skip_sau or (self.ever_paused and self.loss_streak >= 1)):
                        self.paused = True; self.ever_paused = True
                        self.shadow = None; self._skip_left = 0
                    else:
                        # cooldown (chế độ auto cược): thua 2 tay liền → nghỉ 1 phiên, thua 4 → nghỉ 3
                        self._skip_left = 0                          # không nghỉ nguội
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
    ky_luat = "bet"                                  # chỉ còn AUTO CƯỢC: mọi phiên đều phân tích + ra cửa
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
        if rec is None:
            _ab_users_load(); rec = _ab_users.get(u)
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
_adm_sess = _PDict(os.getenv("AB_ADM_SESS_FILE", os.path.join(_SESS_DIR, "ab_adm_sess.json")))
_adm_sess.setdefault("tok", None); _adm_sess.setdefault("ts", 0.0)
AB_ADMIN_FILE = os.getenv("AB_ADMIN_FILE", os.path.join(_SESS_DIR, "ab_admin.json"))

def _adm_pass_ok(pw):
    """Mật khẩu admin ĐỔI ĐƯỢC: hash PBKDF2 lưu ab_admin.json; chưa đổi thì so ADMIN_PASS env."""
    try:
        with open(AB_ADMIN_FILE, "r", encoding="utf-8") as f:
            rec = json.load(f)
        if isinstance(rec, dict) and rec.get("salt") and rec.get("hash"):
            return hmac.compare_digest(str(rec["hash"]), _ab_hash(pw, str(rec["salt"])))
    except (OSError, ValueError):
        pass
    return hmac.compare_digest(str(pw or ""), AB_ADMIN_PASS)

def _adm_ok():
    tok = request.cookies.get("adm_tok", "")
    if tok and _adm_sess.get("tok") != tok:
        _adm_sess.reload()
    return bool(tok) and _adm_sess.get("tok") == tok and time.time() - _adm_sess["ts"] < 12 * 3600

@app.route("/adm/login", methods=["POST"])
def adm_login():
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr or "0")
    if not _ab_rl_ok(ip):
        return out({"ok": False, "thong_bao": "Thử quá nhiều lần, chờ 10 phút"}, 429)
    j = request.get_json(silent=True) or {}
    if not _adm_pass_ok(str(j.get("pass") or "")):                        # so sánh hằng thời gian
        print("[ADMIN] SA pass tu IP %s" % ip, flush=True)
        return out({"ok": False, "thong_bao": "Sai mật khẩu admin"}, 401)
    tok = secrets.token_hex(24)
    _adm_sess["tok"] = tok; _adm_sess["ts"] = time.time()
    resp = out({"ok": True, "thong_bao": "Admin đã vào"})
    resp.set_cookie("adm_tok", tok, max_age=12 * 3600, httponly=True, samesite="Lax")
    return resp

@app.route("/adm/logout", methods=["POST"])
def adm_logout():
    _adm_sess["tok"] = None; _adm_sess["ts"] = 0.0
    resp = out({"ok": True, "thong_bao": "Đã đăng xuất admin"})
    resp.delete_cookie("adm_tok")
    return resp

@app.route("/adm/pass", methods=["POST"])
def adm_pass():
    """Đổi mật khẩu admin (lưu hash PBKDF2) — khuyến nghị đổi ngay khỏi mật khẩu env mặc định."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    if not _adm_pass_ok(str(j.get("old") or "")):
        return out({"ok": False, "thong_bao": "Mật khẩu hiện tại không đúng"}, 401)
    new = str(j.get("new") or "")
    if len(new) < 8:
        return out({"ok": False, "thong_bao": "Mật khẩu mới tối thiểu 8 ký tự"}, 400)
    salt = secrets.token_hex(16)
    try:
        tmp = AB_ADMIN_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"salt": salt, "hash": _ab_hash(new, salt), "changed_at": now_iso()}, f)
        os.replace(tmp, AB_ADMIN_FILE)
    except OSError as e:
        return out({"ok": False, "thong_bao": "Ghi đĩa lỗi: %s" % e}, 500)
    return out({"ok": True, "thong_bao": "Đã đổi mật khẩu admin — lần sau dùng mật khẩu mới"})

@app.route("/adm/key/bulk", methods=["POST"])
def adm_key_bulk():
    """Tạo hàng loạt key cùng gói / cùng hạn — mỗi key một dòng riêng."""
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
    try:
        count = int(j.get("count"))
    except (TypeError, ValueError):
        count = 1
    count = max(1, min(100, count))
    made = []
    with _keys_lock:
        for _ in range(count):
            rec = _key_new(name, package, days, note)
            made.append(rec["key"])
        _keys_save()
    return out({"ok": True, "thong_bao": "Đã tạo %d key" % len(made), "keys": made, "count": len(made)})

@app.route("/adm/engine", methods=["GET"])
def adm_engine():
    """Báo cáo não thuật toán từng bàn: engine, cửa sổ đang dùng, chế độ cầu, tỉ lệ ăn live."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _BRAINS_LOCK:
        items = list(_BRAINS.items())
    rows = []
    for k, br in items:
        try:
            rp = dict(br.report() or {})
        except Exception:
            rp = {}
        rp["nao"] = k
        rows.append(rp)
    return out({"ok": True, "brains": rows})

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

AB_ADMIN_HTML = """
<!DOCTYPE html>
<html lang="vi"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#060911">
<title>Khu vực vận hành</title>
<style>
:root{--bg:#060911;--s1:#0c1220;--s2:#111a2e;--line:#1f2a47;--line2:#2b3a63;--ink:#e9eefb;--muted:#8792b4;--ok:#2ce5a7;--bad:#ff5d7a;--gold:#ffd166;--cy:#22d3ee;--vio:#8b5cf6;--r:16px}
*{margin:0;padding:0;box-sizing:border-box;font-family:Inter,'Segoe UI',system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}
html{color-scheme:dark}
body{background:var(--bg);color:var(--ink);min-height:100vh;line-height:1.5;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background:radial-gradient(44% 30% at 82% 0%,rgba(34,211,238,.12),transparent 66%),radial-gradient(40% 28% at 8% 100%,rgba(139,92,246,.12),transparent 66%)}
.ic{width:18px;height:18px;vertical-align:-4px}
.wrap{max-width:1120px;margin:0 auto;padding:0 16px;position:relative;z-index:2}
.top{position:sticky;top:0;z-index:20;background:rgba(6,9,17,.85);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.tin{max-width:1120px;margin:0 auto;display:flex;align-items:center;gap:9px;padding:11px 16px;flex-wrap:wrap}
.brand{font-weight:800;font-size:16px;display:flex;gap:9px;align-items:center;letter-spacing:.3px}
.die{width:32px;height:32px;border-radius:10px;display:grid;place-items:center;color:#fff;background:linear-gradient(140deg,var(--cy),#3b82f6);box-shadow:0 8px 20px rgba(34,211,238,.35)}
.die svg{width:18px;height:18px}.sp{flex:1}
.card{border:1px solid var(--line);border-radius:var(--r);padding:20px;background:rgba(12,18,32,.88);backdrop-filter:blur(8px);box-shadow:0 18px 42px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.04);margin-bottom:16px;position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(34,211,238,.55),rgba(139,92,246,.45),transparent)}
.card h3{font-size:17px;font-weight:800;margin-bottom:4px;display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.sub{color:var(--muted);font-size:13px;margin-bottom:14px;line-height:1.6}
.btn{border:0;background:linear-gradient(135deg,var(--cy),#3b82f6);color:#04121c;padding:10px 18px;min-height:44px;border-radius:12px;font-weight:800;cursor:pointer;font-size:14px;display:inline-flex;align-items:center;gap:8px;justify-content:center;text-decoration:none;transition:.15s}
.btn:hover{filter:brightness(1.1)}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line2)}
.btn.red{background:linear-gradient(135deg,#ff5d7a,#e11d48);color:#fff}
.btn.mini{padding:6px 11px;min-height:32px;font-size:12px;border-radius:9px}
label{display:block;font-size:11px;font-weight:800;margin:12px 0 6px;letter-spacing:.6px;color:#96a2c6;text-transform:uppercase}
input{width:100%;min-height:46px;padding:10px 14px;border:1px solid var(--line);border-radius:12px;font-size:15px;outline:none;background:var(--bg);color:var(--ink);transition:.15s}
input:focus{border-color:var(--cy);box-shadow:0 0 0 3px rgba(34,211,238,.16)}
.msg{margin-top:12px;font-size:13.5px;font-weight:700;min-height:18px}.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.stat{display:grid;grid-template-columns:repeat(4,1fr);gap:11px;margin:16px 0}
@media(max-width:860px){.stat{grid-template-columns:repeat(2,1fr)}}
.k{border:1px solid var(--line);border-radius:14px;padding:13px;background:var(--s1);display:flex;gap:11px;align-items:center}
.k .ki{width:38px;height:38px;border:1px solid var(--line2);border-radius:11px;display:flex;align-items:center;justify-content:center;flex:none;color:#67e8f9;background:rgba(34,211,238,.08)}
.k .ki svg{width:18px;height:18px}
.k b{display:block;font-size:10px;color:var(--muted);letter-spacing:.7px;font-weight:800}
.k span{font-size:19px;font-weight:900;word-break:break-word}
.pos{color:var(--ok)}.neg{color:var(--bad)}
.tabs{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;background:var(--bg);border:1px solid var(--line);border-radius:13px;padding:4px;margin:16px 0}
@media(max-width:860px){.tabs{grid-template-columns:repeat(3,1fr)}}
.tabs button{border:0;background:transparent;color:var(--muted);min-height:42px;border-radius:10px;font-weight:800;font-size:12.5px;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px;transition:.15s;padding:6px 4px}
.tabs button svg{width:14px;height:14px}
.tabs button.on{background:linear-gradient(135deg,var(--cy),#3b82f6);color:#04121c;box-shadow:0 6px 16px rgba(34,211,238,.3)}
.tabpage{display:none}.tabpage.on{display:block}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-size:10.5px;color:var(--muted);text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);letter-spacing:.5px;white-space:nowrap}
td{padding:8px 6px;border-bottom:1px solid rgba(31,42,71,.7);font-weight:600;vertical-align:top}
.pill{border:1px solid var(--line2);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:800;white-space:nowrap;display:inline-flex;gap:4px;align-items:center;background:rgba(255,255,255,.04)}
.pill.g{background:rgba(44,229,167,.14);color:var(--ok);border-color:rgba(44,229,167,.5)}
.pill.y{background:rgba(255,209,102,.12);color:var(--gold);border-color:rgba(255,209,102,.45)}
.pill.r{background:rgba(255,93,122,.12);color:var(--bad);border-color:rgba(255,93,122,.5)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;background:#31406b}
.dot.live{background:var(--ok);box-shadow:0 0 8px var(--ok)}
.muted{color:var(--muted);font-weight:600;font-size:11.5px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
@media(max-width:860px){.grid2{grid-template-columns:1fr}}
.rowbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 14px}
.switch{display:inline-flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;cursor:pointer;user-select:none}
.switch input{width:auto;min-height:0;accent-color:var(--cy)}
.qdays{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.qdays button{border:1px solid var(--line2);background:rgba(255,255,255,.04);color:var(--ink);border-radius:9px;padding:6px 13px;font-weight:800;font-size:12px;cursor:pointer}
.qdays button:hover{border-color:var(--cy)}
.search{margin-bottom:12px;max-width:380px;padding-left:36px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%238792b4' stroke-width='2'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='M20 20l-3.5-3.5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-size:15px;background-position:11px center}
.logline{font-size:12px;padding:5px 8px;border-bottom:1px solid rgba(31,42,71,.7);font-weight:600;line-height:1.55}
.hrow{display:flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;padding:6px 8px;border-bottom:1px solid rgba(31,42,71,.7);flex-wrap:wrap}
.mlabel{font-size:11px;font-weight:800;color:var(--muted);letter-spacing:.6px;margin:14px 0 5px}
#modal{position:fixed;inset:0;background:rgba(3,5,11,.72);backdrop-filter:blur(4px);z-index:50;display:none;align-items:center;justify-content:center;padding:16px}
#modal.on{display:flex}
.mbox{background:var(--s1);border:1px solid var(--line2);border-radius:18px;box-shadow:0 28px 60px rgba(0,0,0,.6);max-width:680px;width:100%;max-height:84vh;overflow:auto;padding:18px}
.mhead{display:flex;gap:10px;align-items:center;margin-bottom:10px}
.mhead h3{flex:1;margin:0}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px;max-width:360px}
.toast{border:1px solid var(--line2);background:var(--s2);color:var(--ink);padding:11px 15px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 14px 30px rgba(0,0,0,.55);animation:pop .2s;display:flex;gap:8px;align-items:center}
.toast.good{border-color:rgba(44,229,167,.5);color:var(--ok)}
.toast.bad{border-color:rgba(255,93,122,.5);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
.hint{border:1px solid var(--line);border-left:3px solid var(--cy);border-radius:12px;padding:12px 14px;font-size:12.5px;color:#b9c4e2;line-height:1.65;background:var(--s2)}
.bignum{font-size:30px;font-weight:900;letter-spacing:-.5px}
</style>
</head><body>
<svg style="display:none" xmlns="http://www.w3.org/2000/svg">
<symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 3l8 3v5c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9 12l2 2 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-key" viewBox="0 0 24 24"><circle cx="8" cy="15" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M11 12L21 2M16 7l3 3M13 10l2 2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-users" viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2.5 20c.8-3.4 3.4-5 6.5-5s5.7 1.6 6.5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="17.5" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16.5 14.6c2.6.3 4.4 1.7 5 4.4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-dl" viewBox="0 0 24 24"><path d="M12 3v12M7 10l5 5 5-5M4 21h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-ul" viewBox="0 0 24 24"><path d="M12 15V3M7 8l5-5 5 5M4 21h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-out" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-coin" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7v10M15 9c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2.2 0 2.8 6 1.6 6 4.4 0 1.4-1.3 2.2-3 2.2-1.4 0-2.5-.5-3-1.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-bot" viewBox="0 0 24 24"><rect x="4" y="8" width="16" height="11" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 8V4M8 4h8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="9" cy="13" r="1" fill="currentColor"/><circle cx="15" cy="13" r="1" fill="currentColor"/><path d="M9.5 16.5h5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-doc" viewBox="0 0 24 24"><path d="M6 3h9l4 4v14H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M14 3v5h5M9 12h6M9 16h6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-refresh" viewBox="0 0 24 24"><path d="M21 12a9 9 0 1 1-2.6-6.3M21 3v6h-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-gear" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-target" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7v5l3.5 2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 2L4 14h6l-1 8 9-12h-6z" fill="currentColor"/></symbol>
<symbol id="i-cpu" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><rect x="10" y="10" width="4" height="4" fill="currentColor"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-lock" viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2"/></symbol>
</svg>

<div class="top"><div class="tin">
<div class="brand"><div class="die"><svg><use href="#i-shield"/></svg></div>KHO VẬN HÀNH <span class="muted" style="font-size:11px;font-weight:800;letter-spacing:1px">· RIÊNG TƯ</span></div><div class="sp"></div>
<span class="muted" id="clockTop"></span>
</div></div>

<div class="wrap" style="padding-top:22px;padding-bottom:40px">

<div class="card" id="loginCard" style="max-width:460px;margin:40px auto">
<h3><svg class="ic"><use href="#i-lock"/></svg> Đăng nhập quản trị</h3>
<div class="sub">Khu vực này chỉ dành cho admin. Toàn bộ dữ liệu, gồm cả Backup, chỉ hiện sau khi đăng nhập đúng mật khẩu. Sai nhiều lần sẽ bị chờ 10 phút.</div>
<label>MẬT KHẨU ADMIN</label><input id="pw" type="password" autocomplete="current-password">
<button class="btn" style="margin-top:14px;width:100%" onclick="doLogin()">Mở kho <svg class="ic"><use href="#i-bolt"/></svg></button>
<div class="msg" id="m"></div>
</div>

<div id="panel" style="display:none">
<div class="stat">
<div class="k"><div class="ki"><svg><use href="#i-users"/></svg></div><div><b>NGƯỜI DÙNG</b><span id="stUser">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-users"/></svg></div><div><b>ĐANG ONLINE</b><span id="stOnl">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-key"/></svg></div><div><b>KEY HOẠT ĐỘNG</b><span id="stHoat">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-key"/></svg></div><div><b>KEY CHƯA KÍCH</b><span id="stChua">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-target"/></svg></div><div><b>TỔNG LƯỢT CƯỢC</b><span id="stCalls">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-bot"/></svg></div><div><b>AUTO ĐANG CHẠY</b><span id="stRun">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-bolt"/></svg></div><div><b>TỔNG LỆNH (LIVE)</b><span id="stLenh">0</span></div></div>
<div class="k"><div class="ki"><svg><use href="#i-coin"/></svg></div><div><b>TỔNG LÃI / LỖ</b><span id="stPL">0</span></div></div>
</div>

<div class="tabs">
<button id="tabO" class="on" onclick="tab('o')"><svg><use href="#i-cpu"/></svg> Tổng quan</button>
<button id="tabK" onclick="tab('k')"><svg><use href="#i-key"/></svg> Keys</button>
<button id="tabU" onclick="tab('u')"><svg><use href="#i-users"/></svg> Người dùng</button>
<button id="tabT" onclick="tab('t')"><svg><use href="#i-plus"/></svg> Tạo key</button>
<button id="tabB" onclick="tab('b')"><svg><use href="#i-dl"/></svg> Backup</button>
<button id="tabS" onclick="tab('s')"><svg><use href="#i-gear"/></svg> Bảo mật</button>
</div>

<div class="tabpage on" id="pageO">
<div class="card">
<h3><svg class="ic"><use href="#i-cpu"/></svg> Não thuật toán đang chạy <span class="muted">ENGINE v71 · Bayes + ensemble cửa sổ</span></h3>
<div class="sub">Mỗi bàn có một não riêng, tự học và lưu đĩa. Bảng dưới là trạng thái live: cửa sổ đang dùng, chế độ cầu nhận diện, tỉ lệ ăn thật trên lệnh live.</div>
<div style="overflow-x:auto"><table><thead><tr><th>NÃO</th><th>ENGINE</th><th>CỬA SỔ</th><th>CHẾ ĐỘ CẦU</th><th>LIVE (ăn/tổng)</th><th>WIN CỬA SỔ</th></tr></thead><tbody id="engT"><tr><td colspan="6" class="muted">chưa có dữ liệu</td></tr></tbody></table></div>
</div>
<div class="rowbar">
<label class="switch"><input type="checkbox" id="autoRef" checked> Tự động làm mới mỗi 15s</label>
<button class="btn ghost mini" onclick="loadAll()"><svg class="ic"><use href="#i-refresh"/></svg> Làm mới</button>
<span class="muted" id="lastSync"></span>
</div>
</div>

<div class="tabpage" id="pageK">
<div class="card">
<h3><svg class="ic"><use href="#i-key"/></svg> Quản lý key</h3>
<div class="sub">Khóa / gia hạn / xóa key · lượt cược · người dùng cuối</div>
<input class="search" id="q" placeholder="lọc theo key / tên / gói..." oninput="renderKeys()">
<div style="overflow-x:auto"><table id="kTable"><thead><tr><th>KEY</th><th>TRẠNG THÁI</th><th>DÙNG CUỐI</th><th>LƯỢT</th><th>THAO TÁC</th></tr></thead><tbody id="kt"></tbody></table></div>
</div>
</div>

<div class="tabpage" id="pageU">
<div class="card">
<h3><svg class="ic"><use href="#i-users"/></svg> Người dùng</h3>
<div class="sub">Tài khoản web · key đang gắn · tk game đã lưu · auto đang chạy · lãi/lỗ từng bàn · nhật ký chạy từ xa</div>
<input class="search" id="qu" placeholder="lọc theo tên / key..." oninput="renderUsers()">
<div style="overflow-x:auto"><table id="uTable"><thead><tr><th>USER</th><th>KEY</th><th>BÀN HŨ</th><th>BÀN MD5</th><th>THAO TÁC</th></tr></thead><tbody id="ut"></tbody></table></div>
</div>
</div>

<div class="tabpage" id="pageT">
<div class="grid2">
<div class="card">
<h3><svg class="ic"><use href="#i-plus"/></svg> Tạo key lẻ</h3>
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
<button class="btn" style="margin-top:14px;width:100%" onclick="createKey()"><svg class="ic"><use href="#i-plus"/></svg> TẠO KEY</button>
<div class="msg" id="km"></div>
</div>
<div class="card">
<h3><svg class="ic"><use href="#i-bolt"/></svg> Tạo hàng loạt</h3>
<div class="sub">Cùng gói + cùng hạn, mỗi key một dòng riêng. Tối đa 100 key / lần.</div>
<label>SỐ LƯỢNG KEY (1–100)</label><input id="bkCount" inputmode="numeric" placeholder="10">
<label>TÊN ĐẶT CHUNG</label><input id="bkName" placeholder="đại_lý_B">
<label>GÓI</label><input id="bkPkg" placeholder="tuần">
<label>SỐ NGÀY (0 = vĩnh viễn)</label><input id="bkDays" inputmode="numeric" placeholder="7">
<div class="qdays">
<button onclick="$('bkDays').value=1">1 ngày</button>
<button onclick="$('bkDays').value=7">7 ngày</button>
<button onclick="$('bkDays').value=30">30 ngày</button>
</div>
<button class="btn" style="margin-top:14px;width:100%" onclick="bulkCreate()"><svg class="ic"><use href="#i-bolt"/></svg> TẠO HÀNG LOẠT</button>
<div class="msg" id="bkm"></div>
<div id="bulkOut" style="display:none;margin-top:12px">
<div class="mlabel">KEY VỪA TẠO (bấm vào ô để copy từng key)</div>
<div id="bulkList" style="font-size:12.5px;font-weight:700;line-height:2;color:var(--gold);cursor:pointer"></div>
</div>
</div>
</div>
</div>

<div class="tabpage" id="pageB">
<div class="grid2">
<div class="card">
<h3><svg class="ic"><use href="#i-dl"/></svg> Tải backup JSON</h3>
<div class="sub">Gói toàn bộ key + người dùng (kèm cấu hình cược, tk game mã hóa) thành 1 file JSON. Nên tải định kỳ 1–2 ngày / lần.</div>
<button class="btn" onclick="dlBackup()"><svg class="ic"><use href="#i-dl"/></svg> TẢI BACKUP NGAY</button>
</div>
<div class="card">
<h3><svg class="ic"><use href="#i-ul"/></svg> Nạp lại backup</h3>
<div class="sub">Chọn file backup JSON đã tải trước đó. Key/user trùng bị GHI ĐÈ, key/user mới được THÊM — deploy lại server không sợ mất data.</div>
<input type="file" id="fBak" accept=".json,application/json" style="padding:9px" onchange="importBak(event)">
<div class="msg" id="bm"></div>
</div>
</div>
<div class="card">
<h3><svg class="ic"><use href="#i-doc"/></svg> Quy tắc key</h3>
<div class="sub">
Key kích hoạt lần đầu khi khách nhập tại /tool — hạn tính từ giây đó.<br><br>
Khóa = khách không chạy được auto, key vẫn còn đó, có thể mở lại.<br><br>
Gia hạn: chưa kích hoạt thì cộng vào số ngày, kích hoạt rồi thì cộng vào ngày hết hạn.<br><br>
User bị khóa key vẫn đăng nhập được web nhưng auto sẽ từ chối chạy.
</div>
</div>
</div>

<div class="tabpage" id="pageS">
<div class="grid2">
<div class="card">
<h3><svg class="ic"><use href="#i-lock"/></svg> Đổi mật khẩu admin</h3>
<div class="sub">Mật khẩu mặc định đặt bằng biến môi trường ADMIN_PASS. Đổi ở đây sẽ lưu hash PBKDF2 trên server và ưu tiên hơn mật khẩu env.</div>
<label>MẬT KHẨU HIỆN TẠI</label><input id="opw" type="password" autocomplete="current-password">
<label>MẬT KHẨU MỚI (tối thiểu 8 ký tự)</label><input id="npw" type="password" autocomplete="new-password">
<label>NHẬP LẠI MẬT KHẨU MỚI</label><input id="npw2" type="password" autocomplete="new-password">
<button class="btn" style="margin-top:14px" onclick="changePass()"><svg class="ic"><use href="#i-check"/></svg> ĐỔI MẬT KHẨU</button>
<div class="msg" id="sm"></div>
</div>
<div class="card">
<h3><svg class="ic"><use href="#i-shield"/></svg> Phiên &amp; an ninh</h3>
<div class="sub">
Mỗi lần đăng nhập tạo 1 token riêng, hạn 12 giờ, lưu server — đăng xuất ở bất kỳ máy nào cũng vô hiệu phiên đó.<br><br>
Chặn CSRF theo Origin/Referer, giới hạn 12 lần đăng nhập / 10 phút / IP, so sánh mật khẩu constant-time, log attempt sai ra console server.<br><br>
Khuyến nghị: đổi mật khẩu ngay sau khi deploy, và đừng chia sẻ link khu vực này.
</div>
<button class="btn red" onclick="admLogout()"><svg class="ic"><use href="#i-out"/></svg> ĐĂNG XUẤT</button>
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
var KEYS=[], USERS=[], ENGINES=[];
var SYNC=null;
function toast(msg,cls){
var d=document.createElement('div');d.className='toast '+(cls||'');
d.innerHTML=(cls==='good'?ic('check'):(cls==='bad'?ic('x'):ic('doc')))+'<span></span>';
d.getElementsByTagName('span')[0].textContent=msg;
$('toasts').appendChild(d);setTimeout(function(){d.remove()},3400)}
async function post(url,body){var r=await fetch(url,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});return await r.json()}
async function doLogin(){
var j=await post('/adm/login',{pass:$('pw').value});
if(j.ok){$('loginCard').style.display='none';$('panel').style.display='';loadAll();startSync();}
else{$('m').className='msg bad';$('m').textContent=j.thong_bao;}}
async function admLogout(){await post('/adm/logout',{});location.reload()}
function startSync(){
if(SYNC)clearInterval(SYNC);
SYNC=setInterval(function(){if($('autoRef').checked)loadAll(true)},15000);}
function tab(t){
$('tabO').className=t==='o'?'on':'';$('tabK').className=t==='k'?'on':'';$('tabU').className=t==='u'?'on':'';
$('tabT').className=t==='t'?'on':'';$('tabB').className=t==='b'?'on':'';$('tabS').className=t==='s'?'on':'';
$('pageO').className='tabpage'+(t==='o'?' on':'');$('pageK').className='tabpage'+(t==='k'?' on':'');
$('pageU').className='tabpage'+(t==='u'?' on':'');$('pageT').className='tabpage'+(t==='t'?' on':'');
$('pageB').className='tabpage'+(t==='b'?' on':'');$('pageS').className='tabpage'+(t==='s'?' on':'');}
function setDays(d){$('kDays').value=d}
async function createKey(){
var j=await post('/adm/key/create',{name:$('kName').value,package:$('kPkg').value,days:$('kDays').value,note:$('kNote').value});
if(j.ok){toast('Đã tạo '+j.key,'good');
$('km').className='msg good';$('km').textContent='Key mới: '+j.key;
loadAll();}
else{$('km').className='msg bad';$('km').textContent=j.thong_bao;toast(j.thong_bao,'bad');}}
async function bulkCreate(){
var j=await post('/adm/key/bulk',{name:$('bkName').value,package:$('bkPkg').value,days:$('bkDays').value,count:$('bkCount').value,note:''});
if(j.ok){toast(j.thong_bao,'good');
$('bkm').className='msg good';$('bkm').textContent=j.thong_bao;
$('bulkOut').style.display='';$('bulkList').innerHTML=(j.keys||[]).join('<br>');
loadAll();}
else{$('bkm').className='msg bad';$('bkm').textContent=j.thong_bao;toast(j.thong_bao,'bad');}}
async function changePass(){
var m=$('sm');
if($('npw').value.length<8){m.className='msg bad';m.textContent='Mật khẩu mới tối thiểu 8 ký tự';return}
if($('npw').value!==$('npw2').value){m.className='msg bad';m.textContent='Nhập lại mật khẩu mới chưa khớp';return}
var j=await post('/adm/pass',{old:$('opw').value,new:$('npw').value});
m.className=j.ok?'msg good':'msg bad';m.textContent=j.thong_bao;
if(j.ok){$('opw').value='';$('npw').value='';$('npw2').value='';toast('Đã đổi mật khẩu admin','good');}}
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
function renderEngines(){
$('engT').innerHTML=(ENGINES||[]).map(function(e){
var live=e.live||'—';
return '<tr><td><b>'+e.nao+'</b></td><td class="muted">'+(e.engine||'—')+'</td>'
+'<td>'+(e.win!=null?e.win+' phiên':'—')+(e.win_acc!=null?' <span class="muted">· ăn '+Math.round(e.win_acc*100)+'%</span>':'')+'</td>'
+'<td><span class="pill y">'+(e.regime||'—')+'</span></td>'
+'<td><b>'+live+'</b></td>'
+'<td class="muted">'+(e.win_acc!=null?Math.round(e.win_acc*100)+'%':'—')+'</td></tr>';
}).join('')||'<tr><td colspan="6" class="muted">chưa có não nào được tạo (mỗi bàn tạo não lần đầu auto chạy)</td></tr>';}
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
$('bulkList').addEventListener('click',function(ev){
var t=ev.target.textContent.trim();
if(t&&t.indexOf('PAXU-')===0&&navigator.clipboard)navigator.clipboard.writeText(t).then(function(){toast('Đã copy '+t,'good')});});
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
if(j.paused)bits.push('<span style="color:var(--gold)">ĐANG SKIP</span>');
h+='<div class="hrow">'+(j.chay?'<span class="dot live"></span>đang chạy':'<span class="dot"></span>đã dừng')
+' · <span class="'+(j.pl>0?'pos':(j.pl<0?'neg':'muted'))+'">'+fmtPL(j.pl)+'đ</span> · '+j.n_bets+' lệnh ('+(j.n_wins||0)+' thắng / '+(j.n_losses||0)+' thua)</div>'
+(bits.length?'<div class="hrow">'+bits.join(' · ')+'</div>':'');
if(j.pred_goc)h+='<div class="hrow" style="color:var(--muted)">'+j.pred_goc+'</div>';
if((j.signals||[]).length){h+='<div class="mlabel">TÍN HIỆU ĐANG DẪN</div>';
j.signals.slice(0,6).forEach(function(x){h+='<div class="hrow">'+x.ten+' → <b>'+x.side+'</b> · sức mạnh '+Math.round(x.s*100)+'%</div>';});}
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
var r1=await fetch('/adm/keys',{credentials:'same-origin'});var j1=await r1.json();
var r2=await fetch('/adm/overview',{credentials:'same-origin'});var j2=await r2.json();
var r3=await fetch('/adm/users',{credentials:'same-origin'});var j3=await r3.json();
var r4=await fetch('/adm/engine',{credentials:'same-origin'});var j4=await r4.json();
if(j1.ok){KEYS=j1.keys;renderKeys();}
if(j2.ok){
$('stUser').textContent=j2.so_user;
$('stOnl').textContent=j3.ok?j3.dang_online:'—';
$('stHoat').textContent=j2.key_hoat_dong;
$('stChua').textContent=j2.key_chua_kich_hoat;
$('stCalls').textContent=j2.tong_luot_cuoc;
$('stRun').textContent=j2.runners_dang_chay;
$('stLenh').textContent=j2.tong_lenh;
var pl=$('stPL');var v=Number(j2.tong_pl)||0;
pl.textContent=fmtPL(v)+'đ';
pl.className=v>0?'pos':(v<0?'neg':'');}
if(j3.ok){USERS=j3.users;renderUsers();}
if(j4.ok){ENGINES=j4.brains;renderEngines();}
if(!quiet){var d=new Date();$('lastSync').textContent='Cập nhật lúc '+d.toLocaleTimeString('vi-VN');}
}catch(e){if(!quiet)toast('Không tải được dữ liệu admin','bad')}}
setInterval(function(){var d=new Date();$('clockTop').textContent=d.toLocaleTimeString('vi-VN')},1000);
loadAll();
</script></body></html>
"""

@app.route("/admin", methods=["GET"])
def ab_admin_page():
    return Response(AB_ADMIN_HTML, mimetype="text/html")

# ════════════════════════════════════════════════════════════════════════════════
#  GIAO DIỆN — TRANG CHỦ (nền trắng · chữ đen · xúc xắc)
# ════════════════════════════════════════════════════════════════════════════════
AB_HOME_HTML = """
<!DOCTYPE html>
<html lang="vi"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#070a16">
<title>PAW TX · Phân tích Tài Xỉu</title>
<style>
:root{--bg:#070a16;--s1:#0d1326;--s2:#131b33;--line:#222c4d;--line2:#2e3a63;--ink:#eef1fc;--muted:#8b96b8;--ok:#2ce5a7;--bad:#ff5d7a;--gold:#ffd166;--vio:#8b5cf6;--sky:#38bdf8;--r:18px}
*{margin:0;padding:0;box-sizing:border-box;font-family:Inter,'Segoe UI',system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}
html{color-scheme:dark}
body{background:var(--bg);color:var(--ink);min-height:100vh;line-height:1.55;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background:
radial-gradient(46% 34% at 14% 8%,rgba(139,92,246,.22),transparent 66%),
radial-gradient(42% 30% at 88% 12%,rgba(56,189,248,.14),transparent 64%),
radial-gradient(50% 36% at 70% 96%,rgba(44,229,167,.10),transparent 66%)}
.ic{width:18px;height:18px;vertical-align:-4px}
.wrap{max-width:1000px;margin:0 auto;padding:0 16px;position:relative;z-index:2}
nav{position:sticky;top:0;z-index:20;background:rgba(7,10,22,.82);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;justify-content:space-between;padding:13px 0}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;font-size:17px;letter-spacing:.3px}
.die{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;color:#fff;background:linear-gradient(140deg,var(--vio),var(--sky));box-shadow:0 8px 22px rgba(139,92,246,.4),inset 0 1px 0 rgba(255,255,255,.3)}
.die svg{width:19px;height:19px;animation:tilt 7s ease-in-out infinite}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(9deg) translateY(-2px)}}
.ver{font-size:10.5px;font-weight:800;color:var(--vio);border:1px solid rgba(139,92,246,.45);background:rgba(139,92,246,.1);border-radius:999px;padding:2px 9px;margin-left:2px}
.btn{border:0;background:linear-gradient(135deg,var(--vio),#6366f1);color:#fff;padding:12px 22px;min-height:48px;border-radius:13px;font-weight:800;cursor:pointer;font-size:15px;display:inline-flex;align-items:center;gap:9px;justify-content:center;text-decoration:none;transition:.18s;box-shadow:0 10px 26px rgba(99,102,241,.35),inset 0 1px 0 rgba(255,255,255,.22)}
.btn:hover{transform:translateY(-2px);box-shadow:0 14px 32px rgba(99,102,241,.45)}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line2);box-shadow:none}
.btn.sm{min-height:40px;padding:8px 16px;font-size:13.5px;border-radius:11px}
.hero{display:grid;grid-template-columns:1.08fr .92fr;gap:30px;align-items:center;padding:56px 0 30px}
@media(max-width:860px){.hero{grid-template-columns:1fr;padding-top:30px;gap:22px}}
.tag{display:inline-flex;gap:8px;align-items:center;font-size:12.5px;font-weight:800;color:#cdbcff;border:1px solid rgba(139,92,246,.5);background:rgba(139,92,246,.09);padding:6px 14px;border-radius:999px;margin-bottom:18px}
.tag svg{width:14px;height:14px}
h1{font-size:clamp(30px,5.6vw,50px);line-height:1.1;font-weight:900;letter-spacing:-.8px}
h1 em{font-style:normal;background:linear-gradient(120deg,var(--vio),var(--sky),var(--ok));-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{color:var(--muted);margin:18px 0 24px;font-size:15.5px;max-width:540px}
.card{border:1px solid var(--line);border-radius:var(--r);padding:22px;background:rgba(13,19,38,.86);backdrop-filter:blur(10px);box-shadow:0 24px 54px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.05);position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(139,92,246,.65),rgba(56,189,248,.5),transparent)}
.card h3{font-size:18px;font-weight:800;margin-bottom:4px}.sub{color:var(--muted);font-size:13px;margin-bottom:14px}
.tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;background:var(--bg);border:1px solid var(--line);border-radius:13px;padding:4px;margin-bottom:8px}
.tabs button{border:0;background:transparent;color:var(--muted);min-height:44px;border-radius:10px;font-weight:800;font-size:14px;cursor:pointer;transition:.15s}
.tabs button.on{background:linear-gradient(135deg,var(--vio),#6366f1);color:#fff;box-shadow:0 6px 16px rgba(99,102,241,.35)}
label{display:block;font-size:11px;font-weight:800;margin:13px 0 6px;letter-spacing:.6px;color:#9aa7cc;text-transform:uppercase}
input{width:100%;min-height:50px;padding:11px 15px;border:1px solid var(--line);border-radius:13px;font-size:16px;outline:none;background:var(--bg);color:var(--ink);transition:.15s}
input:focus{border-color:var(--vio);box-shadow:0 0 0 3px rgba(139,92,246,.18)}
input::placeholder{color:#4d5878}
.msg{margin-top:13px;font-size:13.5px;font-weight:700;min-height:20px}.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.feat{display:grid;grid-template-columns:repeat(3,1fr);gap:13px;padding:14px 0 26px}
@media(max-width:860px){.feat{grid-template-columns:1fr}}
.f{border:1px solid var(--line);border-radius:16px;padding:18px;background:rgba(13,19,38,.7);transition:.2s}
.f:hover{border-color:rgba(139,92,246,.55);transform:translateY(-3px)}
.f svg{width:24px;height:24px;color:#a78bfa;margin-bottom:9px}.f b{display:block;font-size:15px;margin-bottom:5px}.f span{color:var(--muted);font-size:13px;line-height:1.55}
.note{border:1px solid rgba(255,209,102,.4);background:rgba(255,209,102,.06);border-radius:16px;padding:15px 17px;color:#fde7a8;font-size:13.5px;margin:6px 0 28px;display:flex;gap:11px;line-height:1.6}
.note svg{flex:0 0 auto;width:20px;height:20px;margin-top:2px}
footer{color:var(--muted);font-size:12px;text-align:center;padding:8px 0 36px}
#toasts{position:fixed;left:12px;right:12px;top:72px;z-index:99;display:flex;flex-direction:column;gap:8px;align-items:center;pointer-events:none}
.toast{border:1px solid var(--line2);background:#101731;padding:11px 16px;border-radius:13px;font-weight:700;font-size:13px;box-shadow:0 14px 34px rgba(0,0,0,.55)}.toast.good{color:var(--ok)}.toast.bad{color:var(--bad)}
</style>
</head>
<body>
<svg style="display:none" xmlns="http://www.w3.org/2000/svg"><defs>
<symbol id="i-dice" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="8.5" cy="8.5" r="1.7" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.7" fill="currentColor"/><circle cx="12" cy="12" r="1.7" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.7" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.7" fill="currentColor"/></symbol>
<symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z" fill="currentColor"/></symbol>
<symbol id="i-target" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="1.4" fill="currentColor"/></symbol>
<symbol id="i-ladder" viewBox="0 0 24 24"><path d="M7 21V5a2 2 0 0 1 2-2h1M11 21V3m0 0h4a2 2 0 0 1 2 2v16M4 8h7m-7 5h7m3 0h6m-6 5h6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
<symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 3 9 5-9 5-9-5 9-5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="m3 13 9 5 9-5M3 17.5l9 5 9-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></symbol>
<symbol id="i-warn" viewBox="0 0 24 24"><path d="M12 3 2 21h20L12 3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 10v5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="17.8" r="1" fill="currentColor"/></symbol>
</defs></svg>
<nav><div class="wrap"><div class="nav">
<div class="logo"><div class="die"><svg><use href="#i-dice"/></svg></div>PAW TX <span class="ver">v72</span></div>
<span style="color:var(--muted);font-size:12.5px;font-weight:700">Phân tích thống kê · 2 bàn · auto cược</span>
</div></div></nav>
<div class="wrap">
<section class="hero">
<div>
<div class="tag"><svg><use href="#i-bolt"/></svg> ENGINE v71 · BAYES + ENSEMBLE CỬA SỔ</div>
<h1>Soi Tài/Xỉu bằng <em>số liệu thật</em>, không bằng cảm tính</h1>
<p class="lead">Chỉ cần vài chục phiên gần nhất: engine fit đồng thời nhiều cửa sổ, so sánh 11 mô hình cầu bằng Bayes, kiểm định runs test, tự hiệu chuẩn theo tỉ lệ ăn thật trên lệnh live — và nói thẳng khi chưa đủ bằng chứng thay vì đoán bừa.</p>
<a class="btn" href="#vao">Vào tool<svg class="ic"><use href="#i-bolt"/></svg></a>
</div>
<div class="card" id="vao">
<h3>Chào mừng trở lại</h3><div class="sub">Đăng nhập để vào tool · chưa có tài khoản thì đăng ký, mất 10 giây</div>
<div class="tabs"><button id="tL" class="on" onclick="tab('l')">Đăng nhập</button><button id="tR" onclick="tab('r')">Đăng ký</button></div>
<label>Tên đăng nhập</label><input id="u" placeholder="ví dụ: paw_master" maxlength="24" autocomplete="username">
<label>Mật khẩu</label><input id="p" type="password" placeholder="tối thiểu 6 ký tự" autocomplete="current-password">
<button class="btn" style="width:100%;margin-top:20px" id="go" onclick="go()">Đăng nhập</button>
<div class="msg" id="m"></div>
</div>
</section>
<section class="feat">
<div class="f"><svg><use href="#i-target"/></svg><b>Phân tích có kiểm định</b><span>So sánh 11 mô hình cầu bằng Bayes trên ensemble 5 cửa sổ, kèm runs test và độ lệch tần suất — % hiển thị là xác suất mô hình ước lượng, không phải con số bịa.</span></div>
<div class="f"><svg><use href="#i-ladder"/></svg><b>Kỷ luật vốn</b><span>Chốt lãi, dừng lỗ, thang cược khóa mức 1 chiều, gấp thép, dãy tùy chỉnh và Cược thông minh theo vốn + độ tin.</span></div>
<div class="f"><svg><use href="#i-layers"/></svg><b>2 bàn song song</b><span>Bàn Hũ và bàn MD5, mỗi bàn một cấu hình và một não riêng, tự đăng nhập lại bằng tk đã lưu mã hóa.</span></div>
</section>
<div class="note"><svg><use href="#i-warn"/></svg><div>Mỗi phiên là 3 xúc xắc ngẫu nhiên, độc lập. Không phương pháp nào đảm bảo thắng dài hạn, và tỉ lệ % hiển thị là ước lượng thống kê, không phải lời hứa. Engine việc của nó là bám cầu đang chạy và tự siết khi cầu gãy; còn giới hạn vốn là việc của bạn. Chỉ chơi bằng số tiền bạn chấp nhận mất.</div></div>
<footer>PAW TX · phân tích thống kê cửa sổ ngắn</footer>
</div>
<div id="toasts"></div>
<script>
var mode='l';
function $(id){return document.getElementById(id)}
function tab(t){mode=t;$('tL').className=t==='l'?'on':'';$('tR').className=t==='r'?'on':'';
$('go').textContent=t==='l'?'Đăng nhập':'Tạo tài khoản';$('m').textContent='';
$('p').setAttribute('autocomplete',t==='l'?'current-password':'new-password');}
function toast(msg,cls){var d=document.createElement('div');d.className='toast '+(cls||'');d.textContent=msg;$('toasts').appendChild(d);setTimeout(function(){d.remove()},3200)}
async function go(){
var u=$('u').value.trim(),p=$('p').value,m=$('m'),b=$('go');
m.className='msg';m.textContent='Đang xử lý...';b.disabled=true;
try{
var r=await fetch('/ab/'+(mode==='l'?'login':'register'),{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({user:u,pass:p})});
var j;try{j=await r.json()}catch(e){j={ok:false,thong_bao:'Server trả lỗi '+r.status}}
if(j.ok){m.className='msg good';m.textContent=j.thong_bao;toast(j.thong_bao,'good');
if(mode==='l'){location.href='/tool';}else{tab('l');m.className='msg good';m.textContent='Đăng ký xong, đăng nhập nhé!';}}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';toast(j.thong_bao||'Lỗi','bad');}
}catch(e){m.className='msg bad';m.textContent='Không kết nối được server: '+e;toast('Lỗi kết nối','bad');}
b.disabled=false;
}
$('p').addEventListener('keydown',function(e){if(e.key==='Enter')go()});
$('u').addEventListener('keydown',function(e){if(e.key==='Enter')$('p').focus()});
</script>
</body></html>
"""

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
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0b0f17">
<title>PAW TX · Tool auto cược</title>
<style>
:root{--bg:#080b17;--s1:#0f1526;--s2:#161f38;--line:#24304f;--line2:#31406b;--ink:#eef2fc;--muted:#8e9abb;--ok:#2ce5a7;--bad:#ff5d7a;--gold:#ffd166;--tai:#ff6b81;--xiu:#4da3ff;--vio:#8b5cf6;--ac:#8b5cf6;--ac2:#4da3ff;--card:#0f1526;--card2:#161f38;--r:18px}
*{margin:0;padding:0;box-sizing:border-box;font-family:Inter,'Segoe UI',system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}
html{color-scheme:dark}
body{background:var(--bg);color:var(--ink);min-height:100vh;padding-bottom:100px;font-size:15px;line-height:1.55;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background:radial-gradient(44% 30% at 12% 0%,rgba(139,92,246,.16),transparent 66%),radial-gradient(40% 28% at 95% 20%,rgba(77,163,255,.12),transparent 66%),radial-gradient(44% 30% at 60% 100%,rgba(139,92,246,.08),transparent 66%)}
.ic{width:18px;height:18px;vertical-align:-4px}.ic.lg{width:20px;height:20px;vertical-align:-5px}
.top{position:sticky;top:0;z-index:20;background:rgba(8,11,23,.86);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.tin{max-width:920px;margin:0 auto;display:flex;align-items:center;gap:10px;padding:11px 14px}
.brand{font-weight:800;font-size:16px;display:flex;gap:9px;align-items:center;letter-spacing:.3px;white-space:nowrap}
.die{width:32px;height:32px;border-radius:10px;display:grid;place-items:center;color:#fff;background:linear-gradient(140deg,var(--vio),var(--ac2));box-shadow:0 8px 20px rgba(139,92,246,.4),inset 0 1px 0 rgba(255,255,255,.3)}
.die svg{width:17px;height:17px;animation:tilt 7s ease-in-out infinite}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(9deg) translateY(-2px)}}
.sp{flex:1}
.chip{border:1px solid var(--line2);border-radius:999px;padding:6px 13px;font-weight:800;font-size:12px;background:var(--s1);display:inline-flex;align-items:center;gap:6px;color:var(--gold);white-space:nowrap;font-variant-numeric:tabular-nums}
.chip.warn{color:var(--bad);border-color:rgba(255,93,122,.5)}.chip svg{width:14px;height:14px}
.wrap{max-width:920px;margin:0 auto;padding:16px 14px;position:relative;z-index:2}
.card{border:1px solid var(--line);border-radius:var(--r);padding:18px;background:rgba(15,21,38,.88);backdrop-filter:blur(8px);margin-bottom:14px;box-shadow:0 16px 38px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.04);position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(139,92,246,.6),rgba(77,163,255,.4),transparent)}
.card h3{font-size:15.5px;font-weight:800;margin-bottom:11px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.sub{color:var(--muted);font-size:13px;margin-bottom:12px;line-height:1.6}
label{display:block;font-size:11px;font-weight:800;margin:11px 0 5px;letter-spacing:.6px;color:var(--muted);text-transform:uppercase}
input{width:100%;min-height:47px;padding:10px 14px;border:1px solid var(--line);border-radius:12px;font-size:16px;outline:none;background:var(--bg);color:var(--ink);transition:.15s}
input::placeholder{color:#4d5878}input:focus{border-color:var(--vio);box-shadow:0 0 0 3px rgba(139,92,246,.18)}input:disabled{opacity:.55}
.btn{border:0;background:linear-gradient(135deg,var(--vio),#6366f1);color:#fff;padding:11px 18px;min-height:47px;border-radius:12px;font-weight:800;cursor:pointer;font-size:15px;display:inline-flex;align-items:center;gap:8px;justify-content:center;transition:.15s;box-shadow:0 8px 20px rgba(99,102,241,.3),inset 0 1px 0 rgba(255,255,255,.2)}
.btn:hover:not(:disabled){filter:brightness(1.12)}.btn:active:not(:disabled){transform:scale(.98)}.btn:disabled{opacity:.4;cursor:not-allowed}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line2);box-shadow:none}
.btn.red{background:linear-gradient(135deg,#ff5d7a,#e11d48);color:#fff;box-shadow:0 8px 20px rgba(225,29,72,.3)}
.btn.green{background:linear-gradient(135deg,#2ce5a7,#0ea5a0);color:#04231a;box-shadow:0 8px 20px rgba(44,229,167,.28)}
.btn.big{width:100%;padding:14px;font-size:16px}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:10px}.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}
.row4{display:grid;grid-template-columns:2fr 1.2fr 1fr .8fr;gap:10px;align-items:end}
@media(max-width:640px){.row,.row3{grid-template-columns:1fr}.row4{grid-template-columns:1fr 1fr}.wrap{padding:11px 10px}.card{padding:15px;border-radius:15px}}
.bans{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px}
.ban{border:1px solid var(--line);border-radius:15px;padding:13px;cursor:pointer;font-weight:800;font-size:15px;background:var(--s1);display:flex;gap:10px;align-items:center;justify-content:center;user-select:none;transition:.15s}
.ban small{display:block;font-weight:500;color:var(--muted);font-size:11px;margin-top:2px}.ban svg{width:22px;height:22px;color:var(--muted)}
.ban:hover{border-color:var(--line2)}
.ban.on{border-color:var(--vio);background:rgba(139,92,246,.1);box-shadow:0 0 0 1px rgba(139,92,246,.4)}.ban.on svg{color:#a78bfa}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;margin-bottom:13px}
@media(max-width:640px){.kpi{grid-template-columns:1fr 1fr}}
.k{border:1px solid var(--line);border-radius:14px;padding:12px 13px;background:var(--s1);position:relative;overflow:hidden}
.k::after{content:'';position:absolute;inset:auto 0 0 0;height:2px;background:linear-gradient(90deg,var(--vio),var(--ac2),transparent);opacity:.65}
.k b{display:block;font-size:10px;letter-spacing:.6px;color:var(--muted);font-weight:800}.k span{font-size:17px;font-weight:800;word-break:break-word}
.hstrip{display:flex;gap:6px;overflow-x:auto;padding:4px 1px 10px;margin-bottom:6px;scrollbar-width:none}.hstrip::-webkit-scrollbar{display:none}
.hpill{flex:0 0 auto;min-width:54px;text-align:center;padding:8px 9px;border-radius:11px;font-weight:800;font-size:12px}
.hpill.t{background:rgba(255,107,129,.12);border:1px solid rgba(255,107,129,.45);color:var(--tai)}
.hpill.x{background:rgba(77,163,255,.12);border:1px solid rgba(77,163,255,.45);color:var(--xiu)}
.hpill b{display:block;font-size:10px;font-weight:600;opacity:.75;margin-top:1px}
.adv{border:1px solid rgba(139,92,246,.45);border-radius:14px;padding:11px 13px;background:rgba(139,92,246,.08);margin-bottom:13px;font-weight:600;font-size:13px;color:#d6ccff;display:none;align-items:center;gap:9px;flex-wrap:wrap}
.adv svg{width:18px;height:18px}.adv.on{display:flex}.adv .hl{border:1px solid rgba(139,92,246,.55);border-radius:999px;padding:2px 10px;font-size:12px;color:#e9e2ff}
.pred{display:grid;grid-template-columns:auto 1fr;gap:18px;align-items:center}
@media(max-width:640px){.pred{grid-template-columns:1fr;text-align:center;justify-items:center}}
.big{font-size:44px;font-weight:900;letter-spacing:1px;line-height:1;min-width:136px;text-align:center;padding:16px 10px;border-radius:18px;background:var(--bg);border:1px solid var(--line2);box-shadow:inset 0 0 24px rgba(139,92,246,.12)}
.pill{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);border-radius:999px;padding:3px 11px;font-size:12px;font-weight:700;margin:0 6px 5px 0;background:var(--bg)}.pill svg{width:13px;height:13px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-size:10px;letter-spacing:.6px;color:var(--muted);text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:9px 6px;border-bottom:1px solid rgba(36,48,79,.6);font-weight:600;white-space:nowrap}
.w{color:var(--ok)}.l{color:var(--bad)}
.log{max-height:210px;overflow-y:auto;font-size:12.5px;line-height:1.7;color:#b4c0dc}.log b{color:#5f6d8e;font-weight:600;margin-right:6px}
.modeBox{border:1px solid var(--line);border-radius:14px;padding:13px;margin-top:10px;background:var(--bg)}
.modeBox .sub b{color:var(--ink)}
.hide{display:none!important}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.tabs button{flex:1 1 0;min-width:120px;padding:10px 12px;min-height:45px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--muted);font-weight:800;font-size:13px;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px;transition:.15s}
.tabs button svg{width:14px;height:14px}.tabs button.on{background:rgba(139,92,246,.14);color:#cdbcff;border-color:var(--vio)}
.badge{display:inline-flex;align-items:center;gap:5px;border:1px solid rgba(44,229,167,.5);color:var(--ok);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:700}.badge svg{width:12px;height:12px}
.smart{border:1px solid rgba(255,209,102,.4);background:rgba(255,209,102,.05);border-radius:14px;padding:13px;margin-top:12px}
.smart h4{font-size:13.5px;font-weight:800;display:flex;gap:8px;align-items:center;margin-bottom:4px;color:var(--gold)}.smart h4 svg{width:17px;height:17px}
.sw{display:flex;align-items:center;gap:10px;cursor:pointer;margin:10px 0 4px;font-weight:700;font-size:13.5px;user-select:none;text-transform:none;letter-spacing:0;color:var(--ink)}
.sw input{display:none}.sw .tr{width:46px;height:26px;border-radius:999px;background:var(--s2);border:1px solid var(--line2);position:relative;transition:.2s;flex:none}
.sw .tr::after{content:'';position:absolute;top:2px;left:2px;width:20px;height:20px;border-radius:50%;background:#7886a8;transition:.2s}
.sw input:checked+.tr{background:var(--vio);border-color:var(--vio)}.sw input:checked+.tr::after{left:22px;background:#fff}
.sw .st{color:var(--muted);font-weight:600;font-size:12px}.sw input:checked~.st{color:#cdbcff}
.sinfo{font-size:12.5px;font-weight:600;color:#c9d3ea;line-height:1.7;margin-top:8px}.sinfo em{font-style:normal;color:var(--gold)}
#toasts{position:fixed;left:12px;right:12px;top:66px;z-index:99;display:flex;flex-direction:column;gap:8px;align-items:center;pointer-events:none}
.toast{border:1px solid var(--line2);background:#101731;padding:10px 15px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 14px 34px rgba(0,0,0,.55);max-width:440px}
.toast.good{border-color:rgba(44,229,167,.5);color:var(--ok)}.toast.bad{border-color:rgba(255,93,122,.5);color:var(--bad)}
.locknote{display:flex;gap:10px;align-items:flex-start;border:1px solid rgba(255,209,102,.4);background:rgba(255,209,102,.06);border-radius:14px;padding:12px 14px;font-size:12.5px;line-height:1.6;color:#fde7a8}.locknote svg{flex:0 0 auto;margin-top:2px}
.thbar{display:flex;gap:8px;overflow-x:auto;padding:10px 1px;margin-top:8px;scrollbar-width:none}
.thchip{flex:0 0 auto;border:1px solid var(--line);border-radius:12px;padding:8px 13px;background:var(--bg);cursor:pointer;user-select:none}
.thchip.on{border-color:var(--vio);background:rgba(139,92,246,.1)}.thchip b{font-size:12px;color:#fff;display:block}.thchip span{font-size:11px;color:var(--gold);font-weight:700}.thchip em{font-size:10.5px;color:var(--muted);font-style:normal;display:block}
.thlv{border:1px solid var(--line);border-radius:15px;padding:13px;margin-bottom:11px;background:var(--bg)}.thlv:focus-within{border-color:var(--vio)}
.thlvhd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px}
.thlvname{font-weight:800;font-size:13.5px;color:#cdbcff;white-space:nowrap}.thlvmoc{flex:1;min-width:140px}
.thtaychips{display:flex;flex-wrap:wrap;gap:7px;margin-top:8px}
.tchip{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:999px;padding:4px 7px 4px 12px;background:var(--s1)}
.tchip input{border:none;background:transparent;color:var(--ink);font-weight:700;font-size:14px;width:64px;padding:0;min-height:30px;box-shadow:none}.tchip input:focus{outline:none}
.tchip .tx{border:none;background:rgba(255,93,122,.14);color:var(--bad);border-radius:999px;width:22px;height:22px;font-size:12px;cursor:pointer;font-weight:800}
.qadd{display:flex;gap:8px;margin-top:10px}.qadd input{flex:1;font-size:14px}.qadd button{flex:0 0 auto;padding:8px 14px;font-size:12px;font-weight:800;min-height:44px}
.thlvtotal{font-size:12.5px;font-weight:700;color:var(--gold);padding:8px 2px 0}
.thgrand,.cusgrand{margin-top:12px;border:1px solid rgba(139,92,246,.45);background:rgba(139,92,246,.07);border-radius:14px;padding:12px 15px;font-weight:700;font-size:13px;color:#e0d7ff;line-height:1.65}.thgrand b{color:#cdbcff;font-size:15px}
.sigstrip{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}
.sig{display:inline-flex;flex-direction:column;gap:3px;border:1px solid var(--line);border-radius:11px;padding:7px 10px 8px;background:var(--bg);min-width:100px}
.sig .sr{display:flex;justify-content:space-between;gap:8px;font-size:11px;font-weight:700}
.sig .sp2{display:block;height:4px;border-radius:99px;background:var(--s2);overflow:hidden}.sig .sp2 i{display:block;height:100%;border-radius:99px}.sig .sn{font-size:9.5px;color:var(--muted);font-weight:600}
.actbar{position:fixed;left:0;right:0;bottom:0;z-index:30;padding:11px 12px calc(11px + env(safe-area-inset-bottom));background:rgba(8,11,23,.94);backdrop-filter:blur(14px);border-top:1px solid var(--line)}
.actbar .row{max-width:920px;margin:0 auto;grid-template-columns:1fr 1fr!important;gap:10px}.actbar .btn{min-height:50px;font-size:15px}
@media(max-width:640px){.tabs{display:grid;grid-template-columns:repeat(3,1fr)}.tabs button{min-width:0!important;flex-direction:column;gap:3px!important;padding:8px 4px!important;font-size:12px!important;line-height:1.2;text-align:center}.tin .btn.ghost{padding:7px 12px;min-height:38px}.chip{font-size:11px;padding:4px 9px}.ban{padding:11px;gap:8px}.ban svg{width:20px;height:20px}}
</style>
</head><body>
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
<div class="brand"><div class="die"><svg><use href="#i-dice"/></svg></div>PAW TX</div><div class="sp"></div>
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
<div><label>Tự bảo vệ</label><input value="Dừng khi vốn &lt; tiền tay kế" disabled></div>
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
<div class="tabs hide" style="margin-top:12px"><button id="kB" class="on" onclick="pk('bet')"><svg><use href="#i-play"/></svg> Auto cược</button><button id="kK" onclick="pk('ken')"><svg><use href="#i-eye"/></svg> Kén lệnh</button><button id="kS" onclick="pk('skip')"><svg><use href="#i-pause"/></svg> Auto skip</button></div>
<div class="modeBox hide" id="boxSkip">
<div class="row">
<div><label>GÃY MẤY TAY THÌ DỪNG CƯỚC (1–5)</label><input id="skipSau" inputmode="numeric" placeholder="2"></div>
<div><label>&nbsp;</label><input value="Chờ dự đoán đúng rồi đánh tiếp" disabled></div>
</div>
<div class="sub" style="margin-top:8px">Ví dụ: gãy 2 tay → ngừng. Chờ dự đoán ĐÚNG 1 phiên → cược tay 3. Tay 3 gãy → lại chờ dự đoán ĐÚNG → tay 4. Ladder không nhảy trong lúc chờ.</div>
</div>
<div class="modeBox hide" id="boxKen">
<div class="sub">Kén lệnh: chỉ cược khi kiểm định walk-forward chứng minh cửa sổ hiện tại có cầu thật hơn tung xu. Game ngẫu nhiên thì gần như mọi phiên sẽ hiện BỎ — đó là đúng chủ đích, không phải lỗi.</div>
</div>
<div class="smart" id="boxSmart">
<h4><svg><use href="#i-bolt"/></svg> CƯỢC THÔNG MINH · tiền tự tính theo vốn + độ tin</h4>
<label class="sw"><input type="checkbox" id="smartOn" onchange="smartStTxt()"><span class="tr"></span> BẬT CƯỢC THÔNG MINH <span class="st" id="smartSt">TẮT</span></label>
<div class="sub" style="margin:6px 0 10px">Bật = quên bảng tay: đăng nhập game là server CHECK SỐ DƯ → vốn setup = 100% số dư (tự lưu). Mỗi lệnh = vốn × % gốc × hệ số độ tin × gỡ lỗ (thua thì tăng dần, có trần an toàn mỗi lệnh). Lưu ý: độ tin thật thường chỉ ~50% nên tiền cược sẽ nhỏ; gỡ lỗ làm tăng rủi ro, hãy đặt dừng lỗ.</div>
<div class="row">
<div><label>% VỐN GỐC MỖI LỆNH (0.2–5)</label><input id="smartPct" inputmode="decimal" placeholder="2"></div>
<div><label>&nbsp;</label><button class="btn ghost" style="width:100%" onclick="rebank()"><svg class="ic"><use href="#i-save"/></svg> SETUP LẠI VỐN = 100% SỐ DƯ</button></div>
</div>
<div class="sinfo" id="smartInfo">—</div>
</div>
<button class="btn ghost" style="margin-top:14px" onclick="saveSet()"><svg class="ic"><use href="#i-save"/></svg> LƯU SETTING</button>
<div class="msg" id="sm"></div>
</div>

<div class="actbar"><div class="row">
<button class="btn green big" id="bGo" onclick="toggle(true)"><svg class="ic lg"><use href="#i-play"/></svg> BẮT ĐẦU</button>
<button class="btn red big" id="bStop" onclick="toggle(false)"><svg class="ic lg"><use href="#i-stop"/></svg> DỪNG</button>
</div></div>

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
async function post(url,body){
try{var r=await fetch(url,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});
if(r.status===401&&url.indexOf('/ab/game_login')<0){toast('Phiên đăng nhập hết hạn — đang về trang đăng nhập','bad');setTimeout(function(){location.href='/'},1200);return {ok:false,thong_bao:'Phiên đăng nhập hết hạn'}}
var j;try{j=await r.json()}catch(e){j={ok:false,thong_bao:'Server trả lỗi '+r.status+' — thử lại sau vài giây'}}
if(j&&j.ok)toast(j.thong_bao,'good');return j}
catch(e){return {ok:false,thong_bao:'Không kết nối được server: '+e}}}
function pickBan(b){ban=b;setBan=null;$('bHu').className='ban'+(b==='hu'?' on':'');$('bMd5').className='ban'+(b==='md5'?' on':'');
$('gm').textContent='';refresh().then(function(){if($('panel').className.indexOf('hide')<0)loadSet()});}
function pm(m){mode=m;$('mGap').className=m==='gap'?'on':'';$('mCus').className=m==='custom'?'on':'';$('mThang').className=m==='thang'?'on':'';
$('boxGap').className=m==='gap'?'modeBox':'modeBox hide';$('boxCus').className=m==='custom'?'modeBox':'modeBox hide';$('boxThang').className=m==='thang'?'modeBox':'modeBox hide';}
function pk(k){k='bet';kl=k;$('kB').className=k==='bet'?'on':'';$('kK').className=k==='ken'?'on':'';$('kS').className=k==='skip'?'on':'';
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
var qadd='<div class="qadd"><input data-q="'+i+'" placeholder="thêm nhanh cả dãy: 1k 3k 5k 10k 30k" onkeydown="if(event.key===\\'Enter\\')thQuick('+i+')"><button type="button" class="btn ghost" data-qgo="'+i+'">→ Thêm dãy</button></div>';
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
var s=j.settings;mode=s.mode;pm(mode);kl='bet';pk(kl);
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
var pl=j.pl||0;$('sPl').textContent=(pl>=0?'+':'')+fmt(pl);$('sPl').style.color=pl>=0?'#065f46':'#ff6b81';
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
$('pSide').style.color=tk?(p.side==='TAI'?'#ff6b81':'#60a5fa'):'#9ca3af';
$('pConf').textContent=tk?(p.conf+'% xác suất ước lượng'):'—';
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
return '<tr><td>'+x.sid+'</td><td><b style="color:'+(x.side==='TAI'?'#ff6b81':'#60a5fa')+'">'+x.side+'</b></td><td>'+fmt(x.amount)+'</td><td><b style="color:'+(x.kq==='TAI'?'#ff6b81':'#60a5fa')+'">'+x.kq+'</b></td><td class="'+(x.win?'w':'l')+'">'+(x.win?'WIN':'LOSE')+'</td><td class="'+(x.win?'w':'l')+'">'+(x.win?'+':'')+fmt(x.amount*(x.win?0.98:0)-(x.win?0:x.amount))+'</td><td class="'+(x.pl>=0?'w':'l')+'">'+(x.pl>=0?'+':'')+fmt(x.pl)+'</td><td>'+x.ts+'</td></tr>'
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
