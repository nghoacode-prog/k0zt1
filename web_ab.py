#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
════════════════════════════════════════════════════════════════════════════════
PAW TX WEB v53 · SÀN AUTO CƯỢC 2 BÀN (HŨ + MD5) — 1 FILE DUY NHẤT
════════════════════════════════════════════════════════════════════════════════
Nền: web_ab v44.3 (giữ nguyên TOÀN BỘ UI / key / admin / phiên đăng nhập / 2 bàn)
Não dự đoán: ENGINE v37 (nhúng trực tiếp) — 19 mô hình, ensemble v2, hiệu chỉnh
nhiệt T bằng log-loss, cổng vào tiền, Kelly phân số. Thêm cold-start: khi chưa
học được gì thì lấy ĐỒNG THUẬN 19 mô hình làm dự đoán rồi mờ dần khi đã học.

v50 SỬA ĐÚNG 3 THỨ NGƯỜI DÙNG BÁO
 1) "Chọn auto dự đoán mà không auto cược"
    · Đăng nhập game xong là BẬT CƯỢC LUÔN (cờ tu_dong_cuoc, mặc định BẬT).
    · Chốt vào tiền "LUÔN CƯỢC" (vao_tien='mo') là mặc định → mọi phiên đều có lệnh.
    · Watchdog: 3 phiên liền có dự đoán mà KHÔNG đặt được lệnh → ÉP cược + ghi log.
 2) "Thanh cược: đủ tiền lên mức 2 rồi gãy cái nhảy loạn về mức 1"
    · Trước đây bảng tay được tính lại SAU MỖI LỆNH, nên đang ở tay 2 của mức 2 mà
      số dư tụt dưới tổng mức 2 là lập tức rơi về mức 1 → gãy cả ladder.
    · Nay: mức được CHỐT cho cả chuỗi — chỉ chọn lại khi tay == 0 (đầu chuỗi).
    · chot_muc: 'lock' (mặc định, đã lên là không tụt) · 'band' (tụt 1 bậc khi
      số dư < mốc × muc_bien%) · 'off' (như cũ).
 3) Thuật toán: cắm engine v37 thay cho bộ cũ (giữ hợp đồng ab_predict cũ).

v53 · NHẬN CẦU SÂU — TỰ THÍCH ỨNG (thay bộ nhận cầu cơ bản)
  · Bộ nhận cầu cũ chỉ có: bệt ≥3 tay, chu kỳ cứng 1/2/3 run, vài mẫu n-gram →
    gặp cầu lạ là tịt, dự đoán đứng một cửa.
  · Nay: 5 tầng nhận diện chạy trên TOÀN BỘ lịch sử, mỗi tầng tự tính độ tin
    theo mẫu hiệu dụng (không có ngưỡng cứng):
      1. HAZARD  — bảng sinh tồn bệt: P(bẻ | bệt dài L), đếm có trọng số theo độ mới
      2. SHAPE   — Markov "hình cầu" (bệt hiện tại · bệt trước · trước nữa), backoff
      3. PERIOD  — tự tương quan lag 1..18, ngưỡng theo Bonferroni ĐỘNG
      4. MOTIF   — khớp hình độ dài bệt (1-1, 2-2, 3-1…) + chu kỳ bit đầy đủ
      5. NGHIÊNG — lệch nền có kiểm định z
  · BỘ NHỚ TỰ CHỌN: thử 4 mức nhớ (half-life ~23/~69/~693/∞), walk-forward 25
    phiên gần nhất chấm điểm rồi chọn — cầu đổi nhanh thì nhớ ngắn, ổn định thì
    nhớ dài. Không fix cứng "cầu đổi sau 2 phiên" hay "bệt ≥3".
  · CHỐNG KẸT: nếu dự đoán sai liên tiếp (ngưỡng tự suy từ độ dài bệt trung
    bình) → lật chiều 1 phiên, kèm nhãn [AUTO-FLIP] trong log.
  · MỨC CƯỢC: khoá mức theo CHUỖI (chỉ chọn lại khi bắt đầu chuỗi mới = sau
    phiên THẮNG hoặc lúc khởi động). "Về tay 1 khi cầu đổi" KHÔNG còn làm mức
    nhảy, vì mức đang khoá không bị chọn lại giữa chuỗi.

v52.2 FIX "TOÀN XỈU / DỰ ĐOÁN KHÔNG ĐI THEO CẦU"
  · Nguyên nhân thấy trong log: engine bám NỀN DÀI HẠN (bias) nên cầu đang ra
    TÀI mà dự đoán vẫn kêu XỈU, xác suất lúc nào cũng ~54% một phía.
  · Thêm mô hình CẦU NGẮN HẠN (30 phiên cuối) vào ensemble, trọng số khởi đầu
    nên có tiếng NGAY: bệt ≥3 tay → THEO BỆT (tin tăng theo độ dài bệt);
    nền đảo ≥65% trong 20 phiên → ĐÁNH ĐẢO. Cầu đổi là dự đoán đổi theo ngay,
    hết cảnh "full xỉu" dù bàn đang bệt TÀI.
  · CHẶN TRÔI NỀN: bias bị giới hạn ±0.35 logit — nền cũ lệch XỈU không còn
    đủ sức kéo mọi dự đoán về XỈU.
  · Nhắc lại thật: 3 xúc xắc là random — tool đọc CẦU đang chạy để bám quy luật
    cầu, không phải biết trước kết quả. Bệt gãy thì tay theo bệt gãy theo.

v52.1 FIX "DỰ ĐOÁN ĐỨNG Ở CHỜ KHÔNG CHẠY"
  · Đã kiểm tra trực tiếp: cả 2 API lịch sử (wtx.tele68.com HŨ · wtxmd52.tele68.com
    MD5) đều SỐNG và trả phiên bình thường → "CHỜ" đứng im = SERVER KHÔNG TẢI
    ĐƯỢC lịch sử (Render bị API game chặn/giới hạn IP, hoặc mạng server chập chờn).
  · fetch_sessions: thử 2 lần (6s → 10s) + GIỮ BỘ NHỚ bản tốt gần nhất (≤15 phút)
    → mạng chập chờn là dự đoán không biến mất.
  · Luồng dự đoán: API trống mà đã có dữ liệu → tính dự đoán NGAY từ dữ liệu đang
    có, không đứng ở CHỜ vô thời hạn.
  · Trang web hiện rõ "đã nạp N phiên" trên dòng engine; khi chưa nạp được phiên
    nào, thẻ dự đoán nói THẲNG nguyên nhân + cách sửa (đổi API_URL_* qua proxy
    hoặc chạy tool trên server khác) thay vì câu "chờ dữ liệu" mơ hồ.

v52 SỬA THEO YÊU CẦU NGƯỜI DÙNG (3 việc)
 1) "Thuật toán không đủ tín hiệu / kẹt tài kẹt xỉu"
    · Engine warmup (dưới 25 phiên) trả cửa theo CHÍNH dữ liệu đang có (theo bệt /
      đảo / phía thiếu) thay vì trả cứng "TAI" → hết cảnh dự đoán kẹt một cửa khi
      đang thu thập dữ liệu. Lỗi engine cũng rơi về cửa dự phòng, không kẹt.
    · Nới ngưỡng vào tiền của engine: lợi thế tối thiểu 5.5%→3%, đồng thuận
      60%→55%, mô hình kiểm chứng cùng phía 2→1 → nhiều phiên hơn được chấm tín
      hiệu "đủ điều kiện" thay vì bị kẹp tin cậy 55%. (Lưu ý thật: xúc xắc vẫn là
      random, không thuật toán nào đọc được trước — % chỉ là độ tin tự đo.)
 2) "Mức cược nhảy loạn"
    · LƯU SETTING giữa ca không còn reset mức đang chốt (giữ nguyên mức nếu bảng
      mới vẫn có mức đó) → hết cảnh lưu setting xong mức tự đổi.
    · Nâng mức chỉ khi số dư ≥ mốc + 3% biên → không nhảy mức theo số dư tạm thời
      (đọc trước khi lệnh chưa trừ tiền / ngay sau khi thắng).
 3) "Chốt khoá tự động"
    · Thêm chốt KHOÁ AUTO (mặc định BẬT): chạm CHỐT LÃI hoặc DỪNG LỖ là auto bị
      KHOÁ HẲN — không tự bật lại cược, không tự cược tiếp khi đủ vốn trở lại.
      Bấm BẮT ĐẦU để mở khoá và chạy ca mới. Trang web hiện băng "ĐANG BỊ KHOÁ".

BẢO MẬT v50 (nâng lên mức cao nhất có thể trong 1 file, stdlib)
  · CSRF 2 lớp: Origin/Referer + double-submit token (cookie ab_csrf ↔ header X-CSRF)
  · Header: CSP, nosniff, DENY frame, no-referrer, COOP, HSTS khi HTTPS, no-store
  · Mật khẩu web: PBKDF2-SHA256 100k vòng + so sánh hằng thời gian
  · Admin: so sánh hằng thời gian, khóa IP sau 5 lần sai, audit log; hỗ trợ
    ADMIN_PASS_HASH (pbkdf2$iters$salt$hash) để KHÔNG lưu mật khẩu thô trên server
  · TK/MK game trong ab_users.json: MÃ HÓA THẬT (HMAC-CTR + tag, khóa từ SECRET_KEY),
    không còn base64 đọc được. Dữ liệu cũ base64 vẫn đọc được.
  · SECRET_KEY: lấy từ env, không có thì sinh 1 lần và lưu .ab_secret (không đổi sau restart)
  · Rate-limit: login/register/đăng nhập game/BẮT ĐẦU theo IP; body ≤ 1MB

BIẾN MÔI TRƯỜNG
  ADMIN_PASS        mật khẩu /admin (ĐỔI NGAY, mặc định "pawadmin")
  ADMIN_PASS_HASH   (khuyến nghị) thay cho ADMIN_PASS
  SECRET_KEY        chuỗi random ≥16 ký tự
  AB_COOKIE_SECURE  "0" nếu chạy HTTP nội bộ (mặc định 1 = chỉ cookie qua HTTPS)
  AB_VERIFY_SSL_WS  "1" nếu WS game lỗi chứng chỉ
  AB_POLL_SEC / AB_BET_DELAY  nhịp poll và độ trễ đặt cược

CHẠY
  gunicorn web_ab:app --timeout 120 --workers 1 --threads 8
"""
import base64, hashlib, hmac, json, math, os, re, secrets, threading, time
from collections import deque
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

def _secret_key():
    """SECRET_KEY: ưu tiên biến môi trường; không có thì tạo 1 lần và LƯU RA ĐĨA
    (.ab_secret) — nhờ vậy restart server không làm chết phiên đăng nhập và
    không làm mất khả năng giải mã tk/mk game đã lưu."""
    k = os.getenv("SECRET_KEY")
    if k and len(k) >= 16:
        return k
    pth = os.path.join(os.path.dirname(os.path.abspath(__file__)) or ".", ".ab_secret")
    try:
        with open(pth, "r", encoding="utf-8") as f:
            v = f.read().strip()
        if len(v) >= 32:
            return v
    except OSError:
        pass
    v = secrets.token_hex(32)
    try:
        with open(pth, "w", encoding="utf-8") as f:
            f.write(v)
        os.chmod(pth, 0o600)
    except OSError:
        pass
    return v


app = Flask(__name__)
app.secret_key = _secret_key()
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("AB_COOKIE_SECURE", "1") == "1"
app.config["JSON_SORT_KEYS"] = False

# ── BẢO MẬT TẦNG 1: chặn CSRF 2 lớp (Origin/Referer + double-submit token) ──
AB_COOKIE_SECURE = os.getenv("AB_COOKIE_SECURE", "1") == "1"
AB_CSRF_CK = "ab_csrf"

def _csrf_tok():
    return request.cookies.get(AB_CSRF_CK) or ""

def _csrf_ok():
    """Double-submit: cookie ab_csrf phải khớp header X-CSRF (hoặc _csrf trong JSON).
    Kẻ tấn công cross-site không đọc được cookie site này → không tạo được header đúng."""
    ck = _csrf_tok()
    tk = request.headers.get("X-CSRF") or ""
    if not tk:
        try:
            tk = str((request.get_json(silent=True) or {}).get("_csrf") or "")
        except Exception:
            tk = ""
    return bool(ck) and bool(tk) and hmac.compare_digest(ck, tk)

@app.before_request
def _ab_guard():
    """POST/PUT/DELETE: phải cùng origin VÀ có CSRF token hợp lệ."""
    if request.method in ("POST", "PUT", "DELETE"):
        host = (request.host or "").lower()
        for h in (request.headers.get("Origin") or "", request.headers.get("Referer") or ""):
            if h:
                m = re.match(r"^https?://([^/:]+)(:\d+)?", h, re.I)
                if m and m.group(1).lower() != host.split(":")[0]:
                    return out({"ok": False, "thong_bao": "Nguồn gốc yêu cầu không hợp lệ"}, 403)
        if not _csrf_ok():
            return out({"ok": False, "thong_bao": "Phiên bảo mật đã hết — tải lại trang (F5) rồi thử lại"}, 403)
    return None

@app.after_request
def _ab_headers(r):
    r.headers.setdefault("X-Content-Type-Options", "nosniff")
    r.headers.setdefault("X-Frame-Options", "DENY")
    r.headers.setdefault("Referrer-Policy", "no-referrer")
    r.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    r.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    r.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
    r.headers.setdefault("Cache-Control", "no-store, max-age=0")
    r.headers.setdefault("Content-Security-Policy",
                        "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; "
                        "script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; "
                        "base-uri 'none'; form-action 'self'")
    if request.is_secure:
        r.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    # cấp CSRF token cho mọi response HTML (double-submit cookie)
    try:
        if not request.cookies.get(AB_CSRF_CK):
            r.set_cookie(AB_CSRF_CK, secrets.token_hex(16), max_age=7 * 86400,
                         httponly=False, samesite="Lax", secure=AB_COOKIE_SECURE)
    except Exception:
        pass
    return r


@app.errorhandler(413)
def _too_big(e):
    return out({"ok": False, "thong_bao": "Dữ liệu gửi lên quá lớn"}, 413)


@app.route("/healthz")
def _healthz():
    return out({"ok": True, "svc": "paw-tx-web", "v": "v52.2"})

VN = timezone(timedelta(hours=7))

def now_iso():
    return datetime.now(VN).replace(microsecond=0).isoformat()

def md5_hash(text):
    return hashlib.md5(str(text or "").encode("utf-8")).hexdigest()

URLS = {"hu":  os.getenv("API_URL_HU",  "https://wtx.tele68.com/v1/tx/sessions"),
        "md5": os.getenv("API_URL_MD5", "https://wtxmd52.tele68.com/v1/txmd5/sessions")}

_API_HDR = {"User-Agent": "Mozilla/5.0 (PAW-TX-WEB)", "Accept": "application/json"}  # mỗi call tạo kết nối riêng — AN TOÀN LUỒNG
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
    v52.1: thử 2 lần (timeout 6s rồi 10s) và GIỮ BỘ NHỚ bản tốt gần nhất — API
    lỗi tạm thời thì trả bản cũ (≤15 phút) thay vì rỗng, để dự đoán không biến
    mất khi mạng chập chờn. Lỗi hoàn toàn → [] (không bao giờ làm sập vòng cược)."""
    for _attempt in range(2):
        try:
            d = _HTTP.get(url, timeout=10 if _attempt else 6, headers=_API_HDR).json()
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
            if got:
                _rows = [got[k] for k in sorted(got)]
                with _FETCH_CACHE_LOCK:
                    _FETCH_CACHE[url] = (_rows, time.time())
                return _rows
        except Exception:
            pass
        if _attempt == 0:
            time.sleep(0.6)                                # thử lần 2 trước khi bỏ cuộc
    with _FETCH_CACHE_LOCK:
        _c = _FETCH_CACHE.get(url)
    if _c and time.time() - _c[1] < 900:                   # bản cũ ≤15 phút vẫn dùng được
        return _c[0]
    return []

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
#  ALGO v44 — AUTO TX ANALYZER v3 (thuật toán do người dùng cung cấp, cắm vào 2 bàn)
#    1 · RANDOMNESS : runs-test + entropy 30 phiên → random thật thì KHÔNG ĐÁNH
#    2 · REGIME     : STABLE / SHIFTING / CHAOTIC theo biến động cầu
#    3 · 8 MẪU CẦU  : bệt · 1-1 · 2-2 · 3-1 · nghiêng · markov · đảo · n-gram
#    4 · TỰ HỌC     : backtest nội bộ trên chính chuỗi → trọng số từng mẫu + age
#                     penalty (cầu chạy quá dài an toàn thì hạ sức nặng)
#    5 · RA QUYẾT   : phiếu có trọng số · backtest <48% → NO EDGE bỏ phiên ·
#                     <52% hạ tin cậy · SHIFTING hạ 25%
#  Gắn vào auto cược: KÉN LỆNH (gate=True) — NO EDGE / CHỜ CẦU / CHAOTIC → BỎ
#  PHIÊN. AUTO CƯỢC (gate=False) — luôn đánh, cửa dự phòng khi analyzer nói
#  NO EDGE. Trên xúc xắc thật analyzer sẽ hay kết luận NO EDGE: đó là sự thật
#  (mỗi lệnh p=105/216≈48.61%, EV −3.75%) chứ không phải lỗi.
# ════════════════════════════════════════════════════════════════════════════════
from collections import Counter, defaultdict

AB_WARMUP_MIN  = 30             # analyzer cần ≥30 phiên lịch sử
AB_MIN_SUPPORT = 8              # tín hiệu tie-breaker cần ≥8 mẫu mới góp tiếng
AB_SHRINK_A    = {"biet": 10.0, "dao11": 12.0, "cau3": 12.0}
AB_TRUE_P      = 105.0 / 216.0  # 0.4861 — xác suất thắng THẬT của MỌI lệnh
AB_EV_TXT      = "p thật 48.61% · EV −3.75%/lệnh"
AB_CONF_MAX    = 65             # trần % hiển thị — không phình 'tỉ lệ cao'
SCAN_W0        = float(os.getenv("SCAN_W0", "0.0"))    # trọng số đầu của tầng nhận cầu sâu
_SCAN_BLEND    = os.getenv("SCAN_BLEND", "0") == "1"   # trộn tay khi não mơ hồ (mặc định TẮT)

def _clean_seq(seq):
    """Lớp làm sạch — chỉ giữ TAI/XIU; dữ liệu rác không bao giờ vào analyzer."""
    try:
        return [x for x in (seq or []) if x in ("TAI", "XIU")]
    except Exception:
        return []

def _algo_signals(s):
    """3 tín hiệu phụ (biet/dao11/cau3) trả (số_mẫu_ra_TÀI, số_mẫu) — dùng cho
    tự chấm điểm walk-forward ở runner + % tự học trên UI. Não chính là AutoTX."""
    s = _clean_seq(s)
    n = len(s); res = {}
    if n < 10:
        return res
    last = s[-1]
    cur = 1
    for i in range(n - 1, 0, -1):
        if s[i] == s[i - 1]:
            cur += 1
        else:
            break
    Lc = max(2, min(cur, 4))
    t = m = 0; run = 1
    for i in range(1, n - 1):
        run = run + 1 if s[i] == s[i - 1] else 1
        if s[i] == last and run >= Lc:
            m += 1
            if s[i + 1] == "TAI":
                t += 1
    if m:
        res["biet"] = (t, m)
    t = m = 0
    for i in range(1, n - 1):
        if s[i] != s[i - 1] and s[i] == last:
            m += 1
            if s[i + 1] == "TAI":
                t += 1
    if m:
        res["dao11"] = (t, m)
    if n >= 8:
        pat = tuple(1 if s[i] != s[i - 1] else 0 for i in range(n - 3, n))
        h_t = h_n = 0
        for i in range(3, n - 1):
            if tuple(1 if s[j] != s[j - 1] else 0 for j in range(i - 2, i + 1)) == pat:
                h_n += 1
                if s[i + 1] == "TAI":
                    h_t += 1
        if h_n:
            res["cau3"] = (h_t, h_n)
    return res


# ════════════════════════════════════════════════════════════════════════════════
#  AUTO TX ANALYZER v3 — STABLE LONG-TERM (nguyên bản do người dùng cung cấp)
# ════════════════════════════════════════════════════════════════════════════════
class AutoTX:
    def __init__(self, min_history=30, weight_window=50):
        self.min_history = min_history
        self.weights = defaultdict(lambda: deque(maxlen=weight_window))
        self.SAFE_MAX = {'bệt':5,'1-1':6,'2-2':4,'3-1':3,
                         'nghiêng':0,'markov':0,'đảo':0,'n-gram':0}

    # ---------------- CORE ----------------
    @staticmethod
    def _parse(s): return [c for c in s.upper() if c in ('T','X')]

    # ---------------- 1. RANDOMNESS ----------------
    def _entropy(self, seq):
        if not seq: return 0.0
        c = Counter(seq); n = len(seq)
        return -sum((v/n)*math.log2(v/n) for v in c.values())

    def _runs_p(self, seq):
        n = len(seq)
        if n < 10: return 1.0
        n1, n2 = seq.count('T'), seq.count('X')
        if n1==0 or n2==0: return 1.0
        runs = 1 + sum(1 for i in range(1,n) if seq[i]!=seq[i-1])
        mu = 2*n1*n2/n + 1
        var = (2*n1*n2*(2*n1*n2-n)) / (n*n*(n-1))
        if var<=0: return 1.0
        z = (runs-mu)/math.sqrt(var)
        return 2*(1 - 0.5*(1+math.erf(abs(z)/math.sqrt(2))))

    def _is_random(self, seq):
        seg = seq[-30:] if len(seq)>=30 else seq
        if len(seg)<20: return True,1.0,1.0
        p,e = self._runs_p(seg), self._entropy(seg)
        return (p>0.30 and e>0.92), p, e

    # ---------------- 2. REGIME (biến động cầu) ----------------
    def _regime(self, seq, short=10, long=30):
        if len(seq)<long: return {'vol':0.5,'regime':'UNKNOWN'}
        s_seg, l_seg = seq[-short:], seq[-long:]
        s_t = s_seg.count('T')/short
        l_t = l_seg.count('T')/long
        ratio_shift = abs(s_t-l_t)

        def avg_streak(seg):
            if not seg: return 1
            runs,k = [],1
            for i in range(1,len(seg)):
                if seg[i]==seg[i-1]: k+=1
                else: runs.append(k); k=1
            runs.append(k); return sum(runs)/len(runs)

        streak_shift = abs(avg_streak(s_seg)-avg_streak(l_seg))/max(avg_streak(l_seg),1)
        flips = sum(1 for i in range(1,len(s_seg)) if s_seg[i]!=s_seg[i-1])
        flip_rate = flips/max(len(s_seg)-1,1)

        vol = min(1.0, ratio_shift*2 + streak_shift*0.5 + abs(flip_rate-0.5)*1.2)
        regime = 'STABLE' if vol<0.25 else 'SHIFTING' if vol<0.55 else 'CHAOTIC'
        return {'vol':round(vol,3),'regime':regime,
                'ratio_shift':round(ratio_shift,3),
                'flip_rate':round(flip_rate,3)}

    # ---------------- 3. 8 PATTERNS ----------------
    def _pat_bet(self,s):
        k=1
        for i in range(len(s)-1,0,-1):
            if s[i]==s[i-1]: k+=1
            else: break
        return (s[-1], min(0.5+k*0.03,0.72), k) if k>=3 else (None,0,0)

    def _pat_11(self,s):
        if len(s)<6: return None,0,0
        seg=s[-6:]
        ok = all(seg[i]!=seg[i-1] for i in range(1,6))
        return (('X' if s[-1]=='T' else 'T'),0.62,6) if ok else (None,0,0)

    def _pat_22(self,s):
        if len(s)<8: return None,0,0
        b=[s[-8:-6], s[-6:-4], s[-4:-2], s[-2:]]   # FIX CRASH: s[-2:0] trả chuỗi rỗng → IndexError → analyzer chết thầm lặng
        ok = all(x[0]==x[1] for x in b) and all(b[i][0]!=b[i+1][0] for i in range(3))
        return (b[-1][0],0.58,4) if ok else (None,0,0)

    def _pat_31(self,s):
        if len(s)<8: return None,0,0
        l=s[-8:]
        ok = l[:4]==l[4:] and len(set(l[:3]))==1 and l[3]!=l[0]
        return (l[0],0.55,3) if ok else (None,0,0)

    def _pat_nghieng(self,s):
        if len(s)<15: return None,0,0
        seg=s[-15:]; t,x=seg.count('T'),seg.count('X'); r=max(t,x)/15
        return (('T' if t>x else 'X'),r*0.5,15) if r>=0.66 else (None,0,0)

    def _pat_markov(self,s):
        if len(s)<10: return None,0,0
        seg=s[-20:] if len(s)>=20 else s
        tr=defaultdict(Counter)
        for i in range(len(seg)-1): tr[seg[i]][seg[i+1]]+=1
        last=seg[-1]; t,x=tr[last]['T'],tr[last]['X']; tot=t+x
        if tot<3: return None,0,0
        if t>x: return 'T',t/tot,tot
        if x>t: return 'X',x/tot,tot
        return None,0,0

    def _pat_dao(self,s):
        if len(s)<8: return None,0,0
        for i in range(len(s)-1,max(len(s)-8,0),-1):
            if s[i]!=s[-1]:
                k=1
                for j in range(i,0,-1):
                    if s[j]==s[j-1]: k+=1
                    else: break
                if k>=3: return s[-1],0.54,k
        return None,0,0

    def _pat_ngram(self,s):
        if len(s)<12: return None,0,0
        for n in (3,2):
            tail=s[-n:]
            hits=[s[i+n] for i in range(len(s)-n-1) if s[i:i+n]==tail]
            if hits:
                top,cnt=Counter(hits).most_common(1)[0]
                if cnt>=2: return top,min(0.5+cnt*0.04,0.68),cnt
        return None,0,0

    def _detect(self,s):
        out=[]
        for name,fn in [('bệt',self._pat_bet),('1-1',self._pat_11),('2-2',self._pat_22),
                        ('3-1',self._pat_31),('nghiêng',self._pat_nghieng),
                        ('markov',self._pat_markov),('đảo',self._pat_dao),('n-gram',self._pat_ngram)]:
            p,c,st = fn(s)
            if p: out.append({'name':name,'pred':p,'conf':c,'strength':st})
        return out

    # ---------------- 3.5 CẦU VẠN — THƯ VIỆN HÀNG TRĂM LOẠI CẦU ----------------
    def _cau_van(self, s, max_k=6, a=8.0):
        """Thư viện cầu vạn năng: MỌI chuỗi cầu dài 2→6 phiên (2+4+8+16+32 hình
        bệt/đảo × 2 chiều ≈ 124 loại cầu có tên) — mỗi loại một bảng thống kê
        riêng lấy từ chính lịch sử. Chọn loại cầu khớp nhất hiện tại (edge cao
        nhất sau thu nhỏ Laplace), cầu nào khớp chơi cầu đó, cầu đổi thì tự
        đổi theo ngữ cảnh mới. Trả dict hoặc None."""
        best = None
        for k in range(2, max_k + 1):
            if len(s) < k + 3: continue
            ctx = tuple(s[-k:])
            t = m = 0
            for i in range(len(s) - k):
                if tuple(s[i:i+k]) == ctx:
                    m += 1
                    if s[i+k] == 'T': t += 1
            if m == 0: continue
            p = (t + a*0.5) / (m + a)
            edge = abs(p - 0.5) * math.sqrt(m)
            if best is None or edge > best['edge']:
                flips = ''.join('D' if ctx[i] != ctx[i-1] else 'B' for i in range(1, k))
                best = {'k': k, 'mau': m, 'p': round(p, 3), 'edge': round(edge, 3),
                        'side': 'T' if p > 0.5 else 'X',
                        'hinh': f"{'T' if ctx[0]=='T' else 'X'}·{flips}"}
        return best

    # ---------------- 4. WEIGHT + AGE ----------------
    def _w(self,name):
        h = self.weights[name]
        return 0.5 if len(h)<5 else max(0.1, sum(h)/len(h))

    def _age_pen(self,name,strength):
        safe = self.SAFE_MAX.get(name,99)
        if strength<=safe: return 1.0
        return max(0.5, 1.0-(strength-safe)*0.12)

    # ---------------- 5. BACKTEST NỘI BỘ ----------------
    def _auto_backtest(self,s,warmup=25):
        stats=defaultdict(lambda:{'w':0,'t':0}); win=tot=0
        for i in range(warmup,len(s)):
            sub,truth=s[:i],s[i]
            act=self._detect(sub)
            if not act: continue
            ts=xs=0.0
            for p in act:
                v = p['conf']*self._w(p['name'])*self._age_pen(p['name'],p['strength'])
                if p['pred']=='T': ts+=v
                else: xs+=v
            if ts==xs: continue
            pred='T' if ts>xs else 'X'
            ok=(pred==truth); tot+=1; win+=int(ok)
            for p in act:
                stats[p['name']]['t']+=1
                stats[p['name']]['w']+=int(p['pred']==truth)
                self.weights[p['name']].append(int(p['pred']==truth))
        return {'so_phien_test':tot,'thang':win,
                'hit_rate':round(win/tot*100,1) if tot else 0,
                'theo_cau':{k:{'win':v['w'],'total':v['t'],
                              'rate':round(v['w']/v['t']*100,1) if v['t'] else 0}
                            for k,v in stats.items()}}

    # ============================================
    # ANALYZE — AUTO, 1 HÀM
    # ============================================
    def analyze(self,history_str,force=False):
        s=self._parse(history_str)
        if len(s)<self.min_history:
            return {'error':f'Cần ≥{self.min_history} phiên, có {len(s)}'}

        # 1) Random check
        is_rand,p,e = self._is_random(s)
        rand_info={'p_value':round(p,3),'entropy':round(e,3),
                   'ket_luan':'RANDOM' if is_rand else 'CÓ PATTERN'}
        if is_rand and not force:
            return {'che_do':'AUTO','randomness':rand_info,
                    'du_doan':'NO EDGE','do_tin_cay':'—',
                    'ly_do':'Chuỗi random thật, không có lợi thế → đứng ngoài'}

        # 2) Regime
        reg = self._regime(s)
        if reg['regime']=='CHAOTIC':
            return {'che_do':'AUTO','randomness':rand_info,'regime':reg,
                    'du_doan':'CHỜ CẦU','ly_do':'Regime CHAOTIC — cầu đang gãy mạnh'}

        # 3) Backtest nội bộ (auto học weight)
        bt = self._auto_backtest(s)

        # 4) Dò cầu hiện tại
        active = self._detect(s)
        if not active:
            return {'che_do':'AUTO','randomness':rand_info,'regime':reg,
                    'du_doan':'CHỜ CẦU','ly_do':'Không pattern nào khớp','backtest':bt}

        # 4.5) MODULE ĐỔI CẦU: mẫu mạnh nhất vừa gãy ≥2/3 phiên cuối?
        # → cầu cũ đã chết, chờ cầu mới định hình thay vì tiếp tục đu cầu cũ
        top = max(active, key=lambda p: p['conf']*self._w(p['name']))
        miss = checked = 0
        for back in (1, 2, 3):
            if len(s) - back < self.min_history: break
            prev = self._detect(s[:-back])
            match = [p for p in prev if p['name'] == top['name']]
            if not match: continue
            checked += 1
            if match[0]['pred'] != s[len(s) - back]:
                miss += 1
        if checked >= 2 and miss >= 2:
            return {'che_do':'AUTO','randomness':rand_info,'regime':reg,
                    'du_doan':'CHỜ CẦU',
                    'ly_do':f"ĐỔI CẦU: cầu '{top['name']}' vừa gãy (sai {miss}/{checked} phiên cuối) — chờ cầu mới định hình",
                    'backtest':bt}

        # 5) Weighted vote + age penalty
        ts=xs=0.0; detail=[]
        for pt in active:
            w = self._w(pt['name'])
            ap = self._age_pen(pt['name'],pt['strength'])
            v = pt['conf']*w*ap
            if pt['pred']=='T': ts+=v
            else: xs+=v
            detail.append({'cau':pt['name'],'pred':pt['pred'],
                           'conf':round(pt['conf'],2),'weight':round(w,2),
                           'age_pen':round(ap,2)})

        # 5.5) CẦU VẠN: cả thư viện hàng trăm loại cầu bỏ phiếu theo edge
        cv = self._cau_van(s)
        if cv:
            if cv['side']=='T': ts += cv['edge']
            else: xs += cv['edge']

        if ts==xs:
            return {'che_do':'AUTO','randomness':rand_info,'regime':reg,
                    'du_doan':'CHỜ CẦU','ly_do':'Tín hiệu cân bằng',
                    'patterns':detail,'backtest':bt}

        final = 'T' if ts>xs else 'X'
        conf = round(max(ts,xs)/(ts+xs)*100)

        # 6) Regime SHIFTING → hạ tin cậy
        if reg['regime']=='SHIFTING':
            conf = int(conf*0.75)

        # 7) Backtest kém → hạ hoặc bỏ
        warn=None
        if bt['so_phien_test']>=20:
            if bt['hit_rate']<48:
                return {'che_do':'AUTO','randomness':rand_info,'regime':reg,
                        'du_doan':'NO EDGE','do_tin_cay':'—',
                        'ly_do':f"Backtest {bt['hit_rate']}% (<48%) — thuật toán thua trên chuỗi này",
                        'backtest':bt}
            elif bt['hit_rate']<52:
                warn=f"⚠️ Backtest {bt['hit_rate']}% — edge mỏng, đánh size nhỏ"
                conf=int(conf*0.85)
            else:
                warn=f"✅ Backtest {bt['hit_rate']}% — có edge nhẹ"

        return {
            'che_do':'AUTO',
            'randomness':rand_info,
            'regime':reg,
            'du_doan':final,
            'do_tin_cay':f'{conf}%',
            'patterns':detail,
            'cau_van': ({'hinh': cv['hinh'], 'dai': cv['k'], 'mau': cv['mau'], 'p': cv['p']}
                        if cv else None),
            'backtest':bt,
            'canh_bao':warn,
        }

_AUTO_TX = AutoTX()   # dùng chung cho 2 bàn (HŨ + MD5) — trọng số tự học chung


def _ab_wilson(h, n, z=1.645):
    try:
        h = int(h); n = int(n)
    except (TypeError, ValueError):
        return 0.0, 1.0
    if n <= 0:
        return 0.0, 1.0
    p = h / n; d = 1 + z * z / n
    c = p + z * z / (2 * n); m_ = z * math.sqrt(max(0.0, p * (1 - p) / n) + z * z / (4 * n * n))
    return (c - m_) / d, (c + m_) / d

def _ab_conf(wins_hist):
    """% TỰ ĐO = Wilson lower-bound trên CHÍNH các lệnh đã đánh của ca chạy.
    Đây là độ tin của kỷ luật, không phải xác suất thắng (xác suất thật 48.61%).
    Chưa đủ 15 lệnh → None (hiện 'đang tự đo' thay vì con số vô nghĩa)."""
    h = [1 if v else 0 for v in (wins_hist or [])]
    if len(h) < 15:
        return None
    lo, _hi = _ab_wilson(sum(h), len(h))
    c = 50.0 + 38.0 * max(0.0, lo - 0.5) * 2.0
    brk = 0
    for v in reversed(h):
        if v: break
        brk += 1
    c -= 5.0 * min(brk, 3)
    return int(round(max(50.0, min(62.0, c))))

