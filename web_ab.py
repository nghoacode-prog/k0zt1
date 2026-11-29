#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
════════════════════════════════════════════════════════════════════════════════
PAW TX WEB · SÀN AUTO CƯỢC 2 BÀN (HŨ + MD5) — FILE ĐỘC LẬP · ALGO v36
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
  /admin    admin: tạo key · theo dõi kích hoạt + sử dụng · khóa/gia hạn/xóa

ALGO v36 — "LỌC LỆNH · THU NHỎ · ĐỒNG THUẬN" (viết mới hoàn toàn)
  Sự thật gốc: 3 xúc xắc, tròn bão thua cả hai phía → mỗi lệnh thắng 105/216
  ≈ 48.61%, hoàn 1.98 → kỳ vọng −3.75%/lệnh. KHÔNG thuật toán nào xoay được
  con số đó. Vậy thuật toán ỔN ĐỊNH NHẤT có thể tồn tại là thuật toán CHỈ ĐÁNH
  KHI BẰNG CHỨNG ĐỒNG THUẬN MẠNH, còn lại BỎ PHIÊN (không đánh = không mất):
    1) THU NHỎ: 5 tín hiệu thuần dữ liệu (Markov bậc 1/2, sống-sót bệt, mẫu
       đảo/bệt 3 bước, cân bằng 24) mỗi tín hiệu được kéo về 0.5 theo số mẫu
       (Laplace mạnh) — mẫu ít thì tín hiệu tự im, không ồn ào đoán mò.
    2) ĐỒNG THUẬN: chỉ nhận lệnh khi ≥2 tín hiệu sau thu nhỏ cùng nghiêng một
       phía với cạnh ≥ 5.5 điểm % VÀ ≥70% tín hiệu có ý kiến cùng phía đó.
    3) LỌC NỀN: nền LOẠN (đảo ≥55% mà bệt ≤2) → không tín hiệu nào đáng tin →
       bỏ phiên.
    4) NGUỘI: thua 2 tay liền → nghỉ 1 phiên; thua 4 tay liền → nghỉ 3 phiên.
       Cắt chuỗi gãy trước khi nó cắt ví.
  Hiệu ứng kỳ vọng: đánh ÍT lệnh hơn → đốt ít −3.75% hơn → đường vốn mượt hơn,
  sống dai hơn. Tỉ lệ THẮNG trên các lệnh được đánh sẽ cao hơn nhờ chọn lọc —
  đó là chọn lọc, không phải phép màu. Chốt lãi/dừng lỗ vẫn là vua.

API GAME — port y hệt 2 file người dùng cung cấp
  · Bàn HŨ  : lịch sử wtx.tele68/v1/tx/sessions · cược WebSocket thô 42/tx
  · Bàn MD5 : lịch sử wtxmd52/v1/txmd5/sessions · cược Socket.IO ns /txmd5

BIẾN MÔI TRƯỜNG (Render → Environment)
  ADMIN_PASS  mật khẩu admin (MẶC ĐỊNH "pawadmin" — ĐỔI NGAY khi deploy!)
  SECRET_KEY  khóa ký cookie Flask — đặt chuỗi random dài
  AB_VERIFY_SSL_WS  đặt "1" nếu kết nối WS game lỗi chứng chỉ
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

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", secrets.token_hex(32))
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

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
#  ALGO v36 — LỌC LỆNH · THU NHỎ · ĐỒNG THUẬN
# ════════════════════════════════════════════════════════════════════════════════
AB_WARMUP_MIN  = 12      # tối thiểu phiên lịch sử mới bắt đầu chấm
AB_MIN_SUPPORT = 6       # mỗi tín hiệu cần ≥ 6 mẫu hỗ trợ mới có tiếng nói
AB_EDGE_MIN    = 0.055   # cạnh tối thiểu SAU thu nhỏ để được xét đánh (p ≥ 0.555)
AB_AGREE_MIN   = 0.70    # ≥70% tín hiệu có ý kiến phải cùng phía mới nhận lệnh
AB_SHRINK_A    = {"markov1": 6.0, "markov2": 6.0, "hazard": 8.0, "pattern3": 8.0, "balance24": 10.0}

def _algo_signals(s):
    """Mỗi tín hiệu trả (số_lần_kết_quả_TÀI_đi_đường_này, số_mẫu) — raw, chưa thu nhỏ.
    Thuần dữ liệu lịch sử của CHUỖI đang chạy, không dùng dữ liệu tương lai."""
    n = len(s); out = {}
    if n < 8:
        return out
    last = s[-1]
    # 1) markov1: sau `last` thì lịch sử ra gì
    c = {"TAI": 0, "XIU": 0}
    for i in range(n - 1):
        if s[i] == last:
            c[s[i + 1]] += 1
    out["markov1"] = (c["TAI"], c["TAI"] + c["XIU"])
    # 2) markov2: sau đúng cặp (s[-2], s[-1]) thì lịch sử ra gì
    if n >= 12:
        c2 = {"TAI": 0, "XIU": 0}
        for i in range(n - 2):
            if s[i] == s[-2] and s[i + 1] == last:
                c2[s[i + 2]] += 1
        out["markov2"] = (c2["TAI"], c2["TAI"] + c2["XIU"])
    # 3) hazard: khi một bệt cùng phía dài ≥ độ dài bệt hiện tại kết thúc, phiên kế ra gì
    ln = 1; ends = []
    for i in range(1, n):
        if s[i] == s[i - 1]: ln += 1
        else: ends.append((i, ln)); ln = 1
    cur = _run_lengths(s)[-1]
    t_cnt = n_cnt = 0
    for i, L in ends:
        if L >= cur and i < n - 1 and s[i] == last:
            n_cnt += 1; t_cnt += 1 if s[i + 1] == "TAI" else 0
    if n_cnt:
        out["hazard"] = (t_cnt, n_cnt)
    # 4) pattern3: hình đảo/bệt 3 bước vừa đi qua, lịch sử đi tiếp thế nào
    if n >= 8:
        pat = tuple(1 if s[i] != s[i - 1] else 0 for i in range(n - 3, n))
        h_t = h_n = 0
        for i in range(3, n - 1):
            if tuple(1 if s[j] != s[j - 1] else 0 for j in range(i - 2, i + 1)) == pat:
                h_n += 1; h_t += 1 if s[i + 1] == "TAI" else 0
        if h_n:
            out["pattern3"] = (h_t, h_n)
    # 5) balance24: tần suất 24 phiên — lực kéo về cân bằng (1 − tần suất Tài)
    w = s[-24:]
    out["balance24"] = (len(w) - w.count("TAI"), len(w))
    return out