def _ab_fallback_side(seq):
    """Cửa dự phòng xác định (không random) khi AUTO CƯỢC buộc phải đánh:
    bệt ≥3 → theo bệt · nền đảo ≥60% → đảo · còn lại → phía thiếu trong 30 phiên."""
    s = _clean_seq(seq)
    if not s:
        return "XIU", "chưa có dữ liệu"
    run = 1
    for i in range(len(s) - 1, 0, -1):
        if s[i] == s[i - 1]:
            run += 1
        else:
            break
    if run >= 3:
        return s[-1], "bệt %d tay đang chạy → đi theo bệt" % run
    flips = sum(1 for i in range(1, len(s)) if s[i] != s[i - 1])
    alt = flips / (len(s) - 1) if len(s) > 1 else 0.5
    if alt >= 0.60 and run <= 2:
        return ("TAI" if s[-1] == "XIU" else "XIU"), "nền đảo %.0f%% → đánh đảo" % (alt * 100)
    w = s[-30:]
    side = "XIU" if w.count("TAI") >= w.count("XIU") else "TAI"
    return side, "trung tính → phía đang thiếu trong 30 phiên (%s)" % side

# ════════════════════════════════════════════════════════════════════════════════
#  ENGINE v37 — NÃO DỰ ĐOÁN CHÍNH (nhúng trực tiếp vào file, không import ngoài)
#  19 mô hình · ensemble v2 · hiệu chỉnh nhiệt T · cổng vào tiền · Kelly phân số
#  Ghi chú: bản gốc trong file cũ (AutoTX) CHƯA TỪNG được khởi tạo (_AUTO_TX không
#  tồn tại) nên mọi lần dự đoán đều ném NameError và bị except nuốt → luôn rơi về
#  "CHỜ CẦU" + cửa dự phòng. Đây là lý do thuật toán cũ "không có não".
# ════════════════════════════════════════════════════════════════════════════════

import math
from collections import deque, defaultdict

MODEL_NAMES = ["markov_2", "markov_3", "markov_4", "markov_6", "markov_8", "pattern", "run_hazard", "chu_ky",
               "lech", "lech_dai", "momentum", "ty_le_nen", "cau", "dao", "dice", "diem_markov", "xuc_xac",
               "chan_le", "diem_xu_huong", "cau_ngan",
               "cau_hazard", "cau_hinh", "cau_nhip", "cau_motif", "cau_nghieng"]
MODEL_LABEL = {"markov_2": "Markov 2 phiên", "markov_3": "Markov 3 phiên", "markov_4": "Markov 4 phiên",
               "markov_6": "Markov 6 phiên", "markov_8": "Markov 8 phiên", "pattern": "Khớp mẫu dài nhất (3-12)",
               "run_hazard": "Xác suất tiếp bệt", "chu_ky": "Chu kỳ tự tương quan", "lech": "Lệch Tài/Xỉu 30p",
               "lech_dai": "Lệch Tài/Xỉu 100p", "momentum": "Động lượng EMA nhanh/chậm",
               "ty_le_nen": "Tỷ lệ nền lệch có ý nghĩa", "cau": "Nhận diện cầu", "dao": "Nhịp đảo 24p",
               "dice": "Điểm xúc xắc phiên trước", "diem_markov": "Markov 2 mức điểm (5 nhóm)",
               "xuc_xac": "Số xúc xắc >=4 phiên trước", "chan_le": "Tổng chẵn/lẻ phiên trước",
               "diem_xu_huong": "Xu hướng tổng điểm tăng/giảm",
               "cau_ngan": "Cầu ngắn hạn 30 phiên (bệt/đảo)",
               "cau_hazard": "Sinh tồn bệt (P bẻ theo độ dài)",
               "cau_hinh": "Markov hình cầu (bệt hiện tại + 2 bệt trước)",
               "cau_nhip": "Nhịp tự tương quan (Bonferroni động)",
               "cau_motif": "Motif cầu lặp (hình bệt + chu kỳ)",
               "cau_nghieng": "Nền nghiêng có kiểm định"}
MODEL_NEEDS = {"dice": "điểm", "diem_markov": "điểm", "xuc_xac": "xúc xắc", "chan_le": "điểm",
               "diem_xu_huong": "điểm"}


# ───────────────────────────────── helpers ─────────────────────────────────
def _logit(p):
    p = min(0.97, max(0.03, p)); return math.log(p / (1 - p))


def _sig(z):
    if z > 30: return 1.0
    if z < -30: return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def _wlb(h, n, z=1.645):
    if n <= 0: return 0.0
    p = h / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    return (c - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def _wub(h, n, z=1.645):
    if n <= 0: return 1.0
    p = h / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    return (c + z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def _rl(seq):
    runs, cur, cnt = [], None, 0
    for c in seq:
        if c == cur: cnt += 1
        else:
            if cur is not None: runs.append(cnt)
            cur, cnt = c, 1
    if cur is not None: runs.append(cnt)
    return runs


def _run_lengths(seq):
    if not seq: return []
    runs, cur, cnt = [], seq[0], 1
    for v in seq[1:]:
        if v == cur: cnt += 1
        else: runs.append(cnt); cur, cnt = v, 1
    runs.append(cnt); return runs


def _stats_tests(b):
    n = len(b); out = {"n": n}
    if n < 20: return out
    n1 = sum(b); n0 = n - n1
    out["ty_le_tai"] = round(n1 / n, 4)
    out["z_lech"] = round((n1 - n / 2) / (0.5 * math.sqrt(n)), 2)
    R = 1 + sum(1 for i in range(1, n) if b[i] != b[i - 1])
    if n0 and n1:
        mu = 2 * n0 * n1 / n + 1; var = (mu - 1) * (mu - 2) / (n - 1)
        out["so_run"] = R; out["z_runs"] = round((R - mu) / math.sqrt(var), 2) if var > 0 else 0.0
    m = min(n, 200); w = b[-m:]; x = [1 if v else -1 for v in w]
    lags = []
    for lag in range(1, 13):
        if m - lag < 20: break
        r = sum(x[i] * x[i - lag] for i in range(lag, m)) / (m - lag)
        lags.append({"lag": lag, "r": round(r, 3), "z": round(r * math.sqrt(m - lag), 2)})
    out["lags"] = lags
    zr = out.get("z_runs", 0.0)
    out["ket_luan"] = ("CẦU ĐẢO (xen kẽ nhiều hơn ngẫu nhiên)" if zr > 1.96 else
                       "CẦU BỆT (gom cụm nhiều hơn ngẫu nhiên)" if zr < -1.96 else
                       "NGẪU NHIÊN (chưa lệch có ý nghĩa)")
    return out


def _markov_chain(b, kmax=8, alpha=4.0):
    n = len(b); H = [0] * (n + 1)
    for i in range(n): H[i + 1] = (H[i] << 1) | b[i]
    p = (sum(b) + 1.0) / (n + 2.0); res = {}
    for j in range(1, kmax + 1):
        if n <= j: break
        mask = (1 << j) - 1; cur = H[n] & mask; c0 = c1 = 0
        for i in range(j, n):
            if (H[i] & mask) == cur:
                if b[i]: c1 += 1
                else: c0 += 1
        c = c0 + c1; p = (c1 + alpha * p) / (c + alpha); res[j] = (p, c)
    return res


def _tab_p(tab, key, base, alpha, min_sup):
    c = tab.get(key)
    if not c: return None
    n = c[0] + c[1]
    if n < min_sup: return None
    return min(0.9, max(0.1, (c[1] + alpha * base) / (n + alpha))), n


# -*- coding: utf-8 -*-
"""CAU SCAN v2.1 — nhận diện cầu TỰ THÍCH ỨNG trên toàn bộ lịch sử.

KHÔNG có ngưỡng cứng kiểu "bệt >= 3 thì theo" hay "đảo >= 65% thì đảo".
Mọi con số đều suy ra từ chính chuỗi đang chạy:

 • BỘ NHỚ TỰ CHỌN (_cs_pick_lam): thử 4 mức "nhớ" (half-life ~23 / ~69 / ~693 / vô hạn),
   chấm điểm từng mức bằng walk-forward trên 25 phiên gần nhất (chỉ dùng dữ liệu
   quá khứ), chọn mức dự báo tốt nhất. Cầu vừa đổi → tự chuyển sang nhớ ngắn;
   cầu ổn định lâu → tự nhớ dài. Không có hằng số nào cố định.

 • HAZARD (sinh tồn bệt): P(bẻ | bệt dài L) đếm có TRỌNG SỐ theo độ mới (λ),
   thu nhỏ về nền 50/50 với cường độ tỷ lệ nghịch cỡ mẫu hiệu dụng.

 • SHAPE (Markov hình cầu): trạng thái (bệt hiện tại · bệt trước · bệt trước nữa),
   backoff 3→2→1 tầng khi mẫu ít, đếm có trọng số theo độ mới.

 • PERIOD: tự tương quan lag 1..18, ngưỡng lấy theo hiệu chỉnh đa phép thử
   (Bonferroni theo đúng số giả thuyết đã thử, không phải số gõ tay).

 • MOTIF: khớp hình độ dài các bệt (1-1, 2-2, 3-1, ...) + chu kỳ bit đầy đủ,
   tỷ lệ khớp tính nhân quả (chỉ những lần đã có kết quả trước hiện tại).

 • GỘP: trung bình logit, trọng số = √(mẫu hiệu dụng) × |edge| — tín hiệu nào
   đang đúng nhiều/đúng mạnh thì tự nặng hơn, không chia đều cứng.
"""

import math
from collections import defaultdict

_CS_LAMBDAS = (0.97, 0.99, 0.999, 1.0)     # half-life ≈ 23 / 69 / 693 / ∞ phiên
_CS_LAM_NAMES = {0.97: "ngắn", 0.99: "vừa", 0.999: "dài", 1.0: "toàn bộ"}


def _cs_wlb(h, n, z=1.645):
    if n <= 0:
        return 0.0
    p = h / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    return (c - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def _cs_logit(p):
    p = min(0.95, max(0.05, p))
    return math.log(p / (1 - p))


def _cs_sig(z):
    if z > 30:
        return 1.0
    if z < -30:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def _cs_runs(b):
    if not b:
        return []
    out = []
    cur, ln = b[0], 1
    for v in b[1:]:
        if v == cur:
            ln += 1
        else:
            out.append((cur, ln))
            cur, ln = v, 1
    out.append((cur, ln))
    return out


def _cs_cur_run(b):
    if not b:
        return 1, 0
    ln = 1
    for i in range(len(b) - 1, 0, -1):
        if b[i] == b[i - 1]:
            ln += 1
        else:
            break
    return ln, b[-1]


# ───────────────────── 1) HAZARD có trọng số độ mới ─────────────────────
def _cs_hazard(b, lam=0.99):
    n = len(b)
    tot = defaultdict(float)
    brk = defaultdict(float)
    run = 1
    for i in range(1, n):
        w = lam ** (n - 1 - i)
        tot[run] += w
        if b[i] != b[i - 1]:
            brk[run] += w
        run = run + 1 if b[i] == b[i - 1] else 1
    tc = sum(tot.values())
    bc = sum(brk.values())
    obs = (bc + 1.0) / (tc + 2.0) if tc else 0.5
    prior = 0.7 * 0.5 + 0.3 * obs
    Lc = _cs_cur_run(b)[0]

    def rate(L, span=0, a=6.0):
        t = k = 0.0
        for d in range(-span, span + 1):
            t += tot.get(L + d, 0.0)
            k += brk.get(L + d, 0.0)
        p = (k + a * prior) / (t + a)
        return p, t

    p_brk, supp = rate(Lc)
    for span in (1, 2, 3):
        if supp >= 25:
            break
        p2, s2 = rate(Lc, span)
        if s2 > supp:
            p_brk, supp = p2, s2
    # thu nhỏ theo mẫu hiệu dụng — mẫu càng ít càng kéo về 0.5
    p_brk = 0.5 + (p_brk - 0.5) * (supp / (supp + 20.0))
    exp_total = float(Lc)
    surv = 1.0
    for k in range(1, 9):
        pb, _ = rate(Lc + k, 1)
        pb = 0.5 + (pb - 0.5) * (supp / (supp + 20.0))
        surv *= (1.0 - pb)
        exp_total += surv
    return {"L": Lc, "p_break": p_brk, "n": round(supp, 1), "prior": round(prior, 4),
            "exp_total": exp_total}


# ───────────────────── 2) SHAPE (hình cầu, backoff) ─────────────────────
def _cs_shape(b, lam=0.99):
    n = len(b)
    if n < 12:
        return None
    feats = []
    hist = []
    run = 0
    for i, v in enumerate(b):
        if run == 0 or v != b[i - 1]:
            if run:
                hist.append(run)
            run = 1
        else:
            run += 1
        feats.append((min(run, 8),
                      min(hist[-1], 6) if hist else 0,
                      min(hist[-2], 6) if len(hist) >= 2 else 0))
    t3, h3 = defaultdict(float), defaultdict(float)
    t2, h2 = defaultdict(float), defaultdict(float)
    t1, h1 = defaultdict(float), defaultdict(float)
    for i in range(n - 1):
        w = lam ** (n - 2 - i)
        a, c, d = feats[i]
        nxt = 1.0 if b[i + 1] == b[i] else 0.0
        for T_, H_, key in ((t3, h3, (a, c, d)), (t2, h2, (a, c)), (t1, h1, (a,))):
            T_[key] += w
            H_[key] += w * nxt
    base = sum(h1.values()) / max(1e-9, sum(t1.values()))
    prior = min(0.85, max(0.15, base))
    f = feats[-1]
    for T_, H_, key, depth in ((t3, h3, f, 3), (t2, h2, f[:2], 2), (t1, h1, f[:1], 1)):
        t = T_.get(key, 0.0)
        if t >= 10.0 or depth == 1:
            k = H_.get(key, 0.0)
            p = (k + 5.0 * prior) / (t + 5.0)
            p = 0.5 + (p - 0.5) * (t / (t + 20.0))
            return {"p_same": p, "n": round(t, 1), "depth": depth,
                    "state": "·".join(str(x) for x in key)}
    return None


# ───────────────────── 3) PERIOD (Bonferroni động) ─────────────────────
def _cs_period(b):
    n = len(b)
    if n < 30:
        return None
    m = min(n, 220)
    x = [1 if v else -1 for v in b[-m:]]
    tried = 0
    best = None
    for lag in range(1, 19):
        if m - lag < 20:
            break
        tried += 1
        s = sum(x[i] * x[i - lag] for i in range(lag, m))
        r = s / float(m - lag)
        z = abs(r) * math.sqrt(m - lag)
        if best is None or z > best[1]:
            best = (lag, z, r)
    if not best or tried == 0:
        return None
    # ngưỡng theo số giả thuyết THẬT SỰ đã thử (2 phía, alpha 5%)
    q = 0.025 / tried
    z_crit = _cs_inv_norm(1 - q)
    lag, z, r = best
    if z < z_crit:
        return None
    same = (x[-lag] * (1 if r > 0 else -1)) > 0
    edge = min(0.20, abs(r) * 0.45)
    return {"lag": lag, "r": r, "z": z, "n": m // max(1, lag),
            "p_same": 0.5 + edge * (1 if same else -1), "z_crit": round(z_crit, 2)}


def _cs_inv_norm(p):
    """Xấp xỉ phân vị chuẩn (Abramowitz-Stegun 26.2.23)."""
    if p <= 0 or p >= 1:
        return 3.0
    if p < 0.5:
        return -_cs_inv_norm(1 - p)
    t = math.sqrt(-2.0 * math.log(1 - p))
    return t - (2.515517 + 0.802853 * t + 0.010328 * t * t) / \
        (1 + 1.432788 * t + 0.189269 * t * t + 0.001308 * t * t * t)


# ───────────────────── 4) MOTIF (hình bệt + chu kỳ bit) ─────────────────────
_CS_MOTIF_NAMES = {(1, 1): "1-1 (đảo)", (2, 2): "2-2", (3, 3): "3-3", (4, 4): "4-4",
                (1, 2): "1-2", (2, 1): "2-1", (3, 1): "3-1", (1, 3): "1-3",
                (1, 2, 1): "1-2-1", (2, 1, 1): "2-1-1"}


def _cs_motif(b):
    runs = _cs_runs(b)
    if len(runs) < 6:
        return None
    lens = [r[1] for r in runs]
    best = None
    for p in (1, 2, 3):
        if len(lens) < 2 * p + 1:
            continue
        cur = tuple(lens[-p:])
        if cur != tuple(lens[-2 * p:-p]):
            continue
        if p == 1 and cur[0] == 1 and (len(lens) < 3 or lens[-3] != 1):
            # bệt 1 đơn lẻ chưa đủ là "cầu 1-1"
            continue
        occ = 0
        nxt = []
        for j in range(len(lens) - p - 1):
            if tuple(lens[j:j + p]) == cur:
                occ += 1
                if j + p < len(lens):
                    nxt.append(lens[j + p])
        exp = max(1, int(round(sum(nxt) / float(len(nxt))))) if nxt else max(1, cur[-1])
        if best is None or occ * p > best["occ"] * best["p"]:
            best = {"motif": cur, "p": p, "occ": occ, "exp": exp,
                    "cur_len": lens[-1],
                    "name": _CS_MOTIF_NAMES.get(cur, "-".join(str(v) for v in cur))}
    bits = None
    n = len(b)
    for P in range(3, 13):
        if n < 4 * P:
            continue
        cur = tuple(b[-P:])
        occ = hit = 0
        for i in range(P, n - 1):
            if tuple(b[i - P:i]) == cur:
                occ += 1
                hit += 1 if b[i] == cur[0] else 0
        if occ < 6:
            continue
        p_hat = (hit + 4.0 * 0.5) / (occ + 4.0)
        p_hat = 0.5 + (p_hat - 0.5) * (occ / (occ + 20.0))
        st = abs(p_hat - 0.5) * math.sqrt(occ)
        if bits is None or st > bits["strength"]:
            bits = {"P": P, "occ": occ, "side": cur[0], "p_hat": p_hat,
                    "strength": st, "name": "Chu kỳ %d phiên" % P}
    return {"motif": best, "bits": bits}


# ───────────────────── 5) nghiêng nền (z động) ─────────────────────
def _cs_nghieng(b):
    n = len(b)
    out = None
    for w in (20, 30, 50, 100, 200):
        if n < w:
            break
        seg = b[-w:]
        t = sum(seg)
        z = abs(t - w / 2.0) / (0.5 * math.sqrt(w))
        if z >= 2.6 and (out is None or z > out["z"]):
            p = (t + 4.0) / (w + 8.0)
            out = {"p_same": p, "n": w, "hit": t, "z": z, "side": 1 if t * 2 > w else 0}
    return out


# ───────────────────── TỰ CHỌN BỘ NHỚ ─────────────────────
def _cs_pick_lam(b):
    """Chọn mức 'nhớ' tốt nhất bằng walk-forward 25 phiên cuối (nhân quả)."""
    n = len(b)
    if n < 80:
        return 1.0, {1.0: 0.5}
    tail = 25
    scores = {}
    for lam in _CS_LAMBDAS:
        hit = tot = 0
        for i in range(n - tail, n):
            sub = b[:i]
            hz = _cs_hazard(sub, lam)
            p_same = 1.0 - hz["p_break"]
            pred = sub[-1] if p_same >= 0.5 else 1 - sub[-1]
            tot += 1
            hit += 1 if pred == b[i] else 0
        scores[lam] = (hit + 3.0 * 0.5) / (tot + 3.0)
    best_lam = max(scores, key=lambda k: scores[k])
    return best_lam, {k: round(v, 3) for k, v in scores.items()}


# ───────────────────── GỘP ─────────────────────
def _cs_scan(b):
    b = [1 if v else 0 for v in (b or [])]
    n = len(b)
    if n < 6:
        return {"ok": False, "n": n, "signals": {}, "p": 0.5, "side": None,
                "label": "Chưa đủ dữ liệu", "note": "n<%d" % 6, "lam": 1.0}
    lam, lam_scores = _cs_pick_lam(b)
    hz = _cs_hazard(b, lam)
    sh = _cs_shape(b, lam)
    pd = _cs_period(b)
    mt = _cs_motif(b)
    ng = _cs_nghieng(b)
    last = b[-1]
    sig = {}

    p_same_h = 1.0 - hz["p_break"]
    sig["cau_hazard"] = {"p_tai": p_same_h if last else 1 - p_same_h, "n": hz["n"],
                         "why": "bệt %d tay → bẻ %.0f%%" % (hz["L"], hz["p_break"] * 100)}
    if sh:
        sig["cau_hinh"] = {"p_tai": sh["p_same"] if last else 1 - sh["p_same"],
                           "n": sh["n"], "why": "hình %s (tầng %d)" % (sh["state"], sh["depth"])}
    if pd:
        sig["cau_nhip"] = {"p_tai": pd["p_same"], "n": pd["n"],
                           "why": "nhịp %d phiên (r=%.2f, z=%.1f≥%.1f)" % (pd["lag"], pd["r"], pd["z"], pd["z_crit"])}
    if mt and mt.get("bits"):
        bb = mt["bits"]
        sig["cau_motif"] = {"p_tai": bb["p_hat"] if bb["side"] else 1 - bb["p_hat"],
                            "n": bb["occ"], "why": bb["name"]}
    if ng:
        sig["cau_nghieng"] = {"p_tai": ng["p_same"], "n": ng["n"],
                              "why": "nghiêng %d/%d (z=%.1f)" % (ng["hit"], ng["n"], ng["z"])}

    z = 0.0
    wsum = 0.0
    for k, v in sig.items():
        p = min(0.85, max(0.15, v["p_tai"]))
        w = math.sqrt(max(1.0, float(v["n"]))) * abs(p - 0.5) * 2.0
        if w <= 0:
            continue
        z += w * (_cs_logit(p) - _cs_logit(0.5))
        wsum += w
    p = _cs_sig(z / wsum) if wsum > 0 else 0.5
    side = 1 if p >= 0.5 else 0

    label = None
    mo = (mt or {}).get("motif")
    if mo and mo["occ"] >= 5 and mo["p"] >= 1 and mo["motif"] in _CS_MOTIF_NAMES:
        label = "Cầu %s · %d lần khớp · bệt hiện tại %d tay" % (mo["name"], mo["occ"], mo["cur_len"])
    elif hz["L"] >= 2:
        label = "Bệt %s %d tay (bẻ %.0f%%, mẫu %.0f)" % (
            "TÀI" if last else "XỈU", hz["L"], hz["p_break"] * 100, hz["n"])
    elif ng:
        label = "Nghiêng %d/%d" % (ng["hit"], ng["n"])
    else:
        label = "Chưa rõ hình (bệt %d tay)" % hz["L"]

    return {"ok": True, "n": n, "signals": sig, "p": p, "side": side, "label": label,
            "hazard": hz, "shape": sh, "period": pd, "motif": mt, "nghieng": ng,
            "run_len": hz["L"], "exp_len": hz["exp_total"], "lam": lam,
            "lam_name": _CS_LAM_NAMES.get(lam, str(lam)), "lam_scores": lam_scores,
            "note": " · ".join(v["why"] for v in sig.values())}


def _cs_do_tin(sc):
    sig = sc.get("signals") or {}
    if not sig:
        return "THẤP"
    top = max(sig.values(), key=lambda v: math.sqrt(max(1.0, float(v["n"]))) * abs(v["p_tai"] - 0.5))
    edge = abs(sc["p"] - 0.5)
    # ngưỡng suy từ chính độ mạnh tín hiệu mạnh nhất, không phải hằng số cảm tính
    strong = math.sqrt(max(1.0, float(top["n"]))) * abs(top["p_tai"] - 0.5)
    if edge >= 0.06 and strong >= 3.0:
        return "CAO"
    if edge >= 0.035 and strong >= 1.5:
        return "VỪA"
    return "THẤP"


def _cs_detect_cau(b, sc=None):
    """Hợp đồng cũ cho UI: {key,label,implied,exp,...}."""
    b = [1 if v else 0 for v in (b or [])]
    if len(b) < 8:
        return None
    sc = sc if sc else _cs_scan(b)
    if not sc.get("ok"):
        return None
    last = b[-1]
    runs = _cs_runs(b)
    cur_len = runs[-1][1] if runs else 1
    mo = (sc["motif"] or {}).get("motif")
    if mo and mo["occ"] >= 5 and mo["motif"] in _CS_MOTIF_NAMES:
        key = "motif:" + "-".join(str(x) for x in mo["motif"])
        label = "%s (%d lần khớp lịch sử)" % (mo["name"], mo["occ"])
    elif cur_len >= 2:
        key = "bet:%d" % min(cur_len, 8)
        label = "Bệt %s %d tay" % ("TÀI" if last else "XỈU", cur_len)
    elif sc["period"]:
        key = "nhip:%d" % sc["period"]["lag"]
        label = "Nhịp %d phiên" % sc["period"]["lag"]
    elif sc["nghieng"]:
        key = "nghieng:%d" % sc["nghieng"]["n"]
        label = "Nghiêng %d/%d" % (sc["nghieng"]["hit"], sc["nghieng"]["n"])
    else:
        key = "shape:%s" % (sc["shape"]["state"] if sc.get("shape") else "?")
        label = "Hình cầu " + key.split(":", 1)[1]
    # tỷ lệ khớp lịch sử của chính hình này (nhân quả)
    hit = tot = 0
    if key.startswith("motif:") and mo:
        p_ = mo["p"]
        lens = [r[1] for r in runs]
        tgt = tuple(lens[-p_:]) if len(lens) >= p_ else ()
        for j in range(len(lens) - p_ - 1):
            if tuple(lens[j:j + p_]) == tgt:
                tot += 1
                hit += 1 if lens[j + p_] == mo["exp"] else 0
    mau = max([float(v["n"]) for v in sc["signals"].values()] or [0])
    return {"key": key, "label": label, "implied": sc["side"], "exp": sc["exp_len"],
            "mau": int(round(mau)), "hit": hit, "n": tot,
            "rate": round(hit / tot, 3) if tot else None,
            "run_len": cur_len, "p": round(sc["p"], 4),
            "do_tin": _cs_do_tin(sc), "note": sc["note"],
            "bo_nho": sc["lam_name"], "score_bo_nho": sc["lam_scores"]}


# ─────────────────────────────────────────────────────────────
def _model_probs(b, pts, faces, scan=None):
    """19 mô hình, CHỈ dùng dữ liệu quá khứ (nhân quả)."""
    n = len(b); out = {}; sup = {}
    if n < 10: return out, sup
    base = sum(b) / n
    ch = _markov_chain(b, 8)
    for k in (2, 3, 4, 6, 8):
        if k in ch and ch[k][1] >= 4:
            out["markov_%d" % k] = min(0.9, max(0.1, ch[k][0])); sup["markov_%d" % k] = ch[k][1]
    H = [0] * (n + 1)
    for i in range(n): H[i + 1] = (H[i] << 1) | b[i]
    for k in range(min(12, n - 6), 2, -1):
        mask = (1 << k) - 1; cur = H[n] & mask; c0 = c1 = 0
        for i in range(k, n):
            if (H[i] & mask) == cur:
                if b[i]: c1 += 1
                else: c0 += 1
        if c0 + c1 >= 4:
            out["pattern"] = min(0.9, max(0.1, (c1 + 2 * base) / (c0 + c1 + 2))); sup["pattern"] = c0 + c1; break
    runs = []; cur_, cnt = b[0], 1
    for v in b[1:]:
        if v == cur_: cnt += 1
        else: runs.append(cnt); cur_, cnt = v, 1
    L = min(cnt, 6); cont = tot = 0
    for r in runs:
        if r >= L: tot += 1; cont += 1 if r > L else 0
    same = sum(1 for i in range(1, n) if b[i] == b[i - 1]) / (n - 1)
    if tot >= 5:
        pc = (cont + 4 * same) / (tot + 4); out["run_hazard"] = min(0.9, max(0.1, pc if b[-1] else 1 - pc)); sup["run_hazard"] = tot
    m = min(n, 200); x = [1 if v else -1 for v in b[-m:]]; best = (0.0, 0, 0.0)
    for lag in range(1, 13):
        if m - lag < 30: break
        r = sum(x[i] * x[i - lag] for i in range(lag, m)) / (m - lag); z = abs(r) * math.sqrt(m - lag)
        if z > best[0]: best = (z, lag, r)
    if best[0] >= 2.2:
        _, lag, r = best; pred = x[-lag] * (1 if r > 0 else -1)
        out["chu_ky"] = 0.5 + 0.5 * min(0.35, abs(r)) * pred; sup["chu_ky"] = m
    w = b[-30:]; t30 = sum(w); z30 = (t30 - len(w) / 2.0) / (0.5 * math.sqrt(len(w)))
    if abs(z30) >= 2.0:
        out["lech"] = (t30 + 10.0) / (len(w) + 20.0); sup["lech"] = len(w)
    if n >= 60:
        w = b[-100:]; t100 = sum(w); z100 = (t100 - len(w) / 2.0) / (0.5 * math.sqrt(len(w)))
        if abs(z100) >= 2.0:
            out["lech_dai"] = (t100 + 25.0) / (len(w) + 50.0); sup["lech_dai"] = len(w)
        if n >= 100 and abs(base - 0.5) / (0.5 / math.sqrt(n)) >= 2.5:
            out["ty_le_nen"] = min(0.9, max(0.1, base)); sup["ty_le_nen"] = n
        fa = sl = base
        for v in b: fa += 0.3 * (v - fa); sl += 0.05 * (v - sl)
        if abs(fa - sl) >= 0.08:
            out["momentum"] = 0.5 + max(-0.3, min(0.3, (fa - sl) * 0.5)); sup["momentum"] = n
    f = sum(1 for i in range(max(1, n - 24), n) if b[i] != b[i - 1]); nn = min(24, n - 1)
    if nn >= 4:
        z_dao = abs(f - nn / 2.0) / (0.5 * math.sqrt(nn))
        if z_dao >= 2.0:
            pf = (f + 2.0) / (nn + 4.0); out["dao"] = pf if not b[-1] else 1 - pf; sup["dao"] = nn
    if len(pts) == n and n >= 40:
        sp = sorted(pts); qs = [sp[n * i // 5] for i in (1, 2, 3, 4)]
        bk5 = lambda v: sum(1 for q in qs if v > q)
        bk3 = lambda v: 0 if v <= sp[n // 3] else (2 if v >= sp[2 * n // 3] else 1)

        def build(keyf, start):
            tab = {}
            for i in range(start, n - 1):
                c = tab.setdefault(keyf(i), [0, 0]); c[b[i + 1]] += 1
            return tab
        r = _tab_p(build(lambda i: bk3(pts[i]), 0), bk3(pts[-1]), base, 8, 6)
        if r: out["dice"], sup["dice"] = r
        t2 = build(lambda i: (bk5(pts[i - 1]), bk5(pts[i])), 1)
        r = _tab_p(t2, (bk5(pts[-2]), bk5(pts[-1])), base, 6, 6)
        if r: out["diem_markov"], sup["diem_markov"] = r
        r = _tab_p(build(lambda i: pts[i] % 2, 0), pts[-1] % 2, base, 8, 10)
        if r: out["chan_le"], sup["chan_le"] = r
        sg = lambda d: (d > 0) - (d < 0)
        r = _tab_p(build(lambda i: sg(pts[i] - pts[i - 1]), 1), sg(pts[-1] - pts[-2]), base, 8, 10)
        if r: out["diem_xu_huong"], sup["diem_xu_huong"] = r
    if len(faces) == n and n >= 40 and len({len(f) for f in faces}) == 1:
        hi = lambda f: sum(1 for d in f if d >= 4)
        tab = {}
        for i in range(n - 1):
            c = tab.setdefault(hi(faces[i]), [0, 0]); c[b[i + 1]] += 1
        r = _tab_p(tab, hi(faces[-1]), base, 8, 8)
        if r: out["xuc_xac"], sup["xuc_xac"] = r
    # v53: 5 tín hiệu nhận cầu sâu (chạy trên toàn bộ lịch sử, độ tin theo mẫu)
    try:
        _sc = scan if scan else _cs_scan(b)
        for _k, _v in (_sc.get("signals") or {}).items():
            if _k not in out and _v.get("n", 0) >= 3:
                out[_k] = min(0.9, max(0.1, _v["p_tai"]))
                sup[_k] = int(round(_v["n"]))
    except Exception:
        pass
    return out, sup


def _detect_cau_v1(b):
    n = len(b)
    if n < 10: return None
    R = _rl(b[-40:]); last = b[-1]; cur = R[-1]; C = R[:-1]
    key = label = None; exp = None
    for p in (1, 2, 3):
        if len(C) >= 2 * p and C[-p:] == C[-2 * p:-p] and (p > 1 or C[-1] != 1 or len(C) >= 3):
            cyc = C[-p:]
            if p == 1 and cyc[0] == 1 and not (len(C) >= 3 and C[-3] == 1): continue
            exp = cyc[0]; key = "lap:" + "-".join(map(str, cyc))
            label = "Cầu %s lặp" % "-".join(map(str, cyc * 2))
            if p == 1: label = "Cầu %d-%d" % (cyc[0], cyc[0]) + (" (đảo 1-1)" if cyc[0] == 1 else "")
            break
    if key is None and cur >= 3:
        key = "bet:%d" % min(cur, 6); label = "Cầu bệt %d%s" % (min(cur, 6), "+" if cur >= 6 else ""); exp = cur + 1
    if key is None and len(C) >= 3 and C[-3] + 1 == C[-2] and C[-2] + 1 == C[-1]:
        key = "tang"; label = "Cầu tăng dần %s" % "-".join(map(str, C[-3:])); exp = C[-1] + 1
    if key is None and len(C) >= 3 and C[-3] - 1 == C[-2] and C[-2] - 1 == C[-1] and C[-1] >= 1:
        key = "giam"; label = "Cầu giảm dần %s" % "-".join(map(str, C[-3:])); exp = max(1, C[-1] - 1)
    if key is not None:
        implied = last if cur < exp else 1 - last
        return {"key": key, "label": label, "exp": exp, "implied": implied}
    w = b[-20:]; t = sum(w)
    if len(w) >= 20 and (t >= 14 or t <= 6):
        imp = 1 if t >= 14 else 0
        return {"key": "nghieng:%s" % ("T" if imp else "X"),
                "label": "Cầu nghiêng %s (%d/20)" % ("Tài" if imp else "Xỉu", max(t, 20 - t)),
                "exp": None, "implied": imp}
    return None


def _detect_cau(b):
    """v53: nhận cầu sâu (hazard/shape/period/motif/nghiêng). Lỗi → về bộ cũ."""
    try:
        c = _cs_detect_cau(b)
        if c:
            return c
    except Exception:
        pass
    try:
        return _detect_cau_v1(b)
    except Exception:
        return None


def _cau_verdict(h, n):
    if n < 15: return "CHƯA ĐỦ MẪU"
    if _wlb(h, n) > 0.5: return "ĐÁNG THEO"
    if _wub(h, n) < 0.5: return "NÊN BẺ"
    return "NGANG MAY RỦI"


# ─────────────────────────────── ENGINE ───────────────────────────────
class Engine:
    MIN_N = 25

    def __init__(self, cfg=None):
        c = {"edge_min": 0.03,           # v52: 0.055 → 0.03 — nới ngưỡng, phân tích ra tín hiệu nhiều hơn
             "agree_min": 0.55,          # v52: 0.60 → 0.55 — đồng thuận thấp hơn vẫn tính
             "min_valid_models": 1,      # v52: 2 → 1 — 1 mô hình kiểm chứng cùng phía là đủ góp tiếng
             "lr0": 0.05, "l2": 0.08,    # học online
             "decay": 0.985,             # quên chậm cho thống kê mô hình
             "kelly": 0.25,              # Kelly phân số
             "stake_max": 3}
        if cfg: c.update(cfg)
        self.cfg = c
        self.w = {k: 0.0 for k in MODEL_NAMES}
        self.w["cau_ngan"] = 0.5              # v52.2: cầu ngắn hạn có tiếng NGAY, không đợi học
        for _k in ("cau_hazard", "cau_hinh", "cau_nhip", "cau_motif", "cau_nghieng"):
            self.w[_k] = SCAN_W0             # v53: trọng số khởi đầu (mặc định 0 = để ensemble tự học)
        self.bias = 0.0
        self.t = 0
        self.sup = {}
        self.log = {k: deque(maxlen=300) for k in MODEL_NAMES}     # (hit, logloss)
        self.st = {k: [1.0, 2.0, 1.0, 2.0] for k in MODEL_NAMES}   # decayed tw: tai_wins,tai_n,xiu_wins,xiu_n
        self.cau_stats = {}
        self.cur_cau = None
        self.cur_base = 0.5
        self.last_signals = {}
        self.last_p = None; self.last_raw = None
        self.T = 1.0                     # nhiệt hiệu chỉnh
        self.ens = deque(maxlen=600)     # (raw_p, y)
        self.betlog = deque(maxlen=200)  # (win, stake) chỉ các phiên CÓ cược
        self.cooldown = 0
        self.loss_streak = 0
        self.regime = "NGẪU NHIÊN"
        self.tests = {}
        self.du_lieu = {}
        # v53: nhận cầu sâu + chống kẹt tự thích ứng
        self.cur_scan = None
        self.last_pred_side = None
        self.wrong_streak = 0
        self._flip_pending = False
        self._last_b = []

    # ─────────── v52.2: CẦU NGẮN HẠN — phản ứng ngay với cầu đang chạy ───────────
    def _short_term(self, b):
        """Đọc 30 phiên cuối, trả tín hiệu theo cầu HIỆN TẠI thay vì bám nền dài
        hạn (nguyên nhân 'kẹt xỉu / toàn xỉu'):
          · Bệt đang chạy ≥3 tay (nền không đảo mạnh) → THEO BỆT, tin tăng theo độ dài bệt.
          · Nền đảo ≥65% trong 20 phiên và bệt ≤2 tay → ĐẢO (đánh ngược tay cuối).
          · Còn lại → không có ý kiến (trả None, ensemble tự quyết).
        Trả (side 1=TÀI/0=XỈU, p, hỗ trợ) hoặc None."""
        n = len(b)
        if n < 20: return None
        run = 1
        for i in range(n - 1, 0, -1):
            if b[i] == b[i - 1]: run += 1
            else: break
        w20 = b[-20:]
        flips = sum(1 for i in range(1, len(w20)) if w20[i] != w20[i - 1])
        alt = flips / max(len(w20) - 1, 1)
        if run >= 3 and alt < 0.60:
            side = 1 if b[-1] else 0
            p = min(0.65, 0.50 + 0.04 * run)
            return side, (p if side == 1 else 1 - p), 30
        if alt >= 0.65 and run <= 2:
            side = 0 if b[-1] else 1
            p = min(0.62, 0.50 + (alt - 0.50) * 0.8)
            return side, (p if side == 1 else 1 - p), 20
        return None

    # ─────────── dự đoán ───────────
    def analyze(self, sessions):
        ok = [s for s in sessions if isinstance(s, dict) and s.get("resultTruyenThong") in ("TAI", "XIU")]
        if len(ok) < self.MIN_N:
            # v52 FIX "kẹt tài kẹt xỉu": trước đây trả cứng "TAI" khi chưa đủ dữ liệu
            # → dự đoán kẹt một cửa suốt. Giờ lấy cửa theo CHÍNH chuỗi đang có
            # (theo bệt / đảo / phía thiếu trong 30 phiên) như cửa dự phòng chuẩn.
            _b0 = [1 if s.get("resultTruyenThong") == "TAI" else 0 for s in ok]
            _side0, _why0 = _ab_fallback_side(["TAI" if v else "XIU" for v in _b0])
            try:                                    # v53: đọc cầu trước khi đủ mẫu
                _sc0 = _cs_scan(_b0)
                if _sc0.get("ok") and _sc0.get("side") is not None:
                    _side0 = "TAI" if _sc0["side"] else "XIU"
                    _why0 = "nhận cầu sớm: " + _sc0["label"]
            except Exception:
                pass
            self.last_pred_side = _side0
            return {"predict": _side0, "confidence": 52.0, "p_tai": (52.0 if _side0 == "TAI" else 48.0),
                    "p_raw": 50.0, "regime": "—",
                    "reason": "Dữ liệu chưa đủ — cần ≥ %d phiên (đang có %d)" % (self.MIN_N, len(ok)),
                    "raw_signals": {}, "models": [], "bet": False, "stake": 0,
                    "agree": 0.0, "valid_models": 0,
                    "ly_do_bo": "chưa đủ dữ liệu — cửa dự phòng: %s" % _why0,
                    "edge": 0.0, "calib_T": round(self.T, 3)}
        b = [1 if s["resultTruyenThong"] == "TAI" else 0 for s in ok]
        self._last_b = b
        pts = [int(s["point"]) for s in ok if s.get("point") is not None]
        faces = [[int(d) for d in (s.get("dices") or []) if str(d).isdigit() and 1 <= int(d) <= 6] for s in ok]
        faces = faces if all(len(f) in (3, 4) for f in faces) else []
        try:                                     # v53: tính nhận cầu MỘT lần, dùng chung
            self.cur_scan = _cs_scan(b)
        except Exception:
            self.cur_scan = None
        probs, self.sup = _model_probs(b, pts, faces, self.cur_scan); self.last_signals = dict(probs)
        self.du_lieu = {"n_phien": len(b), "n_co_diem": len(pts), "n_co_xuc_xac": len(faces) if faces else 0,
                        "diem_tb": round(sum(pts) / len(pts), 2) if pts else None}
        cau = (_cs_detect_cau(b, self.cur_scan) if self.cur_scan else _detect_cau(b)); self.cur_cau = None
        if cau:
            st = self.cau_stats.get(cau["key"]); h_, n_ = (st[0], st[1]) if st else (0, 0)
            cau = dict(cau, hit=h_, n=n_, rate=round(h_ / n_, 3) if n_ else None,
                       lb=round(_wlb(h_, n_), 3) if n_ else None, verdict=_cau_verdict(h_, n_), label_ds=cau["label"])
            self.cur_cau = cau
            if n_ >= 8:
                rt = (h_ + 2.0) / (n_ + 4.0)
                probs["cau"] = min(0.9, max(0.1, rt if cau["implied"] else 1 - rt)); self.sup["cau"] = n_
        # v52.2: CẦU NGẮN HẠN bỏ phiếu cùng ensemble — cầu đang chạy là gì thì
        # dự đoán theo cầu đó (bệt theo bệt, đảo đánh đảo), không kẹt một cửa
        _st = self._short_term(b)
        if _st is not None:
            probs["cau_ngan"] = _st[1]; self.sup["cau_ngan"] = _st[2]
        self.tests = _stats_tests(b); zr = self.tests.get("z_runs", 0.0)
        self.regime = "ĐẢO" if zr > 1.96 else "BỆT" if zr < -1.96 else "NGẪU NHIÊN"

        base = (sum(b) + 1.0) / (len(b) + 2.0); self.cur_base = base; lb0 = _logit(base)
        z = self.bias
        rows = []
        for k, p in probs.items():
            xk = _logit(p) - (0.0 if k == "ty_le_nen" else lb0)
            contrib = self.w[k] * xk
            z += contrib
            lg = self.log[k]; nl = len(lg); hh = sum(1 for q in lg if q[0])
            rows.append({"name": k, "p": round(p, 4), "w": round(self.w[k], 3), "x": round(xk, 3),
                         "contrib": round(contrib, 3),
                         "mau": self.sup.get(k, 0), "n": nl, "hits": hh,
                         "acc": round(hh / nl, 3) if nl else None,
                         "lb": round(_wlb(hh, nl), 3) if nl else None})
        # đồng thuận có trọng số (cold start: trọng số = 0 → dùng trọng số đều)
        wsum = sum(abs(r["w"]) for r in rows)
        if wsum < 1e-9:
            agree_t = sum(1 for r in rows if r["p"] > 0.5) / float(len(rows) or 1)
        else:
            agree_t = sum(abs(r["w"]) for r in rows if r["p"] > 0.5) / wsum
        raw_p = _sig(z)
        # COLD START: khi chưa học được gì (t nhỏ, trọng số ~0) thì lấy ĐỒNG THUẬN
        # của 19 mô hình làm dự đoán, mờ dần về ensemble đã học khi t tăng.
        if self.t < 40:
            ps = [r["p"] for r in rows if (r.get("mau") or 0) >= 8]
            if ps:
                pc = sum(ps) / len(ps)
                wc = 1.0 - self.t / 40.0
                raw_p = _sig((1 - wc) * _logit(raw_p) + wc * _logit(min(0.85, max(0.15, pc))))
        # v53: NHẬN CẦU SÂU CHỈ CAN THIỆP KHI NÃO CŨ KHÔNG CÓ Ý KIẾN.
        # Lý do: ensemble 20 mô hình đã tự học; can thiệp đều tay sẽ pha loãng.
        # Nhưng đúng lúc p sát 50% (não mơ hồ) thì nó hay bám nền và kẹt một cửa —
        # lúc đó để nhận cầu quyết, với trọng số suy từ độ mạnh × mẫu hiệu dụng.
        try:
            _scn = self.cur_scan or {}
            if _SCAN_BLEND and _scn.get("ok") and abs(raw_p - 0.5) < 0.05:
                _ps = min(0.85, max(0.15, _scn["p"]))
                _eff = max([float(v["n"]) for v in (_scn.get("signals") or {}).values()] or [0.0])
                _st = abs(_ps - 0.5) * 2.0 * (1.0 - math.exp(-_eff / 60.0))
                _ws = min(0.65, _st / (_st + 0.30))
                if _ws > 0.02:
                    raw_p = _sig((1.0 - _ws) * _logit(raw_p) + _ws * _logit(_ps))
                    self._scan_w = _ws
        except Exception:
            pass
        self.last_raw = raw_p
        p_cal = _sig(_logit(raw_p) / max(0.4, self.T))      # hiệu chỉnh nhiệt
        pf = min(0.9, max(0.1, p_cal))
        side = "TAI" if pf >= 0.5 else "XIU"
        edge = abs(pf - 0.5)
        # v53 CHỐNG KẸT: bộ đếm sai liên tiếp do feedback() đặt cờ → lật 1 phiên
        flip_txt = ""
        if self._flip_pending:
            side = "XIU" if side == "TAI" else "TAI"
            pf = 1.0 - pf
            edge = abs(pf - 0.5)
            self._flip_pending = False
            flip_txt = " · [AUTO-FLIP] vừa sai liên tiếp → lật chiều 1 phiên"
        self.last_pred_side = side

        # ── mô hình được kiểm chứng ──
        valid = []
        for k in probs:
            s = self.st[k]; tw, tn, xw, xn = s      # tn / xn = số lần ĐÃ NÓI phía đó
            if tn >= 12 and _wlb(tw, tn) > 0.5: valid.append((k, 1))
            elif xn >= 12 and _wlb(xw, xn) > 0.5: valid.append((k, 0))
        valid_same = [k for k, d in valid if d == (1 if side == "TAI" else 0)]
        agree = agree_t if side == "TAI" else 1 - agree_t

        # ── track-record của chính các phiên đủ điều kiện ──
        bl = list(self.betlog)
        tr_h = sum(1 for w_, _s in bl if w_); tr_n = len(bl)
        tr_lb = _wlb(tr_h, tr_n) if tr_n else 1.0
        tr_ok = tr_n < 30 or tr_lb >= 0.5

        reasons = []
        if self.cooldown > 0: reasons.append("tạm dừng %d phiên (thua liên tiếp)" % self.cooldown)
        if edge < self.cfg["edge_min"]: reasons.append("lợi thế %.1f%% < %.1f%%" % (edge * 100, self.cfg["edge_min"] * 100))
        if len(valid_same) < self.cfg["min_valid_models"]:
            reasons.append("chỉ %d mô hình kiểm chứng cùng phía (cần %d)" % (len(valid_same), self.cfg["min_valid_models"]))
        if agree < self.cfg["agree_min"]: reasons.append("đồng thuận %.0f%% < %.0f%%" % (agree * 100, self.cfg["agree_min"] * 100))
        if not tr_ok: reasons.append("track-record tụt (%.1f%%, LB %.1f%%)" % (tr_h / tr_n * 100, tr_lb * 100))
        bet = not reasons
        stake = 0
        if bet:
            f = max(0.0, 2 * pf - 1)                     # Kelly even-money
            stake = int(min(self.cfg["stake_max"], max(1, round(1 + (f * self.cfg["kelly"] * 20)))))
        conf = round(100 * max(pf, 1 - pf), 1)
        return {"predict": side, "confidence": conf if bet else min(conf, 55.0),
                "p_tai": round(100 * pf, 2), "p_raw": round(100 * raw_p, 2), "regime": self.regime,
                "reason": ("ensemble v2 · %d mô hình · %s" % (len(rows), " ".join(sorted(probs))))
                          + flip_txt,
                "raw_signals": probs, "models": rows, "tests": self.tests, "base": base, "cau": self.cur_cau,
                "cau_scan": self.cur_scan,
                "bet": bet, "stake": stake, "edge": round(edge, 4), "agree": round(agree, 3),
                "valid_models": len(valid_same), "track": {"n": tr_n, "hits": tr_h, "lb": round(tr_lb, 3) if tr_n else None},
                "ly_do_bo": "; ".join(reasons) if reasons else "", "calib_T": round(self.T, 3)}  # noqa

    # ─────────── học ───────────
    def feedback(self, actual, signals=None, p_final=None, base=None, cau=None):
        sig = signals if signals else self.last_signals
        if not sig: return
        y = 1 if actual == "TAI" else 0
        self.t += 1
        # v53: ngưỡng lật chiều KHÔNG cố định — lấy từ độ dài bệt trung bình
        # của 60 phiên gần nhất (cầu đảo nhanh → ngưỡng thấp, bệt dài → ngưỡng cao)
        if self.last_pred_side in ("TAI", "XIU"):
            ok_pred = (self.last_pred_side == actual)
            self.wrong_streak = 0 if ok_pred else self.wrong_streak + 1
            try:
                _bb = self._last_b[-60:] or []
                _runs = _rl(_bb) if _bb else []
                _mr = (sum(_runs) / float(len(_runs))) if _runs else 1.5
            except Exception:
                _mr = 1.5
            _thr = int(max(2, min(6, round(_mr))))
            if self.wrong_streak >= _thr:
                self._flip_pending = True
                self.wrong_streak = 0
        # cầu tự quên
        for _st in self.cau_stats.values():
            _st[0] *= 0.98; _st[1] *= 0.98
        if isinstance(cau, dict) and cau.get("key"):
            st = self.cau_stats.setdefault(cau["key"], [0, 0, cau.get("label", cau["key"])])
            st[1] += 1; st[0] += 1 if cau.get("implied") == y else 0
            if len(self.cau_stats) > 60:
                self.cau_stats.pop(min(self.cau_stats, key=lambda k: self.cau_stats[k][1]))
        # thống kê 2 chiều có quên
        d = self.cfg["decay"]
        for k, p in sig.items():
            hit = (p > 0.5) == bool(y) if abs(p - 0.5) > 1e-9 else None
            if hit is not None: self.log[k].append((hit, -math.log(max(1e-6, p if y else 1 - p))))
            m = self.st[k]
            if p > 0.5:   m[0] = m[0] * d + (1.0 if y else 0.0); m[1] = m[1] * d + 1.0
            elif p < 0.5: m[2] = m[2] * d + (0.0 if y else 1.0); m[3] = m[3] * d + 1.0
        # logistic online: bias + trọng số, lr giảm dần
        lb0 = _logit(base if base is not None else self.cur_base)
        x = {k: _logit(p) - (0.0 if k == "ty_le_nen" else lb0) for k, p in sig.items()}
        z = self.bias + sum(self.w[k] * x[k] for k in x)
        err = y - _sig(z)
        lr = self.cfg["lr0"] / math.sqrt(1.0 + self.t / 40.0)
        for k in x:
            self.w[k] += lr * (err * x[k] - self.cfg["l2"] * self.w[k])
        # v52.2: CHẶN TRÔI NỀN — bias (xác suất nền) không được kéo dự đoán quá xa,
        # hết cảnh cầu đang ra TÀI mà tool cứ kêu XỈU vì nền cũ lệch XỈU
        self.bias = max(-0.35, min(0.35, self.bias + lr * err * 0.5 - lr * 0.02 * self.bias))
        # hiệu chỉnh nhiệt: lưu (raw, y), cứ 20 phiên chọn T tối thiểu log-loss
        raw = getattr(self, "last_raw", None)
        if raw is not None:
            self.ens.append((raw, y))
            if len(self.ens) >= 40 and len(self.ens) % 20 == 0:
                self._tune_T()
        # thanh toán danh nghĩa
        # (app tự gọi record_bet để ghi cược thật)
        self.last_signals = {}

    def _tune_T(self):
        """Chọn T (0.6..2.5) tối thiểu log-loss trên lịch sử đã chấm."""
        hist = list(self.ens)[-400:]
        if len(hist) < 40: return
        best, best_ll = self.T, 1e9
        T = 0.6
        while T <= 2.5001:
            ll = 0.0
            for raw, y in hist:
                p = min(0.97, max(0.03, _sig(_logit(raw) / T)))
                ll -= math.log(p if y else 1 - p)
            if ll < best_ll: best_ll, best = ll, T
            T += 0.05
        self.T = round(best, 3)

    def record_bet(self, won, stake=1):
        """App auto-cược gọi hàm này sau khi có kết quả phiên ĐÃ cược (để chấm track-record)."""
        self.betlog.append((1 if won else 0, int(stake)))
        if won:
            self.loss_streak = 0
        else:
            self.loss_streak += 1
            if self.loss_streak >= 3:
                self.cooldown = 3; self.loss_streak = 0

    def tick(self):
        """Gọi mỗi phiên (kể cả phiên bỏ) để giảm cooldown."""
        if self.cooldown > 0: self.cooldown -= 1

    def report(self):
        ens = list(self.ens); n = len(ens)
        cal = [(min(0.97, max(0.03, _sig(_logit(p) / max(0.4, self.T)))), y) for p, y in ens]
        hits = sum(1 for p, y in cal if (p >= 0.5) == bool(y))
        brier = sum((p - y) ** 2 for p, y in cal) / n if n else None
        bl = list(self.betlog); bn = len(bl); bh = sum(1 for w_, _ in bl if w_)
        models = []
        for k in MODEL_NAMES:
            h = self.log[k]; m = len(h); hh = sum(1 for x in h if x[0])
            s = self.st[k]
            models.append({"name": k, "label": MODEL_LABEL[k], "w": round(self.w[k], 3), "n": m,
                           "acc": round(hh / m, 3) if m else None, "lb": round(_wlb(hh, m), 3) if m else None,
                           "mau": self.sup.get(k, 0), "can": MODEL_NEEDS.get(k, "kết quả"),
                           "dang_chay": k in self.sup, "co_loi_the": bool(m >= 40 and _wlb(hh, m) > 0.5)})
        return {"n_danh_gia": n, "dung": hits, "acc": round(hits / n, 4) if n else None,
                "brier": round(brier, 4) if brier is not None else None, "brier_ngau_nhien": 0.25,
                "calib_T": round(self.T, 3), "so_phien_cuoc": bn,
                "ti_le_thang_khi_cuoc": round(bh / bn, 4) if bn else None,
                "lb_khi_cuoc": round(_wlb(bh, bn), 4) if bn else None,
                "loi_nhuan_1_don_vi": (bh - (bn - bh)) if bn else 0,
                "cooldown": self.cooldown, "mo_hinh": models, "kiem_dinh": self.tests,
                "che_do": self.regime, "du_lieu": self.du_lieu}

    # ─────────── lưu trạng thái (sống qua redeploy) ───────────
    def state(self):
        return {"w": {k: round(v, 5) for k, v in self.w.items()}, "bias": round(self.bias, 5), "t": self.t,
                "T": round(self.T, 4), "st": {k: [round(x, 3) for x in v] for k, v in self.st.items()},
                "cau": {k: [round(v[0], 3), round(v[1], 3), v[2]] for k, v in self.cau_stats.items()},
                "betlog": list(self.betlog)[-120:], "cooldown": self.cooldown, "loss": self.loss_streak}

    def load_state(self, s):
        try:
            self.w.update({k: float(v) for k, v in (s.get("w") or {}).items() if k in self.w})
            self.bias = float(s.get("bias", 0.0)); self.t = int(s.get("t", 0))
            self.T = float(s.get("T", 1.0))
            for k, v in (s.get("st") or {}).items():
                if k in self.st and isinstance(v, list) and len(v) == 4: self.st[k] = [float(x) for x in v]
            for k, v in (s.get("cau") or {}).items():
                if isinstance(v, list) and len(v) == 3: self.cau_stats[k] = [float(v[0]), float(v[1]), v[2]]
            self.betlog = deque([(int(a), int(b)) for a, b in (s.get("betlog") or [])], maxlen=200)
            self.cooldown = int(s.get("cooldown", 0)); self.loss_streak = int(s.get("loss", 0))
            return True
        except Exception:
            return False

ENGINE_DIR = os.getenv("AB_ENGINE_DIR", os.path.dirname(os.path.abspath(__file__)) or ".")
try:
    os.makedirs(ENGINE_DIR, exist_ok=True)
except OSError:
    pass


def _sessions_of(rows, seq, pts):
    """Dựng danh sách phiên đúng định dạng engine v37 yêu cầu.
    Ưu tiên `rows` (có đủ xúc xắc → bật cả 19 mô hình); thiếu thì ghép từ seq/pts."""
    out = []
    try:
        if rows:
            for r in list(rows)[-400:]:
                res = r.get("result") or r.get("resultTruyenThong")
                if res not in ("TAI", "XIU"):
                    continue
                d3 = r.get("dices") or []
                out.append({"resultTruyenThong": res, "point": r.get("point"),
                            "dices": [int(x) for x in d3 if str(x).isdigit()] if d3 else []})
        if not out:
            for i, s in enumerate(list(seq)[-400:]):
                if s not in ("TAI", "XIU"):
                    continue
                out.append({"resultTruyenThong": s,
                            "point": (list(pts)[i] if i < len(list(pts)) else None), "dices": []})
    except Exception:
        pass
    return out


class Brain:
    """Bọc Engine v37: khóa luồng + tự lưu trạng thái học ra đĩa (sống qua restart)."""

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
            if bet is not None:
                try:
                    self.eng.record_bet(bool(won), int(bet) or 1)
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


def ab_predict(seq, pts, wins_hist, pressure=0.0, gate=True, sig_score=None,
               brain=None, rows=None, vao_tien="mo"):
    """Dự đoán bằng engine v37, giữ nguyên hợp đồng cũ cho runner/UI.
    gate=True  (KÉN LỆNH / AUTO SKIP): chỉ trả take=True khi engine đủ điều kiện vào tiền.
    gate=False (AUTO CƯỢC):
        vao_tien='mo'   → LUÔN cược (take=True) — đúng yêu cầu "auto dự đoán phải auto cược"
        vao_tien='cach' → chỉ cược khi engine đủ lợi thế
    """
    seq = _clean_seq(seq)
    pts = list(pts or [])
    n = len(seq)
    conf_hist = _ab_conf(wins_hist)
    always = (str(vao_tien or "mo") == "mo")
    br = brain if brain is not None else _brain("hu", "stream")
    try:
        d = br.predict(rows or [], seq, pts)
    except Exception as e:
        # v52 FIX "kẹt tài": lỗi engine trước đây trả cứng "TAI" → giờ dùng cửa dự
        # phòng theo dữ liệu thật để dự đoán không bao giờ đứng im một phía.
        _fs, _fw = _ab_fallback_side(seq)
        d = {"predict": _fs, "confidence": 50.0, "bet": False, "stake": 0, "edge": 0.0,
             "agree": 0.0, "valid_models": 0, "regime": "—",
             "ly_do_bo": "engine lỗi: %s — dùng cửa dự phòng (%s)" % (e, _fw),
             "p_tai": 50.0, "p_raw": 50.0, "calib_T": 1.0, "models": []}
    side = d.get("predict") if d.get("predict") in ("TAI", "XIU") else "TAI"
    eng_bet = bool(d.get("bet"))
    try:
        edge = float(d.get("edge") or 0.0)
    except (TypeError, ValueError):
        edge = 0.0
    try:
        agree = float(d.get("agree") or 0.0)
    except (TypeError, ValueError):
        agree = 0.0
    vm = int(d.get("valid_models") or 0)
    regime = d.get("regime") or "—"
    p_tai = d.get("p_tai") or 50.0
    p_raw = d.get("p_raw") or 50.0
    T = d.get("calib_T") or 1.0
    n_model = len(d.get("models") or [])

    # ── WARMUP: chưa đủ dữ liệu cho engine ──
    if n < 20:
        fb, why = _ab_fallback_side(seq)
        if always and not gate:
            return {"p": round(AB_TRUE_P, 4), "side": fb, "conf": conf_hist,
                    "che_do": "v37 · WARMUP", "take": True,
                    "goc": "chưa đủ 20 phiên (%d) — cửa dự phòng: %s · %s" % (n, why, AB_EV_TXT),
                    "so_goc": 0, "edge": 0.0, "engine_bet": False, "regime": "—",
                    "p_tai": p_tai, "p_raw": p_raw, "calib_T": T, "models": 0, "agree": 0.0, "valid": 0}
        return {"p": round(AB_TRUE_P, 4), "side": "XIU", "conf": None, "che_do": "WARMUP",
                "take": False, "goc": "đang thu thập dữ liệu (%d/20 phiên)" % n,
                "so_goc": 0, "edge": 0.0, "engine_bet": False, "regime": "—",
                "p_tai": p_tai, "p_raw": p_raw, "calib_T": T, "models": 0, "agree": 0.0, "valid": 0}

    try:
        conf = int(round(float(d.get("confidence"))))
    except (TypeError, ValueError):
        conf = 50
    conf = max(50, min(AB_CONF_MAX, conf))
    take = eng_bet if gate else (always or eng_bet)

    base_txt = ("v37 · %s %d%% · lợi thế %.1f%% · đồng thuận %.0f%% · %d mô hình kiểm chứng · chế độ %s"
                % (side, conf, edge * 100, agree * 100, vm, regime))
    try:                                        # v53: hiện rõ đang đọc ra cầu gì
        _csx = d.get("cau_scan") or {}
        if _csx.get("label"):
            base_txt += " · cầu: %s (nhớ %s)" % (_csx["label"], _csx.get("lam_name", "?"))
    except Exception:
        pass
    if take:
        che = "v37 · BIÊN ĐỦ" if eng_bet else "v37 · LUÔN CƯỢC"
        goc = base_txt
        if not eng_bet and d.get("ly_do_bo"):
            goc += " · engine chưa đủ biên (%s) nhưng chốt đang để LUÔN CƯỢC" % d.get("ly_do_bo")
        if pressure >= 0.3:
            goc += " · đang siết nhẹ vì winrate gần đây thấp"
    else:
        che = "v37 · BỎ PHIÊN"
        goc = "v37 BỎ PHIÊN: %s · (%s)" % (d.get("ly_do_bo") or "không đủ điều kiện", base_txt)
    return {"p": round(AB_TRUE_P, 4), "side": side, "conf": conf, "che_do": che,
            "take": bool(take), "goc": goc, "so_goc": n_model,
            "edge": round(edge, 4), "engine_bet": eng_bet, "regime": regime,
            "p_tai": p_tai, "p_raw": p_raw, "calib_T": T, "models": n_model,
            "agree": round(agree, 3), "valid": vm}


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

# v52.1: bộ nhớ đệm lịch sử phiên — API lỗi tạm thời vẫn còn bản tốt gần nhất
_FETCH_CACHE = {}                                       # url -> ([rows], timestamp)
_FETCH_CACHE_LOCK = threading.Lock()

# v51: dùng chung kết nối HTTP (keep-alive + connection pool) cho MỌI call ra ngoài
# (login game, lobby, balance, lịch sử phiên) → không phải bắt tay TLS lại từng lần,
# login game / poll nhanh hơn rõ rệt. Session an toàn đa luồng với gunicorn threads.
_HTTP = requests.Session()
try:
    from requests.adapters import HTTPAdapter
    _ad = HTTPAdapter(pool_connections=8, pool_maxsize=16)
    _HTTP.mount("https://", _ad); _HTTP.mount("http://", _ad)
except Exception:
    pass

_ab_users = {}
_ab_users_lock = threading.Lock()
_ab_web_sess = {}                                   # token -> {"user","ts"} (RAM, chết cùng restart là chấp nhận được)
_ab_runners = {}                                    # (user, ban) -> AutoBet
_ab_runners_lock = threading.Lock()
_ab_login_rl = {}                                   # ip -> [số lần, mốc thời gian]
_ab_game_sess = {}                                  # FIX 2 BÀN: tk game -> phiên đăng nhập DÙNG CHUNG
_ab_game_sess_lock = threading.Lock()
AB_GAME_SESS_TTL = 6 * 3600                         # token game hết hạn ~vài giờ → refresh định kỳ

def _ab_game_login(gu, gp):
    """FIX 'chạy 2 bàn thì bàn HŨ không cược': cả HŨ lẫn MD5 dùng CÙNG một đầu
    đăng nhập game — login bàn thứ 2 bằng tk cũ sẽ đá chết token của bàn 1.
    Giờ 1 tài khoản chỉ giữ 1 phiên, hai bàn dùng chung token → không đá nhau,
    reconnect/re-login của bàn này cũng cấp token mới cho bàn kia ngay lập tức."""
    with _ab_game_sess_lock:
        s = _ab_game_sess.get(str(gu).lower())
    if s and (time.time() - s.get("ts", 0) < AB_GAME_SESS_TTL) and s.get("jwt"):
        return s
    r = _HTTP.get(AB_HU_LOGIN, params={"c": "3", "un": gu, "pw": md5_hash(gp),
                                       "cp": "R", "cl": "R", "pf": "web", "at": ""}, timeout=9).json()
    if not r.get("success"):
        raise RuntimeError("Sai tài khoản/mật khẩu game (%s)" % str(r.get("message") or r)[:80])
    sk = str(r.get("sessionKey") or "")
    sk += "=" * ((4 - len(sk) % 4) % 4)
    _nick = str(json.loads(base64.b64decode(sk)).get("nickname") or gu)
    _access = str(r.get("accessToken") or "")
    lob = _HTTP.post(AB_LOBBY, params={"cp": "R", "cl": "R", "pf": "web", "at": ""},
                     json={"nickName": _nick, "accessToken": _access}, timeout=9).json()
    _jwt = str(lob.get("token") or "")
    if not _jwt:
        raise RuntimeError("Lobby không trả token")
    try: _bal = int(lob.get("remoteLoginResp", {}).get("money", 0) or 0)
    except (TypeError, ValueError): _bal = 0
    with _ab_game_sess_lock:
        s2 = {"access": _access, "jwt": _jwt, "nick": _nick, "bal": _bal,
              "ts": time.time(), "gu": gu, "gp": gp}
        _ab_game_sess[str(gu).lower()] = s2
        return s2

def _ab_game_drop(gu):
    with _ab_game_sess_lock:
        _ab_game_sess.pop(str(gu).lower(), None)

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

def _seal_key():
    """Khóa mã hóa dẫn xuất từ SECRET_KEY của server."""
    return hashlib.sha256(("paw-seal-v2|" + str(app.secret_key)).encode("utf-8")).digest()

def _ks(nonce, n):
    """Keystream HMAC-SHA256 counter mode (PRF-based, stdlib)."""
    k = _seal_key(); out = b""; i = 0
    while len(out) < n:
        out += hmac.new(k, b"ks|" + nonce + i.to_bytes(8, "big"), hashlib.sha256).digest()
        i += 1
    return out[:n]

def _ab_enc(s):
    """MÃ HÓA THẬT (không phải base64): nonce 16B + HMAC-CTR + tag 16B (encrypt-then-MAC).
    Khóa nằm ở server (SECRET_KEY). Ai lấy được file JSON cũng không đọc được tk/mk game."""
    raw = str(s or "").encode("utf-8")
    nonce = secrets.token_bytes(16)
    ct = bytes(a ^ b for a, b in zip(raw, _ks(nonce, len(raw))))
    tag = hmac.new(_seal_key(), b"tag|" + nonce + ct, hashlib.sha256).digest()[:16]
    return "v2:" + base64.urlsafe_b64encode(nonce + tag + ct).decode("ascii")

def _ab_dec(s):
    s = str(s or "")
    if not s.startswith("v2:"):
        try: return base64.b64decode(s).decode("utf-8")      # tương thích dữ liệu cũ (base64)
        except Exception: return ""
    try:
        blob = base64.urlsafe_b64decode(s[3:].encode("ascii"))
        nonce, tag, ct = blob[:16], blob[16:32], blob[32:]
        good = hmac.new(_seal_key(), b"tag|" + nonce + ct, hashlib.sha256).digest()[:16]
        if not hmac.compare_digest(good, tag):
            return ""
        return bytes(a ^ b for a, b in zip(ct, _ks(nonce, len(ct)))).decode("utf-8")
    except Exception:
        return ""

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

def _ab_ip():
    """IP thật của client (sau nginx: X-Forwarded-For lấy phần tử đầu)."""
    try:
        xff = (request.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        return xff or (request.remote_addr or "0")
    except Exception:
        return "0"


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
    """Bàn HŨ: đọc phiên qua HTTP, đặt cược qua WebSocket thô (theo lc79.py).
    Token đọc động từ phiên dùng chung _ab_game_login → 2 bàn không đá token nhau."""
    ban = "hu"
    sock_ok = True                                   # chỉ cần websocket-client

    def __init__(self):
        self._sess = None
        self._bal = None

    @property
    def access(self):
        return (_ab_game_sess.get(getattr(self, "_gu", "")) or self._sess or {}).get("access") or ""

    @property
    def jwt(self):
        return (_ab_game_sess.get(getattr(self, "_gu", "")) or self._sess or {}).get("jwt") or ""

    @property
    def nick(self):
        return (_ab_game_sess.get(getattr(self, "_gu", "")) or self._sess or {}).get("nick") or ""

    def login(self, user, pw):
        self._gu = str(user).lower()               # phiên DÙNG CHUNG cả 2 bàn — đọc token trực tiếp từ cache
        self._sess = _ab_game_login(user, pw)
        self._bal = self._sess.get("bal")

    def balance(self):
        try:
            r = _HTTP.get(AB_ACCOUNT, params={"cp": "R", "cl": "R", "pf": "web", "at": self.access},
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
    """Bàn MD5: đọc phiên qua HTTP, đặt cược qua Socket.IO (theo h.txt).
    Token đọc động từ phiên dùng chung _ab_game_login → 2 bàn không đá token nhau."""
    ban = "md5"
    sock_ok = _sio_lib is not None

    def __init__(self):
        self._sess = None
        self._bal = None
        self.sio = None
        self.hook = None                              # AutoBet gắn callback vào đây

    @property
    def access(self):
        return (_ab_game_sess.get(getattr(self, "_gu", "")) or self._sess or {}).get("access") or ""

    @property
    def jwt(self):
        return (_ab_game_sess.get(getattr(self, "_gu", "")) or self._sess or {}).get("jwt") or ""

    @property
    def nick(self):
        return (_ab_game_sess.get(getattr(self, "_gu", "")) or self._sess or {}).get("nick") or ""

    def login(self, user, pw):
        self._gu = str(user).lower()               # phiên DÙNG CHUNG cả 2 bàn — đọc token trực tiếp từ cache
        self._sess = _ab_game_login(user, pw)
        self._bal = self._sess.get("bal")

    def balance(self):
        try:
            r = _HTTP.get(AB_ACCOUNT, params={"cp": "R", "cl": "R", "pf": "web", "at": self.access},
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
    """'10k' → 10000 · '2.5tr' → 2500000 · '2300' → 2300 · '10.000đ' → 10000 · '2,5tr' → 2500000. Lỗi → None.
    Quy ước: có hậu tố k/tr thì dấu chấm/phẩy là THẬP PHÂN (2.5tr); không hậu tố thì là DẤU NGĂN CÁCH (10.000đ)."""
    t = str(s or "").strip().lower().replace("đ", "").replace("vnd", "").replace(" ", "")
    m = re.fullmatch(r"([0-9]+(?:[.,][0-9]+)?)(k|tr)?", t)
    if m and m.group(2):                                   # 2.5tr / 1,2tr → thập phân
        try: v = float(m.group(1).replace(",", ".")) * (1_000_000 if m.group(2) == "tr" else 1_000)
        except (TypeError, ValueError): return None
        v = int(round(v))
        return v if v > 0 else None
    m2 = re.fullmatch(r"([0-9]+)k([0-9])", t)              # 2k3 → 2300 · 3k5 → 3500
    if m2:
        return int(m2.group(1)) * 1000 + int(m2.group(2)) * 100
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
        self.betting = False                           # True = đang đặt cược (bấm BẮT ĐẦU); False = chỉ dự đoán
        self.locked = False                            # v52 CHỐT KHOÁ TỰ ĐỘNG: True = chạm chốt lãi/dừng lỗ → khoá hẳn cho tới khi bấm BẮT ĐẦU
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
        self.sig_score = {}                            # TỰ HỌC: tên tín hiệu -> deque đúng/sai gần đây (walk-forward)
        self.history = deque(maxlen=300)               # dòng bảng lịch sử
        self.nohu = deque(maxlen=10)                   # sự kiện NỔ HŨ (bàn HŨ: 111 / 666)
        self.logs = deque(maxlen=100)
        self.err = ""
        self._sock_ready = False
        self._err_streak = 0
        self._bet_fail = 0                             # đặt cược lỗi liên tiếp → tự đăng nhập lại
        self._last_sock_ts = 0.0                       # nhịp socket MD5 gần nhất (watchdog)
        self._last_bal_ts = 0.0                        # lần cập nhật số dư thật gần nhất
        self._skip_left = 0                            # cooldown: số phiên nghỉ sau chuỗi thua
        self.loss_streak = 0                           # số tay thua liên tiếp hiện tại
        self.paused = False                            # SKIP: đang dừng cược chờ dự đoán bóng thắng
        self.ever_paused = False                       # đã từng vào SKIP trong ca chạy này
        self.shadow = None                             # dự đoán bóng đang đi: {"side": ...}
        self.pressure = 0.0                            # độ siết ngưỡng theo winrate gần đây (0..1)
        self.cred = None                               # (user, pw) game — chỉ trong RAM
        self.settings_user = False                     # True chỉ khi cấu hình do NGƯỜI DÙNG lưu
        self.funds_wait = False                        # tự ngừng vì thiếu vốn → đủ vốn sẽ TỰ BẬT LẠI
        self._last_flow_ts = 0.0                       # lần cuối thấy phiên mới kết thúc (watchdog treo)
        self._last_beat = time.time()                  # nhịp báo sống (heartbeat)
        self._skip_run = 0                             # đếm phiên liền BỎ (kén lệnh) để giải thích cho người dùng
        self._last_empty_warn = 0.0                    # lần cuối cảnh báo API lịch sử trả rỗng
        # ── v37: bộ nhớ phiên đầy đủ (kết quả + điểm + xúc xắc) cho engine 19 mô hình ──
        self.rows = deque(maxlen=400)
        self.brain = _brain(ban, "runner")             # não riêng của runner (học độc lập với luồng dự đoán)
        self.vao_tien = str((settings or {}).get("vao_tien") or "mo")
        # ── CHỐT MỨC: bậc/mức đang dùng được GIỮ NGUYÊN cả chuỗi, không nhảy loạn ──
        self.lv_cur = None                             # mức đang chốt (index)
        self.lv_hi = 0                                 # mức cao nhất từng chạm
        self.muc_khoa = None                           # v53: mức KHOÁ cho cả chuỗi
        self._chain_new = True                         # v53: đang ở đầu chuỗi mới?
        self._no_bet_run = 0                           # số phiên liên tiếp có dự đoán mà KHÔNG đặt được lệnh

    # ── log chung ──
    def say(self, msg):
        with self.lock:
            self.logs.appendleft({"ts": time.strftime("%H:%M:%S"), "msg": str(msg)[:220]})
        try: print("[AB %s/%s] %s" % (self.user, self.ban, msg), flush=True)
        except Exception: pass

    # ── hook nhận event từ socket MD5 ──
    def on_sock(self, kind, data):
        try:
            with self.lock:
                self._last_sock_ts = time.time()       # watchdog: socket còn thở
            if kind == "tick":
                if isinstance(data, dict) and data.get("state") == "BETTING" and self.pred_now and not self.pending \
                        and self.running and self.betting and not self.stop_req:
                    with self.lock:
                        if not self.pred_now.get("take") or self._skip_left > 0 or self.paused:
                            return                      # ALGO v36: bỏ phiên / đang SKIP — không cược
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

    # ── tiền tay hiện tại, tự cứu khi hết bảng / thiếu vốn ──
    def _resolve_stake(self):
        """Trả (stake, None) hoặc (None, thông_báo_dừng). Hết bảng hoặc vốn không đủ
        tay kế mà còn đủ tay 1 → tự về tay 1 đánh tiếp thay vì dừng cả auto."""
        plan, _lv = self._plan_now()
        if not plan: return None, "Không có bảng tay cược"
        if self.tay >= len(plan):
            self.tay = 0
            self.say("↩️ Hết bảng tay → về tay 1 (%sđ) đánh tiếp" % plan[0])
        stake = int(plan[self.tay])
        if self.balance is not None and stake > self.balance:
            if self.tay > 0 and self.balance >= int(plan[0]):
                self.say("↩️ Vốn %s không đủ tay %d (%sđ) → về tay 1 (%sđ) đánh tiếp" % (
                    self.balance, self.tay + 1, stake, plan[0]))
                self.tay = 0; stake = int(plan[0])
            elif self._levels() and self.balance < int(plan[0]) and self.lv_cur is not None:
                # v51 FIX: đang KHÓA mức mà không đủ tiền tay 1 mức đó → hạ tạm theo số dư
                # (trước đây auto đứng im chờ vốn mãi mãi, hoặc tụt về mức 1 âm thầm)
                _lvls = self._levels()
                _want = self._pick_level(_lvls, self.balance)
                if _want < self.lv_cur:
                    self.say("🔓 Vốn %s không đủ tiền tay 1 mức #%d (%sđ) → hạ tạm xuống mức #%d (%sđ) — đủ vốn sẽ TỰ NÂNG LẠI" % (
                        self.balance, self.lv_cur + 1, plan[0], _want + 1, _lvls[_want]["plan"][0]))
                    self.lv_cur = _want
                    plan = list(_lvls[_want]["plan"])
                    self.tay = 0
                    stake = int(plan[0])
                else:
                    self.funds_wait = True
                    return None, "🛑 Vốn %s < tiền tay 1 %sđ → NGỪNG CƯỢC tạm thời (đủ vốn sẽ TỰ BẬT LẠI)" % (self.balance, stake)
            else:
                self.funds_wait = True
                return None, "🛑 Vốn %s < tiền tay 1 %sđ → NGỪNG CƯỢC tạm thời (đủ vốn sẽ TỰ BẬT LẠI)" % (self.balance, stake)
        return stake, None

    def _md5_fire(self):
        with self.lock:
            if self.locked: return                           # v52: đã bị khoá tự động — không cược
            if not self.betting: return                      # chỉ dự đoán — chưa bật cược
            if self.pending or not self.pred_now or not self.pred_now.get("take"): return
            if self._skip_left > 0 or self.paused: return   # nghỉ nguội / SKIP — không cược
            stake, stopmsg = self._resolve_stake()
            if stopmsg:
                self.say(stopmsg); self.betting = False; self.funds_wait = True; return
            if self._is_sim():
                # MÔ PHỎNG: không gửi lệnh socket — ghi sổ ảo theo kết quả thật
                self.pending = {"sid": self.pred_sid, "side": self.pred_now["side"], "amount": stake, "ts": time.time()}
                self.say("🧪 MÔ PHỎNG MD5: %s vào %s (tay %d) — KHÔNG đặt tiền thật" % (stake, self.pred_now["side"], self.tay + 1))
                return
            ok, err = self.c.place_bet(self.pred_now["side"], stake)
            if ok:
                self._bet_fail = 0
                self.pending = {"sid": self.pred_sid, "side": self.pred_now["side"], "amount": stake, "ts": time.time()}
                self.say("Đã gửi lệnh MD5: %s %s (tay %d)" % (stake, self.pred_now["side"], self.tay + 1))
            else:
                self._bet_fail += 1
                self.say("Lỗi đặt cược MD5 (%d lần liền): %s" % (self._bet_fail, err))

    # ── BẢNG MỨC (muc / thang) + CHỐT MỨC ──
    def _levels(self):
        """Danh sách mức: [{'need': số dư cần, 'plan': [tiền tay...]}] theo thứ tự thấp→cao."""
        st = self.settings or {}
        mode = st.get("mode")
        if mode == "muc" and isinstance(st.get("muc"), list):
            return [{"need": int(m.get("total") or 0),
                     "plan": [int(x) for x in (m.get("bets") or [])]} for m in st["muc"]]
        if mode == "thang" and isinstance(st.get("thang"), list):
            return [{"need": int(t.get("moc") or 0),
                     "plan": _ladder_plan(t.get("base"), t.get("mult"), t.get("max_tay"))}
                    for t in st["thang"]]
        return None

    @staticmethod
    def _pick_level(lvls, bal):
        idx = 0
        for i, L in enumerate(lvls):
            if (bal or 0) >= L["need"]:
                idx = i
        return idx

    def _plan_now(self):
        """Bảng tay đang dùng. CÓ CHỐT:
        · Bậc/mức được chọn lại CHỈ KHI tay == 0 (đầu chuỗi) → giữa chuỗi không đổi bảng,
          hết cảnh "đang tay 2 tự dưng tụt về mức 1" làm gãy cả ladder.
        · chot_muc='lock' (mặc định): đã lên mức nào thì GIỮ mức đó, không tự tụt.
        · chot_muc='band': chỉ tụt khi số dư < mốc hiện tại × muc_bien% (biên an toàn),
          và mỗi lần chỉ tụt 1 bậc.
        · chot_muc='off': như cũ (vẫn không đổi giữa chuỗi).
        """
        with self.lock:
            st = self.settings or {}
            lvls = self._levels()
            if not lvls:
                return ab_plan(st), None
            bal = self.balance if self.balance is not None else (self.initial or 0)
            want = self._pick_level(lvls, bal)
            if self.lv_cur is None or self.lv_cur >= len(lvls):
                # v51 FIX: đã từng lên mức cao hơn (lv_hi) mà vẫn đủ tiền tay 1 của mức đó
                # → GIỮ mức, không tụt chỉ vì restart server / bấm BẮT ĐẦU lại / lưu setting
                hi = min(self.lv_hi, len(lvls) - 1)
                if hi > want and bal >= int(lvls[hi]["plan"][0]):
                    want = hi
                self.lv_cur = want
            elif self.tay == 0 and self._chain_new:   # v53: chỉ đổi ở ĐẦU CHUỖI MỚI
                # (về tay 1 do "cầu đổi chiều" KHÔNG tính là chuỗi mới → mức giữ nguyên)
                self._chain_new = False
                if want > self.lv_cur:
                    # v52 CHỐNG NHẢY MỨC: chỉ nâng khi số dư vượt mốc + 3% biên —
                    # không nâng theo số dư tạm thời (đọc trước khi lệnh trừ tiền /
                    # ngay sau khi thắng rồi tụt lại) gây lên/xuống loạn.
                    _moc = int(lvls[want]["need"] or 0)
                    if bal >= _moc + int(_moc * 0.03):
                        self.lv_cur = want            # đủ tiền + biên 3% → NÂNG
                elif want < self.lv_cur:
                    lock = str(st.get("chot_muc") or "lock")
                    try:
                        keep = float(st.get("muc_bien") or 70) / 100.0
                    except (TypeError, ValueError):
                        keep = 0.70
                    keep = max(0.5, min(0.95, keep))
                    if lock == "lock":
                        pass                          # 🔒 chốt: không tụt
                    elif lock == "band" and bal >= lvls[self.lv_cur]["need"] * keep:
                        pass                          # còn trong biên → giữ
                    else:
                        self.lv_cur = max(0, self.lv_cur - 1)   # tụt đúng 1 bậc
            self.lv_hi = max(self.lv_hi, self.lv_cur)
            self.muc_khoa = self.lv_cur
            return list(lvls[self.lv_cur]["plan"]), self.lv_cur

    def _stake_for_tay(self):
        plan, _lv = self._plan_now()
        if not plan: return None
        if self.tay >= len(plan): return None
        return int(plan[self.tay])

    # ── vòng chính ──
    def loop(self):
        _mtxt = {"gap": "gấp thép x%g" % self.settings.get("mult", 2),
                 "custom": "bảng tay tùy chỉnh",
                 "thang": "thang số dư %d bậc" % len(self.settings.get("thang") or []),
                 "muc": "thanh cược thông minh %d mức" % len(self.settings.get("muc") or [])}.get(
                     self.settings.get("mode"), str(self.settings.get("mode")))
        self.say("Bắt đầu auto dự đoán %s — chế độ %s · cược sẽ chạy khi bấm BẮT ĐẦU" % (self.ban, _mtxt))
        b = self.c.balance()
        with self.lock:
            self.balance = b if b is not None else self.balance
            if self.initial is None: self.initial = self.balance
        self.say("Số dư ban đầu: %s" % self.balance)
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
                        if self.cred:
                            _ab_game_drop(self.cred[0])    # bỏ phiên cũ (có thể đã chết) → login mới thật
                            self.c.login(self.cred[0], self.cred[1])
                        if self.ban == "md5":
                            self.c.sock_stop()
                            self._sock_ready = False
                        self._err_streak = 0
                    except Exception as e2:
                        self.say("Đăng nhập lại thất bại: %s" % e2)
                        time.sleep(10)
            if self._bet_fail >= 3:                    # cược lỗi 3 lần liền → phiên game hết hạn? đăng nhập lại
                self._bet_fail = 0
                self.say("🔁 Đặt cược lỗi 3 lần liền → tự đăng nhập lại game...")
                try:
                    if self.cred:
                        _ab_game_drop(self.cred[0])            # bỏ token chết → login mới, bàn còn lại cũng nhận token mới
                        self.c.login(self.cred[0], self.cred[1])
                    if self.ban == "md5":
                        self.c.sock_stop(); self._sock_ready = False
                        ok, serr = self.c.sock_start()
                        if ok: self._sock_ready = True; self.say("🔁 Đã nối lại socket MD5")
                        else: self.say("🔁 Nối lại socket MD5 lỗi: %s" % serr)
                except Exception as e2:
                    self.say("Đăng nhập lại (sau lỗi cược) thất bại: %s" % e2)
            _beat = time.time()
            if _beat - self._last_beat > 900:
                self._last_beat = _beat
                with self.lock:
                    self.say("💓 auto còn sống · %d lệnh · L/L %+d · số dư %s — không treo, không tự tắt" % (
                        self.n_bets, round(self.pl), self.balance))
            time.sleep(AB_POLL_SEC)
        self._shutdown()

    def _cred(self): pass

    def _tick(self):
        with self.lock:
            st = self.settings
        # SỐ DƯ THẬT TỰ CẬP NHẬT mỗi ~10 giây (không chỉ sau mỗi lệnh cược)
        _now = time.time()
        if _now - self._last_bal_ts > 10:
            self._last_bal_ts = _now
            try:
                b = self.c.balance()
                if b is not None:
                    with self.lock: self.balance = b
            except Exception:
                pass
        # TỰ BẬT LẠI cược sau khi ngừng vì thiếu vốn — đủ tiền tay 1 là chạy tiếp, KHÔNG tắt auto
        if self.funds_wait and not self.betting and not self.stop_req and self.running and not self.locked:  # v52: bị khoá tự động thì KHÔNG tự bật lại
            _plan0 = None
            try:
                _p = (self._plan_now()[0], None)     # v51 FIX: tự bật lại theo bảng mức ĐÃ CHỐT, không chọn lại theo số dư
                _plan0 = int(_p[0][0]) if _p and _p[0] else None
            except Exception:
                _plan0 = None
            if _plan0 is not None and self.balance is not None and self.balance >= _plan0:
                with self.lock:
                    self.betting = True; self.funds_wait = False
                self.say("💰 Vốn %s đủ tiền tay 1 (%sđ) → TỰ BẬT LẠI AUTO CƯỢC" % (self.balance, _plan0))
        # v51: BẬT CƯỢC MÀ KHÔNG THẤY LỆNH → nói thẳng lý do vào nhật ký mỗi 60s
        if self.betting and not self.pending and _now - getattr(self, "_last_why_ts", 0.0) > 60:
            _why = []
            if not self.running: _why.append("vòng dự đoán chưa chạy — bấm BẮT ĐẦU lại")
            if not self.seq: _why.append("chưa có dữ liệu phiên nào (API lịch sử trả rỗng — kiểm tra API_URL/network server)")
            if not self.pred_now: _why.append("chưa có dự đoán phiên kế")
            elif not self.pred_now.get("take"): _why.append("đang BỎ phiên: %s" % self.pred_now.get("goc", ""))
            if self.funds_wait: _why.append("đang chờ đủ vốn (thiếu tiền tay 1)")
            if self.paused: _why.append("đang SKIP — chờ dự đoán bóng thắng mới cược lại")
            if self._skip_left > 0: _why.append("nghỉ nguội %d phiên sau chuỗi thua" % self._skip_left)
            if self.ban == "md5" and not self._is_sim():
                if not getattr(self, "_sock_ready", False):
                    _why.append("socket MD5 CHƯA NỐI — tiền thật MD5 chỉ đặt khi socket báo cửa sổ cược")
                elif self._last_sock_ts and _now - self._last_sock_ts > 120:
                    _why.append("socket MD5 im lặng %ds — phiên game/token có thể đã chết" % int(_now - self._last_sock_ts))
            if _why:
                self._last_why_ts = _now
                self.say("❓ ĐANG BẬT CƯỢC nhưng chưa có lệnh → %s" % "; ".join(_why))
        # WATCHDOG MD5: socket im lặng >3 phút trong khi auto đang chạy → tự nối lại
        if self.ban == "md5" and self.running and self._last_sock_ts and _now - self._last_sock_ts > 180:
            self._last_sock_ts = _now
            self.say("🔄 Socket MD5 im lặng >3 phút → tự kết nối lại...")
            try:
                self.c.sock_stop(); self._sock_ready = False
                ok, serr = self.c.sock_start()
                self._sock_ready = bool(ok)
                self.say("🔄 Nối lại socket MD5: %s" % ("OK" if ok else ("lỗi %s" % serr)))
            except Exception as e:
                self.say("🔄 Nối lại socket MD5 lỗi: %s" % e)
        # WATCHDOG CHỐNG TREO: >6 phút không thấy phiên nào kết thúc trong khi auto đang chạy
        # → token/API có thể chết ngầm: tự đăng nhập lại + nối lại socket, auto KHÔNG tắt
        if self.running and self._last_flow_ts and _now - self._last_flow_ts > 360:
            self._last_flow_ts = _now
            self.say("⏱ >6 phút không có phiên mới kết thúc → tự đăng nhập lại + nối lại kết nối (auto KHÔNG tắt)")
            try:
                if self.cred:
                    _ab_game_drop(self.cred[0])
                    self.c.login(self.cred[0], self.cred[1])
                if self.ban == "md5":
                    self.c.sock_stop(); self._sock_ready = False
                    _ok, _serr = self.c.sock_start()
                    self._sock_ready = bool(_ok)
            except Exception as e:
                self.say("⏱ tự cứu kết nối lỗi: %s" % e)
        rows = self.c.sessions() or []
        if not rows and self.running and _now - self._last_empty_warn > 60:
            self._last_empty_warn = _now
            self.say("⚠ API lịch sử không trả phiên nào — dự đoán/cược sẽ đứng im. Kiểm tra URLS/API hoặc server có bị chặn IP không")
        fin = {}
        for r in rows:
            if r.get("result") in ("TAI", "XIU") and r["id"] not in self.seen:
                fin[r["id"]] = r
        # nạp kết quả mới vào lịch sử
        for sid in sorted(fin):
            if sid not in self.seen:
                self.seen.add(sid)
                self._last_flow_ts = time.time()       # watchdog: lịch sử phiên vẫn chảy
                with self.lock:
                    # TỰ CHẤM ĐIỂM TÍN HIỆU: dự đoán ngầm từ lịch sử TRƯỚC phiên này
                    # vs kết quả thật — tín hiệu nào sai nhiều tự mất tiếng nói
                    try:
                        _res_now = fin[sid]["result"]
                        for _nm, (_t, _m) in _algo_signals(list(self.seq)).items():
                            if _m < AB_MIN_SUPPORT: continue
                            _a = AB_SHRINK_A.get(_nm, 8.0)
                            _side = "TAI" if ((_t + _a * 0.5) / (_m + _a)) > 0.5 else "XIU"
                            _sc = self.sig_score.setdefault(_nm, deque(maxlen=40))
                            _sc.append(1 if _side == _res_now else 0)
                    except Exception:
                        pass
                    self.seq.append(fin[sid]["result"])
                    if fin[sid].get("point") is not None: self.pts.append(fin[sid]["point"])
                    self.rows.append({"result": fin[sid]["result"], "point": fin[sid].get("point"),
                                      "dices": list(fin[sid].get("dices") or [])})
                # NỔ HŨ (bàn HŨ): ba xúc xắc cùng 1 hoặc cùng 6
                d3 = fin[sid].get("dices") or []
                if self.ban == "hu" and len(d3) == 3 and d3[0] == d3[1] == d3[2] and d3[0] in (1, 6):
                    with self.lock:
                        self.nohu.appendleft({"sid": sid, "dices": d3,
                                              "point": fin[sid].get("point"),
                                              "ts": time.strftime("%d/%m %H:%M")})
                    self.say("💥💥 NỔ HŨ phiên %s: xúc xắc %s — tổng %s 💥💥 🎉 CHÚC MỪNG NỔ HŨ! 🎉" % (
                        sid, " - ".join(str(x) for x in d3), fin[sid].get("point")))
        if len(self.seen) > 5000:
            self.seen = set(sorted(self.seen)[-2000:])
        newest = max(fin) if fin else None
        # chốt lệnh đang chờ: lệnh đặt trong cửa sổ cược phiên kế → kết quả là phiên
        # MỚI KẾT THÚC ĐẦU TIÊN sau lúc đặt (id phiên đó chưa biết lúc đặt, không đoán mò)
        with self.lock:
            p = self.pending
        if p and not fin and time.time() - p.get("ts", time.time()) > 240:
            # GIẢI CỨU LỆNH TREO: đã đặt nhưng >4 phút không thấy phiên nào kết thúc
            # (API trục trặc / kết quả không về) → hủy lệnh chờ, chạy tiếp bình thường
            with self.lock:
                self.pending = None; self.pred_now = None
            self.say("⌛ Lệnh chờ >4 phút không thấy kết quả → hủy lệnh chờ, auto chạy tiếp")
        elif p and fin:
            p_sid = min(fin)                           # phiên kết thúc sớm nhất trong đợt mới
            res = fin[p_sid]["result"]
            won = (res == p["side"])
            try:                                        # v37 TỰ HỌC: dạy engine bằng kết quả thật
                self.brain.feedback(res, bet=p.get("amount"), won=won)
            except Exception:
                pass
            delta = round(p["amount"] * 0.98) if won else -p["amount"]
            with self.lock:
                self.pl += delta
                self.n_bets += 1; self.n_wins += 1 if won else 0; self.n_losses += 0 if won else 1
                self.wins_hist.append(1 if won else 0)
                self.history.appendleft({"sid": p_sid, "side": p["side"], "amount": p["amount"],
                                         "kq": res, "win": won, "pl": round(self.pl),
                                         "tay": (self.tay + 1), "ts": time.strftime("%d/%m %H:%M")})
                # thua → nâng tay; thắng → về tay 1; hết bảng → về tay 1
                # FIX "full TÀI gặp full XỈU bay sạch": phiên thua do CẦU VỪA ĐỔI chiều
                # (đảo) → VỀ TAY 1, không gấp tiếp vào chiều cầu mới
                plan_now, _lvx = self._plan_now()   # v51 FIX: dùng bảng mức ĐÃ CHỐT — không chọn lại theo số dư lúc đang gấp (nguyên nhân nhảy mức 2 ↔ mức 1)
                _seq_l = list(self.seq)
                _prev_res = _seq_l[-2] if len(_seq_l) >= 2 else None
                _flip_note = None
                if won:
                    self.tay = 0
                    self._chain_new = True             # v53: thắng = kết thúc chuỗi → mới được chọn lại mức
                elif _prev_res is not None and res != _prev_res and st.get("reset_flip"):
                    self.tay = 0
                    _flip_note = "🔄 Cầu vừa ĐỔI chiều (%s → %s) → VỀ TAY 1 (đang bật 'về tay 1 khi cầu đổi chiều')" % (_prev_res, res)
                else:
                    self.tay = self.tay + 1 if self.tay + 1 < len(plan_now) else 0
                # TỰ RÚT KINH NGHIỆM: winrate 12 lệnh gần nhất → độ siết ngưỡng
                rec12 = list(self.wins_hist)[-12:]
                self.pressure = (max(0.0, min(1.0, (0.45 - sum(rec12) / float(len(rec12))) / 0.25))
                                 if len(rec12) >= 12 else 0.0)
                # kỷ luật: thua → SKIP (skip) · kén lệnh nguội nhẹ · AUTO CƯỚC KHÔNG NGHỈ PHIÊN NÀO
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
                    elif kl == "ken":
                        # kén lệnh: thua nhiều thì nguội nhẹ 1 phiên, ngoài ra đánh tiếp
                        self._skip_left = 1 if self.loss_streak >= 3 else 0
                    else:
                        # AUTO CƯỢC: người dùng chọn đánh liên tục → không nghỉ phiên nào
                        self._skip_left = 0
                self.pending = None
                self.pred_now = None
                pause_msg = (self.paused and "⏸ Gãy %d tay liên tiếp → chuyển SKIP: dừng cược, chờ DỰ ĐOÁN ĐÚNG rồi đánh tay %d" % (self.loss_streak, self.tay + 1)) or None
            if pause_msg:
                self.say(pause_msg)
            if _flip_note:
                self.say(_flip_note)
            if not self._is_sim():
                _ab_key_count_bet(self.user)            # chỉ đếm lượt cược TIỀN THẬT lên key (mô phỏng không tính)
            self.say("%s phiền %s → %s | L/L phiên %+d | tổng %+d" % (
                p["sid"], p["side"], "WIN ✅" if won else "LOSE ❌", delta, round(self.pl)))
            b = self.c.balance()
            if b is not None:
                with self.lock: self.balance = b
            # chốt lãi / dừng lỗ (+ v52: CHỐT KHOÁ TỰ ĐỘNG)
            with self.lock:
                profit = self.pl
                if self.initial is not None and self.balance is not None: profit = self.balance - self.initial
                tp, sl = st.get("chot_lai") or 0, st.get("chot_lo") or 0
                khoa = bool(st.get("khoa_auto", True))
            if tp and profit >= tp:
                if khoa:
                    self.locked = True; self.betting = False; self.funds_wait = False
                    self.say("🔐 CHỐT KHOÁ TỰ ĐỘNG: lãi %+d đã chạm CHỐT LÃI %d → KHOÁ auto (không tự cược lại). Bấm BẮT ĐẦU để mở khoá, chạy ca mới" % (profit, tp))
                    return
                self.say("🎯 Chạm CHỐT LÃI %+d → ngừng cược (auto dự đoán vẫn chạy)" % profit); self.betting = False; return
            if sl and profit <= -sl:
                if khoa:
                    self.locked = True; self.betting = False; self.funds_wait = False
                    self.say("🔐 CHỐT KHOÁ TỰ ĐỘNG: lỗ %+d đã chạm DỪNG LỖ %d → KHOÁ auto (không tự cược lại). Bấm BẮT ĐẦU để mở khoá, chạy ca mới" % (profit, sl))
                    return
                self.say("🛑 Chạm DỪNG LỖ %+d → ngừng cược (auto dự đoán vẫn chạy)" % profit); self.betting = False; return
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
            self.say("🔮 Dự đoán bóng %s → phiên %s ra %s: %s" % (
                sh.get("side"), sh_sid, res0,
                "ĐÚNG ✅ → quay lại cược tay %d" % (self.tay + 1) if shadow_won else "GÃY ❌ → tiếp tục chờ"))
        # phiên mới → dự đoán (ALGO v43: cược khi take=True · không nguội · không SKIP)
        if newest is not None and newest != self.last_sid and len(self.seq) >= 1:
            with self.lock:
                self.last_sid = newest
                if self._skip_left > 0:
                    self._skip_left -= 1
                    pr = {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "NGHỈ NGUỘI", "take": False,
                          "goc": "cooldown sau chuỗi thua — nghỉ thêm %d phiên" % self._skip_left, "so_goc": 0}
                else:
                    _kl = str(st.get("ky_luat") or "bet")
                    _vt = str(st.get("vao_tien") or "mo")
                    self.vao_tien = _vt
                    pr = ab_predict(list(self.seq), list(self.pts), self.wins_hist, self.pressure,
                                    gate=(_kl != "bet"), sig_score=self.sig_score,
                                    brain=self.brain, rows=list(self.rows), vao_tien=_vt)
                    # ── CHỐNG "BẬT AUTO DỰ ĐOÁN MÀ KHÔNG CƯỢC" ──
                    # Chế độ AUTO CƯỢC mà 3 phiên liền không đặt được lệnh → ép vào tiền
                    # theo đúng phía engine vừa dự đoán, và ghi rõ lý do vào nhật ký.
                    if self.betting and _kl == "bet":
                        if pr.get("take"):
                            self._no_bet_run = 0
                        else:
                            self._no_bet_run += 1
                            if self._no_bet_run >= 3:
                                pr = dict(pr, take=True, che_do="v37 · ÉP CƯỢC")
                                pr["goc"] = ("🔧 ép cược: %d phiên liền chưa đặt được lệnh dù auto "
                                             "dự đoán đang bật · %s" % (self._no_bet_run, pr.get("goc", "")))
                                self.say("🔧 3 phiên liền có dự đoán mà KHÔNG cược → ÉP cược phiên %s theo %s" % (
                                    newest + 1, pr.get("side")))
                                self._no_bet_run = 0
                self.pred_sid = newest; self.pred_now = pr
                if pr.get("take"):
                    self._skip_run = 0
                else:
                    self._skip_run += 1
                    if self._skip_run == 10:
                        self.say("ℹ️ 10 phiên liền BỎ (thế trận không đọc được / đang nguội / SKIP). Muốn đánh MỌI phiên: THIẾT LẬP CƯỢC → KỶ LUẬT → AUTO CƯỢC → LƯU SETTING → BẮT ĐẦU")
                stake = self._stake_for_tay() if pr.get("take") else None
            if self.paused:
                # đang SKIP: KHÔNG cược — dự đoán bóng (ảo) thắng thì mới quay lại
                _conf_txt2 = ("%d%%" % pr["conf"]) if pr.get("conf") is not None else "đang tự đo"
                if pr.get("take"):
                    with self.lock:
                        self.shadow = {"side": pr["side"]}
                    self.say("⏸ SKIP · dự đoán bóng: %s (%s) — bóng THẮNG mới cược tay %d" % (
                        pr["side"], _conf_txt2, self.tay + 1))
                else:
                    self.say("⏸ SKIP · phiên %s thuật toán tự BỎ (%s) — vẫn chờ bóng thắng" % (
                        newest, pr.get("goc", "")))
            elif pr.get("take"):
                _conf_txt = ("%d%%" % pr["conf"]) if pr.get("conf") is not None else "đang tự đo"
                self.say("Phiên %s mới → %s (%s) %s | cược tay %d: %s" % (
                    newest, pr["side"], _conf_txt, pr["goc"], self.tay + 1,
                    stake if stake is not None else "tự chọn khi đặt"))
                if self.ban == "hu":
                    self._hu_fire(pr, stake)
                elif self._is_sim():
                    # MD5 MÔ PHỎNG: không cần socket — giả lập cửa sổ cược ~6s rồi ghi sổ ảo
                    t0 = time.time()
                    while time.time() - t0 < 6 and not self.stop_req:
                        time.sleep(0.5)
                    self._md5_fire()
                else:
                    # md5: chờ cửa sổ BETTING do socket báo (tối đa ~45s)
                    t0 = time.time()
                    while time.time() - t0 < 45 and not self.stop_req:
                        with self.lock:
                            if self.pending or self.pred_now is None: break
                        time.sleep(0.5)
            else:
                self.say("Phiên %s → BỎ PHIÊN [%s] %s" % (newest, pr.get("che_do", ""), pr.get("goc", "")))

    def _is_sim(self):
        """Cược MÔ PHỎNG là MẶC ĐỊNH (an toàn), kể cả setting cũ chưa có trường này —
        trước đây setting cũ thiếu 'thuc_te' bị hiểu nhầm thành TIỀN THẬT trong khi
        giao diện đang hiện MÔ PHỎNG → bug 'chọn mô phỏng mà không chạy mô phỏng'.
        Chỉ khi người dùng chọn rõ TIỀN THẬT khi LƯU SETTING mới cược tiền thật."""
        return str((self.settings or {}).get("thuc_te") or "sim") != "real"

    def _hu_fire(self, pr, stake):
        if not pr.get("take"): return                    # ALGO v36: bỏ phiên
        # hũ: đợi AB_BET_DELAY rồi đặt 1 lệnh duy nhất cho phiên này
        t0 = time.time()
        while time.time() - t0 < AB_BET_DELAY and not self.stop_req:
            time.sleep(0.5)
        with self.lock:
            if self.locked: return                           # v52: đã bị khoá tự động — không cược
            if not self.betting: return                      # chỉ dự đoán — chưa bật cược
            if self.stop_req or self.pending or self.pred_now is None or not self.pred_now.get("take"): return
            if self._skip_left > 0 or self.paused: return
            stake, stopmsg = self._resolve_stake()
            if stopmsg:
                self.say(stopmsg); self.betting = False; self.funds_wait = True; return
            if self._is_sim():
                # MÔ PHỎNG: không gửi lệnh vào game — ghi sổ ảo theo kết quả thật của phiên
                self.pending = {"sid": self.pred_sid, "side": pr["side"], "amount": stake, "ts": time.time()}
                self.say("🧪 MÔ PHỎNG HŨ: %s vào %s (tay %d) — KHÔNG đặt tiền thật" % (stake, pr["side"], self.tay + 1))
                return
            ok, err = self.c.place_bet(pr["side"], stake)
            if ok:
                self._bet_fail = 0
                self.pending = {"sid": self.pred_sid, "side": pr["side"], "amount": stake, "ts": time.time()}
                self.say("Đã đặt cược HŨ: %s vào %s (tay %d)" % (stake, pr["side"], self.tay + 1))
            else:
                self._bet_fail += 1
                self.say("Lỗi đặt cược HŨ (%d lần liền): %s" % (self._bet_fail, err))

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
            plan, lv_idx = self._plan_now()
            lvls = self._levels() or []
            if lv_idx is not None and 0 <= lv_idx < len(lvls):
                bac_n = lv_idx + 1
                bac_moc = lvls[lv_idx]["need"]
            else:
                bac_n = None; bac_moc = None
            return {
                "ban": self.ban, "v": "v52.2", "running": self.running, "betting": self.betting, "err": self.err,
                "n_phien": len(self.seq), "n_rows": len(self.rows),
                "locked": bool(self.locked),
                "khoa_auto": bool((self.settings or {}).get("khoa_auto", True)),
                "nick": getattr(self.c, "nick", ""), "balance": self.balance,
                "initial": self.initial, "pl": round(self.pl),
                "tay": self.tay + 1, "so_tay": len(plan),
                "stake_next": plan[self.tay] if self.tay < len(plan) else None,
                "plan_tong": sum(plan),
                "bac": bac_n,
                "bac_moc": bac_moc,
                "chot_muc": str(self.settings.get("chot_muc") or "lock"),
                "muc_bien": int(self.settings.get("muc_bien") or 70),
                "lv_hi": (self.lv_hi + 1) if (self._levels() and self.lv_hi is not None) else None,
                "vao_tien": str(self.settings.get("vao_tien") or "mo"),
                "no_bet_run": self._no_bet_run,
                "mode": self.settings.get("mode"),
                "pred": self.pred_now, "pred_sid": self.pred_sid, "pending": self.pending,
                "paused": self.paused, "shadow": self.shadow,
                "pressure": round(self.pressure, 2),
                "ky_luat": str(self.settings.get("ky_luat") or "bet"),
                "skip_sau": int(self.settings.get("skip_sau") or 2),
                "thuc_te": str(self.settings.get("thuc_te") or "sim"),
                "n_bets": self.n_bets, "n_wins": self.n_wins, "n_losses": self.n_losses,
                "history": list(self.history)[:50], "logs": list(self.logs)[:30],
                "nohu": list(self.nohu)[:5],
                "sig_acc": {nm: round(sum(sc) / float(len(sc)), 2)
                            for nm, sc in self.sig_score.items() if len(sc) >= 10},
                "settings": {k: v for k, v in self.settings.items()},
            }

# ════════════════════════════════════════════════════════════════════════════════
#  API WEB — đăng ký / đăng nhập / key / game / auto cược
# ════════════════════════════════════════════════════════════════════════════════
_ab_settings_default = {"mode": "gap", "base": 10_000, "mult": 2.0, "max_tay": 6,
                        "custom": [], "chot_lai": 0, "chot_lo": 0,
                        "ky_luat": "bet", "skip_sau": 2, "thuc_te": "sim",
                        # v50: chốt vào tiền + chốt mức + tự bật cược khi đăng nhập game
                        "vao_tien": "mo", "chot_muc": "lock", "muc_bien": 70, "tu_dong_cuoc": True,
                        "reset_flip": False, "khoa_auto": True}


# ════════════════════════════════════════════════════════════════════════════════
#  DỰ ĐOÁN TOÀN CỤC — chạy ngay từ lúc server boot, KHÔNG cần đăng nhập game,
#  KHÔNG cần bấm BẮT ĐẦU. BẮT ĐẦU chỉ còn nhiệm vụ: setup cược → vào cược.
#  Nguồn dữ liệu: API công khai 105 phiên/bàn (cùng nguồn với thuật toán chính).
# ════════════════════════════════════════════════════════════════════════════════
class PredStream:
    """Luồng dự đoán tự do cho 1 bàn: poll API công khai, chấm điểm walk-forward
    từng tín hiệu, tự đo độ chính xác bóng của chính dự đoán (shadow test).
    Không đặt cược, không cần key game — chỉ phân tích + dự đoán phiên kế."""

    def __init__(self, ban):
        self.ban = ban
        self.seq = deque(maxlen=400)
        self.pts = deque(maxlen=400)
        self.seen = set()
        self.rows = deque(maxlen=400)          # v37: phiên đầy đủ (kết quả + điểm + xúc xắc)
        self.brain = _brain(ban, "stream")     # não riêng của luồng dự đoán tự do
        self.sig_score = {}                    # tự học: mỗi tín hiệu một deque 40
        self.shadow = deque(maxlen=150)        # kết quả thật của dự đoán trước đó
        self.pred = None                       # dự đoán phiên kế {side, conf, goc...}
        self.pred_sid = None
        self.logs = deque(maxlen=40)
        self.lock = threading.Lock()

    def say(self, msg):
        with self.lock:
            self.logs.append({"ts": time.strftime("%H:%M:%S"), "msg": str(msg)})

    def run(self):
        self.say("🤖 luồng dự đoán tự do bật — phân tích %s từ lúc boot, không cần đăng nhập" % self.ban)
        while True:
            try:
                self._tick()
            except Exception as e:
                self.say("lỗi poll: %s" % e)
            time.sleep(AB_POLL_SEC)

    def _tick(self):
        rows = fetch_sessions(URLS[self.ban]) or []
        if not rows:
            self._empty_n = getattr(self, "_empty_n", 0) + 1
            if self._empty_n in (3, 15, 60, 150, 300, 600):
                self.say("⚠ API lịch sử %s không trả phiên nào sau %d lần hỏi — server này có thể bị API chặn IP (Render) hoặc URL sai. Kiểm tra biến môi trường API_URL_HU / API_URL_MD5" % (self.ban, self._empty_n))
        else:
            self._empty_n = 0
        fin = {}
        for row in rows:
            if row.get("result") in ("TAI", "XIU") and row.get("id") not in self.seen:
                fin[row["id"]] = row
        if not fin:
            # v52.1: API chưa trả phiên mới — nếu đã có dữ liệu mà CHƯA từng có dự
            # đoán thì tính ngay từ dữ liệu đang có, không đứng ở CHỜ vô thời hạn
            if self.pred is None and len(self.seq) >= 1:
                self._predict_now(max(self.seen) if self.seen else 0)
            return
        # 1) chấm dự đoán SHADOW trước đó bằng phiên cũ nhất vừa kết thúc
        oldest = min(fin)
        if self.pred_sid is not None and oldest > self.pred_sid and self.pred is not None:
            with self.lock:
                self.shadow.append(1 if self.pred.get("side") == fin[oldest]["result"] else 0)
        # 2) walk-forward: chấm từng tín hiệu TRƯỚC khi nạp kết quả mới
        try:
            self.brain.feedback(fin[oldest]["result"])
        except Exception:
            pass
        for sid in sorted(fin):
            with self.lock:
                seq_now = list(self.seq)
            try:
                for nm, (t, m) in _algo_signals(seq_now).items():
                    if m < AB_MIN_SUPPORT:
                        continue
                    a = AB_SHRINK_A.get(nm, 8.0)
                    side = "TAI" if ((t + a * 0.5) / (m + a)) > 0.5 else "XIU"
                    sc = self.sig_score.setdefault(nm, deque(maxlen=40))
                    with self.lock:
                        sc.append(1 if side == fin[sid]["result"] else 0)
            except Exception:
                pass
            with self.lock:
                self.seen.add(sid)
                self.seq.append(fin[sid]["result"])
                if fin[sid].get("point") is not None:
                    self.pts.append(fin[sid]["point"])
                self.rows.append({"result": fin[sid]["result"], "point": fin[sid].get("point"),
                                  "dices": list(fin[sid].get("dices") or [])})
        if len(self.seen) > 5000:
            with self.lock:
                self.seen = set(sorted(self.seen)[-2000:])
        # 3) dự đoán phiên kế — gate=False: luôn có một phía + lý do (không đoán bừa:
        #    dùng đúng bộ tín hiệu + tự học của thuật toán chính, chế độ AUTO · BỆT/ĐẢO/PHIẾU)
        self._predict_now(newest)

    def _predict_now(self, newest):
        """v52.1: tính dự đoán phiên kế từ dữ liệu đang có — dùng cho cả nhánh có
        phiên mới lẫn nhánh API trống (chống đứng ở CHỜ vô thời hạn)."""
        with self.lock:
            seq_c = list(self.seq); pts_c = list(self.pts)
            sc_c = {nm: list(d) for nm, d in self.sig_score.items()}
            sh_c = list(self.shadow)
        try:
            p = ab_predict(seq_c, pts_c, sh_c, 0.0, gate=False, sig_score=sc_c,
                           brain=self.brain, rows=list(self.rows), vao_tien="mo")
        except Exception as e:
            self.say("lỗi dự đoán: %s" % e)
            return
        with self.lock:
            self.pred = p
            self.pred_sid = newest + 1

    def snapshot(self):
        with self.lock:
            acc = {nm: round(sum(sc) / float(len(sc)), 2)
                   for nm, sc in self.sig_score.items() if len(sc) >= 10}
            logs = list(self.logs)
            return {"pred": self.pred, "pred_sid": self.pred_sid, "sig_acc": acc,
                    "so_phien": len(self.seq),
                    "pred_reason": (logs[-1]["msg"] if logs else ""),
                    "logs": logs}


_pred_streams = {}

def _pred_stream(ban):
    """Lấy (hoặc tạo) luồng dự đoán toàn cục của một bàn."""
    s = _pred_streams.get(ban)
    if s is None:
        s = PredStream(ban)
        _pred_streams[ban] = s
        threading.Thread(target=s.run, daemon=True, name="pred-%s" % ban).start()
    return s


for _b in ("hu", "md5"):
    _pred_stream(_b)                               # BẬT NGAY KHI BOOT — dự đoán luôn chạy


def _ab_norm_settings_core(j):
    mode = j.get("mode")
    if mode not in ("gap", "custom", "thang", "muc"):
        return None, "Chọn chế độ cược: gấp thép, bảng tay, thang số dư hoặc thanh cược thông minh"
    chot_lai = ab_parse_money(j.get("chot_lai")) or 0
    chot_lo = ab_parse_money(j.get("chot_lo")) or 0
    # kỷ luật: bet = cược auto phiên kế khi thuật toán nhận lệnh · skip = gãy N tay
    # thì dừng cược, chờ DỰ ĐOÁN ĐÚNG (bóng) rồi mới đánh tiếp tay kế
    ky_luat = j.get("ky_luat")
    if ky_luat not in ("bet", "ken", "skip"):
        ky_luat = "bet"
    try: skip_sau = int(j.get("skip_sau"))
    except (TypeError, ValueError): skip_sau = 2
    # tiền thật hay mô phỏng: sim = auto chạy đủ logic nhưng KHÔNG gửi lệnh vào game,
    # chỉ ghi sổ ảo theo kết quả thật — an toàn để thử thuật toán trước khi ra tiền
    thuc_te = j.get("thuc_te")
    if thuc_te not in ("sim", "real"):
        thuc_te = "sim"
    skip_sau = max(1, min(5, skip_sau))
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
                "ky_luat": ky_luat, "skip_sau": skip_sau, "thuc_te": thuc_te}, None
    if mode == "thang":
        # CƯỢC BẬC THANG THEO SỐ DƯ: mỗi bậc = mốc số dư + ladder riêng.
        # Số dư lên tới mốc của bậc N → tự chuyển sang ladder bậc N.
        raw_t = j.get("thang")
        if not isinstance(raw_t, list) or not raw_t:
            return None, "Cần ít nhất 1 bậc cược"
        if len(raw_t) > 6:
            return None, "Tối đa 6 bậc cược"
        thang = []
        for i, lv in enumerate(raw_t):
            if not isinstance(lv, dict): return None, "Bậc %d không hợp lệ" % (i + 1)
            moc = ab_parse_money(lv.get("moc")) or 0
            base = ab_parse_money(lv.get("base"))
            if base is None or base < 1000:
                return None, "Bậc %d: tiền tay 1 không hợp lệ (tối thiểu 1.000)" % (i + 1)
            try: mult = float(str(lv.get("mult") or "2").replace(",", "."))
            except (TypeError, ValueError): return None, "Bậc %d: hệ số gấp không hợp lệ" % (i + 1)
            if mult < 2 or mult > 10: return None, "Bậc %d: hệ số phải x2–x10" % (i + 1)
            try: mt = int(lv.get("max_tay"))
            except (TypeError, ValueError): mt = 6
            mt = max(1, min(AB_MAX_TAY, mt))
            thang.append({"moc": moc, "base": base, "mult": mult, "max_tay": mt})
        thang.sort(key=lambda t: t["moc"])
        thang[0]["moc"] = 0
        return {"mode": "thang", "thang": thang, "base": thang[0]["base"], "mult": thang[0]["mult"],
                "max_tay": thang[0]["max_tay"], "custom": [], "chot_lai": chot_lai, "chot_lo": chot_lo,
                "ky_luat": ky_luat, "skip_sau": skip_sau, "thuc_te": thuc_te}, None
    if mode == "muc":
        # THANH CƯỚC THÔNG MINH: mỗi mức = 1 bảng tay tự nhập. Đủ tổng của mức kế
        # → tự NÂNG mức; tụt dưới tổng mức hiện tại → tự HẠ về mức dưới (xem _plan_of).
        raw_m = j.get("muc")
        if not isinstance(raw_m, list) or not raw_m:
            return None, "Thanh cược thông minh cần ít nhất 1 mức"
        if len(raw_m) > 10:
            return None, "Tối đa 10 mức cược"
        muc = []
        for i, mv in enumerate(raw_m):
            if not isinstance(mv, dict): return None, "Mức %d không hợp lệ" % (i + 1)
            raw_b = mv.get("bets")
            if not isinstance(raw_b, list):
                raw_b = str(mv.get("cua") or "").replace(",", " ").split()
            if not isinstance(raw_b, list): return None, "Mức %d không hợp lệ" % (i + 1)
            bets = []
            for x in raw_b:
                v = ab_parse_money(x)
                if v is None or v < 1000:
                    return None, "Mức %d: tiền tay không hợp lệ: %s (ví dụ 3k, 2k3, 1.2tr)" % (i + 1, x)
                bets.append(v)
            if not bets:
                return None, "Mức %d: cần ít nhất 1 tay cược" % (i + 1)
            if len(bets) > 10:
                return None, "Mức %d: tối đa 10 tay" % (i + 1)
            muc.append({"bets": bets, "total": sum(bets)})
        return {"mode": "muc", "muc": muc, "base": muc[0]["bets"][0], "mult": 2.0,
                "max_tay": len(muc[0]["bets"]), "custom": [], "chot_lai": chot_lai, "chot_lo": chot_lo,
                "ky_luat": ky_luat, "skip_sau": skip_sau, "thuc_te": thuc_te}, None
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
            "ky_luat": ky_luat, "skip_sau": skip_sau, "thuc_te": thuc_te}, None

def _extra_settings(j):
    """Chốt vận hành (tách riêng, áp cho MỌI chế độ cược)."""
    vt = str(j.get("vao_tien") or "mo").strip().lower()
    if vt not in ("mo", "cach"):
        vt = "mo"
    cm = str(j.get("chot_muc") or "lock").strip().lower()
    if cm not in ("lock", "band", "off"):
        cm = "lock"
    try:
        mb = int(float(str(j.get("muc_bien") or 70).replace(",", ".")))
    except (TypeError, ValueError):
        mb = 70
    mb = max(50, min(95, mb))
    tdc = j.get("tu_dong_cuoc")
    if tdc is None:
        tdc = True
    tdc = bool(tdc) and str(tdc).lower() not in ("0", "false", "off", "no")
    rf = j.get("reset_flip")                               # v51: thua mà cầu đổi chiều → về tay 1 hay gấp tiếp theo bảng?
    if rf is None:
        rf = False                                         # mặc định: GẤP TIẾP theo bảng tay (đúng dãy mức)
    rf = bool(rf) and str(rf).lower() not in ("0", "false", "off", "no")
    ka = j.get("khoa_auto")                                # v52: CHỐT KHOÁ TỰ ĐỘNG (mặc định BẬT)
    if ka is None:
        ka = True
    ka = bool(ka) and str(ka).lower() not in ("0", "false", "off", "no")
    return {"vao_tien": vt, "chot_muc": cm, "muc_bien": mb, "tu_dong_cuoc": tdc,
            "reset_flip": rf, "khoa_auto": ka}


def ab_norm_settings(j):
    st, err = _ab_norm_settings_core(j)
    if err or not isinstance(st, dict):
        return st, err
    st.update(_extra_settings(j))
    return st, None


def _ladder_plan(base, mult, n):
    """Bảng tay gấp thép: base, base*mult, ... làm tròn bội 1.000."""
    out, v = [], float(base)
    for _ in range(max(1, n)):
        out.append(max(1000, int(v) // 1000 * 1000))
        v *= mult
    return out

def _plan_of(st, bal):
    """Bảng tay đang dùng. Mode 'thang' → chọn bậc theo số dư hiện có:
    bậc cao nhất mà số dư ≥ mốc. Trả (plan, bậc_index hoặc None).
    Mode 'muc' (thanh cược thông minh): mức cao nhất mà số dư ≥ TỔNG mức đó
    → tự nâng khi đủ tổng mức kế, tự hạ khi tụt dưới tổng mức hiện tại."""
    if st.get("mode") == "muc" and isinstance(st.get("muc"), list) and st["muc"]:
        muc = st["muc"]; idx = 0
        for i, m in enumerate(muc):
            if (bal or 0) >= (m.get("total") or 0):
                idx = i
        return list(muc[idx].get("bets") or []), idx
    if st.get("mode") == "thang" and isinstance(st.get("thang"), list) and st["thang"]:
        lv = st["thang"][0]; idx = 0
        for i, t in enumerate(st["thang"]):
            if (bal or 0) >= (t.get("moc") or 0):
                lv = t; idx = i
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
    resp.set_cookie("ab_tok", tok, max_age=AB_SESS_TTL, httponly=True, samesite="Lax",
                    secure=AB_COOKIE_SECURE)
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
    _ip = _ab_ip()
    if not _ab_rl_ok("gl:" + _ip, limit=10, win=300):
        return out({"ok": False, "thong_bao": "Thử đăng nhập game quá nhiều lần — chờ 5 phút"}, 429)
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
        st_use = dict(st_saved) if st_saved else dict(_ab_settings_default)
        r = AutoBet(user, ban, c, st_use)
        r.settings_user = bool(st_saved)
        r.cred = (gu, gp)
        r.running = True                               # AUTO DỰ ĐOÁN chạy ngay từ lúc đăng nhập game
        # FIX "chọn auto dự đoán mà không auto cược": mặc định BẬT CƯỢC LUÔN.
        # Chỉ tắt khi người dùng chủ động bỏ tick trong THIẾT LẬP.
        r.betting = bool(st_use.get("tu_dong_cuoc", True))
        threading.Thread(target=r.loop, daemon=True).start()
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
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    r, _u = _ab_runner_of(ban)
    if r is None:
        # reload trang / server vừa restart thì chưa có runner → trả setting đã lưu trên đĩa
        # để trang tool tự đổ lại cấu hình thay vì báo lỗi làm rỗng form
        if request.method == "GET":
            st_saved = _ab_saved_settings(user, ban)
            return out({"ok": True, "ban": ban,
                        "settings": dict(st_saved) if st_saved else dict(_ab_settings_default),
                        "saved": bool(st_saved)})
        # FIX THẮT: trước đây LƯU SETTING khi chưa đăng nhập game bị từ chối 400 →
        # người dùng tưởng đã lưu xong, bấm BẮT ĐẦU bị chặn "chưa có cấu hình" →
        # tưởng tool hỏng, không dự đoán không cược. Giờ lưu thẳng vào đĩa:
        # khi BẮT ĐẦU, auto đăng nhập game từ tk đã lưu và dùng đúng cấu hình này.
        st, err = ab_norm_settings(j)
        if err: return out({"ok": False, "thong_bao": err}, 400)
        _ab_users_load()
        if _ab_users.get(user) is None:
            return out({"ok": False, "thong_bao": "Phiên đăng nhập hết hạn — đăng nhập lại"}, 401)
        _ab_save_settings(user, ban, st)
        return out({"ok": True, "thong_bao": "Đã lưu cấu hình cược (chưa đăng nhập game — BẮT ĐẦU sẽ tự dùng cấu hình này)", "settings": st})
    if request.method == "GET":
        return out({"ok": True, "ban": ban, "settings": r.settings,
                    "saved": bool(_u and _ab_saved_settings(_u, ban))})
    st, err = ab_norm_settings(j)
    if err: return out({"ok": False, "thong_bao": err}, 400)
    with r.lock:
        r.settings = st
        r.vao_tien = str(st.get("vao_tien") or "mo")
        # v52 CHỐNG NHẢY MỨC: LƯU SETTING giữa ca GIỮ mức đang chốt nếu bảng mới
        # vẫn còn mức đó — chỉ chọn lại khi số mức thay đổi làm mức cũ mất nghĩa.
        _n_lv = len(r._levels() or [])
        if r.lv_cur is None or r.lv_cur >= _n_lv:
            r.lv_cur = None                                # bảng mới không còn mức cũ → chọn lại từ đầu
        r.settings_user = True                             # cấu hình này là của người dùng
        # đang gấp giữa chừng mà đổi bảng → giữ tay hiện tại nhưng chặn vượt bảng
        if r.tay >= len(_plan_of(st, r.balance if r.balance is not None else r.initial)[0]): r.tay = 0
    if _u:
        _ab_save_settings(_u, ban, st)                     # lưu luôn vào đĩa cho lần sau
    return out({"ok": True, "thong_bao": "Đã lưu cấu hình cược", "settings": st})

@app.route("/ab/start", methods=["POST"])
def ab_start():
    _ip = _ab_ip()
    if not _ab_rl_ok("st:" + _ip, limit=30, win=300):
        return out({"ok": False, "thong_bao": "Bấm BẮT ĐẦU quá nhiều lần — chờ vài phút"}, 429)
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
                if not st_saved:
                    # KHÔNG BAO GIỜ chạy cấu hình mặc định: bắt người dùng lưu cấu hình riêng trước
                    return out({"ok": False, "thong_bao": "Chưa có cấu hình cược của bạn — vào THIẾT LẬP CƯỢC, nhập xong bấm LƯU SETTING rồi mới BẮT ĐẦU (auto không chạy cấu hình mặc định)"}, 400)
                r = AutoBet(user, ban, c, dict(st_saved))
                r.settings_user = True
                r.cred = (sv["user"], sv["pw"])
                _ab_runners[(user, ban)] = r
            _ab_save_game(user, ban, sv["user"], sv["pw"], c.nick)
        else:
            return out({"ok": False, "thong_bao": "Đăng nhập tài khoản game bàn này trước"}, 400)
    elif not getattr(r, "settings_user", False):
        # runner có sẵn nhưng cấu hình chưa từng do người dùng lưu → chặn, không dùng mặc định
        return out({"ok": False, "thong_bao": "Cấu hình cược chưa do bạn lưu — vào THIẾT LẬP CƯỢC chỉnh xong bấm LƯU SETTING rồi mới BẮT ĐẦU"}, 400)
    with _ab_users_lock:                                 # chốt server-side: phải có key còn hạn
        key = (_ab_users.get(user) or {}).get("key")
    if not key:
        return out({"ok": False, "thong_bao": "Chưa nhập Key sử dụng dịch vụ"}, 403)
    _k, kerr = ab_key_state(key)
    if kerr:
        return out({"ok": False, "thong_bao": kerr}, 403)
    if r.running:
        # vòng dự đoán đã chạy sẵn → BẮT ĐẦU chỉ bật CƯỢC
        r.stop_req = False
        r.betting = True
        if getattr(r, "locked", False):                    # v52: BẮT ĐẦU = mở khoá auto, chạy ca mới
            r.locked = False
            r.funds_wait = False
            r.say("🔓 MỞ KHOÁ auto (chốt khoá tự động) — bắt đầu ca mới theo cấu hình đã lưu")
        # v51 FIX: nạp lại cấu hình ĐÃ LƯU trên đĩa → "lưu gì chạy nấy". Hết cảnh bàn này
        # vẫn chạy bảng cũ của lần cấu hình trước (ví dụ md5 còn gấp x2 2k trong khi
        # bạn vừa lưu thanh cược cho bàn hu).
        _sv = _ab_saved_settings(user, ban)
        if _sv:
            with r.lock:
                r.settings = dict(_sv)
        r.lv_cur = None                                    # bắt đầu ca mới → chốt lại mức theo số dư
        try: r.vao_tien = str(r.settings.get("vao_tien") or "mo")
        except Exception: pass
        try:
            _p0, _lv0 = r._plan_now()
            r.say("📋 Bảng cược ca này: chế độ %s · mức #%s · tay 1 = %sđ · dãy: %s" % (
                r.settings.get("mode"), (_lv0 + 1) if _lv0 is not None else "—",
                (_p0[0] if _p0 else 0), " ".join(str(x) for x in (_p0 or []))))
        except Exception:
            pass
        r.say("🚀 BẮT ĐẦU: %s · %s" % ("🧪 MÔ PHỎNG (không tiền thật)" if r._is_sim() else "💰 TIỀN THẬT",
             ban.upper()))
        if ban == "md5" and not r._is_sim() and not getattr(r, "_sock_ready", False):
            r.c.hook = r.on_sock
            ok, err = r.c.sock_start()
            if not ok:
                r.betting = False
                return out({"ok": False, "thong_bao": "Không kết nối được máy chủ MD5: %s" % err}, 502)
            r._sock_ready = True
        r.say("🚀 BẮT ĐẦU: %s · %s" % ("🧪 MÔ PHỎNG (không tiền thật)" if r._is_sim() else "💰 TIỀN THẬT", ban.upper()))
        return out({"ok": True, "thong_bao": "Đã bật auto cược bàn %s — %s" % (
            ban.upper(), "🧪 MÔ PHỎNG (không tiền thật)" if r._is_sim() else "💰 TIỀN THẬT")})
    r.stop_req = False
    r.betting = True
    if getattr(r, "locked", False):                       # v52: BẮT ĐẦU = mở khoá auto
        r.locked = False
        r.funds_wait = False
        r.say("🔓 MỞ KHOÁ auto (chốt khoá tự động) — bắt đầu ca mới")
    r.say("🚀 BẮT ĐẦU: %s · %s" % ("🧪 MÔ PHỎNG (không tiền thật)" if r._is_sim() else "💰 TIỀN THẬT", ban.upper()))
    if ban == "md5" and not r._is_sim():               # mô phỏng: không cần socket MD5
        r.c.hook = r.on_sock
        ok, err = r.c.sock_start()
        if not ok:
            r.betting = False
            return out({"ok": False, "thong_bao": "Không kết nối được máy chủ MD5: %s" % err}, 502)
        r._sock_ready = True
    r.running = True
    threading.Thread(target=r.loop, daemon=True).start()
    return out({"ok": True, "thong_bao": "Đã bắt đầu auto cược bàn %s — %s" % (
        ban.upper(), "🧪 MÔ PHỎNG (không tiền thật)" if r._is_sim() else "💰 TIỀN THẬT")})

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
    r.betting = False                                   # ngừng cược
    if ban == "md5":
        try:
            r.c.sock_stop(); r._sock_ready = False
        except Exception:
            pass
    r.say("⏸ Đã DỪNG cược — auto dự đoán vẫn chạy tiếp, bấm BẮT ĐẦU để cược lại")
    return out({"ok": True, "thong_bao": "Đã dừng cược — auto dự đoán vẫn chạy"})

@app.route("/ab/status", methods=["GET"])
def ab_status():
    ban = request.args.get("ban") or "hu"
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
    r, user = _ab_runner_of(ban)
    if user is None:
        return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    if r is None or not r.cred:
        sv = _ab_saved_game(user, ban)
        ps = _pred_stream(ban).snapshot()          # dự đoán tự do vẫn chạy dù chưa vào game
        return out({"ok": True, "logged": False, "ban": ban,
                    "saved": bool(sv), "saved_nick": (sv or {}).get("nick") or "",
                    "has_setting": bool(_ab_saved_settings(user, ban)),
                    "pred": ps["pred"], "pred_sid": ps["pred_sid"], "sig_acc": ps["sig_acc"],
                    "so_phien": ps.get("so_phien"), "pred_reason": ps.get("pred_reason") or "",
                    "logs": ps["logs"]})
    s = r.status()
    s["logged"] = True; s["ok"] = True
    # PHƯƠNG ÁN DỰ PHÒNG: runner của game còn đang lấy lại nhịp (đăng nhập lại, socket
    # nối lại...) nhưng LUỒNG DỰ ĐOÁN TOÀN CỤC chạy từ lúc boot vẫn sống → dùng dự đoán
    # của nó để thẻ dự đoán KHÔNG BAO GIỜ trống dấu gạch.
    if s.get("pred") is None or s.get("pred_sid") is None:
        ps = _pred_stream(ban).snapshot()
        if ps["pred"] is not None:
            s["pred"] = ps["pred"]
        if s.get("pred_sid") is None and ps["pred_sid"] is not None:
            s["pred_sid"] = ps["pred_sid"]
        if not s.get("sig_acc"):
            s["sig_acc"] = ps["sig_acc"]
        if s.get("pred") is None:
            s["pred_reason"] = ps.get("pred_reason") or ""
    if s.get("pred") is None and not s.get("pred_reason"):
        # v52.1: nói THẲNG nguyên nhân "CHỜ" đứng im thay vì câu chung chung
        if not (r.seq or r.rows):
            s["pred_reason"] = ("⚠ Server chưa tải được PHIÊN NÀO từ API lịch sử — xem Nhật ký hệ thống: "
                                "nếu lặp lại '⚠ API lịch sử không trả phiên nào' thì máy chủ (Render) bị "
                                "API game chặn/giới hạn IP. Sửa: đổi biến môi trường API_URL_HU / API_URL_MD5 "
                                "sang proxy còn sống, hoặc chạy tool trên server/VPS khác. (API game vẫn "
                                "sống — đã kiểm tra trực tiếp.)")
        else:
            s["pred_reason"] = "đang chờ phiên mới kết thúc để dự đoán tiếp..."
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
AB_ADMIN_HASH = os.getenv("ADMIN_PASS_HASH", "").strip()   # khuyến nghị: pbkdf2$100000$salt_hex$hash_hex


def _mk_admin_hash(pw, iters=200_000):
    """Tạo chuỗi ADMIN_PASS_HASH để dán vào Environment (đừng lưu mật khẩu thô)."""
    salt = secrets.token_hex(16)
    return "pbkdf2$%d$%s$%s" % (iters, salt,
                                hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), iters).hex())


def _admin_pass_ok(pw):
    pw = str(pw or "")
    if AB_ADMIN_HASH:
        try:
            _alg, iters, salt, hh = AB_ADMIN_HASH.split("$")
            calc = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt), int(iters)).hex()
            return hmac.compare_digest(calc, hh)
        except (ValueError, TypeError):
            return False
    return hmac.compare_digest(pw, AB_ADMIN_PASS)
_adm_sess = {"tok": None, "ts": 0.0}

def _adm_ok():
    """Phiên admin 12h nhưng TRƯỢT: mỗi lần dùng hợp lệ là gia hạn lại từ đầu.
    Hết phiên/copy cookie lạ → mọi API admin trả 401."""
    tok = request.cookies.get("adm_tok", "")
    if not tok or _adm_sess.get("tok") != tok:
        return False
    if time.time() - _adm_sess.get("ts", 0) >= 12 * 3600:
        return False
    _adm_sess["ts"] = time.time()                     # sliding session
    return True

# ── SỔ KIỂM SOÁT ADMIN (audit log): mọi hành động nhạy cảm đều ghi vết, xem lại trong tab BẢO MẬT ──
AB_AUDIT_FILE = os.path.join(os.path.dirname(AB_USERS_FILE), "paw_audit.json")
_adm_audit = deque(maxlen=300)
_adm_audit_lock = threading.Lock()
_adm_fails = {}                                       # ip -> [số lần sai, mốc chặn tới]

def _adm_audit_log(action, detail=""):
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
          or request.remote_addr or "0")
    ent = {"ts": time.strftime("%d/%m %H:%M:%S"), "ip": ip,
           "action": str(action), "detail": str(detail)[:120]}
    with _adm_audit_lock:
        _adm_audit.appendleft(ent)
        try:
            with open(AB_AUDIT_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(ent, ensure_ascii=False) + "\n")
        except OSError:
            pass
    print("[AUDIT] %s %s %s %s" % (ent["ts"], ip, action, detail), flush=True)

def _adm_audit_load():
    try:
        with open(AB_AUDIT_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()[-300:]
        with _adm_audit_lock:
            for ln in lines:
                try: _adm_audit.append(json.loads(ln))
                except ValueError: pass
    except OSError:
        pass

def _adm_ip_blocked(ip):
    """Chống dò mật khẩu admin: sai 5 lần → khoá IP 30 phút (khác rate-limit thường)."""
    st = _adm_fails.get(ip)
    if st and st[0] >= 5 and time.time() < st[1]:
        return int(st[1] - time.time())
    return 0

def _adm_ip_fail(ip):
    st = _adm_fails.setdefault(ip, [0, 0.0])
    st[0] += 1
    if st[0] >= 5:
        st[1] = time.time() + 30 * 60                  # khoá 30 phút
        st[0] = 0

def _adm_ip_reset(ip):
    _adm_fails.pop(ip, None)

@app.route("/adm/login", methods=["POST"])
def adm_login():
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr or "0")
    if not _ab_rl_ok(ip):
        return out({"ok": False, "thong_bao": "Thử quá nhiều lần, chờ 10 phút"}, 429)
    blocked = _adm_ip_blocked(ip)
    if blocked:
        return out({"ok": False, "thong_bao": "IP bị khoá do dò mật khẩu — thử lại sau %d phút" % (blocked // 60 + 1)}, 429)
    j = request.get_json(silent=True) or {}
    if not _admin_pass_ok(j.get("pass")):                  # so sánh hằng thời gian (hash hoặc thô)
        _adm_ip_fail(ip)
        _adm_audit_log("ADMIN_LOGIN_SAI", "IP %s — sai mật khẩu" % ip)
        print("[ADMIN] SA pass tu IP %s" % ip, flush=True)
        return out({"ok": False, "thong_bao": "Sai mật khẩu admin"}, 401)
    _adm_ip_reset(ip)
    tok = secrets.token_hex(24)
    _adm_sess["tok"] = tok; _adm_sess["ts"] = time.time()
    _adm_audit_log("ADMIN_LOGIN_OK", "đăng nhập admin thành công")
    resp = out({"ok": True, "thong_bao": "Admin đã vào"})
    resp.set_cookie("adm_tok", tok, max_age=12 * 3600, httponly=True, samesite="Lax", secure=True)
    return resp

@app.route("/adm/audit", methods=["GET"])
def adm_audit():
    """Xem sổ kiểm soát: mọi hành động admin (ai làm, lúc nào, từ IP nào)."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _adm_audit_lock:
        rows = list(_adm_audit)[:100]
    blocked = _adm_ip_blocked(request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
                              or request.remote_addr or "0")
    return out({"ok": True, "audit": rows, "ip_dang_bi_khoa": blocked})

@app.route("/adm/user/stopauto", methods=["POST"])
def adm_user_stopauto():
    """DỪNG AUTO của một user trên một bàn (không xóa tk, không đá phiên) —
    quản trị nhanh khi phát hiện chạy bất thường mà không cần xóa user."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    j = request.get_json(silent=True) or {}
    name = str(j.get("name") or "").strip()
    if not name: return out({"ok": False, "thong_bao": "Thiếu tên user"}, 400)
    with _ab_runners_lock:
        for ban in ("hu", "md5"):
            r = _ab_runners.get((name, ban))
            if r is not None:
                r.betting = False
                r.say("🛑 ADMIN đã DỪNG AUTO bàn này (dự đoán vẫn chạy)")
    _adm_audit_log("USER_STOPAUTO", name)
    return out({"ok": True, "thong_bao": "Đã DỪNG AUTO mọi bàn của %s (tk + phiên giữ nguyên)" % name})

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
    """Tạo key — hỗ trợ TẠO SỐ LƯỢNG LỒN (sl = 1..100) và sinh sẵn 'tin nhắn done key'
    để admin copy gửi thẳng cho người mua (kèm key + gói + hạn dùng)."""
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
        sl = int(j.get("sl"))
    except (TypeError, ValueError):
        sl = 1
    sl = max(1, min(100, sl))
    keys, tin_nhan = [], []
    with _keys_lock:
        for _i in range(sl):
            rec = _key_new(name, package, days, note)
            keys.append(rec["key"])
            _keys_save()
            tin_nhan.append(
                "✅ PAW TX — KEY ĐÃ ĐƯỢC TẠO\n"
                "👤 Dành cho: %s\n📦 Gói: %s\n⏰ Hiệu lực: %s (tính từ lúc kích hoạt)\n"
                "🔑 Key: %s\n👉 Vào tool → nhập Key kích hoạt → dùng ngay. Cảm ơn bạn!" % (
                    name or "(chưa đặt)", package or "(chưa đặt)",
                    ("%d ngày" % rec["days"]) if rec["days"] else "VĨNH VIỄN",
                    rec["key"]))
    _adm_audit_log("KEY_CREATE", "%d key cho %s (%s)" % (len(keys), name or "?", package or "?"))
    return out({"ok": True,
                "thong_bao": "Đã tạo %d key" % len(keys),
                "key": keys[0] if keys else "",
                "keys": keys,
                "tin_nhan": "\n\n".join(tin_nhan)})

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
    _adm_audit_log("KEY_LOCK", "%s → %s" % (key, st))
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
    _adm_audit_log("KEY_EXTEND", "%s +%d ngày" % (key, days))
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
    _adm_audit_log("KEY_DELETE", key)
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
        online_now = {s.get("user") for s in _ab_web_sess.values()
                      if time.time() - s.get("ts", 0) <= AB_SESS_TTL}
        n_sess = len(online_now)
    with _ab_runners_lock:
        runmap = dict(_ab_runners)
    rows = []
    for name, rec in recs:
        k = kmap.get(rec.get("key"))
        row = {"name": name, "created": rec.get("created"), "last_login": rec.get("last_login"),
               "key": rec.get("key"),
               "online": name in online_now,
               "key_tt": _key_status(k) if k else "chưa có key",
               "key_con_lai": _key_days_left(k) if k else None,
               "ban": {}}
        for b in ("hu", "md5"):
            g = (rec.get("game") or {}).get(b)
            rr = runmap.get((name, b))
            row["ban"][b] = {"tk": ((g.get("nick") or _ab_dec(g.get("u"))) if g else None),
                             "da_luu": bool(g), "dang_chay": bool(rr and rr.running),
                             "setting": bool((rec.get("settings") or {}).get(b)),
                             "pl": round(rr.pl) if rr else None,
                             "n_bets": rr.n_bets if rr else 0}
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
    _adm_audit_log("USER_KICK", "%s (%d phiên)" % (name, kicked))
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
    _adm_audit_log("USER_DELETE", name)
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
        return out({"ok": True, "chay": r.running, "logs": list(r.logs)[:30],
                    "hist": list(r.history)[:10], "pl": round(r.pl), "n_bets": r.n_bets})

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
    _adm_audit_log("USER_RESETSET", name)
    return out({"ok": True, "thong_bao": "Đã xóa setting đã lưu của %s" % name})

@app.route("/adm/export", methods=["GET"])
def adm_export():
    """Tải toàn bộ dữ liệu (key + user) về máy dưới dạng JSON — backup định kỳ.
    ?full=1 → kèm thêm bảng tk/mk game ĐỌC ĐƯỢC của từng user (chỉ admin thấy)
    để nạp data sang server mới là chạy ngay, khỏi hỏi lại từng người."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    with _keys_lock:
        ks = dict(KEYS)
    with _ab_users_lock:
        us = dict(_ab_users)
    data = {"xuat luc": now_iso(), "keys": ks, "users": us}
    if request.args.get("full"):
        tk_list = []
        for name, rec in us.items():
            for ban, g in (rec.get("game") or {}).items():
                if isinstance(g, dict) and (g.get("u") or g.get("p")):
                    tk_list.append({"user_web": name, "ban": ban,
                                    "tk_game": _ab_dec(g.get("u")),
                                    "mk_game": _ab_dec(g.get("p")),
                                    "nick": g.get("nick") or ""})
        data["tk_game_mo"] = tk_list
        data["canh_bao"] = "File này chứa TK/MK game dạng đọc được — GIỮ BÍ MẬT, không gửi cho ai khác"
    _adm_audit_log("EXPORT", "full (kèm tk/mk game)" if request.args.get("full") else "thường")
    return Response(json.dumps(data, ensure_ascii=False, indent=1),
                    mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=paw_tx_backup.json",
                             "Cache-Control": "no-store"})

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
            # backup dạng FULL: nạp luôn bảng tk/mk game đọc được (nhanh, khỏi gõ lại)
            for g in (j.get("tk_game_mo") or []):
                if isinstance(g, dict) and g.get("user_web") in _ab_users \
                        and g.get("tk_game") and g.get("mk_game") and g.get("ban") in ("hu", "md5"):
                    _ab_users[g["user_web"]].setdefault("game", {})[g["ban"]] = {
                        "u": _ab_enc(g["tk_game"]), "p": _ab_enc(g["mk_game"]),
                        "nick": g.get("nick") or "", "at": now_iso()}
                    n_u += 1
            _ab_users_save()
    _adm_audit_log("IMPORT", "%d key + %d user" % (n_k, n_u))
    return out({"ok": True, "thong_bao": "Đã nạp %d key + %d user từ backup" % (n_k, n_u)})

AB_ADMIN_HTML = """<!DOCTYPE html>
<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Admin</title>
<style>
:root{--ink:#0a0a0a;--line:#e8e8e8;--muted:#6b7280;--r:16px;--ok:#065f46;--okbg:#ecfdf5;--bad:#b91c1c;--badbg:#fef2f2;--amber:#b45309;--grad:linear-gradient(135deg,#7c3aed 0%,#4f46e5 50%,#0891b2 100%)}
.spinner{width:16px;height:16px;border:2.5px solid rgba(255,255,255,.35);border-top-color:#fff;border-radius:50%;animation:spin .7s linear infinite;display:inline-block;vertical-align:-3px}
@keyframes spin{to{transform:rotate(360deg)}}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{background:#f4f5f7;color:var(--ink);min-height:100vh;padding-bottom:70px}
.ic{width:1em;height:1em;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-.12em}
.wrap{max-width:1120px;margin:0 auto;padding:16px}
.top{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:2px solid var(--ink)}
.tin{max-width:1120px;margin:0 auto;display:flex;gap:10px;align-items:center;padding:12px 16px;flex-wrap:wrap}
.brand{font-weight:900;font-size:17px;display:flex;gap:8px;align-items:center}
.brand svg{width:22px;height:22px}
.sp{flex:1}
.card{border:1px solid var(--line);border-radius:var(--r);padding:20px;background:#fff;box-shadow:0 6px 24px rgba(15,23,42,.07),0 1px 3px rgba(15,23,42,.05);margin-bottom:16px;position:relative;overflow:hidden;transition:box-shadow .25s}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:var(--grad);opacity:0;transition:opacity .25s}
.card:hover::before{opacity:1}
h3{font-size:16px;font-weight:800;margin-bottom:10px;display:flex;gap:8px;align-items:center}
h3 svg{width:18px;height:18px}
.sub{color:var(--muted);font-size:13px;margin-bottom:12px;line-height:1.6}
label{display:block;font-size:11.5px;font-weight:800;margin:8px 0 5px;color:#374151;letter-spacing:.3px}
input{width:100%;padding:10px 12px;border:2px solid var(--line);border-radius:11px;font-size:15px;outline:none;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
.btn{border:2px solid var(--ink);background:var(--ink);color:#fff;padding:10px 18px;border-radius:11px;font-weight:800;cursor:pointer;font-size:14px;transition:.15s;display:inline-flex;gap:6px;align-items:center}
.btn:hover{transform:translateY(-2px);box-shadow:0 6px 14px rgba(0,0,0,.15)}
.btn.ghost{background:#fff;color:var(--ink)}
.btn.red{background:var(--bad);border-color:var(--bad)}
.btn.green{background:var(--ok);border-color:var(--ok)}
.mini{padding:5px 10px;font-size:11.5px;border-radius:9px}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
@media(max-width:820px){.grid2{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-size:10.5px;color:var(--muted);text-align:left;padding:7px 6px;border-bottom:2px solid var(--ink);letter-spacing:.4px;white-space:nowrap}
td{padding:7px 6px;border-bottom:1px solid var(--line);font-weight:600;vertical-align:top}
.pill{border:2px solid var(--ink);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:800;white-space:nowrap;display:inline-flex;gap:4px;align-items:center}
.pill svg{width:11px;height:11px}
.pill.g{background:var(--ok);color:#fff;border-color:var(--ok)}
.pill.y{background:#fff}.pill.r{background:var(--bad);color:#fff;border-color:var(--bad)}
.stat{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:16px}
@media(max-width:820px){.stat{grid-template-columns:repeat(2,1fr)}}
.k{border:2px solid var(--line);border-radius:13px;padding:12px;background:#fff;display:flex;gap:10px;align-items:center}
.k .ki{width:36px;height:36px;border:2px solid var(--ink);border-radius:10px;display:flex;align-items:center;justify-content:center;flex:none}
.k .ki svg{width:18px;height:18px}
.k b{display:block;font-size:10px;color:var(--muted);letter-spacing:.6px;font-weight:800}
.k span{font-size:19px;font-weight:900}
.pos{color:var(--ok)}.neg{color:var(--bad)}
.tabs{display:flex;border:2px solid var(--ink);border-radius:12px;overflow:hidden;margin-bottom:16px;background:#fff}
.tabs button{flex:1;padding:11px;border:0;background:#fff;font-weight:800;cursor:pointer;font-size:14px;display:flex;gap:6px;align-items:center;justify-content:center}
.tabs button svg{width:15px;height:15px}
.tabs button.on{background:var(--ink);color:#fff}
.tabpage{display:none}.tabpage.on{display:block}
.search{margin-bottom:10px;max-width:360px;padding-left:34px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%236b7280' stroke-width='2'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='M20 20l-3.5-3.5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-size:15px;background-position:10px center}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;background:#d1d5db}
.dot.live{background:#16a34a;box-shadow:0 0 6px #16a34a}
.muted{color:var(--muted);font-weight:600;font-size:11.5px}
.qdays{display:flex;gap:6px;margin-top:6px;flex-wrap:wrap}
.qdays button{border:2px solid var(--line);background:#fff;border-radius:9px;padding:5px 12px;font-weight:800;font-size:12px;cursor:pointer}
.qdays button:hover{border-color:var(--ink)}
.rowbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
.switch{display:inline-flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;cursor:pointer;user-select:none}
.switch input{width:auto;accent-color:var(--ink)}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px;max-width:340px}
.toast{border:2px solid var(--ink);background:#fff;padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:4px 4px 0 var(--ink);animation:pop .2s;display:flex;gap:8px;align-items:center}
.toast svg{width:15px;height:15px;flex:none}
.toast.good{border-color:var(--ok);color:var(--ok)}
.toast.bad{border-color:var(--bad);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
#modal{position:fixed;inset:0;background:rgba(10,10,10,.55);z-index:50;display:none;align-items:center;justify-content:center;padding:16px}
#modal.on{display:flex}
.mbox{background:#fff;border:2px solid var(--ink);border-radius:16px;box-shadow:8px 8px 0 var(--ink);max-width:640px;width:100%;max-height:84vh;overflow:auto;padding:18px}
.mhead{display:flex;gap:10px;align-items:center;margin-bottom:10px}
.mhead h3{flex:1;margin:0}
.logline{font-size:12px;padding:5px 8px;border-bottom:1px solid var(--line);font-weight:600;line-height:1.5}
.hrow{display:flex;gap:8px;align-items:center;font-size:12.5px;font-weight:700;padding:6px 8px;border-bottom:1px solid var(--line);flex-wrap:wrap}
.mlabel{font-size:11px;font-weight:800;color:var(--muted);letter-spacing:.5px;margin:12px 0 4px}
/* ── DARK THEME (admin) ── */
body.dark{--ink:#e5eaf3;--line:#26334d;--muted:#8fa2c0;background:#0b1220;color:#e5eaf3}
body.dark .top{background:rgba(11,18,32,.88);border-bottom-color:var(--line)}
body.dark .card,body.dark .mbox,body.dark .k,body.dark .tabs,body.dark .tabs button{background:#101a2e;border-color:var(--line)}
body.dark .card.login,body.dark .k{background:#101a2e}
body.dark .sub,body.dark label,body.dark .k b,body.dark th{color:var(--muted)}
body.dark input{background:#0b1220;color:#e5eaf3;border-color:var(--line)}
body.dark input:focus{background:#0e1729}
body.dark .btn.ghost,body.dark .qdays button{background:transparent;color:#e5eaf3;border-color:var(--line)}
body.dark .tabs button{color:var(--muted)}
body.dark .pill.y{background:#0b1220;border-color:var(--line)}
body.dark td{color:#dbe3ef;border-bottom-color:var(--line)}
body.dark .logline,body.dark .hrow{border-bottom-color:var(--line);color:#9fb0c9}
body.dark .toast{background:#101a2e;color:#e5eaf3;border-color:var(--line)}
body.dark ::-webkit-scrollbar-thumb{background:#33415c}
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
<symbol id="i-pause" viewBox="0 0 24 24"><rect x="6" y="5" width="4" height="14" rx="1.5"/><rect x="14" y="5" width="4" height="14" rx="1.5"/></symbol>
<symbol id="i-home" viewBox="0 0 24 24"><path d="M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10"/></symbol>
</svg>

<div class="top"><div class="tin">
<div class="brand"><svg class="ic"><use href="#i-shield"/></svg> PAW TX ADMIN</div><div class="sp"></div>
<button class="btn ghost mini" id="bTheme" onclick="toggleTheme()">🌙 Tối</button>
<button class="btn ghost mini" id="bBak" style="display:none" onclick="dlBackup()"><svg class="ic"><use href="#i-dl"/></svg> Backup JSON</button>
<button class="btn ghost mini" id="bBakFull" style="display:none;border-color:#b45309;color:#b45309" onclick="dlBackup(1)"><svg class="ic"><use href="#i-dl"/></svg> Backup FULL (kèm tk/mk game)</button>
<button class="btn ghost mini" id="bImport" style="display:none" onclick="document.getElementById('fBak').click()"><svg class="ic"><use href="#i-ul"/></svg> Nạp backup</button>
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
<button id="tabS" onclick="tab('s')"><svg class="ic"><use href="#i-shield"/></svg> Bảo mật</button>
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
<label>SỐ LƯỢNG KEY CẦN TẠO (1–100, tạo hàng loạt)</label><input id="kSl" inputmode="numeric" placeholder="1">
<div class="qdays">
<button onclick="setSl(1)">1</button>
<button onclick="setSl(10)">10</button>
<button onclick="setSl(20)">20</button>
<button onclick="setSl(50)">50</button>
</div>
<label>GHI CHÚ</label><input id="kNote" placeholder="...">
<button class="btn" style="margin-top:12px;width:100%;justify-content:center" onclick="createKey()"><svg class="ic"><use href="#i-plus"/></svg> TẠO KEY</button>
<div class="msg" id="km"></div>
<div id="doneBox" style="display:none;margin-top:12px">
<div class="mlabel">TIN NHẮN DONE KEY — copy gửi cho người mua</div>
<textarea id="doneMsg" readonly style="width:100%;min-height:150px;border:2px solid var(--line);border-radius:11px;padding:10px;font:12.5px/1.6 'Segoe UI',system-ui;color:inherit;background:var(--okbg)"></textarea>
<button class="btn green" style="margin-top:8px" onclick="copyDone()"><svg class="ic"><use href="#i-doc"/></svg> COPY TIN NHẮN</button>
</div>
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
<div class="tabpage" id="pageS">
<div class="card">
<h3><svg class="ic"><use href="#i-shield"/></svg> Sổ kiểm soát admin (audit log)</h3>
<div class="sub">Mọi hành động nhạy cảm đều ghi vết: lúc nào, IP nào, làm gì — kể cả đăng nhập SAI mật khẩu. Lưu trên đĩa, restart không mất.</div>
<div class="rowbar"><button class="btn ghost mini" onclick="loadAudit()"><svg class="ic"><use href="#i-refresh"/></svg> Làm mới</button><span class="muted" id="auditInfo"></span></div>
<div id="auditBox" style="max-height:420px;overflow:auto"><div class="muted">bấm Làm mới để tải...</div></div>
</div>
<div class="card">
<h3><svg class="ic"><use href="#i-lock"/></svg> Bảo mật đang bật</h3>
<div class="sub" style="line-height:1.8">
✅ Mật khẩu admin so sánh hằng thời gian (chống đo thời gian)<br>
✅ Sai 5 lần → IP tự khoá 30 phút · rate-limit riêng cho đăng nhập admin<br>
✅ Cookie phiên HttpOnly + Secure + SameSite — JS không đọc được, chỉ chạy HTTPS<br>
✅ Phiên admin 12h kiểu TRƯỢT: mỗi lần dùng được gia hạn, bỏ không 12h là tự hết<br>
✅ Mọi API admin kiểm tra cookie riêng — trang web F12 cũng không lấy được data<br>
✅ Backup FULL (kèm tk/mk game) chỉ tải được sau khi đăng nhập admin<br>
✅ Backup/khoá/xoá/tạo key... đều ghi vào sổ kiểm soát ở trên<br>
ℹ️ Chặn chuột phải/F12 chỉ là lớp chắn sơ — bảo mật thật là các dòng trên.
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
function CST(){var m=document.cookie.match(/(?:^|; )ab_csrf=([^;]+)/);return m?m[1]:''}
async function post(url,body){var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF':CST()},body:JSON.stringify(body||{})});return await r.json()}
async function doLogin(){
var j=await post('/adm/login',{pass:$('pw').value});
if(j.ok){$('loginCard').style.display='none';$('panel').style.display='';showAdmTools();loadAll();startSync();}
else{$('m').className='msg bad';$('m').textContent=j.thong_bao;}}
function showAdmTools(){['bBak','bBakFull','bImport'].forEach(function(id){var b=document.getElementById(id);if(b)b.style.display=''})}
async function bootAdmin(){
// mở trang là kiểm tra phiên: chưa đăng nhập admin → MỌI nút nhạy cảm đều ẩn,
// server cũng từ chối mọi API admin bằng cookie riêng nên data không thể lấy trộm
try{var j=await (await fetch('/adm/keys')).json();
if(j.ok){$('loginCard').style.display='none';$('panel').style.display='';showAdmTools();loadAll();startSync();}
}catch(e){}}
function startSync(){
if(SYNC)clearInterval(SYNC);
SYNC=setInterval(function(){if($('autoRef').checked)loadAll(true)},15000);}
function tab(t){
$('tabK').className=t==='k'?'on':'';$('tabU').className=t==='u'?'on':'';$('tabT').className=t==='t'?'on':'';$('tabS').className=t==='s'?'on':'';
$('pageK').className='tabpage'+(t==='k'?' on':'');$('pageU').className='tabpage'+(t==='u'?' on':'');$('pageT').className='tabpage'+(t==='t'?' on':'');$('pageS').className='tabpage'+(t==='s'?' on':'');
if(t==='s')loadAudit();}
async function loadAudit(){
try{var j=await (await fetch('/adm/audit')).json();
if(!j.ok){toast('Chưa đăng nhập admin','bad');return}
$('auditInfo').textContent=j.ip_dang_bi_khoa?('⚠️ IP hiện tại bị khoá '+Math.ceil(j.ip_dang_bi_khoa/60)+' phút (do dò mật khẩu)'):'✅ IP hiện tại không bị khoá';
$('auditBox').innerHTML=(j.audit||[]).length?j.audit.map(function(x){
var cls=x.action.indexOf('SAI')>=0?'neg':(x.action.indexOf('LOGIN_OK')>=0?'pos':'muted');
return '<div class="hrow"><span class="'+cls+'"><b>'+x.ts+'</b></span><span class="muted">'+x.ip+'</span><b>'+x.action+'</b><span class="muted">'+(x.detail||'')+'</span></div>';
}).join(''):'<div class="muted">chưa có sự kiện nào</div>';
}catch(e){toast('Không tải được sổ kiểm soát','bad')}}
function setDays(d){$('kDays').value=d}
function setSl(n){$('kSl').value=n}
async function createKey(){
var j=await post('/adm/key/create',{name:$('kName').value,package:$('kPkg').value,days:$('kDays').value,note:$('kNote').value,sl:$('kSl').value||1});
if(j.ok){toast('Đã tạo '+(j.keys?j.keys.length:1)+' key','good');
$('km').className='msg good';$('km').textContent='✅ '+j.thong_bao+(j.keys&&j.keys.length>1?(' — từ '+j.keys[0]+' đến '+j.keys[j.keys.length-1]):(' — '+j.key));
var db=$('doneBox');db.style.display='';
$('doneMsg').value=j.tin_nhan||('🔑 Key: '+j.key);
loadAll();}
else{$('km').className='msg bad';$('km').textContent=j.thong_bao;toast(j.thong_bao,'bad');}}
function copyDone(){var t=$('doneMsg');t.select();t.setSelectionRange(0,99999);
try{navigator.clipboard.writeText(t.value);toast('Đã copy tin nhắn done key','good')}catch(e){document.execCommand('copy');toast('Đã copy','good')}}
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
return tk+'<br>'+live+set+'<br><span class="'+plc+'">'+pltxt+'</span>';}
function renderUsers(){
var q=($('qu').value||'').toLowerCase();
$('ut').innerHTML=USERS.filter(function(u){return !q||((u.name||'')+' '+(u.key||'')).toLowerCase().indexOf(q)>=0}).map(function(u){
var kpill=(u.online?'<span class="dot live"></span>':'<span class="dot"></span>')+(u.key?'<b>'+u.key+'</b><br><span class="muted">'+u.key_tt+(u.key_con_lai!=null?' · còn '+fmtD(u.key_con_lai):'')+'</span>':'<span class="muted">chưa nhập key</span>');
return '<tr><td><b>'+u.name+'</b>'+(u.online?' <span class="muted">· online</span>':'')+'<br><span class="muted">'+ic('clock')+' '+(u.last_login||u.created||'—')+'</span></td>'
+'<td>'+kpill+'</td>'
+'<td>'+banCell(u,'hu')+'</td><td>'+banCell(u,'md5')+'</td>'
+'<td><button class="btn ghost mini" data-u="'+u.name+'" data-b="hu" data-a="log">'+ic('doc')+' HŨ</button> '
+'<button class="btn ghost mini" data-u="'+u.name+'" data-b="md5" data-a="log">'+ic('doc')+' MD5</button> '
+'<button class="btn ghost mini" data-u="'+u.name+'" data-a="stopauto">'+ic('pause')+' DỪNG AUTO</button> '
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
if(a==='stopauto'){if(confirm('DỪNG AUTO mọi bàn của '+u+'? (tk + phiên giữ nguyên, user có thể tự bấm BẮT ĐẦU lại)'))act('/adm/user/stopauto',{name:u});}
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
h+='<div class="mlabel">TRẠNG THÁI</div>';
h+='<div class="hrow">'+(j.chay?'<span class="dot live"></span>đang chạy':'<span class="dot"></span>đã dừng')
+' · <span class="'+(j.pl>0?'pos':(j.pl<0?'neg':'muted'))+'">'+fmtPL(j.pl)+'đ</span> · '+j.n_bets+' lệnh</div>';
if((j.hist||[]).length){
h+='<div class="mlabel">LỊCH SỬ GẦN NHẤT</div>';
j.hist.forEach(function(x){
var st=x.kq==='WIN'?'pos':(x.kq==='LOSE'?'neg':'muted');
var s=Number(x.stake)||0;var w=Number(x.win)||0;
h+='<div class="hrow">'+ic('target')+' phiên '+x.sid+' · '+x.side+' '+s.toLocaleString('vi-VN')+'đ · tay '+(x.tay||1)
+' · <span class="'+st+'">'+x.kq+'</span>'+(x.kq==='WIN'?' +'+w.toLocaleString('vi-VN')+'đ':'')+'</div>';});}
h+='<div class="mlabel">NHẬT KÝ</div>';
(j.logs||[]).forEach(function(l){h+='<div class="logline">'+l+'</div>'});
if(!(j.logs||[]).length)h+='<div class="muted">chưa có log</div>';
$('mBody').innerHTML=h;}
function closeModal(){$('modal').classList.remove('on')}
function dlBackup(full){location.href='/adm/export'+(full?'?full=1':'')}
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
bootAdmin();
function applyTheme(t){document.body.className=t==='dark'?'dark':'';
var b=document.getElementById('bTheme');if(b)b.textContent=t==='dark'?'☀️ Sáng':'🌙 Tối';
try{localStorage.setItem('pawtx_theme',t)}catch(e){}}
function toggleTheme(){applyTheme(document.body.classList.contains('dark')?'light':'dark')}
applyTheme((localStorage.getItem('pawtx_theme'))||(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
document.addEventListener('contextmenu',function(e){e.preventDefault()});
document.addEventListener('keydown',function(e){var k=(e.key||'').toUpperCase();
if(k==='F12'||(e.ctrlKey&&e.shiftKey&&(k==='I'||k==='J'||k==='C'))||(e.ctrlKey&&k==='U'))e.preventDefault()});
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
:root{--ink:#0a0a0a;--paper:#ffffff;--line:#e8e8e8;--muted:#6b7280;--ok:#065f46;--bad:#b91c1c;--blue:#1d4ed8;--r:18px;--grad:linear-gradient(135deg,#7c3aed 0%,#4f46e5 50%,#0891b2 100%)}
.spinner{width:16px;height:16px;border:2.5px solid rgba(255,255,255,.35);border-top-color:#fff;border-radius:50%;animation:spin .7s linear infinite;display:inline-block;vertical-align:-3px}
@keyframes spin{to{transform:rotate(360deg)}}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,-apple-system,sans-serif}
html{scroll-behavior:smooth}
body{background:var(--paper);color:var(--ink);min-height:100vh;overflow-x:hidden}
.ic{width:18px;height:18px;vertical-align:-4px}
.ic.lg{width:24px;height:24px;vertical-align:-6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px;position:relative;z-index:2}
.bgfx{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.bgfx .fd{position:absolute;opacity:.06;animation:floaty 14s ease-in-out infinite}
.bgfx .fd:nth-child(1){top:6%;left:4%;width:120px;animation-delay:0s}
.bgfx .fd:nth-child(2){top:60%;left:10%;width:90px;animation-delay:-4s}
.bgfx .fd:nth-child(3){top:20%;right:6%;width:140px;animation-delay:-7s}
.bgfx .fd:nth-child(4){top:70%;right:14%;width:80px;animation-delay:-2s}
.bgfx .fd:nth-child(5){top:40%;left:45%;width:70px;animation-delay:-9s}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-26px) rotate(14deg)}}
nav{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.92);backdrop-filter:blur(8px);border-bottom:2px solid var(--ink)}
.nav{display:flex;justify-content:space-between;align-items:center;padding:14px 0}
.logo{display:flex;gap:10px;align-items:center;font-weight:800;font-size:19px;letter-spacing:.5px}
.die{width:38px;height:38px;border:2.5px solid var(--ink);border-radius:9px;display:grid;place-items:center;background:#fff;animation:tilt 6s ease-in-out infinite;color:var(--ink)}
.die svg{width:22px;height:22px}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(10deg) translateY(-3px)}}
.navlink{color:var(--muted);font-weight:700;text-decoration:none;font-size:14px;margin-right:16px}
.navlink:hover{color:var(--ink)}
.btn{border:2px solid var(--ink);background:var(--ink);color:#fff;padding:11px 22px;border-radius:12px;font-weight:700;cursor:pointer;font-size:15px;transition:.18s;text-decoration:none;display:inline-block}
.btn:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(0,0,0,.18)}
.btn.ghost{background:#fff;color:var(--ink)}
.btn.big{padding:14px 26px;font-size:16px}
.hero{padding:70px 0 34px;position:relative}
.tag{display:inline-flex;align-items:center;gap:7px;border:2px solid var(--ink);border-radius:999px;padding:6px 15px;font-size:12.5px;font-weight:800;background:#fafafa;margin-bottom:18px}
.hero h1{font-size:clamp(34px,6vw,64px);line-height:1.04;font-weight:900;letter-spacing:-1px}
.hero h1 em{font-style:normal;-webkit-text-stroke:1.6px var(--ink);color:#fff}
.hero p{margin-top:16px;color:var(--muted);font-size:17px;max-width:620px;line-height:1.6}
.cta{display:flex;gap:12px;margin-top:26px;flex-wrap:wrap}
.diceRow{display:flex;gap:14px;margin-top:32px}
.diceRow .d{width:52px;height:52px;border:2.5px solid var(--ink);border-radius:12px;display:grid;place-items:center;background:#fff;box-shadow:4px 4px 0 var(--ink);color:var(--ink)}
.diceRow .d svg{width:26px;height:26px}
.diceRow .d:nth-child(2){animation:hop 2.4s ease-in-out infinite}
.diceRow .d:nth-child(3){animation:hop 2.4s .3s ease-in-out infinite}
.diceRow .d:nth-child(4){animation:hop 2.4s .6s ease-in-out infinite}
@keyframes hop{0%,100%{transform:translateY(0) rotate(0)}40%{transform:translateY(-12px) rotate(8deg)}}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0 40px}
@media(max-width:720px){.stats{grid-template-columns:repeat(2,1fr)}}
.s{border:2px solid var(--line);border-radius:14px;padding:16px;background:#fff;display:flex;gap:12px;align-items:center}
.s svg{width:26px;height:26px;color:var(--ink);flex:none}
.s b{display:block;font-size:22px;font-weight:900;line-height:1.1}
.s span{font-size:11.5px;color:var(--muted);font-weight:700;letter-spacing:.4px}
.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:22px;padding:20px 0 50px;align-items:start}
@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{border:2px solid var(--ink);border-radius:var(--r);padding:26px;background:#fff;box-shadow:6px 6px 0 var(--ink)}
.card h3{font-size:20px;font-weight:800;margin-bottom:4px;display:flex;align-items:center;gap:9px}
.card .sub{color:var(--muted);font-size:13.5px;margin-bottom:18px}
.tabs{display:flex;border:2px solid var(--ink);border-radius:12px;overflow:hidden;margin-bottom:18px}
.tabs button{flex:1;padding:11px;border:0;background:#fff;font-weight:700;cursor:pointer;font-size:15px}
.tabs button.on{background:var(--ink);color:#fff}
label{display:block;font-size:12.5px;font-weight:700;margin:12px 0 6px;letter-spacing:.4px}
input{width:100%;padding:12px 14px;border:2px solid var(--line);border-radius:12px;font-size:15px;outline:none;transition:.15s;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
.msg{margin-top:12px;font-size:14px;font-weight:600;min-height:20px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.feat{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:8px 0 70px}
@media(max-width:900px){.feat{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.feat{grid-template-columns:1fr}}
.f{border:2px solid var(--line);border-radius:14px;padding:20px;background:#fff;transition:.2s}
.f:hover{border-color:var(--ink);transform:translateY(-3px);box-shadow:4px 4px 0 var(--ink)}
.f svg{width:26px;height:26px;margin-bottom:10px}
.f b{display:block;font-size:15px;margin-bottom:6px}
.f span{color:var(--muted);font-size:13.5px;line-height:1.5}
footer{border-top:2px solid var(--ink);padding:20px 0 40px;color:var(--muted);font-size:12.5px;line-height:1.6}
.marq{overflow:hidden;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink);padding:9px 0;white-space:nowrap;font-weight:800;font-size:13.5px;letter-spacing:1px;background:#fafafa;position:relative;z-index:2}
.rv{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s}
.rv.vis{opacity:1;transform:none}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:2px solid var(--ink);background:#fff;padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:4px 4px 0 var(--ink);animation:pop .2s}
.toast.good{border-color:var(--ok);color:var(--ok)}
.toast.bad{border-color:var(--bad);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
/* ── THẺ ĐĂNG NHẬP NÂNG CẤP + DARK / LIGHT (trang chủ) ── */
.card.login::before{opacity:1}
.card.login input{padding:13px 15px;font-size:16px;border-radius:13px}
body.dark{--ink:#e5eaf3;--line:#26334d;--muted:#8fa2c0;--paper:#0b1220;background:#0b1220;color:#e5eaf3}
body.dark nav{background:rgba(11,18,32,.88);border-bottom-color:var(--line)}
body.dark .card{background:#101a2e;border-color:var(--line);box-shadow:0 8px 26px rgba(0,0,0,.5)}
body.dark .sub,body.dark .navlink,body.dark footer,body.dark .f span{color:var(--muted)}
body.dark .navlink:hover{color:#e5eaf3}
body.dark input{background:#0b1220;color:#e5eaf3;border-color:var(--line)}
body.dark .btn{background:#e5eaf3;color:#0b1220;border-color:transparent}
body.dark .btn.ghost{background:transparent;color:#e5eaf3;border-color:var(--line)}
body.dark .btn:hover{box-shadow:0 8px 22px rgba(124,58,237,.4)}
body.dark .marq{background:#0d1526;border-color:var(--line)}
body.dark .toast{background:#101a2e;color:#e5eaf3;border-color:var(--line);box-shadow:none}
body.dark .die{border-color:#e5eaf3;color:#e5eaf3;background:transparent}
body.dark ::-webkit-scrollbar-thumb{background:#33415c}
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
<button class="btn ghost" id="bTheme" style="padding:9px 14px" onclick="toggleTheme()">🌙 Tối</button><a class="btn" style="padding:9px 18px;font-size:14px" href="/admin"><svg class="ic"><use href="#i-shield"/></svg> Admin</a></div>
</div></div></nav>
<div class="marq"><span>PHÂN TÍCH ĐA GÓC NHÌN &nbsp;·&nbsp; ĐỘ TIN WILSON THẬT THỰ &nbsp;·&nbsp; TỰ ĐỘNG 2 BÀN HŨ + MD5 &nbsp;·&nbsp; AUTO CƯỢC / AUTO SKIP &nbsp;·&nbsp; THANG CƯỢC THEO SỐ DƯ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA &nbsp;&nbsp;&nbsp;&nbsp;PHÂN TÍCH ĐA GÓC NHÌN &nbsp;·&nbsp; ĐỘ TIN WILSON THẬT THỰ &nbsp;·&nbsp; TỰ ĐỘNG 2 BÀN HŨ + MD5 &nbsp;·&nbsp; AUTO CƯỢC / AUTO SKIP &nbsp;·&nbsp; THANG CƯỢC THEO SỐ DƯ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA</span></div>
<div class="wrap">
<section class="hero">
<div class="tag"><svg class="ic"><use href="#i-bolt"/></svg> ALGO v44.3 · AUTO TX ANALYZER + CẦU VẠN · FIX 2-2 · ĐỔI CẦU · RANDOM CHECK · 8 CẦU · BACKTEST TỰ HỌC</div>
<h1>SOI CẦU BẰNG DỮ LIỆU,<br><em>không bằng năng lực ter</em></h1>
<p>Thuật toán tự chấm điểm chính nó: đang thua thì tự siết ngưỡng, đang ổn thì đánh đều. Auto cược 2 bàn với kỷ luật vốn: auto skip khi gãy tay, thang cược theo số dư, chốt lãi, dừng lỗ.</p>
<div class="cta"><a class="btn big" href="#vao">Bắt đầu ngay</a><a class="btn ghost big" href="/tool"><svg class="ic"><use href="#i-play"/></svg> Mở tool</a></div>
<div class="diceRow"><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div></div>
</section>
<div class="stats rv" id="stStrip">
<div class="s"><svg><use href="#i-target"/></svg><div><b data-c="9">0</b><span>TÍN HIỆU DỮ LIỆU</span></div></div>
<div class="s"><svg><use href="#i-layers"/></svg><div><b data-c="2">0</b><span>BÀN AUTO SONG SONG</span></div></div>
<div class="s"><svg><use href="#i-ladder"/></svg><div><b data-c="7">0</b><span>TAY GẤP TỐI ĐA</span></div></div>
<div class="s"><svg><use href="#i-clock"/></svg><div><b data-c="24">0</b><span>GIỜ TREO SERVER</span></div></div>
</div>
<section class="grid" id="vao">
<div class="card rv login">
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
<div class="f rv"><svg><use href="#i-target"/></svg><b>Chốt lãi / dừng lỗ</b><span>Tự dừng khi đạt mục tiêu hoặc chạm giới hạn mất — kỷ luật đặt trước, không cảm xúc.</span></div>
<div class="f rv"><svg><use href="#i-ladder"/></svg><b>Gấp thép &amp; bảng tay</b><span>X2 chuẩn hoặc hệ số tùy chỉnh x2.1, x2.5... tối đa 7 tay; hoặc bảng tay tự nhập 2k3, 10k, 2.5tr...</span></div>
<div class="f rv"><svg><use href="#i-layers"/></svg><b>Thang cược theo số dư</b><span>Đặt mốc số dư cho từng bậc: đủ mốc là tự nâng ladder cao hơn, hiện tổng vốn cần đi đủ từng bậc.</span></div>
<div class="f rv"><svg><use href="#i-pause"/></svg><b>Auto skip thông minh</b><span>Gãy đủ N tay → ngừng cược, chờ dự đoán ĐÚNG (bóng, không tốn tiền) rồi mới đánh tiếp tay kế.</span></div>
</section>
<footer><svg class="ic"><use href="#i-info"/></svg> Sàn PAW TX · thuật toán v44.3 · server Render nhớ bật keep-alive ping mỗi 5–10 phút để không ngủ.<br>Chơi có trách nhiệm: kết quả mỗi phiên ngẫu nhiên và độc lập.</footer>
</div>
<div id="toasts"></div>
<script>
var mode='l';
function $(id){return document.getElementById(id)}
function tab(t){mode=t;$('tL').className=t==='l'?'on':'';$('tR').className=t==='r'?'on':'';
$('go').textContent=t==='l'?'Đăng nhập':'Tạo tài khoản';$('m').textContent='';}
function toast(msg,cls){var d=document.createElement('div');d.className='toast '+(cls||'');d.textContent=msg;$('toasts').appendChild(d);setTimeout(function(){d.remove()},3200)}
function CST(){var m=document.cookie.match(/(?:^|; )ab_csrf=([^;]+)/);return m?m[1]:''}
async function go(){
var u=$('u').value.trim(),p=$('p').value,m=$('m'),b=$('go');
m.className='msg';b.disabled=true;b.innerHTML='<span class="spinner"></span> '+((mode==='l')?'ĐANG ĐĂNG NHẬP':'ĐANG TẠO TÀI KHOẢN')+'...';
try{
var r=await fetch('/ab/'+(mode==='l'?'login':'register'),{method:'POST',headers:{'Content-Type':'application/json','X-CSRF':CST()},body:JSON.stringify({user:u,pass:p})});
var j=await r.json();
if(j.ok){m.className='msg good';m.textContent=j.thong_bao;toast(j.thong_bao,'good');
if(mode==='l'){location.href='/tool';}else{tab('l');m.textContent='Đăng ký xong — đăng nhập nhé!';}}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';toast(j.thong_bao||'Lỗi','bad');}
}catch(e){m.className='msg bad';m.textContent='Không kết nối được server: '+e;toast('Lỗi kết nối','bad');}
b.disabled=false;b.textContent=(mode==='l')?'Đăng nhập':'Tạo tài khoản';}
$('p').addEventListener('keydown',function(e){if(e.key==='Enter')go()});
$('u').addEventListener('keydown',function(e){if(e.key==='Enter')$('p').focus()});
// đếm số trên dải thống kê khi lăn tới
function countUp(el){var target=parseInt(el.getAttribute('data-c'),10)||0;var t0=null;
function step(t){if(!t0)t0=t;var k=Math.min(1,(t-t0)/900);el.textContent=Math.round(target*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(step);}
requestAnimationFrame(step);}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('vis');
e.target.querySelectorAll('[data-c]').forEach(countUp);io.unobserve(e.target);}})},{threshold:.2});
document.querySelectorAll('.rv').forEach(function(el){io.observe(el)});
function applyTheme(t){document.body.className=t==='dark'?'dark':'';
var b=document.getElementById('bTheme');if(b)b.textContent=t==='dark'?'☀️ Sáng':'🌙 Tối';
try{localStorage.setItem('pawtx_theme',t)}catch(e){}}
function toggleTheme(){applyTheme(document.body.classList.contains('dark')?'light':'dark')}
applyTheme((localStorage.getItem('pawtx_theme'))||(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
document.addEventListener('contextmenu',function(e){e.preventDefault()});
document.addEventListener('keydown',function(e){var k=(e.key||'').toUpperCase();
if(k==='F12'||(e.ctrlKey&&e.shiftKey&&(k==='I'||k==='J'||k==='C'))||(e.ctrlKey&&k==='U'))e.preventDefault()});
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
:root{--ink:#0f172a;--paper:#fff;--line:#e2e8f0;--muted:#64748b;--ok:#059669;--bad:#dc2626;--blue:#1d4ed8;--r:18px;--grad:linear-gradient(135deg,#7c3aed 0%,#4f46e5 50%,#0891b2 100%);--grad2:linear-gradient(135deg,#f59e0b,#ef4444)}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{background:#f1f5f9;color:var(--ink);min-height:100vh;padding-bottom:60px}
.ic{width:18px;height:18px;vertical-align:-4px}
.ic.lg{width:22px;height:22px;vertical-align:-5px}
.top{position:sticky;top:0;z-index:9;background:rgba(241,245,249,.85);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.tin{max-width:1020px;margin:0 auto;display:flex;align-items:center;gap:12px;padding:12px 18px;flex-wrap:wrap}
.brand{font-weight:900;font-size:17px;display:flex;gap:8px;align-items:center}
.die{width:30px;height:30px;border:2.5px solid var(--ink);border-radius:8px;display:grid;place-items:center;animation:tilt 5s ease-in-out infinite;color:var(--ink)}
.die svg{width:17px;height:17px}
@keyframes tilt{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}
.sp{flex:1}
.chip{border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-weight:800;font-size:13px;background:#fff;box-shadow:0 2px 8px rgba(15,23,42,.06);display:inline-flex;align-items:center;gap:6px}
.chip.warn{background:linear-gradient(135deg,#ef4444,#dc2626);color:#fff;border-color:transparent}
.chip svg{width:14px;height:14px}
.wrap{max-width:1020px;margin:0 auto;padding:18px;position:relative}
.card{border:1px solid var(--line);border-radius:var(--r);padding:20px;background:#fff;box-shadow:0 6px 24px rgba(15,23,42,.07),0 1px 3px rgba(15,23,42,.05);margin-bottom:16px;position:relative;overflow:hidden;transition:box-shadow .25s}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:var(--grad);opacity:0;transition:opacity .25s}
.card:hover::before{opacity:1}
.card h3{font-size:16px;font-weight:800;margin-bottom:12px;display:flex;align-items:center;gap:8px}
.sub{color:var(--muted);font-size:13px;margin-bottom:14px}
label{display:block;font-size:11.5px;font-weight:800;margin:10px 0 5px;letter-spacing:.4px;color:#374151}
input{width:100%;padding:11px 13px;border:2px solid var(--line);border-radius:11px;font-size:15px;outline:none;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
input:disabled{opacity:.7}
.btn{border:0;background:var(--grad);color:#fff;padding:11px 20px;border-radius:12px;font-weight:800;cursor:pointer;font-size:14.5px;transition:.18s;display:inline-flex;align-items:center;gap:8px;justify-content:center;box-shadow:0 4px 14px rgba(79,70,229,.28)}
.btn:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 8px 22px rgba(79,70,229,.4)}
.btn:disabled{opacity:.5;cursor:not-allowed}
.btn.ghost{background:#fff;color:var(--ink);border:2px solid var(--line);box-shadow:none}
.btn.red{background:linear-gradient(135deg,#ef4444,#dc2626);border:0}
.btn.green{background:linear-gradient(135deg,#10b981,#059669);border:0}
.btn.big{width:100%;padding:15px;font-size:16.5px}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.row4{display:grid;grid-template-columns:2fr 1.2fr 1fr .8fr;gap:10px;align-items:end}
@media(max-width:720px){.row,.row3{grid-template-columns:1fr}.row4{grid-template-columns:1fr 1fr}}
.bans{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.ban{border:2px solid var(--line);border-radius:14px;padding:16px;text-align:center;cursor:pointer;font-weight:900;font-size:16px;background:#fff;transition:.18s;user-select:none;display:flex;gap:10px;align-items:center;justify-content:center}
.ban small{display:block;font-weight:600;color:var(--muted);font-size:11.5px;margin-top:4px}
.ban svg{width:24px;height:24px}
.ban:hover{border-color:#a5b4fc;transform:translateY(-1px)}
.ban.on{background:var(--grad);color:#fff;border-color:transparent;box-shadow:0 6px 18px rgba(79,70,229,.35)}
.ban.on small{color:#d1d5db}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
@media(max-width:640px){.kpi{grid-template-columns:repeat(2,1fr)}}
.k{border:1px solid var(--line);border-radius:13px;padding:12px;background:#fff;box-shadow:0 2px 10px rgba(15,23,42,.05)}
.k b{display:block;font-size:10.5px;letter-spacing:.5px;color:var(--muted)}
.k span{font-size:17px;font-weight:900}
.adv{border:2px solid var(--blue);border-radius:13px;padding:12px 14px;background:#fff;margin-bottom:16px;font-weight:700;font-size:13.5px;color:#1e3a8a;display:none;align-items:center;gap:9px;flex-wrap:wrap}
.adv svg{width:19px;height:19px}
.adv.on{display:flex}
.adv .hl{border:2px solid var(--blue);border-radius:999px;padding:2px 10px;font-size:12px;background:#eff6ff}
.pred{display:grid;grid-template-columns:auto 1fr;gap:18px;align-items:center}
@media(max-width:640px){.pred{grid-template-columns:1fr;text-align:center}}
.big{font-size:44px;font-weight:900;letter-spacing:1px}
.pill{display:inline-flex;align-items:center;gap:5px;border:2px solid var(--ink);border-radius:999px;padding:4px 12px;font-size:12px;font-weight:800;margin-right:6px;margin-bottom:4px}
.pill svg{width:13px;height:13px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-size:10.5px;letter-spacing:.5px;color:var(--muted);text-align:left;padding:8px 6px;border-bottom:2px solid var(--ink)}
td{padding:8px 6px;border-bottom:1px solid var(--line);font-weight:600}
.w{color:var(--ok)}.l{color:var(--bad)}
.log{max-height:180px;overflow-y:auto;font-size:12.5px;line-height:1.7;color:#374151}
.log b{color:#9ca3af;font-weight:600;margin-right:6px}
.modeBox{border:2px solid var(--line);border-radius:13px;padding:14px;margin-top:10px}
.hide{display:none}
.tabs{display:flex;border:1px solid var(--line);border-radius:11px;overflow:hidden;margin:8px 0;background:#f8fafc}
.tabs button{flex:1;padding:9px;border:0;background:transparent;font-weight:800;cursor:pointer;font-size:13px;display:flex;align-items:center;justify-content:center;gap:6px;transition:.15s;color:var(--muted)}
.tabs button svg{width:14px;height:14px}
.tabs button.on{background:var(--grad);color:#fff;box-shadow:0 3px 10px rgba(79,70,229,.3)}
.badge{display:inline-flex;align-items:center;gap:5px;border:2px solid var(--ok);color:var(--ok);border-radius:999px;padding:3px 10px;font-size:11px;font-weight:800}
.badge svg{width:12px;height:12px}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:1px solid var(--line);background:#fff;padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 8px 24px rgba(15,23,42,.15);animation:pop .2s;max-width:320px}
.toast.good{border-color:var(--ok);color:var(--ok)}
.toast.bad{border-color:var(--bad);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
@keyframes nohuFlash{0%,100%{filter:brightness(1)}50%{filter:brightness(1.7)}}
@keyframes nohuPop{0%{transform:scale(.2) rotate(-6deg);opacity:0}45%{transform:scale(1.18) rotate(2deg);opacity:1}65%{transform:scale(.94)}100%{transform:scale(1)}}
@keyframes nohuShine{to{background-position:220% 0}}
@keyframes nohuFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
.nohuOv{position:fixed;inset:0;z-index:98;pointer-events:none;display:flex;align-items:center;justify-content:center;animation:nohuFlash .5s ease-in-out infinite}
.nohuOv .nb{position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,rgba(255,208,0,.34),rgba(255,64,0,.16) 52%,transparent 76%)}
.nohuBox{position:relative;text-align:center;padding:26px 34px;border:3px solid #b45309;border-radius:22px;background:rgba(255,251,235,.96);box-shadow:0 0 46px 12px rgba(255,170,0,.55);animation:nohuPop .65s cubic-bezier(.2,1.7,.4,1)}
.nohuBox .emo{font-size:34px;letter-spacing:10px;animation:nohuFloat 1.1s ease-in-out infinite}
.nohuBox h1{margin:6px 0 4px;font-size:clamp(40px,10vw,86px);font-weight:900;letter-spacing:3px;background:linear-gradient(90deg,#ffd700,#ff3d00,#ffd700);background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:nohuShine 1.1s linear infinite}
.nohuBox p{margin:0;font-size:15px;font-weight:800;color:#b45309}
/* ── MOBILE: gọn gàng, không vỡ bố cục ── */
@media(max-width:640px){
.wrap{padding:10px}
.card{padding:14px;border-radius:14px;box-shadow:0 4px 16px rgba(15,23,42,.07);margin-bottom:12px}
.kpi{gap:8px;margin-bottom:12px}
.k{padding:10px}
.k span{font-size:14px}
.big{font-size:clamp(30px,11vw,44px)}
.tabs{flex-wrap:wrap}
.tabs button{flex:1 1 44%;font-size:12px;padding:8px 4px}
.btn.big{padding:12px 8px;font-size:14.5px}
.tin{padding:10px 12px}
.chip{font-size:11.5px;padding:5px 10px}
table{font-size:11.5px}
td,th{padding:6px 4px}
.pred{gap:10px}
}
/* ── LUỒNG SÁNG: nền aurora + card dự đoán phát sáng khi auto đang chạy ── */
body::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
background:linear-gradient(125deg,rgba(124,58,237,.09),rgba(8,145,178,.07) 35%,rgba(245,158,11,.06) 70%,rgba(79,70,229,.08));
background-size:280% 280%;animation:aur 14s ease-in-out infinite}
@keyframes aur{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.card.glow{animation:cardGlow 2.6s ease-in-out infinite}
@keyframes cardGlow{0%,100%{box-shadow:0 6px 24px rgba(15,23,42,.07)}50%{box-shadow:0 6px 24px rgba(15,23,42,.07),0 0 30px rgba(124,58,237,.45)}}
.card.glow::before{opacity:1;animation:gradSlide 3s linear infinite;background:linear-gradient(90deg,#7c3aed,#0891b2,#f59e0b,#7c3aed);background-size:300% 100%}
@keyframes gradSlide{to{background-position:300% 0}}
/* ── HIỆU ỨNG LOAD TRANG: màn chờ + logo nảy + thanh tiến trình ── */
#pre{position:fixed;inset:0;z-index:999;background:linear-gradient(135deg,#0f172a,#1e1b4b 55%,#134e4a);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;transition:opacity .5s,visibility .5s}
#pre.off{opacity:0;visibility:hidden}
#pre .pdie{width:64px;height:64px;border-radius:18px;background:var(--grad);display:grid;place-items:center;color:#fff;box-shadow:0 0 40px rgba(124,58,237,.6);animation:preBounce 1.1s cubic-bezier(.3,1.6,.4,1) infinite}
#pre .pdie svg{width:34px;height:34px}
@keyframes preBounce{0%,100%{transform:translateY(0) rotate(-8deg) scale(1)}50%{transform:translateY(-16px) rotate(8deg) scale(1.08)}}
#pre .pttl{color:#fff;font-weight:900;font-size:20px;letter-spacing:3px}
#pre .psub{color:#94a3b8;font-size:12.5px;font-weight:700}
#pre .pbar{width:220px;height:6px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden}
#pre .pbar i{display:block;height:100%;width:40%;border-radius:99px;background:var(--grad);animation:preSlide 1.1s ease-in-out infinite}
@keyframes preSlide{0%{transform:translateX(-110%)}100%{transform:translateX(340%)}}
/* ── HIỆU ỨNG ĐĂNG NHẬP GAME: card rung sáng + nút quay vòng ── */
.card.logging{animation:logPulse 1s ease-in-out infinite}
@keyframes logPulse{0%,100%{box-shadow:0 6px 24px rgba(15,23,42,.07)}50%{box-shadow:0 0 0 3px rgba(124,58,237,.35),0 0 30px rgba(124,58,237,.45)}}
.spinner{width:16px;height:16px;border:2.5px solid rgba(255,255,255,.35);border-top-color:#fff;border-radius:50%;animation:spin .7s linear infinite;display:inline-block}
.spinner.dark{border-color:rgba(15,23,42,.2);border-top-color:var(--ink)}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes blink{0%,100%{opacity:.25}50%{opacity:1}}
/* ── VÀO TRANG MƯỢT: thẻ trượt lên lần lượt ── */
@keyframes fadeUp{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
#cols{display:grid;gap:16px;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);grid-template-areas:"colL colR" "colB colR";align-items:start}
#colL{grid-area:colL;min-width:0}#colR{grid-area:colR;min-width:0}#colB{grid-area:colB;min-width:0}
@media(min-width:980px){#colL{position:sticky;top:74px}}
@media(max-width:979px){#cols{grid-template-columns:1fr;grid-template-areas:"colL" "colR" "colB"}}
#cols>*{animation:fadeUp .5s cubic-bezier(.2,.8,.3,1) both}
#cols>*:nth-child(2){animation-delay:.07s}#cols>*:nth-child(3){animation-delay:.14s}
/* ── SỐ DƯ / L-L NHẤP NHÁY khi có lệnh mới ── */
.flashUp{animation:fUp .9s ease}.flashDown{animation:fDn .9s ease}
@keyframes fUp{0%{color:#059669;transform:scale(1.18)}100%{transform:none}}
@keyframes fDn{0%{color:#dc2626;transform:scale(1.18)}100%{transform:none}}
.k span{display:inline-block;transition:transform .3s}
/* ── SCROLLBAR + CHỌN CHỮ ── */
::-webkit-scrollbar{width:9px;height:9px}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#a5b4fc,#67e8f9);border-radius:99px}
::-webkit-scrollbar-track{background:transparent}
#service{position:relative;z-index:1}
/* nút thông báo bật */
#bNoti.on{background:linear-gradient(135deg,#f59e0b,#ef4444);color:#fff;border:0;box-shadow:0 4px 14px rgba(239,68,68,.35)}
/* cảm giác "năng suất": nhấn nút lún nhẹ, hover thẻ nổi nhẹ, mọi chuyển động có nhịp */
.btn:active:not(:disabled){transform:scale(.97)}
.card:hover{box-shadow:0 12px 34px rgba(15,23,42,.12)}
input,select{transition:border-color .2s,box-shadow .2s,background .2s}
input:focus{border-color:#7c3aed;box-shadow:0 0 0 3px rgba(124,58,237,.15);background:#fff}
.pill,.tabs button,.ban{transition:all .18s ease}
@media(prefers-reduced-motion:reduce){*{animation-duration:.001s!important;transition-duration:.001s!important}}
/* ── THẺ ĐĂNG NHẬP NÂNG CẤP: viền gradient sáng sẵn + input to hơn ── */
.card.login::before{opacity:1}
.card.login h3{font-size:17px;letter-spacing:.2px}
.card.login input{padding:13px 15px;font-size:16px;border-radius:13px}
.card.login .btn{padding:13px 22px}
/* ── DARK / LIGHT: người dùng tự chọn trắng đen hay đen trắng ── */
body.dark{--ink:#e5eaf3;--line:#26334d;--muted:#8fa2c0;background:#0b1220;color:#e5eaf3}
body.dark .top{background:rgba(11,18,32,.88);border-bottom-color:var(--line)}
body.dark .card{background:#101a2e;border-color:var(--line);box-shadow:0 8px 26px rgba(0,0,0,.5)}
body.dark .card.login{background:linear-gradient(180deg,#121d34,#0d1526)}
body.dark .sub,body.dark label,body.dark .k b,body.dark th,body.dark .muted{color:var(--muted)}
body.dark input{background:#0b1220;color:#e5eaf3;border-color:var(--line)}
body.dark input:focus{background:#0e1729;box-shadow:0 0 0 3px rgba(124,58,237,.25)}
body.dark input:disabled{opacity:.55}
body.dark .btn.ghost{background:transparent;color:#e5eaf3;border-color:var(--line);box-shadow:none}
body.dark .tabs{background:#0b1220;border-color:var(--line)}
body.dark .tabs button{color:var(--muted);background:transparent}
body.dark .ban{background:#101a2e;border-color:var(--line)}
body.dark .ban small{color:#8fa2c0}
body.dark .k{background:#0d1526;border-color:var(--line)}
body.dark .adv{background:#0d1526;color:#93c5fd;border-color:#1e40af}
body.dark .adv .hl{background:#0b1220;border-color:#1e40af;color:#93c5fd}
body.dark .modeBox{border-color:var(--line)}
body.dark table td{border-bottom-color:var(--line);color:#dbe3ef}
body.dark .log{color:#9fb0c9}
body.dark .log b{color:#5b6b85}
body.dark .chip{background:#101a2e;color:#e5eaf3;border-color:var(--line)}
body.dark .toast{background:#101a2e;color:#e5eaf3;border-color:var(--line)}
body.dark #pGoc{color:#93c5fd!important}
body.dark #pSig{color:#a5b4fc!important}
body.dark ::-webkit-scrollbar-thumb{background:#33415c}
body.dark .die{border-color:#e5eaf3;color:#e5eaf3}
body.dark .pill{border-color:var(--line)}
</style></head><body>
<div id="pre"><div class="pdie"><svg><use href="#i-dice"/></svg></div><div class="pttl">PAW TX</div><div class="pbar"><i></i></div><div class="psub">ĐANG TẢI TOOL AUTO CƯỢC...</div></div>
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
</defs></svg>
<div class="top"><div class="tin">
<div class="brand"><div class="die"><svg><use href="#i-dice"/></svg></div>PAW TX TOOL</div><span class="chip" id="vTag" title="phiên bản code đang chạy trên server">v?</span><div class="sp"></div>
<div class="chip" id="keyChip"><svg><use href="#i-clock"/></svg><span id="keyTxt">KEY: ...</span></div>
<button class="btn ghost" id="bTheme" style="padding:7px 14px;font-size:13px" onclick="toggleTheme()">🌙 Tối</button>
<button class="btn ghost" id="bNoti" style="padding:7px 14px;font-size:13px" onclick="toggleNoti()"><svg class="ic"><use href="#i-clock"/></svg> 🔔 Thông báo</button>
<button class="btn ghost" style="padding:7px 14px;font-size:13px" onclick="doLogout()"><svg class="ic"><use href="#i-out"/></svg> Thoát</button>
</div></div>
<div class="wrap">

<div class="card login" id="gate">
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

<div id="cols">
<div id="colL">
<div class="card glow" id="predCard">
<h3><svg class="ic lg"><use href="#i-bot"/></svg> Dự đoán phiên kế tiếp <span class="pill" style="font-size:11px">TỰ ĐỘNG · chạy từ lúc mở tool</span></h3>
<div class="pred">
<div class="big" id="pSide">—</div>
<div>
<div><span class="pill" id="pKl"><svg><use href="#i-play"/></svg><span id="pKlTxt">Dự đoán tự do</span></span></div>
<div><span class="pill" id="pConf">--</span><span class="pill" id="pMode">--</span><span class="pill" id="pSid">--</span><span class="pill hide" id="pTT" style="border-color:#d97706;color:#b45309;background:#fffbeb">🧪 MÔ PHỎNG</span></div>
<div class="sub" style="margin:8px 0 0" id="pGoc">đang chờ dữ liệu...</div>
<div class="sub" style="margin:4px 0 0;font-size:11.5px;color:#0f766e" id="pEng"></div>
<div class="sub" style="margin:4px 0 0;font-size:11.5px;color:#1e3a8a" id="pSig"></div>
<div style="margin-top:8px;font-weight:800" id="pStake">Tiền tay kế: —</div>
</div>
</div>
</div>
</div>
<div id="colR">
<div class="card login" id="gLogin">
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
<div class="adv" id="advBar"><svg><use href="#i-layers"/></svg><span id="advTxt"></span></div>

<div class="card">
<h3><svg class="ic lg"><use href="#i-gear"/></svg> Thiết lập cược <span class="badge hide" id="setBadge"><svg><use href="#i-save"/></svg> ĐÃ LƯU TRƯỚC ĐÓ</span></h3>
<div class="row3">
<div><label>CHỐT LÃI (lãi tới mức này thì dừng)</label><input id="tp" placeholder="50k · 100000"></div>
<div><label>DỪNG LỖ (lỗ tới mức này thì dừng)</label><input id="sl" placeholder="100k · 150000"></div>
<div><label>&nbsp;</label><input value="Tự dừng khi vốn dưới tiền tay kế" disabled></div>
</div>
<div class="sub" style="margin-top:14px;font-weight:800;color:var(--ink)">CHẾ ĐỘ TIỀN</div>
<div class="tabs"><button id="ttSim" class="on" onclick="ptt('sim')">🧪 Cược mô phỏng</button><button id="ttReal" onclick="ptt('real')">💰 Tiền thật</button></div>
<div class="sub" id="ttNote" style="margin-top:2px">Mô phỏng: auto chạy ĐỦ logic + tự học, ghi sổ ảo theo kết quả thật — không gửi lệnh vào game, không mất đồng nào. Chọn TIỀN THẬT khi đã tin chế độ của mình.</div>
<div class="tabs"><button id="mGap" class="on" onclick="pm('gap')"><svg><use href="#i-ladder"/></svg> Gấp thép xN</button><button id="mCus" onclick="pm('custom')"><svg><use href="#i-doc"/></svg> Bảng tay tùy chỉnh</button><button id="mThang" onclick="pm('thang')"><svg><use href="#i-layers"/></svg> Thang số dư</button><button id="mMuc" onclick="pm('muc')"><svg><use href="#i-play"/></svg> Thanh cược</button></div>
<div class="modeBox" id="boxGap">
<div class="row3">
<div><label>TIỀN TAY 1</label><input id="base" placeholder="10k"></div>
<div><label>HỆ SỐ GẤP (tối thiểu x2)</label><input id="mult" placeholder="2 · 2.1 · 2.5" inputmode="decimal"></div>
<div><label>TỐI ĐA SỐ TAY (1–7)</label><input id="mt" placeholder="6" inputmode="numeric"></div>
</div>
<div class="sub" style="margin-top:10px">Thua nâng tay theo hệ số, thắng về tay 1. Tiền thắng tính hệ số 1.98.</div>
</div>
<div class="modeBox hide" id="boxCus">
<div class="sub">Nhập từng tay — bỏ trống tay nào thì dừng ở đó. Hiểu 2k3 = 2.300đ, 10k = 10.000đ, 2.5tr = 2.500.000đ.</div>
<div class="row3">
<div><label>TAY 1</label><input id="c1" placeholder="10k"></div>
<div><label>TAY 2</label><input id="c2" placeholder="30k"></div>
<div><label>TAY 3</label><input id="c3" placeholder="70k"></div>
</div>
<div class="row3" style="margin-top:4px">
<div><label>TAY 4</label><input id="c4" placeholder="200k"></div>
<div><label>TAY 5</label><input id="c5" placeholder="500k"></div>
<div><label>TAY 6</label><input id="c6" placeholder="1.2tr"></div>
</div>
<div class="row3" style="margin-top:4px">
<div><label>TAY 7</label><input id="c7" placeholder="3tr"></div>
</div>
</div>
<div class="modeBox hide" id="boxThang">
<div class="sub">Cược bậc thang theo số dư: số dư lên tới mốc của bậc N là tự chuyển sang ladder bậc N. Bậc 1 là ladder khởi đầu (mốc 0).</div>
<div id="thRows"></div>
<button class="btn ghost" style="margin-top:10px;padding:8px 14px;font-size:13px" onclick="addBac()">+ Thêm bậc</button>
</div>
<div class="modeBox hide" id="boxMuc">
<div class="sub">THANH CƯỚC THÔNG MINH: mỗi mức là một bảng tay tự nhập, cách nhau bằng dấu cách hoặc phẩy (3k 5k 11k 22k 55k 130k · 2k3 · 1.2tr). <b>Đủ tổng của mức kế → tự NÂNG mức kế. Tụt dưới tổng mức hiện tại → tự HẠ về mức dưới.</b> Bao nhiêu mức tùy bạn, tối đa 10.</div>
<div id="mucRows"></div>
<button class="btn ghost" style="margin-top:10px;padding:8px 14px;font-size:13px" onclick="addMuc()">+ Thêm mức</button>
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
<div class="sub" style="margin-top:18px;font-weight:800;color:var(--ink)">CHỐT VẬN HÀNH</div>
<div class="tabs"><button id="vMo" class="on" onclick="pv('mo')">⚡ Luôn cược</button><button id="vCach" onclick="pv('cach')">🎯 Chỉ khi đủ lợi thế</button></div>
<div class="sub" id="vNote" style="margin-top:2px">LUÔN CƯỢC: bật auto dự đoán là auto đặt tiền mọi phiên (đúng yêu cầu "dự đoán phải cược"). CHỈ KHI ĐỦ LỢI THẾ: engine v37 tự bỏ phiên khi biên < 5.5%.</div>
<div class="row3" style="margin-top:12px">
<div><label>CHỐT MỨC (thanh cược / thang số dư)</label>
<div class="tabs" style="margin:0"><button id="cLock" class="on" onclick="pc('lock')">🔒 Giữ mức</button><button id="cBand" onclick="pc('band')">↕ Có biên</button><button id="cOff" onclick="pc('off')">Tắt chốt</button></div>
<div class="sub" id="cNote" style="margin-top:4px">Giữ mức: đã lên mức 2 là ở mức 2, không tụt về mức 1 giữa chuỗi.</div></div>
<div><label>BIÊN AN TOÀN (%)</label><input id="mucBien" inputmode="numeric" placeholder="70" value="70">
<div class="sub" style="margin-top:4px">Chỉ dùng khi chọn "Có biên": tụt dưới 70% mốc mức đang dùng mới hạ 1 bậc.</div></div>
<div><label>THUA MÀ CẦU VỪA ĐỔI CHIỀU</label>
<div class="tabs" style="margin:0"><button id="rfOn" onclick="prf(1)">↩ Về tay 1</button><button id="rfOff" class="on" onclick="prf(0)">↑ Gấp tiếp theo bảng</button></div>
<div class="sub" id="rfNote" style="margin-top:4px">Gấp tiếp: thua là đi đúng dãy bảng tay (2k→3k→7k→15k...) dù cầu vừa đổi chiều — cầu đảo liên tục vẫn gấp đều. Về tay 1: an toàn hơn nhưng cầu đảo liên tục thì không bao giờ gấp lên.</div></div>
<div><label>TỰ BẬT CƯỢC KHI VÀO GAME</label>
<div class="tabs" style="margin:0"><button id="tdOn" class="on" onclick="ptd(true)">Bật</button><button id="tdOff" onclick="ptd(false)">Tắt</button></div>
<div class="sub" style="margin-top:4px">Bật: đăng nhập game xong là vừa dự đoán vừa cược luôn, khỏi bấm BẮT ĐẦU.</div></div>
<div><label>CHỐT KHOÁ TỰ ĐỘNG (chốt lãi / dừng lỗ)</label>
<div class="tabs" style="margin:0"><button id="kaOn" class="on" onclick="pka(true)">🔐 Khoá cứng</button><button id="kaOff" onclick="pka(false)">⛔ Chỉ ngừng</button></div>
<div class="sub" id="kaNote" style="margin-top:4px">Khoá cứng: chạm CHỐT LÃI hoặc DỪNG LỖ là auto bị KHOÁ HẲN — không tự cược lại, bấm BẮT ĐẦU để mở khoá chạy ca mới.</div></div>
</div>
<button class="btn ghost" style="margin-top:14px" onclick="saveSet()"><svg class="ic"><use href="#i-save"/></svg> LƯU SETTING</button>
<div class="msg" id="sm"></div>
</div>

<div class="row" style="margin-bottom:16px">
<button class="btn green big" id="bGo" onclick="toggle(true)"><svg class="ic lg"><use href="#i-play"/></svg> BẮT ĐẦU</button>
<button class="btn red big" id="bStop" onclick="toggle(false)"><svg class="ic lg"><use href="#i-stop"/></svg> DỪNG</button>
</div>
</div>
<div id="colB" class="hide">
<div class="card">
<h3><svg class="ic lg"><use href="#i-hist"/></svg> Lịch sử dự đoán</h3>
<div style="overflow-x:auto"><table><thead><tr><th>PHIÊN</th><th>DỰ ĐOÁN</th><th>TIỀN</th><th>KẾT QUẢ</th><th>WIN/LOSE</th><th>L/L PHIÊN</th><th>TỔNG</th><th>GIỜ</th></tr></thead>
<tbody id="hist"><tr><td colspan="8" style="color:var(--muted)">chưa có lệnh nào</td></tr></tbody></table></div>
</div>
<div class="card"><h3><svg class="ic lg"><use href="#i-doc"/></svg> Nhật ký hệ thống</h3><div class="log" id="log">—</div></div>
</div>
</div>

</div>
</div>
<div id="toasts"></div>
<script>
var ban='hu', mode='gap', kl='bet', tt='sim', vt='mo', cm='lock', tdc=true, ka=true, rf=0, keyOk=false, timer=null, remain=null, myKey='', setLoadedBan=null, _plInit=false, lastNoti=null, notiOn=false;
try{notiOn=localStorage.getItem('pawtx_noti')==='1'}catch(e){}
// ── DARK / LIGHT THEME: theo máy lần đầu, chọn xong nhớ luôn ──
function applyTheme(t){document.body.className=t==='dark'?'dark':'';
var b=$('bTheme');if(b)b.textContent=t==='dark'?'☀️ Sáng':'🌙 Tối';
try{localStorage.setItem('pawtx_theme',t)}catch(e){}}
function toggleTheme(){applyTheme(document.body.classList.contains('dark')?'light':'dark')}
// ── THÔNG BÁO WIN/LOSE: báo ngoài trình duyệt khi ẩn tab + toast trong trang ──
function toggleNoti(){
if(!('Notification' in window)){toast('Trình duyệt này không hỗ trợ thông báo ngoài','bad');return}
if(!notiOn){
Notification.requestPermission().then(function(p){
if(p==='granted'){notiOn=true;try{localStorage.setItem('pawtx_noti','1')}catch(e){}
new Notification('PAW TX',{body:'Đã bật thông báo WIN/LOSE — sẽ báo ngay khi có kết quả ✅'});}
else toast('Bạn chưa cho phép thông báo trong trình duyệt','bad');
paintNoti();});}
else{notiOn=false;try{localStorage.setItem('pawtx_noti','0')}catch(e){}paintNoti();}}
function paintNoti(){var b=$('bNoti');if(!b)return;
b.className='btn '+(notiOn?'on':'ghost');b.innerHTML=notiOn?'🔔 ĐANG BÁO':'🔔 Thông báo';}
function flashEl(el,up){if(!el)return;el.classList.remove('flashUp','flashDown');void el.offsetWidth;
el.classList.add(up?'flashUp':'flashDown');setTimeout(function(){el.classList.remove('flashUp','flashDown')},950);}
function notifyBet(x){
var plus=x.win, txt=(plus?'🎉 WIN  +':'❌ LOSE  −')+(fmt(plus?Math.round(x.amount*0.98):x.amount))+'đ  ·  '+x.side;
toast(txt,plus?'good':'bad');
flashEl($('sPl'),plus);flashEl($('sBal'),plus);
if(notiOn&&document.hidden&&'Notification' in window&&Notification.permission==='granted'){
try{new Notification(plus?'PAW TX · WIN ✅':'PAW TX · LOSE ❌',{body:txt+'  (phiên '+x.sid+')'})}catch(e){}}}
function $(id){return document.getElementById(id)}
// ── NHỚ CẤU HÌNH KHI LOAD LẠI TRANG (localStorage) ──
function draftIds(){var a=['tp','sl','skipSau','base','mult','mt'];for(var i=1;i<=7;i++)a.push('c'+i);for(var j=0;j<6;j++)a.push('tMoc'+j,'tBase'+j,'tMult'+j,'tMt'+j);for(var k2=0;k2<10;k2++)a.push('muCua'+k2);return a}
function saveDraft(){try{var d={};draftIds().forEach(function(id){var e=$(id);if(e)d[id]=e.value});
localStorage.setItem('pawtx_draft_'+ban,JSON.stringify(d));
localStorage.setItem('pawtx_ban',ban);localStorage.setItem('pawtx_mode',mode);localStorage.setItem('pawtx_kl',kl);}catch(e){}}
function applyDraft(){var d=null;try{d=JSON.parse(localStorage.getItem('pawtx_draft_'+ban)||'null')}catch(e){}
if(!d)return;draftIds().forEach(function(id){var e=$(id);if(e&&d[id]!=null&&d[id]!=='')e.value=d[id]});}
function hasDraft(){try{return !!localStorage.getItem('pawtx_draft_'+ban)}catch(e){return false}}
function lsGet(k,def){try{return localStorage.getItem(k)||def}catch(e){return def}}
document.addEventListener('input',function(ev){if(ev.target&&ev.target.id)saveDraft()});
document.addEventListener('change',function(ev){if(ev.target&&ev.target.id)saveDraft()});
function toast(msg,cls){var d=document.createElement('div');d.className='toast '+(cls||'');d.textContent=msg;$('toasts').appendChild(d);setTimeout(function(){d.remove()},3400)}
function CST(){var m=document.cookie.match(/(?:^|; )ab_csrf=([^;]+)/);return m?m[1]:''}
async function post(url,body){var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF':CST()},body:JSON.stringify(body||{})});var j=await r.json();if(j&&j.ok)toast(j.thong_bao,'good');return j}
function pickBan(b){ban=b;setLoadedBan=null;try{localStorage.setItem('pawtx_ban',ban)}catch(e){}
$('bHu').className='ban'+(b==='hu'?' on':'');$('bMd5').className='ban'+(b==='md5'?' on':'');
$('gm').textContent='';refresh().then(function(){if($('panel').className.indexOf('hide')<0)loadSet()});}
function pm(m){mode=m;try{localStorage.setItem('pawtx_mode',mode)}catch(e){}$('mGap').className=m==='gap'?'on':'';$('mCus').className=m==='custom'?'on':'';$('mThang').className=m==='thang'?'on':'';$('mMuc').className=m==='muc'?'on':'';
$('boxGap').className=m==='gap'?'modeBox':'modeBox hide';$('boxCus').className=m==='custom'?'modeBox':'modeBox hide';$('boxThang').className=m==='thang'?'modeBox':'modeBox hide';$('boxMuc').className=m==='muc'?'modeBox':'modeBox hide';}
function pv(v){vt=v;try{localStorage.setItem('pawtx_vt',vt)}catch(e){}
$('vMo').className=v==='mo'?'on':'';$('vCach').className=v==='cach'?'on':'';
$('vNote').textContent=v==='mo'?'LUÔN CƯỢC: bật auto dự đoán là auto đặt tiền mọi phiên (đúng yêu cầu "dự đoán phải cược"). CHỈ KHI ĐỦ LỢI THẾ: engine v37 tự bỏ phiên khi biên < 3%.':'CHỈ KHI ĐỦ LỢI THẾ: engine v37 chỉ vào tiền khi lợi thế ≥3% + ≥1 mô hình kiểm chứng cùng phía + đồng thuận ≥55%. Phiên nào không đủ sẽ BỎ — đó là chủ đích.';}
function pc(c){cm=c;try{localStorage.setItem('pawtx_cm',cm)}catch(e){}
$('cLock').className=c==='lock'?'on':'';$('cBand').className=c==='band'?'on':'';$('cOff').className=c==='off'?'on':'';
$('cNote').textContent=c==='lock'?'Giữ mức: đã lên mức 2 là ở mức 2, không tụt về mức 1 giữa chuỗi.':(c==='band'?'Có biên: chỉ hạ 1 bậc khi số dư tụt dưới biên an toàn.':'Tắt chốt: hạ ngay khi số dư không đủ mức đang dùng (dễ nhảy loạn như bản cũ).');}
function prf(v){rf=v;$('rfOn').className=v?'on':'';$('rfOff').className=v?'':'on';
$('rfNote').textContent=v?'Về tay 1: thua mà cầu vừa đổi chiều là quay về tay 1 — an toàn hơn, nhưng cầu đảo liên tục thì không bao giờ gấp lên.':'Gấp tiếp: thua là đi đúng dãy bảng tay (2k→3k→7k→15k...) dù cầu vừa đổi chiều.';}
function ptd(v){tdc=!!v;try{localStorage.setItem('pawtx_tdc',v?'1':'0')}catch(e){}
$('tdOn').className=tdc?'on':'';$('tdOff').className=tdc?'':'on';}
function pka(v){ka=!!v;try{localStorage.setItem('pawtx_ka',v?'1':'0')}catch(e){}
$('kaOn').className=ka?'on':'';$('kaOff').className=ka?'':'on';
$('kaNote').textContent=ka?'Khoá cứng: chạm CHỐT LÃI hoặc DỪNG LỖ là auto bị KHOÁ HẲN — không tự cược lại, bấm BẮT ĐẦU để mở khoá chạy ca mới.':'Chỉ ngừng: chạm chốt lãi/dừng lỗ thì ngừng cược như bản cũ (auto dự đoán vẫn chạy, tự bật lại khi đủ vốn).';}
function pk(k){kl=k;try{localStorage.setItem('pawtx_kl',kl)}catch(e){}$('kB').className=k==='bet'?'on':'';$('kK').className=k==='ken'?'on':'';$('kS').className=k==='skip'?'on':'';
$('boxSkip').className=k==='skip'?'modeBox':'modeBox hide';$('boxKen').className=k==='ken'?'modeBox':'modeBox hide';}
function fmt(n){return n==null?'—':Number(n).toLocaleString('vi-VN')}
// ── NỔ HŨ (bàn HŨ: 111 / 666) — overlay chúc mừng riêng, sặc sỡ ──
var seenNohu={}, nohuInit=false;
function showNohu(x){
var d=(x.dices||[]).join(' - ');
var ov=document.createElement('div');ov.className='nohuOv';
ov.innerHTML='<div class="nb"></div><div class="nohuBox"><div class="emo">🎊 ✨ 💥 ✨ 🎊</div><h1>NỔ HŨ!</h1><p>💥 Phiên '+x.sid+' · xúc xắc '+d+' · tổng '+x.point+'<br>🎉 CHÚC MỪNG NỔ HŨ! 🎉</p></div>';
document.body.appendChild(ov);
setTimeout(function(){ov.remove()},7000);
toast('💥 NỔ HŨ! Phiên '+x.sid+' ra '+d+' — chúc mừng nổ hũ! 🎉','good');}
// ── THANG CƯỢC ──
function bacRow(i,lv){
var moc=i===0?'<input value="0" disabled>':'<input id="tMoc'+i+'" placeholder="100k" inputmode="numeric" value="'+(lv&&lv.moc?lv.moc:'')+'">';
var base='<input id="tBase'+i+'" placeholder="10k" inputmode="numeric" value="'+(lv&&lv.base?lv.base:'')+'">';
var mult='<input id="tMult'+i+'" placeholder="2" inputmode="decimal" value="'+(lv&&lv.mult?lv.mult:'')+'">';
var mt='<input id="tMt'+i+'" placeholder="6" inputmode="numeric" value="'+(lv&&lv.max_tay?lv.max_tay:'')+'">';
var tot='<div style="font-size:11.5px;font-weight:800;color:#1e3a8a;padding:8px 2px" id="tTot'+i+'">tổng: —</div>';
return '<div class="row4" style="margin-bottom:8px"><div><label>BẬC '+(i+1)+' — MỐC SỐ DƯ TỪ'+(i===0?' 0Đ (KHỞI ĐẦU)':'')+'</label>'+moc+'</div><div><label>TIỀN TAY 1</label>'+base+'</div><div><label>HỆ SỐ</label>'+mult+'</div><div><label>SỐ TAY</label>'+mt+'</div></div>'+tot;}
var thN=0;
function renderThang(lvs){
lvs=lvs||[];thN=Math.max(4,(lvs.length||0));var h='';
for(var i=0;i<thN;i++){h+=bacRow(i,lvs[i]);}
$('thRows').innerHTML=h;
for(var j=0;j<thN;j++){['tMoc','tBase','tMult','tMt'].forEach(function(p){var e=$(p+j);if(e)e.addEventListener('input',function(){thTotals();saveDraft();})});}
thTotals();}
function addBac(){
if(thN>=6){toast('Tối đa 6 bậc cược rồi — dùng bậc nào điền bậc đó','bad');return}
thN++;var e=document.createElement('div');e.innerHTML=bacRow(thN-1,null);
$('thRows').appendChild(e);
['tMoc','tBase','tMult','tMt'].forEach(function(p){var el=$(p+(thN-1));if(el)el.addEventListener('input',function(){thTotals();saveDraft();})});
thTotals();saveDraft();toast('Đã thêm bậc '+thN+' — điền mốc số dư + tiền tay 1','good')}
function ladder(base,mult,n){var out=[],v=Number(base)||0;for(var i=0;i<n;i++){out.push(Math.max(1000,Math.floor(v/1000)*1000));v*=Number(mult)||2;}return out;}
function thTotals(){
for(var i=0;i<6;i++){var b=$('tBase'+i);var t=$('tTot'+i);if(!b||!t)continue;
if(!b.value.trim()){t.textContent='bậc trống — không dùng';continue}
var m=parseFloat(($('tMult'+i)||{}).value||'2')||2;var n=parseInt(($('tMt'+i)||{}).value||'6',10)||6;
var p=ladder(b.value.replace(/[.,]/g,''),m,n);var s=p.reduce(function(a,c){return a+c},0);
t.textContent='tổng vốn đi đủ '+n+' tay: '+s.toLocaleString('vi-VN')+'đ';}}
// ── THANH CƯỚC THÔNG MINH ──
var mucN=0;
function mucRow(i,mv){
var cua=(mv&&mv.bets&&mv.bets.length)?mv.bets.join(' '):'';
return '<div style="border:2px solid var(--line);border-radius:12px;padding:10px 12px;margin-bottom:8px;background:#fafafa">'
+'<label>MỨC '+(i+1)+' — BẢNG TAY CƯỢC (cách nhau dấu cách hoặc phẩy)</label>'
+'<input id="muCua'+i+'" placeholder="3k 5k 11k 22k 55k 130k" value="'+cua+'">'
+'<div style="font-size:11.5px;font-weight:800;color:#1e3a8a;padding:6px 2px" id="muTot'+i+'">tổng: —</div></div>';}
function muTotals(){
for(var i=0;i<mucN;i++){var c=$('muCua'+i),t=$('muTot'+i);if(!c||!t)continue;
if(!c.value.trim()){t.textContent='mức trống — không dùng';continue}
var parts=c.value.replace(/,/g,' ').split(/\\s+/).filter(function(x){return x!==''});
var s=0,bad=false;
for(var j=0;j<parts.length;j++){var v=mucMoney(parts[j]);if(v==null){bad=true;break}s+=v;}
t.textContent=bad?'⚠ có tay không hiểu — viết kiểu 3k · 2k3 · 1.2tr':('tổng: '+s.toLocaleString('vi-VN')+'đ — đủ tổng mức kế là tự nâng');}}
function mucMoney(x){
x=String(x).trim().toLowerCase();
var m=x.match(/^([0-9]+(?:\\.[0-9]+)?)\\s*(k[0-9]?|tr|triệu|)$/);
if(!m)return null;
var n=parseFloat(m[1]);if(isNaN(n))return null;
var suf=m[2]||'';
if(suf==='tr'||suf==='triệu')return Math.round(n*1000000);
if(suf==='k')return Math.round(n*1000);
if(/^k[0-9]$/.test(suf))return Math.round(n*1000)+parseInt(suf.slice(1),10)*100;
return Math.round(n);}
function renderMuc(lvs){
lvs=lvs||[];mucN=Math.max(2,(lvs.length||0));var h='';
for(var i=0;i<mucN;i++){h+=mucRow(i,lvs[i]);}
$('mucRows').innerHTML=h;
for(var j=0;j<mucN;j++){var e=$('muCua'+j);if(e)e.addEventListener('input',function(){muTotals();saveDraft();});}
muTotals();}
function addMuc(){
if(mucN>=10){toast('Tối đa 10 mức cược','bad');return}
mucN++;var e=document.createElement('div');e.innerHTML=mucRow(mucN-1,null);
$('mucRows').appendChild(e);
var c=$('muCua'+(mucN-1));if(c)c.addEventListener('input',function(){muTotals();saveDraft();});
muTotals();saveDraft();toast('Đã thêm mức '+(mucN)+' — điền bảng tay cho mức này','good')}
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
async function doLogout(){try{await fetch('/ab/logout',{method:'POST',headers:{'X-CSRF':CST(),'Content-Type':'application/json'},body:'{}'})}catch(e){};location.href='/';}
async function loadInfo(){
var j=await (await fetch('/ab/keyinfo')).json();
if(j.key){keyOk=true;myKey=j.key;showService();remain=j.con_lai_giay;cd();
if(j.loi){$('keyTxt').textContent='KEY LỖI: '+j.loi;$('keyChip').className='chip warn';}
refresh();}
}
async function gameLogin(useSaved){
var m=$('gm'),gcard=$('gLogin');
var btns=gcard?gcard.querySelectorAll('.btn'):[];
btns.forEach(function(b){b.disabled=true});
gcard.className='card logging';                          // hiệu ứng: card rung sáng khi đang vào game
m.className='msg';m.innerHTML='<span class="spinner dark"></span> Đang đăng nhập vào game'+(useSaved?' bằng tk đã lưu':'')+'<span style="animation:blink 1s infinite">...</span>';
var body={ban:ban};
if(useSaved){body.use_saved=true;}else{body.user=$('gu').value.trim();body.pw=$('gp').value;}
try{
var j=await post('/ab/game_login',body);
if(j.ok){m.className='msg good';m.innerHTML='✅ '+j.thong_bao+' — chào <b>'+(j.nick||'')+'</b> 🎉';
$('savedInfo').className='';$('savedNick').textContent=j.nick||'';$('btnSaved').classList.remove('hide');
$('panel').className='';$('colB').className='';loadSet();refresh();startPoll();}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';}
}catch(e){m.className='msg bad';m.textContent='Lỗi kết nối: '+e;}
btns.forEach(function(b){b.disabled=false});
gcard.className='card';}
function ptt(t){tt=t;try{localStorage.setItem('pawtx_tt',tt)}catch(e){}
$('ttSim').className=tt==='sim'?'on':'';$('ttReal').className=tt==='real'?'on':'';
$('ttNote').textContent=tt==='sim'?'Mô phỏng: auto chạy ĐỦ logic + tự học, ghi sổ ảo theo kết quả thật — không gửi lệnh vào game, không mất đồng nào. Chọn TIỀN THẬT khi đã tin chế độ của mình.':'💰 TIỀN THẬT: mỗi lệnh do auto đặt là tiền thật trong tài khoản game. Chốt lãi / dừng lỗ vẫn tự chặn. Hãy chắc chắn bạn đã thử mô phỏng trước.';}
async function forgetGame(){
if(!confirm('Xóa tk game đã lưu của bàn này? Auto đang chạy sẽ dừng.'))return;
var j=await post('/ab/forget',{ban:ban});
if(j.ok){$('savedInfo').className='hide';$('btnSaved').classList.add('hide');$('panel').className='hide';$('colB').className='hide';$('gm').textContent='Đã xóa — nhập lại tk game nhé';}}
async function loadSet(){
var j=await (await fetch('/ab/settings?ban='+ban)).json();
$('setBadge').className=j.ok&&j.saved?'badge':'badge hide';
if(!j.ok){applyDraft();return;}
if(!j.saved&&hasDraft()){applyDraft();return;}   // server chưa lưu gì → giữ bản nháp đang gõ
var s=j.settings;mode=s.mode;pm(mode);kl=s.ky_luat||'bet';pk(kl);tt=s.thuc_te||'sim';ptt(tt);
vt=s.vao_tien||'mo';pv(vt);cm=s.chot_muc||'lock';pc(cm);tdc=(s.tu_dong_cuoc===undefined?true:!!s.tu_dong_cuoc);ptd(tdc);rf=(s.reset_flip===undefined?0:(s.reset_flip?1:0));prf(rf);ka=(s.khoa_auto===undefined?true:!!s.khoa_auto);pka(ka);
$('mucBien').value=s.muc_bien||70;
$('skipSau').value=s.skip_sau||2;
$('tp').value=s.chot_lai?s.chot_lai:'';$('sl').value=s.chot_lo?s.chot_lo:'';
if(mode==='gap'){$('base').value=s.base;$('mult').value=s.mult;$('mt').value=s.max_tay;}
else if(mode==='thang'){renderThang(s.thang||[]);}
else if(mode==='muc'){renderMuc(s.muc||[]);}
else for(var i=0;i<7;i++){var e=$('c'+(i+1));if(e)e.value=s.custom&&s.custom[i]!=null?s.custom[i]:'';}
applyDraft();}
async function saveSet(){
var m=$('sm');m.className='msg';m.textContent='Đang lưu...';
var body={ban:ban,mode:mode,chot_lai:$('tp').value,chot_lo:$('sl').value,ky_luat:kl,skip_sau:$('skipSau').value||2,thuc_te:tt,
vao_tien:vt,chot_muc:cm,muc_bien:($('mucBien').value||70),tu_dong_cuoc:tdc,reset_flip:!!rf,khoa_auto:ka};
if(mode==='gap'){body.base=$('base').value;body.mult=$('mult').value;body.max_tay=$('mt').value;}
else if(mode==='thang'){body.thang=[];for(var i=0;i<6;i++){var b=$('tBase'+i);if(b&&b.value.trim()!=='')body.thang.push({moc:i===0?'0':(($('tMoc'+i)||{}).value||'0'),base:b.value,mult:($('tMult'+i)||{}).value||'2',max_tay:($('tMt'+i)||{}).value||'6'});}
if(!body.thang.length){m.className='msg bad';m.textContent='Thang cược cần ít nhất bậc 1 có tiền tay 1';return}}
else if(mode==='muc'){body.muc=[];for(var i3=0;i3<mucN;i3++){var c3=$('muCua'+i3);if(c3&&c3.value.trim()!=='')body.muc.push({cua:c3.value.trim()});}
if(!body.muc.length){m.className='msg bad';m.textContent='Thanh cược cần ít nhất 1 mức có bảng tay';return}}
else{body.custom=[];for(var i2=0;i2<7;i2++){var e=$('c'+(i2+1));if(e&&e.value.trim()!=='')body.custom.push(e.value.trim());}}
var j=await post('/ab/settings',body);
if(j.ok){m.className='msg good';m.textContent='✅ '+j.thong_bao+' — lưu luôn vào server';$('setBadge').className='badge';}
else{m.className='msg bad';m.textContent=j.thong_bao;}}
async function toggle(on){
if(on){var b=$('bGo');b.disabled=true;}
var j=await post(on?'/ab/start':'/ab/stop',{ban:ban});
if(!j.ok)toast('❌ '+j.thong_bao,'bad');
$('bGo').disabled=false;
refresh();}
var _pc=null;
function renderPred(j){                                    // dự đoán hiện ở MỌI trạng thái: chưa login game, đã login, đang cược
var p=j.pred, tk=p&&p.take;
_pc=$('predCard');if(_pc)_pc.className=(j.running&&tk)?'card glow':'card';
$('pSide').textContent=p?(tk?p.side:(p.che_do==='NGHỈ NGUỘI'?'NGHỈ':(p.che_do==='WARMUP'?'...':'BỎ'))):'—';
$('pSide').style.color=tk?(p.side==='TAI'?'#b91c1c':'#1d4ed8'):'#9ca3af';
$('pConf').textContent=tk?((p.conf!=null?(p.conf+'% tự đo'):'đang tự đo...')):'—';
$('pMode').textContent=j.paused?'SKIP':(p?p.che_do:(j.pred_reason?'CHỜ':'--'));
$('pKlTxt').textContent=!j.logged?'Dự đoán tự do · chưa bật cược':(j.paused?'Đang SKIP · chờ dự đoán đúng':(j.ky_luat==='skip'?'Auto skip · gãy '+j.skip_sau+' tay':(j.ky_luat==='ken'?'Kén lệnh · chỉ đánh khi có cầu':'Auto cược · luôn đánh phiên kế')));
$('pSid').textContent='phiên '+(j.pred_sid||'--');
$('pGoc').textContent=(j.paused&&j.shadow?('bóng đang đi: '+j.shadow.side+' — '):'')+(p?p.goc:((j.pred_reason||'đang chờ dữ liệu...')+(j.so_phien!=null?(' · đã thu thập '+j.so_phien+' phiên'):'')));
var _en=$('pEng');
if(_en){if(p&&p.edge!=null){_en.textContent='ENGINE v37 · lợi thế '+(p.edge*100).toFixed(1)+'% · đồng thuận '+Math.round((p.agree||0)*100)+'% · '+p.valid+' mô hình kiểm chứng · '+p.regime+' · p TÀI '+(p.p_tai||50).toFixed(1)+'% (thô '+(p.p_raw||50).toFixed(1)+'% · T='+(p.calib_T||1)+') · '+(p.models||0)+' mô hình · đã nạp '+(j.n_phien!=null?j.n_phien:(j.so_phien!=null?j.so_phien:'?'))+' phiên';}else{_en.textContent='';}}
var _sa=j.sig_acc||{};var _sat=Object.keys(_sa).map(function(k){return k+' '+Math.round(_sa[k]*100)+'%'}).join(' · ');
$('pSig').textContent=_sat?('🎯 TỰ HỌC (độ chính xác thật của từng tín hiệu): '+_sat):'';
var _tt=$('pTT');
if(j.logged){_tt.className='pill';_tt.textContent=j.thuc_te==='sim'?'🧪 MÔ PHỎNG':'💰 TIỀN THẬT';
_tt.style.borderColor=j.thuc_te==='sim'?'#d97706':'#059669';_tt.style.color=j.thuc_te==='sim'?'#b45309':'#047857';_tt.style.background=j.thuc_te==='sim'?'#fffbeb':'#ecfdf5';}
else _tt.className='pill hide';
$('pStake').textContent=j.logged?('Tiền tay kế: '+(j.stake_next?fmt(j.stake_next):'—')+(j.tay?' · tay '+j.tay+'/'+j.so_tay:'')+(j.mode==='thang'&&j.plan_tong?' · tổng ladder '+fmt(j.plan_tong):'')):'Tiền tay kế: — (chưa bật cược)';
}
async function refresh(){
var j=await (await fetch('/ab/status?ban='+ban)).json();
if(!j.ok)return;
if(j.v)$('vTag').textContent=j.v;                        // phiên bản code đang chạy trên server
renderPred(j);                                            // dự đoán TỰ ĐỘNG: hiện ở mọi trạng thái
if(!j.logged){
if(j.logs&&!_plInit){_plInit=true;$('log').innerHTML=j.logs.map(function(x){return '<div><b>'+x.ts+'</b>'+x.msg+'</div>'}).join('');}
if(j.saved){$('service').className='';$('savedInfo').className='';$('savedNick').textContent=j.saved_nick||'';
$('btnSaved').classList.remove('hide');
$('gm').className='msg good';$('gm').textContent='Có tk game đã lưu '+(j.saved_nick||'')+' — bấm Dùng tk đã lưu hoặc BẮT ĐẦU là tự đăng nhập lại.';
$('panel').className='';$('colB').className='';
if(setLoadedBan!==ban){setLoadedBan=ban;loadSet();}}
return;}
$('panel').className='';$('colB').className='';                                  // reload trang mà auto vẫn chạy → hiện lại panel để bấm DỪNG
if(setLoadedBan!==ban){setLoadedBan=ban;loadSet();}       // nạp setting đã lưu đúng 1 lần, không đè lúc đang gõ
$('sNick').textContent=j.nick||'—';
$('sBal').textContent=fmt(j.balance);
var pl=j.pl||0;$('sPl').textContent=(pl>=0?'+':'')+fmt(pl);$('sPl').style.color=pl>=0?'#065f46':'#b91c1c';
$('sCnt').textContent=j.n_bets+' · '+j.n_wins+'/'+j.n_losses;
$('savedInfo').className='';$('savedNick').textContent=j.nick||$('savedNick').textContent;
$('btnSaved').classList.remove('hide');
if(j.locked){$('advBar').className='adv on';
$('advTxt').innerHTML='🔐 <span class="hl">AUTO ĐANG BỊ KHOÁ</span> (chốt khoá tự động) — tổng L/L '+(pl>=0?'+':'')+fmt(pl)+'đ · bấm <span class="hl">BẮT ĐẦU</span> để MỞ KHOÁ và chạy ca mới';}
else if(j.mode==='thang'&&j.bac){$('advBar').className='adv on';
$('advTxt').innerHTML='BẬC CƯỢC HIỆN TẠI: <span class="hl">#'+j.bac+' · từ '+fmt(j.bac_moc||0)+'đ</span> Tổng vốn đi đủ <span class="hl">'+j.so_tay+' tay</span> ở bậc này: <span class="hl">'+fmt(j.plan_tong)+'đ</span>';}
else if(j.mode==='muc'&&j.bac){$('advBar').className='adv on';
$('advTxt').innerHTML='⚡ MỨC CƯỚC HIỆN TẠI: <span class="hl">#'+j.bac+' · tổng '+fmt(j.bac_moc||0)+'đ</span> Bảng tay đủ <span class="hl">'+j.so_tay+' tay</span>: <span class="hl">'+fmt(j.plan_tong)+'đ</span> — '+(j.chot_muc==='lock'?'<span class="hl">🔒 ĐANG CHỐT MỨC</span> (không tụt giữa chuỗi, đủ tổng mức kế là nâng)':(j.chot_muc==='band'?'có biên '+j.muc_bien+'%: đủ tổng mức kế là nâng, tụt dưới biên mới hạ 1 bậc':'chốt tắt: tự lên/xuống theo số dư'))+' · mức cao nhất đã chạm: #'+(j.lv_hi||j.bac);}
else $('advBar').className='adv';
$('bGo').textContent='';$('bGo').insertAdjacentHTML('beforeend','<svg class="ic lg"><use href="#i-play"/></svg> '+(j.betting?'ĐANG CƯỢC':'BẮT ĐẦU')+(j.thuc_te==='sim'?' 🧪':' 💰'));
$('bGo').className=j.betting?'btn big':'btn green big';
$('bStop').disabled=!j.betting;
_pc=$('predCard');if(_pc)_pc.className=j.running?'card glow':'card';
if(remain==null&&j.con_lai_giay!=null){remain=j.con_lai_giay}
var h=j.history||[];
if(h.length&&h[0].sid!=null&&h[0].sid!==lastNoti){if(lastNoti!==null)notifyBet(h[0]);lastNoti=h[0].sid;}
$('hist').innerHTML=h.length?h.map(function(x){
return '<tr><td>'+x.sid+'</td><td><b style="color:'+(x.side==='TAI'?'#b91c1c':'#1d4ed8')+'">'+x.side+'</b></td><td>'+fmt(x.amount)+'</td><td><b style="color:'+(x.kq==='TAI'?'#b91c1c':'#1d4ed8')+'">'+x.kq+'</b></td><td class="'+(x.win?'w':'l')+'">'+(x.win?'WIN':'LOSE')+'</td><td class="'+(x.win?'w':'l')+'">'+(x.win?'+':'')+fmt(x.amount*(x.win?0.98:0)-(x.win?0:x.amount))+'</td><td class="'+(x.pl>=0?'w':'l')+'">'+(x.pl>=0?'+':'')+fmt(x.pl)+'</td><td>'+x.ts+'</td></tr>'
}).join(''):'<tr><td colspan="8" style="color:var(--muted)">chưa có lệnh nào</td></tr>';
var lg=j.logs||[];$('log').innerHTML=lg.length?lg.map(function(x){return '<div><b>'+x.ts+'</b>'+x.msg+'</div>'}).join(''):'—';
(j.nohu||[]).forEach(function(x){if(x&&x.sid!=null){if(!nohuInit){seenNohu[x.sid]=1;return}
if(!seenNohu[x.sid]){seenNohu[x.sid]=1;showNohu(x);}}});
nohuInit=true;
}
function startPoll(){if(timer)clearInterval(timer);timer=setInterval(refresh,2000);refresh();}
// ── KHỞI ĐỘNG: khôi phục bàn + chế độ + cấu hình trước đó ngay khi mở trang ──
(function init(){
$('bHu').className='ban'+(ban==='hu'?' on':'');$('bMd5').className='ban'+(ban==='md5'?' on':'');
var m0=lsGet('pawtx_mode','gap'),k0=lsGet('pawtx_kl','bet'),t0=lsGet('pawtx_tt','sim'),
v0=lsGet('pawtx_vt','mo'),c0=lsGet('pawtx_cm','lock'),d0=lsGet('pawtx_tdc','1'),ka0=lsGet('pawtx_ka','1');
if(['gap','custom','thang','muc'].indexOf(m0)>=0)mode=m0;
if(['bet','ken','skip'].indexOf(k0)>=0)kl=k0;
if(['sim','real'].indexOf(t0)>=0)tt=t0;
if(['mo','cach'].indexOf(v0)>=0)vt=v0;
if(['lock','band','off'].indexOf(c0)>=0)cm=c0;
tdc=(d0!=='0');
ka=(ka0!=='0');
ptt(tt);pv(vt);pc(cm);ptd(tdc);pka(ka);
pm(mode);pk(kl);
if(mode==='thang')renderThang([]);
if(mode==='muc')renderMuc([]);
applyDraft();
loadInfo();
paintNoti();
applyTheme(lsGet('pawtx_theme', null)||(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
})();
// tắt màn hình load khi trang sẵn sàng (tối thiểu hiển thị 0.9s cho mượt)
window.addEventListener('load',function(){setTimeout(function(){var p=document.getElementById('pre');if(p)p.className='off';setTimeout(function(){var q=document.getElementById('pre');if(q&&q.parentNode)q.parentNode.removeChild(q)},600)},900)});
// CHỐNG BẤM LỜI: chặn chuột phải + F12/DevTools/U (lớp chắn sơ — bảo mật thật nằm ở server: pass hash pbkdf2, cookie HttpOnly, rate-limit, CSRF theo Origin)
document.addEventListener('contextmenu',function(e){e.preventDefault()});
document.addEventListener('keydown',function(e){var k=(e.key||'').toUpperCase();
if(k==='F12'||(e.ctrlKey&&e.shiftKey&&(k==='I'||k==='J'||k==='C'))||(e.ctrlKey&&k==='U'))e.preventDefault()});
</script>
</body></html>"""

@app.route("/tool", methods=["GET"])
def ab_tool():
    if not ab_get_user():
        return redirect("/")
    return Response(AB_TOOL_HTML, mimetype="text/html")

_ab_users_load()                                          # nạp user ngay khi boot
_keys_load()                                              # nạp key store ngay khi boot
_adm_audit_load()                                         # nạp sổ kiểm soát admin ngay khi boot

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True)