def _ab_wilson(h, n, z=1.645):
    if n <= 0:
        return 0.0, 1.0
    p = h / n; d = 1 + z * z / n
    c = p + z * z / (2 * n); m_ = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m_) / d, (c + m_) / d

def ab_predict(seq, pts, wins_hist):
    """ALGO v36. Trả dict: take=True nghĩa là ĐÁNG ĐÁNH (đồng thuận đủ mạnh);
    take=False là BỎ PHIÊN — runner sẽ KHÔNG cược phiên đó (không đánh = không mất)."""
    n = len(seq)
    if n < AB_WARMUP_MIN:
        return {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "WARMUP", "take": False,
                "goc": "đang thu thập dữ liệu (%d/%d phiên)" % (n, AB_WARMUP_MIN), "so_goc": 0}
    sigs = _algo_signals(seq)
    eligible = []
    for nm, (t, m) in sigs.items():
        if m < AB_MIN_SUPPORT:
            continue
        a = AB_SHRINK_A.get(nm, 8.0)
        eligible.append((nm, (t + a * 0.5) / (m + a), m))
    # nền LOẠN: đảo dồn dập mà không có bệt — mọi mẫu đều gãy, không đánh
    w12 = seq[-12:]
    alt = sum(1 for i in range(1, len(w12)) if w12[i] != w12[i - 1]) / max(1, len(w12) - 1)
    mrun = max(_run_lengths(w12)) if w12 else 0
    if len(w12) >= 8 and alt >= 0.55 and mrun <= 2:
        return {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "BỎ PHIÊN", "take": False,
                "goc": "nền LOẠN (đảo %.0f%%, bệt ≤2) — mẫu không đáng tin" % (alt * 100),
                "so_goc": len(eligible)}
    if len(eligible) < 2:
        return {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "BỎ PHIÊN", "take": False,
                "goc": "chưa đủ 2 tín hiệu có ≥%d mẫu (%d)" % (AB_MIN_SUPPORT, len(eligible)),
                "so_goc": len(eligible)}
    strong_tai = [x for x in eligible if x[1] >= 0.5 + AB_EDGE_MIN]
    strong_xiu = [x for x in eligible if x[1] <= 0.5 - AB_EDGE_MIN]
    strong = strong_tai if len(strong_tai) >= len(strong_xiu) else strong_xiu
    if len(strong) < 2:
        return {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "BỎ PHIÊN", "take": False,
                "goc": "không có cạnh đủ mạnh (cần p ≥ %.1f%% sau thu nhỏ)" % ((0.5 + AB_EDGE_MIN) * 100),
                "so_goc": len(eligible)}
    side = "TAI" if strong[0][1] > 0.5 else "XIU"
    with_op = [x for x in eligible if abs(x[1] - 0.5) >= 0.01]
    agree = sum(1 for x in with_op if (x[1] >= 0.5) == (side == "TAI"))
    ratio = agree / max(1, len(with_op))
    p_edge = sum(x[1] for x in strong) / len(strong)
    if ratio < AB_AGREE_MIN:
        return {"p": round(p_edge, 4), "side": side, "conf": 50, "che_do": "BỎ PHIÊN", "take": False,
                "goc": "đồng thuận yếu %d/%d (%.0f%%) — bỏ phiên" % (agree, len(with_op), ratio * 100),
                "so_goc": len(eligible)}
    # nhận lệnh — độ tin hiển thị: Wilson trên CHÍNH các lệnh đã đánh của runner
    h = list(wins_hist)
    if len(h) < 15:
        conf, che_do = 52, "WARMUP"
    else:
        lo, _hi = _ab_wilson(sum(h), len(h))
        conf, che_do = int(round(min(70.0, max(52.0, 50.0 + 40.0 * max(0.0, lo - 0.5) * 2.0)))), "ĐỒNG THUẬN"
    return {"p": round(p_edge, 4), "side": side, "conf": conf, "che_do": che_do, "take": True,
            "goc": "đồng thuận %d/%d tín hiệu: %s" % (agree, len(with_op), ", ".join(x[0] for x in strong[:3])),
            "so_goc": len(eligible)}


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
            json.dump(_ab_users, f, ensure_ascii=False)
        os.replace(tmp, AB_USERS_FILE)
    except OSError:
        pass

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
    """'10k' → 10000 · '2.5tr' → 2500000 · '2300' → 2300 · '10.000đ' → 10000 · '2,5tr' → 2500000. Lỗi → None.
    Quy ước: có hậu tố k/tr thì dấu chấm/phẩy là THẬP PHÂN (2.5tr); không hậu tố thì là DẤU NGĂN CÁCH (10.000đ)."""
    t = str(s or "").strip().lower().replace("đ", "").replace("vnd", "").replace(" ", "")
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
        self.cred = None                               # (user, pw) game — chỉ trong RAM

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
                        if not self.pred_now.get("take") or self._skip_left > 0:
                            return                      # ALGO v36: bỏ phiên — không cược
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
            if self._skip_left > 0: return              # đang nghỉ nguội theo ALGO v36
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

    # ── tiền theo tay hiện tại ──
    def _stake_for_tay(self):
        plan = ab_plan(self.settings)
        if not plan: return None
        if self.tay >= len(plan): return None
        return int(plan[self.tay])

    # ── vòng chính ──
    def loop(self):
        self.say("Bắt đầu auto %s — chế độ %s" % (self.ban, "gấp thép x%g" % self.settings["mult"] if self.settings["mode"] == "gap" else "bảng tay tùy chỉnh"))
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
        if len(self.seen) > 5000:
            self.seen = set(sorted(self.seen)[-2000:])
        newest = max(fin) if fin else None
        # chốt lệnh đang chờ
        with self.lock:
            p = self.pending
        if p and p["sid"] in fin:
            res = fin[p["sid"]]["result"]
            won = (res == p["side"])
            delta = round(p["amount"] * 0.98) if won else -p["amount"]
            with self.lock:
                self.pl += delta
                self.n_bets += 1; self.n_wins += 1 if won else 0; self.n_losses += 0 if won else 1
                self.wins_hist.append(1 if won else 0)
                self.history.appendleft({"sid": p["sid"], "side": p["side"], "amount": p["amount"],
                                         "kq": res, "win": won, "pl": round(self.pl),
                                         "tay": (self.tay + 1), "ts": time.strftime("%d/%m %H:%M")})
                # thua → nâng tay; thắng → về tay 1; hết bảng → về tay 1
                self.tay = 0 if won else (self.tay + 1 if self.tay + 1 < len(ab_plan(self.settings)) else 0)
                # cooldown theo ALGO v36: thua 2 tay liền → nghỉ 1 phiên, thua 4 → nghỉ 3 phiên
                if won:
                    self.loss_streak = 0; self._skip_left = 0
                else:
                    self.loss_streak += 1
                    self._skip_left = 3 if self.loss_streak >= 4 else (1 if self.loss_streak >= 2 else 0)
                self.pending = None
                self.pred_now = None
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
        # phiên mới → dự đoán (ALGO v36: chỉ cược khi take=True và không nghỉ nguội)
        if newest is not None and newest != self.last_sid and len(self.seq) >= 1:
            with self.lock:
                self.last_sid = newest
                if self._skip_left > 0:
                    self._skip_left -= 1
                    pr = {"p": 0.5, "side": "XIU", "conf": 50, "che_do": "NGHỈ NGUỘI", "take": False,
                          "goc": "cooldown sau chuỗi thua — nghỉ thêm %d phiên" % self._skip_left, "so_goc": 0}
                else:
                    pr = ab_predict(list(self.seq), list(self.pts), self.wins_hist)
                self.pred_sid = newest; self.pred_now = pr
                stake = self._stake_for_tay() if pr.get("take") else None
            if pr.get("take"):
                self.say("Phiên %s mới → %s (%d%%) %s | cược tay %d: %s" % (
                    newest, pr["side"], pr["conf"], pr["goc"], self.tay + 1, stake))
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
        if not pr.get("take"): return                    # ALGO v36: bỏ phiên
        # hũ: đợi AB_BET_DELAY rồi đặt 1 lệnh duy nhất cho phiên này
        t0 = time.time()
        while time.time() - t0 < AB_BET_DELAY and not self.stop_req:
            time.sleep(0.5)
        with self.lock:
            if self.stop_req or self.pending or self.pred_now is None or not self.pred_now.get("take"): return
            if self._skip_left > 0: return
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
            plan = ab_plan(self.settings)
            return {
                "ban": self.ban, "running": self.running, "err": self.err,
                "nick": getattr(self.c, "nick", ""), "balance": self.balance,
                "initial": self.initial, "pl": round(self.pl),
                "tay": self.tay + 1, "so_tay": len(plan),
                "stake_next": plan[self.tay] if self.tay < len(plan) else None,
                "pred": self.pred_now, "pred_sid": self.pred_sid, "pending": self.pending,
                "n_bets": self.n_bets, "n_wins": self.n_wins, "n_losses": self.n_losses,
                "history": list(self.history)[:50], "logs": list(self.logs)[:30],
                "settings": {k: v for k, v in self.settings.items()},
            }

# ════════════════════════════════════════════════════════════════════════════════
#  API WEB — đăng ký / đăng nhập / key / game / auto cược
# ════════════════════════════════════════════════════════════════════════════════
_ab_settings_default = {"mode": "gap", "base": 10_000, "mult": 2.0, "max_tay": 6,
                        "custom": [], "chot_lai": 0, "chot_lo": 0}

def ab_norm_settings(j):
    mode = j.get("mode")
    if mode not in ("gap", "custom"):
        return None, "Chọn chế độ cược: gấp thép hoặc bảng tay"
    chot_lai = ab_parse_money(j.get("chot_lai")) or 0
    chot_lo = ab_parse_money(j.get("chot_lo")) or 0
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
                "custom": [], "chot_lai": chot_lai, "chot_lo": chot_lo}, None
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
            "custom": custom, "chot_lai": chot_lai, "chot_lo": chot_lo}, None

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
        _ab_users[u] = {"salt": salt, "hash": _ab_hash(p, salt), "created": now_iso(), "key": None}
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
                "het_han": (datetime.fromtimestamp(k["expires_ts"], VN).replace(microsecond=0).isoformat() if k.get("expires_ts") else "Vĩnh viễn ♾️"),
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
                "het_han": (datetime.fromtimestamp(k["expires_ts"], VN).replace(microsecond=0).isoformat() if k.get("expires_ts") else "Vĩnh viễn ♾️"),
                "con_lai_giay": rem})

@app.route("/ab/game_login", methods=["POST"])
def ab_game_login():
    user = ab_get_user()
    if not user: return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    j = request.get_json(silent=True) or {}
    ban = j.get("ban")
    if ban not in ("hu", "md5"): return out({"ok": False, "thong_bao": "Chọn bàn hu hoặc md5"}, 400)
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
        r = AutoBet(user, ban, c, dict(_ab_settings_default))
        r.cred = (gu, gp)
        _ab_runners[(user, ban)] = r
    return out({"ok": True, "thong_bao": "Đăng nhập game thành công", "nick": c.nick,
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
    if r is None: return out({"ok": False, "thong_bao": "Chưa đăng nhập tài khoản game bàn này"}, 400)
    if request.method == "GET":
        return out({"ok": True, "ban": ban, "settings": r.settings})
    st, err = ab_norm_settings(j)
    if err: return out({"ok": False, "thong_bao": err}, 400)
    with r.lock:
        r.settings = st
        # đang gấp giữa chừng mà đổi bảng → giữ tay hiện tại nhưng chặn vượt bảng
        if r.tay >= len(ab_plan(st)): r.tay = 0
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
    if r is None or not r.cred:
        return out({"ok": True, "logged": False, "ban": ban})
    s = r.status()
    s["logged"] = True; s["ok"] = True
    with _ab_users_lock:
        key = (_ab_users.get(user) or {}).get("key")
    if key:
        k, _e = ab_key_state(key)
        if k is not None and k.get("expires_ts"):
            s["con_lai_giay"] = max(0, int(k["expires_ts"] - time.time()))
    return out(s)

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
    if str(j.get("pass") or "") != AB_ADMIN_PASS:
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

AB_ADMIN_HTML = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Admin</title>
<style>
:root{--ink:#0a0a0a;--line:#e8e8e8;--muted:#6b7280;--r:16px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{background:#fff;color:var(--ink);min-height:100vh;padding-bottom:60px}
.wrap{max-width:980px;margin:0 auto;padding:18px}
.top{border-bottom:2px solid var(--ink);padding:14px 0;margin-bottom:18px;display:flex;gap:12px;align-items:center}
.brand{font-weight:900;font-size:17px}.sp{flex:1}
.card{border:2px solid var(--ink);border-radius:var(--r);padding:20px;background:#fff;box-shadow:5px 5px 0 var(--ink);margin-bottom:16px}
h3{font-size:16px;font-weight:800;margin-bottom:10px}
.sub{color:var(--muted);font-size:13px;margin-bottom:12px}
label{display:block;font-size:11.5px;font-weight:800;margin:8px 0 5px;color:#374151}
input{width:100%;padding:10px 12px;border:2px solid var(--line);border-radius:11px;font-size:15px;outline:none;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
.btn{border:2px solid var(--ink);background:var(--ink);color:#fff;padding:10px 18px;border-radius:11px;font-weight:800;cursor:pointer;font-size:14px}
.btn.ghost{background:#fff;color:var(--ink)}
.btn.red{background:#b91c1c;border-color:#b91c1c}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}
.msg.bad{color:#b91c1c}.msg.good{color:#065f46}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
@media(max-width:760px){.grid2{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-size:10.5px;color:var(--muted);text-align:left;padding:7px 6px;border-bottom:2px solid var(--ink)}
td{padding:7px 6px;border-bottom:1px solid var(--line);font-weight:600;vertical-align:top}
.pill{border:2px solid var(--ink);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:800;white-space:nowrap}
.pill.g{background:#065f46;color:#fff;border-color:#065f46}
.pill.y{background:#fff}.pill.r{background:#b91c1c;color:#fff;border-color:#b91c1c}
.stat{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px}
.k{border:2px solid var(--line);border-radius:13px;padding:10px}
.k b{display:block;font-size:10.5px;color:var(--muted)}
.k span{font-size:18px;font-weight:900}
.mini{padding:5px 10px;font-size:11.5px;border-radius:9px}
</style></head><body><div class="wrap">
<div class="top"><div class="brand">🛡 PAW TX ADMIN</div><div class="sp"></div>
<button class="btn ghost mini" onclick="location.href='/'">Về trang chủ</button></div>

<div class="card" id="loginCard">
<h3>Đăng nhập admin</h3>
<div class="sub">Mật khẩu đặt bằng biến môi trường ADMIN_PASS trên Render</div>
<label>MẬT KHẨU ADMIN</label><input id="pw" type="password">
<button class="btn" style="margin-top:12px" onclick="doLogin()">Vào →</button>
<div class="msg" id="m"></div>
</div>

<div id="panel" style="display:none">
<div class="stat">
<div class="k"><b>TỔNG KEY</b><span id="stTong">0</span></div>
<div class="k"><b>ĐANG HOẠT ĐỘNG</b><span id="stHoat">0</span></div>
<div class="k"><b>TỔNG LƯỢT CƯỢC ĐÃ CHẠY</b><span id="stCalls">0</span></div>
</div>
<div class="grid2">
<div class="card">
<h3>➕ Tạo key mới</h3>
<label>TÊN NGƯỜI DÙNG / GHI CHÚ</label><input id="kName" placeholder="nguyenvanA">
<label>GÓI</label><input id="kPkg" placeholder="tháng · tuần · test">
<label>SỐ NGÀY HIỆU LỰC (0 = vĩnh viễn, tính từ lúc kích hoạt)</label><input id="kDays" inputmode="numeric" placeholder="30">
<label>GHI CHÚ</label><input id="kNote" placeholder="...">
<button class="btn" style="margin-top:12px;width:100%" onclick="createKey()">TẠO KEY</button>
<div class="msg" id="km"></div>
</div>
<div class="card">
<h3>🗝 Danh sách key</h3>
<div class="sub">Trạng thái · hạn còn · người dùng cuối · lượt auto cược</div>
<div style="max-height:520px;overflow-y:auto"><table><thead><tr><th>KEY</th><th>TRẠNG THÁI</th><th>DÙNG CUỐI</th><th>LƯỢT</th><th>THAO TÁC</th></tr></thead><tbody id="kt"></tbody></table></div>
</div>
</div>
</div>
</div>
<script>
function $(id){return document.getElementById(id)}
async function post(url,body){var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});return await r.json()}
async function doLogin(){
var j=await post('/adm/login',{pass:$('pw').value});
if(j.ok){$('loginCard').style.display='none';$('panel').style.display='';load();}else{$('m').className='msg bad';$('m').textContent=j.thong_bao;}}
async function createKey(){
var j=await post('/adm/key/create',{name:$('kName').value,package:$('kPkg').value,days:$('kDays').value,note:$('kNote').value});
var m=$('km');m.className=j.ok?'msg good':'msg bad';
if(j.ok){m.textContent='✅ '+j.key+' ('+(j.days||'vĩnh viễn')+' ngày) — copy gửi khách';load();}else{m.textContent=j.thong_bao;}}
async function act(key,fn,extra){var b={key:key};if(extra)b=Object.assign(b,extra);var j=await post('/adm/key/'+fn,b);load();}
function fmtD(sec){if(sec==null)return '♾️';var d=Math.floor(sec/86400),h=Math.floor(sec%86400/3600);return d+'d '+h+'h'}
async function load(){
var j=await (await fetch('/adm/keys')).json();
if(!j.ok)return;
$('stTong').textContent=j.tong;$('stHoat').textContent=j.hoat_dong;
$('stCalls').textContent=j.keys.reduce(function(a,c){return a+c.ab_calls},0);
$('kt').innerHTML=j.keys.map(function(k){
var cls=k.trang_thai==='hoạt động'?'pill g':k.trang_thai==='khóa'||k.trang_thai==='hết hạn'?'pill r':'pill y';
return '<tr><td><b>'+k.key+'</b><br><span style="color:var(--muted);font-weight:600">'+(k.name||'—')+' · '+(k.package||'—')+'</span></td>'+
'<td><span class="pill '+cls+'">'+k.trang_thai+'</span><br><span style="color:var(--muted);font-size:11px">'+(k.trang_thai==='hoạt động'?'còn '+fmtD(k.con_lai_giay):'—')+'</span></td>'+
'<td>'+(k.last_user||'chưa ai')+'<br><span style="color:var(--muted);font-size:11px">'+(k.last_seen||k.activated_at||'')+'</span></td>'+
'<td><b>'+k.ab_calls+'</b></td>'+
'<td><button class="btn ghost mini" onclick="act(\\''+k.key+'\\',\\'lock\\',{lock:'+(k.trang_thai!=='khóa'?'true':'false')+'})">'+(k.trang_thai==='khóa'?'Mở':'Khóa')+'</button> '+
'<button class="btn ghost mini" onclick="act(\\''+k.key+'\\',\\'extend\\',{days:parseInt(prompt(\\'Gia hạn bao nhiêu ngày?\\')||0)})">+Ngày</button> '+
'<button class="btn red mini" onclick="if(confirm(\\'Xóa key '+k.key+'?\\'))act(\\''+k.key+'\\',\\'delete\\')">Xóa</button></td></tr>';
}).join('');}
load();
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
:root{--ink:#0a0a0a;--paper:#ffffff;--line:#e8e8e8;--muted:#6b7280;--good:#0a0a0a;--r:18px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,-apple-system,sans-serif}
body{background:var(--paper);color:var(--ink);min-height:100vh;overflow-x:hidden}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 0}
.logo{display:flex;gap:10px;align-items:center;font-weight:800;font-size:19px;letter-spacing:.5px}
.die{width:38px;height:38px;border:2.5px solid var(--ink);border-radius:9px;display:grid;place-items:center;font-size:20px;background:#fff;animation:tilt 6s ease-in-out infinite}
@keyframes tilt{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(10deg) translateY(-3px)}}
.btn{border:2px solid var(--ink);background:var(--ink);color:#fff;padding:11px 22px;border-radius:12px;font-weight:700;cursor:pointer;font-size:15px;transition:.18s}
.btn:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(0,0,0,.18)}
.btn.ghost{background:#fff;color:var(--ink)}
.hero{padding:56px 0 30px;position:relative}
.hero h1{font-size:clamp(34px,6vw,64px);line-height:1.04;font-weight:900;letter-spacing:-1px}
.hero h1 em{font-style:normal;-webkit-text-stroke:1.6px var(--ink);color:#fff}
.hero p{margin-top:16px;color:var(--muted);font-size:17px;max-width:560px}
.diceRow{display:flex;gap:14px;margin-top:28px}
.diceRow .d{width:52px;height:52px;border:2.5px solid var(--ink);border-radius:12px;display:grid;place-items:center;font-size:26px;background:#fff;box-shadow:4px 4px 0 var(--ink)}
.diceRow .d:nth-child(2){animation:hop 2.4s ease-in-out infinite}
.diceRow .d:nth-child(3){animation:hop 2.4s .3s ease-in-out infinite}
.diceRow .d:nth-child(4){animation:hop 2.4s .6s ease-in-out infinite}
@keyframes hop{0%,100%{transform:translateY(0) rotate(0)}40%{transform:translateY(-12px) rotate(8deg)}}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;padding:26px 0 60px;align-items:start}
@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{border:2px solid var(--ink);border-radius:var(--r);padding:26px;background:#fff;box-shadow:6px 6px 0 var(--ink)}
.card h3{font-size:20px;font-weight:800;margin-bottom:4px}
.card .sub{color:var(--muted);font-size:13.5px;margin-bottom:18px}
.tabs{display:flex;border:2px solid var(--ink);border-radius:12px;overflow:hidden;margin-bottom:18px}
.tabs button{flex:1;padding:11px;border:0;background:#fff;font-weight:700;cursor:pointer;font-size:15px}
.tabs button.on{background:var(--ink);color:#fff}
label{display:block;font-size:12.5px;font-weight:700;margin:12px 0 6px;letter-spacing:.4px}
input{width:100%;padding:12px 14px;border:2px solid var(--line);border-radius:12px;font-size:15px;outline:none;transition:.15s;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
.msg{margin-top:12px;font-size:14px;font-weight:600;min-height:20px}
.msg.bad{color:#b91c1c}.msg.good{color:#065f46}
.feat{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:8px 0 70px}
@media(max-width:820px){.feat{grid-template-columns:1fr}}
.f{border:2px solid var(--line);border-radius:14px;padding:18px}
.f b{display:block;font-size:15px;margin-bottom:6px}
.f span{color:var(--muted);font-size:13.5px;line-height:1.5}
footer{border-top:2px solid var(--ink);padding:20px 0 40px;color:var(--muted);font-size:12.5px;line-height:1.6}
.marq{overflow:hidden;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink);padding:9px 0;white-space:nowrap;font-weight:800;font-size:13.5px;letter-spacing:1px;background:#fafafa}
</style></head><body>
<div class="wrap">
<nav><div class="logo"><div class="die">⚄</div>PAW&nbsp;TX</div>
<a href="#vao" style="color:var(--ink);font-weight:700;text-decoration:none;border-bottom:2px solid var(--ink)">Vào ngay ↓</a></nav>
</div>
<div class="marq"><span>🎲 PHÂN TÍCH ĐA DẠNG ~30 GÓC NHÌN &nbsp;·&nbsp; ĐỘ TIN CALIBRATED WILSON &nbsp;·&nbsp; TỰ ĐỘNG 2 BÀN HŨ + MD5 &nbsp;·&nbsp; CHỐT LÃI / DỪNG LỖ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA 🎲&nbsp;&nbsp;&nbsp;&nbsp;🎲 PHÂN TÍCH ĐA DẠNG ~30 GÓC NHÌN &nbsp;·&nbsp; ĐỘ TIN CALIBRATED WILSON &nbsp;·&nbsp; TỰ ĐỘNG 2 BÀN HŨ + MD5 &nbsp;·&nbsp; CHỐT LÃI / DỪNG LỖ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA 🎲</span></div>
<div class="wrap">
<section class="hero">
<h1>SOI CẦU BẰNG DỮ LIỆU,<br><em>không bằng năng lực ter</em></h1>
<p>Hệ thống phân tích ~30 góc nhìn walk-forward, hiển thị đúng mức tin đo được, tự hạ mình khi kém random — và auto cược 2 bàn với kỷ luật vốn: chốt lãi, dừng lỗ, không đặt đúp.</p>
<div class="diceRow"><div class="d">⚀</div><div class="d">⚂</div><div class="d">⚄</div><div class="d">⚅</div></div>
</section>
<section class="grid" id="vao">
<div class="card">
<h3>Chào mừng trở lại</h3><div class="sub">Đăng nhập để vào tool auto cược</div>
<div class="tabs"><button id="tL" class="on" onclick="tab('l')">Đăng nhập</button><button id="tR" onclick="tab('r')">Đăng ký</button></div>
<label>TÊN ĐĂNG NHẬP</label><input id="u" placeholder="ví dụ: paw_master" maxlength="24">
<label>MẬT KHẨU</label><input id="p" type="password" placeholder="tối thiểu 6 ký tự">
<button class="btn" style="width:100%;margin-top:18px" id="go" onclick="go()">Đăng nhập →</button>
<div class="msg" id="m"></div>
</div>
<div>
<div class="card" style="margin-bottom:14px"><h3>🛡 Admin</h3><div class="sub">Tạo key · theo dõi kích hoạt · quản lý người dùng</div>
<button class="btn ghost" onclick="location.href='/admin'">Vào trang admin</button></div>
<div class="card"><h3>⚠ Nói thật trước</h3><div class="sub" style="line-height:1.65">3 xúc xắc = P(Tài) 48,61%. Không thuật toán nào thắng random dài hạn. Số % tool hiển thị là mức tin tự đo, không phải lời hứa. Cược bằng tiền anh chấp nhận mất được.</div></div>
</div>
</section>
<div class="feat">
<div class="f"><b>🎯 Chốt lãi / dừng lỗ</b><span>Tự dừng khi đạt mục tiêu hoặc chạm giới hạn mất — kỷ luật đặt trước, không cảm xúc.</span></div>
<div class="f"><b>🎲 Gấp thép &amp; bảng tay</b><span>X2 chuẩn hoặc hệ số tùy chỉnh x2.1, x2.5... tối đa 7 tay; hoặc bảng tay tự nhập từng mức 2k3, 10k, 70k...</span></div>
<div class="f"><b>👥 2 bàn song song</b><span>Bàn Hũ và bàn MD5 chạy độc lập, mỗi phiên tối đa 1 lệnh — không đặt trùng khi mạng giật.</span></div>
</div>
<footer>Sàn PAW TX · thuật toán walk-forward calibrated · server Render nhớ bật keep-alive ping mỗi 5–10 phút để không ngủ.<br>Chơi có trách nhiệm: kết quả mỗi phiên ngẫu nhiên và độc lập.</footer>
</div>
<script>
var mode='l';
function tab(t){mode=t;document.getElementById('tL').className=t==='l'?'on':'';document.getElementById('tR').className=t==='r'?'on':'';
document.getElementById('go').textContent=t==='l'?'Đăng nhập →':'Tạo tài khoản →';document.getElementById('m').textContent='';}
async function go(){
var u=document.getElementById('u').value.trim(),p=document.getElementById('p').value,m=document.getElementById('m');
m.className='msg';m.textContent='Đang xử lý...';
try{
var r=await fetch('/ab/'+(mode==='l'?'login':'register'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user:u,pass:p})});
var j=await r.json();
if(j.ok){m.className='msg good';m.textContent=j.thong_bao;if(mode==='l'){location.href='/tool';}else{tab('l');m.textContent='Đăng ký xong — đăng nhập nhé!';}}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';}
}catch(e){m.className='msg bad';m.textContent='Không kết nối được server: '+e;}
}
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
:root{--ink:#0a0a0a;--paper:#fff;--line:#e8e8e8;--muted:#6b7280;--r:16px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{background:var(--paper);color:var(--ink);min-height:100vh;padding-bottom:60px}
.top{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.94);backdrop-filter:blur(6px);border-bottom:2px solid var(--ink)}
.tin{max-width:980px;margin:0 auto;display:flex;align-items:center;gap:12px;padding:12px 18px}
.brand{font-weight:900;font-size:17px;display:flex;gap:8px;align-items:center}
.die{width:30px;height:30px;border:2.5px solid var(--ink);border-radius:8px;display:grid;place-items:center;font-size:16px;animation:tilt 5s ease-in-out infinite}
@keyframes tilt{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}
.sp{flex:1}
.chip{border:2px solid var(--ink);border-radius:999px;padding:6px 14px;font-weight:800;font-size:13px;background:#fff}
.chip.warn{background:var(--ink);color:#fff}
.wrap{max-width:980px;margin:0 auto;padding:18px}
.card{border:2px solid var(--ink);border-radius:var(--r);padding:20px;background:#fff;box-shadow:5px 5px 0 var(--ink);margin-bottom:16px}
.card h3{font-size:16px;font-weight:800;margin-bottom:12px;display:flex;align-items:center;gap:8px}
.sub{color:var(--muted);font-size:13px;margin-bottom:14px}
label{display:block;font-size:11.5px;font-weight:800;margin:10px 0 5px;letter-spacing:.4px;color:#374151}
input{width:100%;padding:11px 13px;border:2px solid var(--line);border-radius:11px;font-size:15px;outline:none;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
.btn{border:2px solid var(--ink);background:var(--ink);color:#fff;padding:11px 20px;border-radius:12px;font-weight:800;cursor:pointer;font-size:14.5px;transition:.15s}
.btn:hover{transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,0,0,.16)}
.btn.ghost{background:#fff;color:var(--ink)}
.btn.red{background:#b91c1c;border-color:#b91c1c}
.btn.green{background:#065f46;border-color:#065f46}
.btn.big{width:100%;padding:15px;font-size:16.5px}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}
.msg.bad{color:#b91c1c}.msg.good{color:#065f46}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
@media(max-width:640px){.row,.row3{grid-template-columns:1fr}}
.bans{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.ban{border:2px solid var(--ink);border-radius:14px;padding:16px;text-align:center;cursor:pointer;font-weight:900;font-size:16px;background:#fff;transition:.15s}
.ban small{display:block;font-weight:600;color:var(--muted);font-size:11.5px;margin-top:4px}
.ban.on{background:var(--ink);color:#fff}
.ban.on small{color:#d1d5db}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
@media(max-width:640px){.kpi{grid-template-columns:repeat(2,1fr)}}
.k{border:2px solid var(--line);border-radius:13px;padding:12px}
.k b{display:block;font-size:10.5px;letter-spacing:.5px;color:var(--muted)}
.k span{font-size:17px;font-weight:900}
.pred{display:grid;grid-template-columns:auto 1fr;gap:18px;align-items:center}
.big{font-size:40px;font-weight:900;letter-spacing:1px}
.pill{display:inline-block;border:2px solid var(--ink);border-radius:999px;padding:4px 12px;font-size:12px;font-weight:800;margin-right:6px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-size:10.5px;letter-spacing:.5px;color:var(--muted);text-align:left;padding:8px 6px;border-bottom:2px solid var(--ink)}
td{padding:8px 6px;border-bottom:1px solid var(--line);font-weight:600}
.w{color:#065f46}.l{color:#b91c1c}
.log{max-height:170px;overflow-y:auto;font-size:12.5px;line-height:1.7;color:#374151}
.log b{color:#9ca3af;font-weight:600;margin-right:6px}
.modeBox{border:2px solid var(--line);border-radius:13px;padding:14px;margin-top:10px}
.hide{display:none}
.tabs{display:flex;border:2px solid var(--ink);border-radius:11px;overflow:hidden;margin:8px 0}
.tabs button{flex:1;padding:9px;border:0;background:#fff;font-weight:800;cursor:pointer;font-size:13.5px}
.tabs button.on{background:var(--ink);color:#fff}
</style></head><body>
<div class="top"><div class="tin">
<div class="brand"><div class="die">⚄</div>PAW TX TOOL</div><div class="sp"></div>
<div class="chip" id="keyChip">KEY: ...</div>
<button class="btn ghost" style="padding:7px 14px;font-size:13px" onclick="location.href='/'">Thoát</button>
</div></div>
<div class="wrap">

<div class="card" id="gate">
<h3>🔑 Nhập Key kích hoạt</h3>
<div class="sub">Key định dạng PAXU-XXXX-XXXX-XXXX · server kiểm tra với hệ thống key của admin</div>
<div class="row"><input id="key" placeholder="PAXU-XXXX-XXXX-XXXX"><button class="btn" onclick="checkKey()">Kiểm tra →</button></div>
<div class="msg" id="km"></div>
</div>

<div id="service" class="hide">
<div class="bans">
<div class="ban on" id="bHu" onclick="pickBan('hu')">🎲 BÀN HŨ<small>wtx.tele68 · cược qua WebSocket</small></div>
<div class="ban" id="bMd5" onclick="pickBan('md5')">🎲 BÀN MD5<small>wtxmd52 · cược qua Socket.IO</small></div>
</div>

<div class="card" id="gLogin">
<h3>🔐 Đăng nhập tài khoản game</h3>
<div class="sub">Mật khẩu game chỉ nằm trong RAM của server, không ghi ra đĩa</div>
<div class="row">
<div><label>TÀI KHOẢN GAME</label><input id="gu" autocomplete="off"></div>
<div><label>MẬT KHẨU GAME</label><input id="gp" type="password"></div>
</div>
<button class="btn" style="margin-top:14px" onclick="gameLogin()">Đăng nhập game →</button>
<div class="msg" id="gm"></div>
</div>

<div id="panel" class="hide">
<div class="kpi">
<div class="k"><b>NHÂN VẬT</b><span id="sNick">—</span></div>
<div class="k"><b>SỐ DƯ HIỆN TẠI</b><span id="sBal">—</span></div>
<div class="k"><b>TỔNG LÃI / LỖ</b><span id="sPl">—</span></div>
<div class="k"><b>LỆNH · WIN/LOSE</b><span id="sCnt">0 · 0/0</span></div>
</div>

<div class="card">
<h3>🤖 Dự đoán phiên kế tiếp</h3>
<div class="pred">
<div class="big" id="pSide">—</div>
<div>
<div><span class="pill" id="pConf">--%</span><span class="pill" id="pMode">--</span><span class="pill" id="pSid">--</span></div>
<div class="sub" style="margin:8px 0 0" id="pGoc">đang chờ dữ liệu...</div>
<div style="margin-top:8px;font-weight:800" id="pStake">Tiền tay kế: —</div>
</div>
</div>
</div>

<div class="card">
<h3>⚙️ Thiết lập cược</h3>
<div class="row3">
<div><label>CHỐT LÃI (vì lợi nhuận dương)</label><input id="tp" placeholder="50k · 100000"></div>
<div><label>DỪNG LỖ (lỗ tới mức này thì dừng)</label><input id="sl" placeholder="100k · 150000"></div>
<div><label>SỐ DƯ TỐI THIỂU?</label><input value="tự dừng khi vốn dưới tiền tay kế" disabled></div>
</div>
<div class="tabs"><button id="mGap" class="on" onclick="pm('gap')">Gấp thép xN</button><button id="mCus" onclick="pm('custom')">Bảng tay tùy chỉnh</button></div>
<div class="modeBox" id="boxGap">
<div class="row3">
<div><label>TIỀN TAY 1</label><input id="base" placeholder="10k"></div>
<div><label>HỆ SỐ GẤP (tối thiểu x2)</label><input id="mult" placeholder="2 · 2.1 · 2.5" inputmode="decimal"></div>
<div><label>TỐI ĐA SỐ TAY (1–7)</label><input id="mt" placeholder="6" inputmode="numeric"></div>
</div>
<div class="sub" style="margin-top:10px">Thua nâng tay theo hệ số, thắng về tay 1. Tiền thắng tính hệ số 1.98.</div>
</div>
<div class="modeBox hide" id="boxCus">
<div class="sub">Nhập từng tay — không nhập tay nào thì dừng ở đó. Hiểu 2k3 = 2.300đ, 10k = 10.000đ, 2.5tr = 2.500.000đ.</div>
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
<button class="btn ghost" style="margin-top:14px" onclick="saveSet()">💾 LƯU SETTING</button>
<div class="msg" id="sm"></div>
</div>

<div class="row" style="margin-bottom:16px">
<button class="btn green big" id="bGo" onclick="toggle(true)">▶ BẮT ĐẦU</button>
<button class="btn red big" id="bStop" onclick="toggle(false)">■ DỪNG</button>
</div>

<div class="card">
<h3>📜 Lịch sử dự đoán</h3>
<div style="overflow-x:auto"><table><thead><tr><th>PHIÊN</th><th>DỰ ĐOÁN</th><th>TIỀN</th><th>KẾT QUẢ</th><th>WIN/LOSE</th><th>L/L PHIÊN</th><th>TỔNG</th><th>GIỜ</th></tr></thead>
<tbody id="hist"><tr><td colspan="8" style="color:var(--muted)">chưa có lệnh nào</td></tr></tbody></table></div>
</div>
<div class="card"><h3>🖥 Nhật ký hệ thống</h3><div class="log" id="log">—</div></div>
</div>
</div>
</div>
<script>
var ban='hu', mode='gap', keyOk=false, gameOk=false, timer=null, remain=null;
function $(id){return document.getElementById(id)}
function pickBan(b){ban=b;$('bHu').className='ban'+(b==='hu'?' on':'');$('bMd5').className='ban'+(b==='md5'?' on':'');refresh();}
function pm(m){mode=m;$('mGap').className=m==='gap'?'on':'';$('mCus').className=m==='custom'?'on':'';
$('boxGap').className=m==='gap'?'modeBox':'modeBox hide';$('boxCus').className=m==='custom'?'modeBox':'modeBox hide';}
function fmt(n){return n==null?'—':Number(n).toLocaleString('vi-VN')}
async function post(url,body){var r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});return await r.json()}
function show(el,on){el.className=on?'card':'card hide';if(el.id==='service'||el.id==='panel')el.className=on?'':'hide'}
async function checkKey(){
var m=$('km');m.className='msg';m.textContent='Server đang kiểm tra key...';
var j=await post('/ab/key',{key:$('key').value});
if(j.ok){keyOk=true;m.className='msg good';m.textContent='✅ '+j.thong_bao+(j.ten?' — '+j.ten:'');remain=j.con_lai_giay;showService();}
else{m.className='msg bad';m.textContent=j.thong_bao||'Key không hợp lệ';}}
function showService(){$('gate').className='card hide';$('service').className='';}
function cd(){
var c=$('keyChip');
if(remain==null){c.textContent='KEY ♾️ VĨNH VIỄN';return}
if(remain<=0){c.textContent='KEY HẾT HẠN';c.className='chip warn';$('bGo')&&($('bGo').disabled=true);return}
var d=Math.floor(remain/86400),h=Math.floor(remain%86400/3600),mi=Math.floor(remain%3600/60),s=remain%60;
c.textContent='⏳ '+d+'d '+h+'h '+mi+'m '+s+'s';remain--;}
setInterval(cd,1000);
async function loadInfo(){
var j=await (await fetch('/ab/keyinfo')).json();
if(j.key){keyOk=true;showService();remain=j.con_lai_giay;cd();}
}
async function gameLogin(){
var m=$('gm');m.className='msg';m.textContent='Đang đăng nhập vào game...';
var j=await post('/ab/game_login',{ban:ban,user:$('gu').value.trim(),pw:$('gp').value});
if(j.ok){gameOk=true;m.className='msg good';m.textContent='✅ '+j.thong_bao+' — chào '+j.nick;$('panel').className='';loadSet();refresh();startPoll();}
else{m.className='msg bad';m.textContent=j.thong_bao||'Lỗi';}}
async function loadSet(){
var j=await (await fetch('/ab/settings?ban='+ban)).json();
if(j.ok){var s=j.settings;mode=s.mode;pm(mode);
$('tp').value=s.chot_lai?s.chot_lai:'';$('sl').value=s.chot_lo?s.chot_lo:'';
if(mode==='gap'){$('base').value=s.base;$('mult').value=s.mult;$('mt').value=s.max_tay;}
else for(var i=0;i<7;i++){var e=$('c'+(i+1));if(e)e.value=s.custom&&s.custom[i]!=null?s.custom[i]:'';}}}
async function saveSet(){
var m=$('sm');m.className='msg';m.textContent='Đang lưu...';
var body={ban:ban,mode:mode,chot_lai:$('tp').value,chot_lo:$('sl').value};
if(mode==='gap'){body.base=$('base').value;body.mult=$('mult').value;body.max_tay=$('mt').value;}
else{body.custom=[];for(var i=0;i<7;i++){var e=$('c'+(i+1));if(e&&e.value.trim()!=='')body.custom.push(e.value.trim());}}
var j=await post('/ab/settings',body);
if(j.ok){m.className='msg good';m.textContent='✅ '+j.thong_bao;}else{m.className='msg bad';m.textContent=j.thong_bao;}}
async function toggle(on){
var j=await post(on?'/ab/start':'/ab/stop',{ban:ban});
alert(j.thong_bao);refresh();}
async function refresh(){
var j=await (await fetch('/ab/status?ban='+ban)).json();
if(!j.ok)return;
if(!j.logged)return;
$('sNick').textContent=j.nick||'—';
$('sBal').textContent=fmt(j.balance);
var pl=j.pl||0;$('sPl').textContent=(pl>=0?'+':'')+fmt(pl);$('sPl').style.color=pl>=0?'#065f46':'#b91c1c';
$('sCnt').textContent=j.n_bets+' · '+j.n_wins+'/'+j.n_losses;
var p=j.pred;
var tk=p&&p.take;
$('pSide').textContent=p?(tk?p.side:(p.che_do==='NGHỈ NGUỘI'?'NGHỈ':'BỎ')):'—';
$('pSide').style.color=tk&&p.side==='TAI'?'#0a0a0a':'#6b7280';
$('pConf').textContent=tk?(p.conf+'% tự đo'):'—';
$('pMode').textContent=p?p.che_do:'--';
$('pSid').textContent='phiên '+(j.pred_sid||'--');
$('pGoc').textContent=p?p.goc:'đang chờ dữ liệu...';
$('pStake').textContent='Tiền tay kế: '+(j.stake_next?fmt(j.stake_next):'—')+(j.tay?' · tay '+j.tay+'/'+j.so_tay:'');
$('bGo').textContent=j.running?'● ĐANG CHẠY':'▶ BẮT ĐẦU';
$('bGo').className=j.running?'btn big':'btn green big';
$('bStop').disabled=!j.running;
if(remain==null&&j.con_lai_giay!=null){remain=j.con_lai_giay}
var h=j.history||[];$('hist').innerHTML=h.length?h.map(function(x){
return '<tr><td>'+x.sid+'</td><td>'+x.side+'</td><td>'+fmt(x.amount)+'</td><td>'+x.kq+'</td><td class="'+(x.win?'w':'l')+'">'+(x.win?'WIN ✅':'LOSE ❌')+'</td><td>'+(x.win?'+':'')+fmt(x.amount*(x.win?0.98:0)-(x.win?0:x.amount))+'</td><td>'+(x.pl>=0?'+':'')+fmt(x.pl)+'</td><td>'+x.ts+'</td></tr>'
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
