#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
════════════════════════════════════════════════════════════════════════════════
PAW TX WEB · SÀN AUTO CƯỢC 2 BÀN (HŨ + MD5) — FILE ĐỘC LẬP · ALGO ENGINE v37 · 19 MÔ HÌNH + SOI CẦU + HỘI ĐỒNG (từ v63)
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

ALGO — ENGINE v37 · 19 MÔ HÌNH + SOI CẦU + HỘI ĐỒNG (port nguyên khối từ web_ab_v63.py)
  5 lớp chống nhiễu, mục tiêu ỔN ĐỊNH DÀI HẠN:
    1 · SOI CẦU    : đọc chuỗi phiên, nhận diện cầu đang chạy (bệt · 1-1 · 2-2 ·
                     3-1 · nghiêng · chu kỳ 1-4 phiên), chấm độ khớp bằng cách
                     đi ngược lịch sử → cầu nào khớp nhất thì theo cầu đó.
    2 · 19 MÔ HÌNH : markov chuỗi · markov điểm · n-gram · mô hình điểm...
                     ensemble v2 + hiệu chỉnh nhiệt T bằng log-loss.
    3 · 8 MẪU CẦU  : bệt · 1-1 · 2-2 · 3-1 · nghiêng · markov · đảo · n-gram.
    4 · TỰ HỌC     : backtest nội bộ trên chính chuỗi → trọng số từng mẫu +
                     age penalty (cầu chạy quá dài an toàn thì hạ sức nặng).
    5 · RA QUYẾT   : phiếu có trọng số · backtest <48% → NO EDGE bỏ phiên ·
                     <52% hạ tin cậy · SHIFTING hạ 25%.
  + HỘI ĐỒNG PHÂN TÍCH THẬT: mỗi phiên bầu lại từ đầu bằng dữ liệu thật —
    engine + từng tín hiệu mẫu cầu (tín hiệu đang sai nhiều bị ĐỔI CHIỀU phiếu)
    + soi cầu. Phiếu ngược engine phải thắng RÕ RỆT (≥8 điểm) mới đảo.
  + Chống kẹt 1 phía: engine kêu 1 phía mà sai ≥4/5 lệnh là bị tước quyền,
    theo cầu thực tế. Cửa dự phòng khi analyzer nói NO EDGE — luôn ra kèo.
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
#  ALGO — ENGINE v37 · 19 MÔ HÌNH + SOI CẦU + HỘI ĐỒNG (port nguyên khối từ v63)
#  Thay hết AEON v39 / DCP. 5 lớp chống nhiễu, mục tiêu ỔN ĐỊNH DÀI HẠN:
#    1 · SOI CẦU      : đọc chuỗi phiên, nhận diện cầu (bệt · 1-1 · 2-2 · 3-1...)
#    2 · 19 MÔ HÌNH   : markov chuỗi · markov điểm · n-gram · mô hình điểm
#    3 · 8 MẪU CẦU    : bệt · 1-1 · 2-2 · 3-1 · nghiêng · markov · đảo · n-gram
#    4 · TỰ HỌC       : backtest nội bộ trên chính chuỗi → trọng số từng mẫu +
#                       age penalty (cầu chạy quá dài an toàn thì hạ sức nặng)
#    5 · RA QUYẾT     : phiếu có trọng số · backtest <48% → NO EDGE bỏ phiên ·
#                       <52% hạ tin cậy · SHIFTING hạ 25%
#  AUTO CƯỢC (gate=False): LUÔN đánh, có cửa dự phòng khi analyzer nói NO EDGE.
#  KÉN LỆNH (gate=True): NO EDGE / CHỜ CẦU / CHAOTIC → BỎ PHIÊN.
#  Não mỗi bàn (_brain) tự lưu đĩa — restart Render không mất học.
# ════════════════════════════════════════════════════════════════════════════════

AB_WARMUP_MIN  = 30             # analyzer cần ≥30 phiên lịch sử
AB_EDGE_GATE   = os.getenv("AB_EDGE_GATE", "0") == "1"   # v57: ngừng vào tiền khi lợi thế đo được âm
AB_EDGE_MIN    = 0.47            # <47% đúng trên ≥20 lệnh gần nhất = đang thua thật → chỉ phân tích
AB_MIN_SUPPORT = 8              # tín hiệu tie-breaker cần ≥8 mẫu mới góp tiếng
AB_SHRINK_A    = {"biet": 10.0, "dao11": 12.0, "cau3": 12.0}
AB_TRUE_P      = 105.0 / 216.0  # 0.4861 — xác suất thắng THẬT của MỌI lệnh
AB_EV_TXT      = "p thật 48.61% · EV −3.75%/lệnh"
AB_CONF_MAX    = 65             # trần % hiển thị — không phình 'tỉ lệ cao'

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
from collections import deque, defaultdict, Counter
import itertools


# ════════════════════════════════════════════════════════════════════════════════
#  v54 ENGINE — DCP v2 (Dynamic Context Predictor) thay engine v37
#  Lấy nguyên khối thuật toán từ app (8).py (v36/v37): chu kỳ nhịp 4 khung
#  S15/S30/M60/L120 + BASE, 4 tín hiệu báo gãy cầu, trọng số học online, tin cậy
#  Wilson, ALWAYS_PREDICT (luôn ra kèo, không CHỜ), kèo dự phòng = phân tích thật
#  DCP v3 (cầu lag fixed-share + Markov + hazard nhịp) + hội đồng mẫu cầu + kiểm
#  định xúc xắc. Gắn vào hợp đồng cũ: class Engine phía dưới vẫn analyze/feedback/
#  state/load_state/report như engine v37 nên AutoBet không phải đổi gì.
# ════════════════════════════════════════════════════════════════════════════════
_SC_CONF_LO = 50
_SC_CONF_HI = 70
ALWAYS_PREDICT = True   # khoá cứng: KHÔNG bao giờ CHỜ/SKIP — luôn ra kèo
_P_TAI_THUC = 105.0 / 216.0    # 0.4861 — xác suất thật của TÀI (3 xúc xắc chuẩn)

# ── Helpers dùng chung (các hàm phân tích phía sau app cũng cần _clamp/_opp) ─
def _clamp(p, lo=0.38, hi=0.62):
    return max(lo, min(hi, p))

def _opp(side: str) -> str:
    return "XIU" if side == "TAI" else "TAI"

def _side_da_so_gan(seq: list):
    """CẤM MẶC ĐỊNH: side dự phòng LUÔN suy từ dữ liệu, không bao giờ trả
    hằng số — đa số các phiên đã có, hoà thì theo phiên gần nhất."""
    if not seq: return None
    _t = seq.count("TAI")
    if _t * 2 > len(seq): return "TAI"
    if _t * 2 < len(seq): return "XIU"
    return seq[-1]

def _run_lengths(seq: list) -> list:
    if not seq:
        return []
    runs, cur, cnt = [], seq[0], 1
    for v in seq[1:]:
        if v == cur:
            cnt += 1
        else:
            runs.append(cnt)
            cur, cnt = v, 1
    runs.append(cnt)
    return runs

def _last_run(seq: list):
    if not seq:
        return ("", 0)
    cur, cnt = seq[-1], 1
    for v in reversed(seq[:-1]):
        if v == cur:
            cnt += 1
        else:
            break
    return (cur, cnt)

def _logit(p):
    p = max(0.02, min(0.98, p))
    return math.log(p / (1.0 - p))

def _sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))

def _wilson(h, n, z=1.645):
    if n <= 0: return 0.0, 1.0
    p = h / n; d = 1 + z * z / n
    c = p + z * z / (2 * n); m_ = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - m_) / d, (c + m_) / d

# ── Helper nhịp run (dùng bởi _eng_windows / analyze_cau) ─────────────────────
def _c2_runs(b):
    r = []
    for x in b:
        if r and r[-1][0] == x: r[-1][1] += 1
        else: r.append([x, 1])
    return r


#  ENGINE v34 — DCP v2 (Dynamic Context Predictor)
#  Thuật toán do chủ app cung cấp, gắn nguyên vẹn logic, chỉ đổi tên hàm thêm tiền tố
#  _dcp_ để không đụng tên trong app. Thêm vài trường phụ (main_tf, w, cycle_age) để UI hiển thị.
#
#   · RLE → chu kỳ nhịp (1-1, 2-2, 1-2 ...) trên 4 khung S15 / S30 / M60 / L120 + BASE rate
#   · 4 tín hiệu báo cầu sắp gãy: age / decay / boundary / dice-shift (vân tay xúc xắc)
#   · trọng số từng khung HỌC ONLINE theo tỉ lệ đúng thật (feedback sau mỗi phiên)
#   · độ tin cậy dùng cận dưới Wilson của tỉ lệ đúng thật; không đủ bằng chứng → NGHỈ PHIÊN
# ══════════════════════════════════════════════════════════════════════════════
def _dcp_rle(seq):
    """TXTTX → [('T',1),('X',1),('T',2),('X',1)]"""
    if not seq:
        return []
    out_ = []
    cur, cnt = seq[0], 1
    for c in seq[1:]:
        if c == cur:
            cnt += 1
        else:
            out_.append((cur, cnt))
            cur, cnt = c, 1
    out_.append((cur, cnt))
    return out_

def _dcp_name_of(counts):
    """[2] → '2-2'; [1,2] → '1-2'; [1,1,2] → '1-1-2'"""
    if not counts:
        return "unknown"
    if len(counts) == 1:
        return "%d-%d" % (counts[0], counts[0])
    return "-".join(str(c) for c in counts)

def _dcp_canon(cyc):
    """Xoay chu kỳ về dạng chuẩn để 1-2 và 2-1 là cùng một cầu."""
    k = len(cyc)
    return min(tuple(cyc[i:] + cyc[:i]) for i in range(k))

def _dcp_detect_cycle(counts, max_clen=8, min_score=0.85):
    """Tìm chu kỳ nhịp sạch nhất trên các run ĐÃ HOÀN THÀNH (v35).
    - Chu kỳ được căn pha theo vị trí → không còn mất cầu khi số run lẻ/chẵn.
    - cycle[i % clen] là nhịp kỳ vọng của run thứ i."""
    n = len(counts)
    if n < 3:
        return None
    best = None
    for clen in range(1, min(max_clen, n // 2) + 1):
        cycle = [None] * clen
        for j in range(n - clen, n):
            cycle[j % clen] = counts[j]
        matches = sum(1 for i in range(n) if counts[i] == cycle[i % clen])
        score = matches / n
        if score >= min_score and (best is None or score > best["score"]):
            best = {"cycle": cycle, "len": clen, "score": score,
                    "name": _dcp_name_of(list(_dcp_canon(cycle)))}
    return best

def _dcp_predict_transition(seq, counts, state):
    """Cầu hiện tại + cầu sắp + xác suất đổi (4 tín hiệu pre-break: age / decay / boundary / dice_shift)."""
    n = len(seq)
    if n < 8:
        return None
    done = counts[:-1]                      # run cuối còn đang chạy dở → không tính vào nhận diện cầu
    cur_cycle = _dcp_detect_cycle(done, max_clen=6, min_score=0.80)
    if not cur_cycle:
        return {"bridge": "unknown", "score": 0.0, "p_change": 0.5, "pre_break": [], "next_bridge": None,
                "cycle": None, "cycle_age": 0, "expected_lifespan": 6}
    cyc = cur_cycle["cycle"]; name = cur_cycle["name"]; score = cur_cycle["score"]

    # Tín hiệu 1: Cycle age
    cycle_age = sum(1 for i in range(len(done)) if done[i] == cyc[i % len(cyc)])
    stats_ = state.get("cycle_stats", {}).get(name, {})
    # v35: chỉ báo "già" khi ĐÃ HỌC được tuổi thọ thật của cầu này (>=3 mẫu); mặc định 6 run làm báo động gần như liên tục
    learned = stats_.get("count", 0) >= 3
    expected_lifespan = stats_.get("avg_runs", 6)
    sig_age = bool(learned and cycle_age / max(1, expected_lifespan) >= 0.85)

    # Tín hiệu 2: Score decay
    if len(done) >= 6 and len(cyc) <= len(done) - 2:
        recent_score = sum(1 for i in range(len(done) - 2, len(done)) if done[i] == cyc[i % len(cyc)]) / 2
        prev_score = sum(1 for i in range(len(done) - 6, len(done) - 2) if done[i] == cyc[i % len(cyc)]) / 4
        sig_decay = recent_score < prev_score - 0.15
    else:
        sig_decay = False

    # Tín hiệu 3: Boundary pressure
    expected_count = cyc[len(done) % len(cyc)]
    actual_count = counts[-1]
    sig_boundary = actual_count > expected_count

    # Tín hiệu 4: Dice shift
    sig_dice = bool(state.get("_dice_shift_flag", False))

    pre_break = []
    if sig_age:      pre_break.append("age")
    if sig_decay:    pre_break.append("decay")
    if sig_boundary: pre_break.append("boundary")
    if sig_dice:     pre_break.append("dice")
    p_change = min(0.90, 0.15 + 0.20 * len(pre_break))

    next_bridge = None
    if p_change >= 0.50:
        if sig_boundary and actual_count >= 2:
            next_bridge = _dcp_name_of([actual_count, actual_count])
        elif sig_age and len(cyc) == 1 and cyc[0] == 1:
            next_bridge = "2-2"
        elif sig_age and len(cyc) == 1 and cyc[0] == 2:
            next_bridge = "3-3" if counts.count(2) >= 4 else "1-1"
        elif sig_age and len(cyc) == 2:
            next_bridge = _dcp_name_of([cyc[1], cyc[0]])
        else:
            next_bridge = "unknown"

    return {"bridge": name, "cycle": cyc, "score": score, "p_change": p_change, "pre_break": pre_break,
            "next_bridge": next_bridge, "cycle_age": cycle_age, "expected_lifespan": expected_lifespan}

def _dcp_follow_cycle(seq, counts, cyc_info):
    """Dự đoán next theo cầu hiện tại.
    v26 ANTI-WHIPSAW: trước đây trả p CỨNG 1.0/0.0 → ensemble bị kéo về cực trị,
    dự đoán nhảy TÀI↔XỈU mỗi phiên khi cầu đổi. Giờ p = 0.5 ± biên tin theo
    độ thuần của cầu (score): cầu càng thuần biên càng lớn (tối đa ±0.30)."""
    if not cyc_info or cyc_info.get("p_change", 0) >= 0.70:
        return 0.5, 0.0
    # v35: cầu đang lệch nhịp (run vượt nhịp kỳ vọng / điểm khớp vừa tụt) → nghi ngờ, KHÔNG đoán bừa theo cầu cũ
    if "boundary" in cyc_info.get("pre_break", []) or "decay" in cyc_info.get("pre_break", []):
        return 0.5, 0.0
    cyc = cyc_info["cycle"]
    runs_done = len(counts) - 1
    last_run = runs_done % len(cyc)
    expected_count = cyc[last_run]
    actual_count = counts[-1] if counts else 1
    last_char = seq[-1]
    score = max(0.0, min(1.0, cyc_info.get("score") or 0.0))
    margin = 0.12 + 0.18 * score                    # 0.12 → 0.30 theo độ thuần
    if actual_count < expected_count:
        # run chưa đủ nhịp → phiên kế vẫn chạy CÙNG phía run đang chạy
        p = (0.5 + margin) if last_char == "T" else (0.5 - margin)
        return p, cyc_info["score"]
    # đủ nhịp → phiên kế ĐỔI phía, biên tin thấp hơn (đổi cầu vốn ít chắc hơn tiếp cầu)
    p = (0.5 - margin * 0.6) if last_char == "T" else (0.5 + margin * 0.6)
    return p, cyc_info["score"]

def _dcp_dice_fingerprint(sessions, window=50):
    """Phân tích xúc xắc: manipulation + shift."""
    if len(sessions) < 20:
        return {"manip": 0.0, "regime": "unknown", "shift": False}
    recent = sessions[-window:]
    totals = [s["point"] for s in recent if s.get("point") is not None]     # nguồn bootstrap không có điểm → bỏ qua
    if len(totals) < 15:
        return {"manip": 0.0, "regime": "unknown", "shift": False}
    mean = sum(totals) / len(totals)
    std = (sum((t - mean) ** 2 for t in totals) / len(totals)) ** 0.5
    mean_dev = abs(mean - 10.5) / 2.96          # 3d6 chuẩn: mean 10.5, std 2.96
    std_dev = abs(std - 2.96) / 2.96
    c = Counter(totals)
    H = -sum((v / len(totals)) * math.log2(v / len(totals)) for v in c.values())
    entropy_dev = max(0, (3.31 - H) / 3.31)
    if len(totals) > 5:
        var = sum((t - mean) ** 2 for t in totals) / len(totals)
        ac = (sum((totals[i] - mean) * (totals[i + 1] - mean) for i in range(len(totals) - 1))
              / (len(totals) - 1) / var) if var > 0 else 0
    else:
        ac = 0
    manip = (0.4 * min(1, mean_dev) + 0.2 * min(1, std_dev) + 0.2 * entropy_dev + 0.2 * min(1, abs(ac)))
    shift = False
    if len(totals) >= 40:
        recent10 = sum(totals[-10:]) / 10
        prev30 = sum(totals[-40:-10]) / 30
        if abs(recent10 - prev30) >= 1.5:
            shift = True
    regime = ("manipulated" if manip >= 0.50 else "structured" if manip >= 0.30 else "random")
    return {"manip": manip, "regime": regime, "shift": shift, "mean": mean, "std": std, "entropy": H, "autocorr": ac}

def _dcp_analyze_tf(seq, tf_name, state):
    """Phân tích 1 khung thời gian."""
    counts = [c for _, c in _dcp_rle(seq)]
    trans = _dcp_predict_transition(seq, counts, state)
    if not trans or trans["bridge"] == "unknown":
        return {"tf": tf_name, "p_tai": 50.0, "conf": 0.0, "bridge": "unknown", "p_change": 0.5,
                "next_bridge": None, "pre_break": []}
    # Cầu sắp đổi → dự theo cầu mới
    if trans["p_change"] >= 0.60 and trans["next_bridge"] not in (None, "unknown"):
        try:
            new_cyc = [int(x) for x in trans["next_bridge"].split("-") if x.isdigit()]
        except Exception:
            new_cyc = []
        if new_cyc:
            last_char = seq[-1]
            expected_first = new_cyc[0]
            # v26: theo cầu mới cũng KHÔNG p cứng — biên tin 0.15 theo điểm thuần
            _mg = 0.10 + 0.10 * max(0.0, min(1.0, trans.get("score") or 0.0))
            if counts[-1] < expected_first:
                p = (0.5 + _mg) if last_char == "T" else (0.5 - _mg)
                return {"tf": tf_name, "p_tai": p * 100, "conf": 60.0, "bridge": trans["bridge"],
                        "next_bridge": trans["next_bridge"], "p_change": trans["p_change"],
                        "pre_break": trans["pre_break"], "following": "new_bridge",
                        "score": trans["score"], "cycle_age": trans["cycle_age"]}
    # Follow cầu hiện tại
    p, conf = _dcp_follow_cycle(seq, counts, trans)
    return {"tf": tf_name, "p_tai": p * 100, "conf": conf * 100, "bridge": trans["bridge"],
            "p_change": trans["p_change"], "next_bridge": trans["next_bridge"], "score": trans["score"],
            "pre_break": trans["pre_break"], "cycle_age": trans["cycle_age"]}

def _dcp_update_weights(state, tf_results, actual):
    """Weight học online theo hit rate, không default."""
    w = state.setdefault("weights", {})
    for r in tf_results:
        name = r["tf"]
        w.setdefault(name, {"hits": 0.0, "total": 0.0, "weight": 1.0})
        pred = "TAI" if r["p_tai"] >= 50 else "XIU"
        hit = 1.0 if pred == actual else 0.0
        w[name]["hits"] = w[name]["hits"] * 0.95 + hit
        w[name]["total"] = w[name]["total"] * 0.95 + 1.0
        if w[name]["total"] >= 3:
            hr = w[name]["hits"] / w[name]["total"]
            w[name]["weight"] = max(0.2, min(3.0, 1.0 + (hr - 0.5) * 6))

def _dcp_get_weight(state, name):
    return state.get("weights", {}).get(name, {}).get("weight", 1.0)

def _dcp_update_cycle_lifespan(state, old_bridge, actual_runs):
    """Khi cầu đổi, ghi lại lifespan của cầu cũ."""
    if not old_bridge or old_bridge == "unknown":
        return
    cs = state.setdefault("cycle_stats", {})
    cs.setdefault(old_bridge, {"total_runs": 0, "count": 0})
    cs[old_bridge]["total_runs"] += actual_runs
    cs[old_bridge]["count"] += 1
    cs[old_bridge]["avg_runs"] = cs[old_bridge]["total_runs"] / cs[old_bridge]["count"]

def _dcp_wilson_lb(wins, total, z=1.96):
    if total == 0:
        return 0.0
    p = wins / total
    denom = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return max(0.0, center - margin)

def _dcp_honest_confidence(p_tai, state):
    hist = state.get("hit_history", [])
    if len(hist) >= 20:
        recent = hist[-100:]
        wins = sum(1 for h in recent if h == 1)
        wilson = _dcp_wilson_lb(wins, len(recent)) * 100
    else:
        wilson = 0.0
    raw = max(p_tai, 100 - p_tai)
    real = min(raw, 50 + wilson * 0.5)
    if wilson >= 55:   tier = "STRONG"
    elif wilson >= 50: tier = "OK"
    elif wilson >= 45: tier = "WEAK"
    else:              tier = "TOSS-UP"
    return real, wilson, tier

def dcp_analyze(sessions, state):
    """sessions: list dict {id, resultTruyenThong, point?}  ·  state: dict persistent của 1 bàn.
    Trả dict dự đoán hoặc None nếu < 25 phiên."""
    if len(sessions) < 25:
        return None
    seq = ["T" if s["resultTruyenThong"] == "TAI" else "X" for s in sessions]
    n = len(seq)

    fp = _dcp_dice_fingerprint(sessions, 50)
    state["_dice_shift_flag"] = fp["shift"]

    tf_results = []
    if n >= 15:  tf_results.append(_dcp_analyze_tf(seq[-15:], "S15", state))
    if n >= 30:  tf_results.append(_dcp_analyze_tf(seq[-30:], "S30", state))
    if n >= 60:  tf_results.append(_dcp_analyze_tf(seq[-60:], "M60", state))
    if n >= 120: tf_results.append(_dcp_analyze_tf(seq[-120:], "L120", state))

    base_p = seq[-100:].count("T") / min(100, n) if n > 0 else 0.5
    tf_results.append({"tf": "BASE", "p_tai": base_p * 100, "conf": 50.0, "bridge": "base_rate",
                       "p_change": 0.0, "next_bridge": None, "pre_break": []})

    total_w = 0.0
    total_p = 0.0
    for r in tf_results:
        w = _dcp_get_weight(state, r["tf"])
        if fp["regime"] == "manipulated" and r["tf"] in ("S15", "S30"):
            w *= 1.4
        if fp["regime"] == "random" and r["tf"] == "S15":
            w *= 0.7
        if r.get("conf", 50) < 40:
            w *= 0.5
        r["w"] = w
        total_w += w
        total_p += r["p_tai"] * w

    p_tai = total_p / total_w / 100 if total_w > 0 else 0.5
    known = [r for r in tf_results if r.get("bridge") not in ("unknown", "base_rate")]
    if not known:
        p_tai = 0.7 * base_p + 0.3 * p_tai
    p_tai = max(0.30, min(0.70, p_tai))
    predict = "TAI" if p_tai >= 0.5 else "XIU"

    # ── v26 CHỐNG WHIPSAW (đổi phía mỗi phiên là nguyên nhân thua cả chuỗi) ──
    # Cầu không đổi mỗi phiên: chỉ cho ĐỔI phía khi bằng chứng đổi đủ mạnh —
    # hoặc ≥2 khung đang nhận ra cầu đồng thuận phía mới, hoặc p lệch hẳn (≥12%).
    # Còn lại GIỮ phía cũ với p gần 50 (khuyến nghị đánh nhỏ), chờ xác nhận rồi mới đổi.
    _known_active = [r for r in tf_results
                     if r.get("bridge") not in ("unknown", None, "base_rate") and r.get("p_tai", 50) != 50]
    _agree_new = sum(1 for r in _known_active if (r["p_tai"] >= 50) == (predict == "TAI"))
    _prev_side = state.get("_last_side")
    flip_hold = False
    if (_prev_side in ("TAI", "XIU") and predict != _prev_side
            and _agree_new < 2 and abs(p_tai - 0.5) < 0.12):
        predict = _prev_side
        p_tai = 0.5 + (0.04 if predict == "TAI" else -0.04)
        flip_hold = True
    state["_last_side"] = predict

    # v26: LUỒNG TỐT NHẤT = khung có tỉ lệ đúng walk-forward cao nhất (trọng số > 1 là đang ăn)
    best_tf = None; best_w = 0.0
    for r in tf_results:
        if r.get("bridge") in ("unknown", None, "base_rate"):
            continue
        _w = _dcp_get_weight(state, r["tf"])
        if _w > best_w:
            best_w = _w; best_tf = r["tf"]

    real_conf, wilson, tier = _dcp_honest_confidence(p_tai * 100, state)

    active = [r for r in tf_results if r.get("p_tai", 50) != 50]
    if active:
        agree = sum(1 for r in active if (r["p_tai"] >= 50) == (predict == "TAI"))
        agreement = agree / len(active) * 100
    else:
        agreement = 0.0

    main_bridge = "unknown"; main_next = None; main_pchange = 0.5; main_pre_break = []; main_tf = None
    for tf_name in ("M60", "S30", "S15"):
        for r in tf_results:
            if r["tf"] == tf_name and r.get("bridge") not in ("unknown", "base_rate"):
                main_bridge = r["bridge"]; main_next = r.get("next_bridge")
                main_pchange = r.get("p_change", 0.5); main_pre_break = r.get("pre_break", []); main_tf = tf_name
                break
        if main_bridge != "unknown":
            break

    skip = False
    skip_reason = None
    if fp["regime"] == "random" and abs(p_tai - 0.5) < 0.04 and agreement < 60:
        skip = True; skip_reason = "no_edge_random"
    if main_bridge == "unknown" and abs(p_tai - 0.5) < 0.03:
        skip = True; skip_reason = "no_bridge_detected"

    return {"predict": predict, "confidence": real_conf, "wilson_lb": wilson, "tier": tier,
            "agreement": agreement, "p_tai": p_tai * 100, "p_xiu": (1 - p_tai) * 100,
            "bridge": main_bridge, "next_bridge": main_next, "p_change": main_pchange, "pre_break": main_pre_break,
            "main_tf": main_tf, "regime": fp["regime"], "manipulation": fp["manip"], "dice_shift": fp["shift"],
            "flip_hold": flip_hold, "agree_doi": _agree_new, "best_tf": best_tf, "best_w": round(best_w, 2),
            "tf_results": tf_results, "skip": skip, "skip_reason": skip_reason,
            "top_id": sessions[-1]["id"], "n": n}

def dcp_feedback(state, result, actual):
    """Gọi sau khi có kết quả phiên để học (weights · hit_history · tuổi thọ cầu)."""
    if not result or result.get("skip"):
        return
    _dcp_update_weights(state, result["tf_results"], actual)
    hit = 1 if result["predict"] == actual else 0
    state.setdefault("hit_history", []).append(hit)
    state["hit_history"] = state["hit_history"][-200:]
    prev_bridge = state.get("last_bridge")
    cur_bridge = result.get("bridge")
    if (prev_bridge and cur_bridge and prev_bridge != cur_bridge
            and prev_bridge != "unknown" and cur_bridge != "unknown"):
        age = state.get("last_cycle_age", 1)
        _dcp_update_cycle_lifespan(state, prev_bridge, age)
    state["last_bridge"] = result.get("next_bridge") or result.get("bridge")
    state["last_cycle_age"] = max(1, int(result.get("p_change", 0.5) * 10))

# ═══ v37: chuyên gia KÈO PHÂN TÍCH THẬT (thay tần suất nền khi chưa có bằng chứng) ═══
_V3_WDECAY = 0.85
_V3_LAGS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)
_V3_VW = (1.0, 0.7, 0.5)
_V3_TFS = (("S15", 15, 10, 2.6), ("S30", 30, 30, 2.4), ("M60", 60, 60, 2.2), ("L120", 120, 120, 2.2))

_V3_HYP = tuple((P, 1) for P in _V3_LAGS) + tuple((P, 3) for P in _V3_LAGS)

def _v3_vote(b, i, P, nv=3):
    """Phiếu cho bit vị trí i từ các bit cách P (nv=1) hoặc P, 2P, 3P (nv=3) bước. >0 = TÀI · <0 = XỈU · 0 = chưa có phiếu.
    nv=1 đổi cầu cực nhanh (không dính dữ liệu cầu cũ) · nv=3 khử nhiễu — fixed-share tự chọn cái nào đang đúng."""
    s = 0.0
    for k, w in enumerate(_V3_VW[:nv], 1):
        j = i - k * P
        if j < 0: break
        s += w if b[j] else -w
    return s

def _v3_hits(b, P, cnt):
    """Danh sách (đúng/sai) của chuyên gia lag-P ở `cnt` vị trí cuối."""
    n = len(b); out_ = []
    for i in range(max(P, n - cnt), n):
        v = _v3_vote(b, i, P)
        if v == 0: continue
        out_.append(1 if (v > 0) == bool(b[i]) else 0)
    return out_

def _v3_best_lag(b, w, min_m, z_min, skip=None):
    best = None
    for P in _V3_LAGS:
        if skip is not None and P == skip: continue
        h = _v3_hits(b, P, w)
        m = len(h)
        if m < min_m: continue
        a = sum(h) / m
        z = (a - 0.5) * math.sqrt(m) / 0.5
        if z < z_min or a < 0.70: continue
        sc = a - 0.004 * P                       # cầu ngắn hơn thắng khi hoà (1-1 thắng cả 2-2-2-2)
        if best is None or sc > best["sc"]:
            best = {"P": P, "hit": sum(h), "m": m, "acc": a, "sc": sc, "hits": h}
    return best

def _v3_name(b, P):
    if P == 1: return "BỆT"
    n = len(b)
    if n < P: return "unknown"
    tmpl = []
    for j in range(P):                           # mẫu chu kỳ = đa số của 3 chu kỳ gần nhất (khử nhiễu)
        pos = [b[n - P + j - k * P] for k in range(3) if n - P + j - k * P >= 0]
        tmpl.append(1 if sum(pos) * 2 > len(pos) else 0 if sum(pos) * 2 < len(pos) else pos[0])
    if all(x == tmpl[0] for x in tmpl): return "BỆT"
    k = 0
    while tmpl[k] == tmpl[k - 1]: k += 1
    r = tmpl[k:] + tmpl[:k]
    runs = [len(list(g)) for _, g in itertools.groupby(r)]
    for d in range(1, len(runs)):                # rút gọn chu kỳ lặp: 1-1-1-1 → 1-1 · 2-2-2-2 → 2-2
        if len(runs) % d == 0 and runs == runs[:d] * (len(runs) // d):
            runs = runs[:d]; break
    return _dcp_name_of(list(_dcp_canon(runs)))

def _v3_changepoint(hits, a_hold, h=0.05):
    """Xác suất cầu ĐÃ GÃY (Bayes tuần tự): hit → giảm, miss → nhân ~4 lần."""
    bk = 0.0
    for o in hits:
        bp = bk + (1 - bk) * h
        lh = a_hold if o else (1 - a_hold)
        num = bp * 0.5
        bk = num / (num + (1 - bp) * lh)
    return bk

_V3_ALPHA = {"S15": 0.10, "S30": 0.06, "M60": 0.04, "L120": 0.03}

def _v3_fs(b, w, alpha, eps=0.10):
    """FIXED-SHARE trên các giả thuyết 'cầu lag-P' (2 kiểu phiếu) + giả thuyết ngẫu nhiên R.
    Mỗi phiên: giả thuyết đoán đúng ×0.9, sai ×0.1, rồi chia sẻ α về tiên nghiệm → cầu mới chiếm lại trọng số sau 2-3 phiên,
    cầu cũ gãy thì mất trọng số ngay (không phải đợi 'phân tích lại'). Trả (trọng số, phiếu phiên kế)."""
    n = len(b); hyp = _V3_HYP
    prior = [0.30] + [0.70 / len(hyp)] * len(hyp)
    wt = prior[:]
    for i in range(max(0, n - w), n):
        for k, (P, nv) in enumerate(hyp, 1):
            v = _v3_vote(b, i, P, nv)
            wt[k] *= 0.5 if v == 0 else ((1 - eps) if (v > 0) == bool(b[i]) else eps)
        wt[0] *= 0.5
        tot = sum(wt)
        wt = [(1 - alpha) * x / tot + alpha * pr for x, pr in zip(wt, prior)]
    votes = [_v3_vote(b, n, P, nv) for (P, nv) in hyp]
    return wt, votes

def _v3_ctx(b, maxk=6, decay=0.95):
    """Markov bậc 1..maxk phân cấp (mỗi bậc lấy bậc thấp hơn làm tiên nghiệm) trên dữ liệu gần, có phai dần."""
    n = len(b)
    cnt = [dict() for _ in range(maxk + 1)]
    c0 = [0.0, 0.0]
    for i in range(n):
        wgt = decay ** (n - 1 - i)
        c0[b[i]] += wgt
        for k in range(1, maxk + 1):
            if i < k: break
            c = cnt[k].setdefault(tuple(b[i - k:i]), [0.0, 0.0]); c[b[i]] += wgt
    p = (c0[1] + 1.0) / (c0[0] + c0[1] + 2.0); depth = 0; ev = 0.0
    for k in range(1, maxk + 1):
        if n < k: break
        c = cnt[k].get(tuple(b[n - k:n]))
        if not c: break
        tot = c[0] + c[1]
        p = (c[1] + 2.0 * p) / (tot + 2.0); depth = k; ev = tot
    return p, depth, ev

def _v3_run(b, decay=0.99):
    """Hazard độ dài nhịp: P(nhịp kết thúc | đã dài l, nhịp trước dài pl)."""
    runs = [len(list(g)) for _, g in itertools.groupby(b)]
    if len(runs) < 3: return 0.5, 0
    cur = runs[-1]; prev = runs[-2]; done = runs[:-1]; m = len(done)
    e1 = {}; e2 = {}; tot_e = tot_n = 0.0
    for j, L in enumerate(done):
        wgt = decay ** (m - 1 - j); pl = min(done[j - 1], 8) if j else 0
        for l in range(1, L + 1):
            end = 1.0 if l == L else 0.0; lc = min(l, 14)
            a = e1.setdefault(lc, [0.0, 0.0]); a[0] += end * wgt; a[1] += wgt
            c = e2.setdefault((lc, pl), [0.0, 0.0]); c[0] += end * wgt; c[1] += wgt
            tot_e += end * wgt; tot_n += wgt
    p_end = (tot_e + 0.5) / (tot_n + 1.0)
    lc = min(cur, 14); pl = min(prev, 8)
    a = e1.get(lc)
    if a: p_end = (a[0] + 2.0 * p_end) / (a[1] + 2.0)
    c = e2.get((lc, pl))
    if c: p_end = (c[0] + 2.0 * p_end) / (c[1] + 2.0)
    p_end = max(0.03, min(0.97, p_end))
    return ((1 - p_end) if b[-1] else p_end), cur


def _v3_pick(bits):
    """KÈO PHÂN TÍCH THẬT khi engine nhịp gốc chưa có bằng chứng (thay 'tần suất nền' / 'phiếu yếu').
    3 chuyên gia: (1) cầu lag-P theo fixed-share ở 3 khung 15/30/60 · (2) Markov bậc 1–6 phân cấp · (3) hazard độ dài nhịp.
    Trộn trên log-odds; chuyên gia chưa có ý kiến thì im lặng. Trả (side, p_tai, nguồn mạnh nhất)."""
    b = [1 if x else 0 for x in bits]
    n = len(b)
    if n < 8:
        return None, 0.5, ""
    ex = []
    for name, w, alpha in (("cầu 15p", 15, 0.10), ("cầu 30p", 30, 0.06), ("cầu 60p", 60, 0.04)):
        if n < w // 2: continue
        wt, votes = _v3_fs(b, min(w, n), alpha)
        p = wt[0] * 0.5
        for k, v in enumerate(votes, 1):
            p += wt[k] * (0.5 if v == 0 else 0.9 if v > 0 else 0.1)
        if abs(p - 0.5) >= 0.04: ex.append((name, p, 1.0))
    pc, dep, _ = _v3_ctx(b[-300:])
    ex.append(("ngữ cảnh Markov bậc %d" % dep, pc, 1.0))
    pr, _ = _v3_run(b[-300:])
    ex.append(("hazard độ dài nhịp", pr, 1.0))
    zs = ws = 0.0; top = ("", 0.0)
    for nm, p, w in ex:
        p = min(0.93, max(0.07, p)); z = math.log(p / (1 - p)); zs += w * z; ws += w
        if abs(z) > abs(top[1]): top = (nm, z)
    z = zs / ws if ws else 0.0
    p = max(0.30, min(0.70, 1.0 / (1.0 + math.exp(-z))))
    if abs(p - 0.5) < 0.004:                       # hoà thật sự → theo hazard nhịp, KHÔNG mặc định TÀI
        p = 0.5 + (0.004 if pr >= 0.5 else -0.004)
    return ("TAI" if p >= 0.5 else "XIU"), p, top[0]

_DCP_NAMES = {"S15": 15, "S30": 30, "M60": 60, "L120": 120}
# v34.1 — CỔNG NGHỈ PHIÊN: không nhận ra cầu / thiếu bằng chứng thì KHÔNG đoán bừa theo tần suất nền
DCP_MIN_AGE = 4        # 1 cầu phải khớp ≥ 4 nhịp run mới được coi là "nhận ra cầu"
DCP_COOL_N = 20        # nghỉ nguội: xét 20 lệnh ảo gần nhất (kể cả phiên đang nghỉ, để biết khi nào lấy lại nhịp)
DCP_COOL_ACC = 0.40
_DCP_SKIP_TXT = {"no_edge_random": "xúc xắc đang ngẫu nhiên, các khung chưa đồng thuận — không có lợi thế",
                 "no_bridge_detected": "chưa nhận ra cầu nhịp sạch ở khung nào",
                 "no_bridge": "chưa nhận ra cầu nhịp nào — không đoán theo tần suất",
                 "weak_bridge": "cầu mới nhú (chưa đủ %d nhịp) hoặc đang ở điểm gãy — chưa có hướng" % DCP_MIN_AGE,
                 "conflict": "tín hiệu cầu ngược với tần suất nền — không rõ hướng",
                 "qc_conflict": "hội đồng 13 mẫu cầu (có lợi thế thống kê) chỉ phía ngược lại engine nhịp — không tự tin đánh ngược",
                 "bias_conflict": "kiểm định dài hạn (≥150 phiên) chỉ xúc xắc lệch thật về phía NGƯỢC LẠI — không đánh ngược bằng chứng thống kê",
                 "cool": "các lệnh ảo gần nhất sai nhiều — đang lấy lại nhịp"}

class _Core:
    """Kho dữ liệu thô của 1 bàn: chuỗi kết quả, chuỗi tổng điểm, chuỗi thua."""
    def __init__(self):
        self.seq = []; self.sums = []; self.loss_streak = 0
    def push(self, rows):
        for r in rows:
            self.seq.append(r["result"])
            if r.get("point") is not None: self.sums.append(r["point"])
        del self.seq[:-600]; del self.sums[:-600]
    def update(self, pred_side, actual_side, pk=None):
        self.loss_streak = 0 if pred_side == actual_side else self.loss_streak + 1

def _eng_windows(b):
    """3 chu kỳ 4 / 13 / 24 phiên: mỗi chu kỳ gọi tên loại cầu + phía nghiêng."""
    out = []
    for ten, w in (("NGẮN", 4), ("TRUNG", 13), ("DÀI", 24)):
        x = b[-w:]
        if len(x) < 3: continue
        n = len(x); t = sum(x); R = [r[1] for r in _c2_runs(x)]
        alt = sum(1 for i in range(1, n) if x[i] != x[i - 1]) / (n - 1); mx = max(R); maj = max(t, n - t) / n
        if alt >= 0.8: loai, ph = "1-1", 1 - x[-1]
        elif mx >= max(3, round(n * 0.6)): loai, ph = "BỆT", x[-1]
        elif maj >= 0.7: loai, ph = "NGHIÊNG", 1 if t * 2 > n else 0
        elif mx <= 2 and 0.45 <= alt < 0.8: loai, ph = "NHỊP 2", (x[-1] if R[-1] < 2 else 1 - x[-1])
        else: loai, ph = "HỖN HỢP", (None if t * 2 == n else (1 if t * 2 > n else 0))
        out.append({"tang": ten, "w": w, "loai": loai, "tai": t, "xiu": n - t, "alt": round(alt, 2),
                    "phia": None if ph is None else ("TAI" if ph else "XIU"),
                    "hanh_dong": None if ph is None else ("THEO" if ph == x[-1] else "BẺ")})
    return out

def _dcp_side_of(p):
    """p_tai theo % → 'TAI' / 'XIU' / None (50 đúng = không ý kiến)."""
    return "TAI" if p > 50 else "XIU" if p < 50 else None

class _DCPCore:
    """BỘ NÃO 1 BÀN — chạy DCP v2. Giữ nguyên hợp đồng cũ: observe / predict / learn."""
    NB = 48
    def __init__(self):
        self.engine = _Core()
        self.history = deque(maxlen=500); self.points = deque(maxlen=500); self._seen_ids = set()
        self._last_prediction = None; self.last_cycle = None
        self.loss_streak = 0; self.win_streak = 0
        self.hit = deque(maxlen=30); self.pred_sides = deque(maxlen=30)
        self.calib = deque(maxlen=400); self.cal = deque(maxlen=120)
        self.bits = deque(maxlen=200); self.t = 0
        self.sessions = deque(maxlen=600)                     # đầu vào của DCP
        self.dcp_state = {"weights": {}, "cycle_stats": {}, "hit_history": []}
        self.tf_hit = {}                                      # tf → 8 lần chấm gần nhất
        self.chain = deque(maxlen=60); self._bridge_now = None
        self.shadow = deque(maxlen=60)                        # kết quả "lệnh ảo" theo cầu (cả phiên nghỉ) — để nghỉ nguội không bị kẹt
        # v30: chấm điểm RIÊNG từng loại kèo — A = kèo ĐÁNG ĐÁNH (đủ bằng chứng), C = kèo THAM KHẢO
        self.hit_tier = {"A": deque(maxlen=100), "C": deque(maxlen=100)}
        self.qc_hit = deque(maxlen=30)                        # v38: hội đồng mẫu cầu đúng/sai gần đây → trọng số trong hỗn hợp

    # ── nuôi dữ liệu ──
    def observe(self, row):
        if not isinstance(row, dict): return False
        try: sid = int(row.get("id"))
        except (TypeError, ValueError): return False
        result = str(row.get("result", "")).strip().upper()
        if sid in self._seen_ids or result not in ("TAI", "XIU"): return False
        point = None
        try:
            point = int(row.get("point"))
            if not 3 <= point <= 18: return False
        except (TypeError, ValueError): pass
        self._seen_ids.add(sid)
        try:
            lp = self._last_prediction
            if lp and lp.get("n_at") == self.t and isinstance(lp.get("dcp"), dict):     # chấm dự đoán cho đúng phiên vừa ra
                dd = lp["dcp"]
                for r in dd.get("tf_results", ()):
                    self.tf_hit.setdefault(r["tf"], deque(maxlen=8)).append(1 if ("TAI" if r["p_tai"] >= 50 else "XIU") == result else 0)
                dcp_feedback(self.dcp_state, dd, result)
                if lp.get("cand"): self.shadow.append(1 if lp["cand"] == result else 0)
                if lp.get("qc_pred"): self.qc_hit.append(1 if lp["qc_pred"] == result else 0)
                self._last_prediction = None
        except Exception: pass
        self.chain.append(self._bridge_now)                   # cầu đang chạy lúc phiên này ra
        bit = 1 if result == "TAI" else 0
        self.t += 1
        self.bits.append(bit); self.history.append(bit)
        if point is not None: self.points.append(point)
        s = {"id": sid, "resultTruyenThong": result, "dices": row.get("dices", [])}
        if point is not None: s["point"] = point
        self.sessions.append(s)
        self.engine.push([{"result": result, "point": point, "dices": row.get("dices", [])}])
        return True

    # ── dự đoán phiên kế tiếp ──
    def predict(self):
        seq = list(self.engine.seq); n = len(seq); b = list(self.bits)
        last = b[-1] if b else None; rl = _last_run(seq)[1] if seq else 0
        w12 = b[-12:]; alt = sum(1 for i in range(1, len(w12)) if w12[i] != w12[i - 1]) / max(1, len(w12) - 1)
        mr12 = max(_run_lengths(seq[-12:])) if seq else 0
        loan = bool(len(w12) >= 8 and alt >= 0.58 and mr12 <= 2)
        win_ = _eng_windows(b)
        d = dcp_analyze(list(self.sessions), self.dcp_state)
        acc, n_ev = self._eval()

        # ── v27: quét ĐA DẠNG CẦU 1 lần mỗi phiên — dùng cho cả kèo chính lẫn THAM KHẢO ──
        _qc = None; _qc_side = None; _qc_k = 0; _qc_pred = None
        _bh = None                                            # v28: bias hunter

        if d is None:                                         # chưa đủ 25 phiên
            base_p = (sum(b[-100:]) / len(b[-100:])) if b else 0.5
            p = max(0.30, min(0.70, base_p)); lean = "TAI" if p >= 0.5 else "XIU"
            side = None; bo = True; conf = 50; tfs = []; cau = None; phu = None; uv = []
            che = "WARMUP"; why = "ĐANG THU THẬP — cần ≥ 25 phiên để DCP v2 phân tích (đang có %d)" % n
            agree = 0; self._bridge_now = None; wilson = 0.0; tier = "TOSS-UP"
            nhan = "cầu loạn · xen kẽ %d%% · bệt dài nhất %d" % (round(alt * 100), mr12)
            phu = {"trang_thai": "THU THẬP", "goi_y": why, "cau_truoc": None}
        else:
            p = d["p_tai"] / 100.0; lean = d["predict"]; bo = bool(d["skip"]); gate = d["skip_reason"] if bo else None
            wilson = d["wilson_lb"]; tier = d["tier"]
            # v27: hội đồng 13 mẫu cầu (walk-forward toàn lịch sử + Wilson) — chỉ kể tiếng khi CÓ lợi thế thống kê
            try:
                _qc = scan_cau_safe(seq, list(self.engine.sums))
                _th = (_qc or {}).get("tong_hop") or {}
                _qc_side = _th.get("phia")
                _qc_k = int(_th.get("tai") or 0) + int(_th.get("xiu") or 0)
            except Exception:
                _qc = None; _qc_side = None; _qc_k = 0
            # v28: kiểm định xúc xắc thật — z-test tỉ lệ · runs-test · χ² phân bố điểm
            try:
                _bh = _bias_hunter(seq, list(self.engine.sums) if len(self.engine.sums) == len(seq) else None)
            except Exception:
                _bh = None
            tfs = [r for r in d["tf_results"] if r["tf"] != "BASE"]
            ev = [r for r in tfs if r.get("bridge") not in ("unknown", None) and _dcp_side_of(r["p_tai"]) and (r.get("cycle_age") or 0) >= DCP_MIN_AGE]
            vote = sum(r.get("w", 1.0) * (1 if r["p_tai"] > 50 else -1) for r in ev)
            cand = None if (not ev or vote == 0) else ("TAI" if vote > 0 else "XIU")
            if not bo:
                if not any(r.get("bridge") not in ("unknown", None) for r in tfs): gate = "no_bridge"
                elif not ev or cand is None: gate = "weak_bridge"
                elif cand != lean: gate = "conflict"
                elif _qc_side is not None and _qc_k >= 1 and cand is not None and cand != _qc_side:
                    gate = "qc_conflict"                                  # v27: đa dạng cầu có bằng chứng phản chéo → hạ về THAM KHẢO
                elif _bh and _bh.get("side") and cand is not None and cand != _bh["side"]:
                    gate = "bias_conflict"                                # v28: bằng chứng thống kê dài hạn phản chéo → không đánh ngược
                else:
                    sh = list(self.shadow)[-DCP_COOL_N:]
                    if len(sh) >= DCP_COOL_N and sum(sh) / len(sh) < DCP_COOL_ACC: gate = "cool"
                bo = gate is not None
            side = None if bo else lean
            # v26: trần độ tin = _SC_CONF_HI (mặc định 70%) — bản cũ để lọt 90–95%
            # dù header hứa trần 70%. Con số >70% là phồng, làm user đánh to rồi cháy.
            act = [r for r in tfs if _dcp_side_of(r["p_tai"])]
            agree = min(3, sum(1 for r in act if _dcp_side_of(r["p_tai"]) == lean))
            # v31: ĐỘ TIN theo SỐ NGUỒN DỮ LIỆU ĐỒNG THUẬN — mỗi nguồn là một phép kiểm dữ liệu THẬT:
            #   1) engine nhịp nhận được cầu · 2) hội đồng mẫu cầu có bằng chứng cùng phía
            #   3) kiểm định xúc xắc lệch thật cùng phía · 4) ≥2 khung thời gian đồng thuận
            if bo:
                conf = 50
            else:
                _ng_src = 1 + (1 if _qc_side == lean else 0) + (1 if bool(_bh and _bh.get("side") == lean) else 0) + (1 if agree >= 2 else 0)
                conf = int(round(max(55, min(_SC_CONF_HI, 52 + 6 * _ng_src))))
            known = d["bridge"] not in ("unknown", None)
            self._bridge_now = d["bridge"] if known else None
            che = "NO_EDGE" if bo else "DCP-" + tier
            cau = phu = None; uv = []
            mr = next((r for r in tfs if r["tf"] == d["main_tf"]), None) if known else None
            if mr:
                ph = _dcp_side_of(mr["p_tai"]) or lean
                hd = ("THEO" if ((ph == "TAI") == bool(last)) else "BẺ") if last is not None else "THEO"
                th = list(self.tf_hit.get(mr["tf"], ())); h8 = sum(th); n8 = len(th)
                streak = 0
                for x in reversed(th):
                    if x: streak += 1
                    else: break
                pc = d["p_change"]; pre = d["pre_break"]; nb = d["next_bridge"]
                ch = list(self.chain); tuoi_chain = 1
                for m in reversed(ch):
                    if m == d["bridge"]: tuoi_chain += 1
                    else: break
                prev = next((m for m in reversed(ch) if m and m != d["bridge"]), None)
                sc = mr.get("score") or 0.0
                if pc >= 0.5:
                    tt = "SẮP GÃY"
                    gy = "CẦU %s SẮP ĐỔI — p(đổi) %d%% · tín hiệu: %s%s" % (d["bridge"], round(pc * 100), ", ".join(pre) or "—",
                                                                         (" · cầu kế: %s" % nb) if nb and nb != "unknown" else "")
                elif prev and tuoi_chain <= 3:
                    tt = "ĐỔI CẦU"; gy = "VỪA ĐỔI TỪ %s SANG %s — theo cầu mới, đừng bám cầu cũ" % (prev, d["bridge"])
                elif sc >= 0.9 and pc < 0.35:
                    tt = "VỮNG"; gy = "CẦU %s CHẮC (độ thuần %d%%) — giữ %s" % (d["bridge"], round(sc * 100), hd)
                else:
                    tt = "MỚI HÌNH THÀNH"; gy = "cầu %s mới nhận — theo nhưng chưa chắc" % d["bridge"]
                wt = self.dcp_state.get("weights", {}).get(mr["tf"], {})
                tot = wt.get("total", 0.0)
                cau = {"ma": "DCP_" + mr["tf"], "ten": "Cầu " + d["bridge"], "nhom": "NHỊP RUN · " + mr["tf"], "phia": ph, "hanh_dong": hd,
                       "streak": streak, "hit8": h8, "n8": n8, "diem": round((h8 / n8) if n8 >= 4 else sc, 3), "do_ro": round(sc, 3),
                       "tuoi": int(mr.get("cycle_age") or 1),
                       "dai_han": {"hit": int(round(wt.get("hits", 0.0))), "n": int(round(tot)), "ti_le": round(wt["hits"] / tot, 3) if tot > 0 else None},
                       "trang_thai": tt}
                phu = {"trang_thai": tt, "goi_y": gy, "cau_truoc": prev, "fit8": round(h8 / n8, 2) if n8 else None,
                       "fit_mid": None, "hit_mid": 0, "n_mid": 0, "cau_ke": nb if nb and nb != "unknown" else None, "p_doi_cau": round(pc, 2)}
                uv = [{"ma": "DCP_" + r["tf"], "ten": "Cầu %s · khung %s" % (r["bridge"], r["tf"]), "phia": _dcp_side_of(r["p_tai"]) or lean,
                       "hanh_dong": ("THEO" if ((_dcp_side_of(r["p_tai"]) or lean) == "TAI") == bool(last) else "BẺ") if last is not None else "THEO",
                       "diem": round(r.get("score") or 0.0, 3)}
                      for r in tfs if r is not mr and r.get("bridge") not in ("unknown", None)][:4]
                nhan = "%s · nhịp thứ %d (%d/%d) → %s %s · %s" % (cau["ten"], cau["tuoi"], h8, n8, hd, "TÀI" if ph == "TAI" else "XỈU", tt)
            else:
                phu = {"trang_thai": "CẦU LOẠN", "goi_y": "chưa khung nào nhận ra cầu nhịp sạch — dự theo phân tích v3 (cầu lag + Markov + hazard nhịp)", "cau_truoc": None}
                nhan = "cầu loạn · xen kẽ %d%% · bệt dài nhất %d" % (round(alt * 100), mr12)
            if bo:
                why = "Phân tích — " + _DCP_SKIP_TXT.get(gate, "chưa đủ lợi thế")
            else:
                why = "DCP v2 · đồng thuận %d%% · xúc xắc %s · %s" % (round(d["agreement"]), d["regime"], nhan)
                if d.get("flip_hold"):
                    why += " · GIỮ phía cũ: mới %d/%d khung nhận ra cầu hướng khác — chờ xác nhận đổi cầu, chưa flip theo 1 phiên" % (
                        d.get("agree_doi", 0), len([r for r in (d.get("tf_results") or []) if r.get("bridge") not in ("unknown", None, "base_rate")]))
                elif d.get("best_tf"):
                    _bw = d.get("best_w") or 1.0
                    _hr = max(0.0, min(1.0, (_bw - 1.0) / 6.0 + 0.5))
                    why += " · luồng tốt nhất: %s (%.0f%% ăn gần đây)" % (d["best_tf"], _hr * 100)
                if _bh:                                                # v28: nói rõ kết quả kiểm định xúc xắc
                    if _bh.get("side"):
                        why += " · KIỂM ĐỊNH XÚC XẮC: lệch thật — TÀI %d%% (%.1fσ) → lợi thế thật nghiêng %s" % (
                            round((_bh.get("ti_le_tai") or 0.5) * 100), _bh.get("z_tai") or 0.0, _bh["side"])
                    elif _bh.get("verdict") == "RANDOM":
                        why += " · kiểm định xúc xắc: RANDOM (%.1fσ) — sạch, không có lợi thế thật để thổi số" % (_bh.get("z_tai") or 0.0)
                    else:
                        why += " · kiểm định xúc xắc: %s — %s" % (_bh.get("verdict") or "?", _bh.get("ghi_chu") or "")
                # v31: mỗi kèo PHẢI ghi rõ dữ liệu đứng sau — hết kèo không nguồn
                _nguon_tx = "cầu nhịp %s · khung %s" % (d.get("bridge") or "?", d.get("main_tf") or "?")
                if _qc_side == side:
                    _nguon_tx += " + hội đồng %d mẫu cầu CÓ bằng chứng thống kê" % max(1, _qc_k)
                if _bh and _bh.get("side") == side:
                    _nguon_tx += " + kiểm định lệch thật (%.1fσ)" % (_bh.get("z_tai") or 0)
                if agree >= 2:
                    _nguon_tx += " + %d/%d khung đồng thuận" % (agree, len(act))
                why += " · NGUỒN: " + _nguon_tx

        # ── AUTO: luôn ra kèo, không CHỜ/NGHỈ. Phiên không đủ lợi thế vẫn ra nhưng gắn nhãn THAM KHẢO (độ tin cậy giữ 50%, không thổi phồng) ──
        tham_khao = False
        if ALWAYS_PREDICT and side is None:
            # v31: kèo dự phòng CŨNG phải có dữ liệu — mỗi tầng nguồn được ghi tên, hết nguồn mù
            # v38: KÈO CHÍNH = trộn 3 nguồn phân tích thật trên log-odds: DCP v3 (cầu lag fixed-share + Markov + hazard nhịp)
            #      + hội đồng 13 mẫu cầu (nghe theo độ đúng thật gần đây) + kiểm định xúc xắc lệch (nếu có)
            _nguon_pick = None; _pconf = 52; pick = None; _p3 = 0.5; _src3 = ""
            try:
                _s3, _p3, _src3 = _v3_pick(b)
            except Exception:
                _s3 = None
            if _s3:
                _z = math.log(_p3 / (1 - _p3)); _parts = ["%s TÀI %.0f%%" % (_src3, _p3 * 100)]
                _qcs = _qc_side if _qc_side in ("TAI", "XIU") else ((_qc or {}).get("tong_hop") or {}).get("phia_yeu")
                if _qcs in ("TAI", "XIU"):
                    _qh = list(self.qc_hit)
                    _sc = 0.6 if len(_qh) < 8 else max(0.0, min(1.0, (sum(_qh) / len(_qh) - 0.5) * 5.0))
                    _zq = (0.9 if _qc_side in ("TAI", "XIU") else 0.45) * _sc
                    _z += _zq if _qcs == "TAI" else -_zq
                    _qc_pred = _qcs
                    if _zq: _parts.append("hội đồng mẫu cầu %s" % SIDE_VN.get(_qcs, _qcs) if "SIDE_VN" in globals() else "hội đồng mẫu cầu %s" % _qcs)
                if _bh and _bh.get("side") in ("TAI", "XIU"):
                    _z += 0.6 if _bh["side"] == "TAI" else -0.6
                    _parts.append("xúc xắc lệch thật %.1fσ" % (_bh.get("z_tai") or 0))
                _ps = list(self.pred_sides)[-10:]; _hs = list(self.hit)[-10:]
                _pp = max(0.30, min(0.70, 1.0 / (1.0 + math.exp(-_z))))
                pick = "TAI" if _pp >= 0.5 else "XIU"
                _pconf = max(_pp, 1 - _pp) * 100
                _nguon_pick = " + ".join(_parts)
            pick = pick or _side_da_so_gan(seq)
            if pick in ("TAI", "XIU"):
                side = pick; tham_khao = False; conf = int(round(max(50, min(62, _pconf))))   # kèo thật từ thuật toán: độ tin = xác suất mô hình, không gắn nhãn tham khảo
                why = "Phân tích: %s — " % (_nguon_pick or "chưa đủ dữ liệu") + why.replace("Phân tích — ", "")
                if _bh:                                                # v28: giải thích vì sao 50% — kiểm định xúc xắc nói gì
                    if _bh.get("side"):
                        why += " · kiểm định xúc xắc: lệch thật — TÀI %d%% (%.1fσ) → kèo này đi theo phía lệch" % (
                            round((_bh.get("ti_le_tai") or 0.5) * 100), _bh.get("z_tai") or 0.0)
                    elif _bh.get("verdict") == "RANDOM":
                        why += " · kiểm định ≥150 phiên: xúc xắc RANDOM (%.1fσ) — độ tin giữ sát 50%% là con số trung thực" % (_bh.get("z_tai") or 0.0)
                    else:
                        why += " · kiểm định xúc xắc: %s — %s" % (_bh.get("verdict") or "?", _bh.get("ghi_chu") or "")
        # ── góc nhìn / tầng (UI admin) ──
        goc_nhin = []
        if d is not None:
            for r in d["tf_results"]:
                ps = _dcp_side_of(r["p_tai"])
                if ps is None: continue
                wt = self.dcp_state.get("weights", {}).get(r["tf"], {}); tot = wt.get("total", 0.0)
                is_base = r["tf"] == "BASE"
                goc_nhin.append({"ten": ("Tần suất %d phiên gần nhất" % min(100, n)) if is_base else "Cầu %s · %s" % (r["bridge"], r["tf"]),
                                 "nhom": "BASE RATE" if is_base else "KHUNG " + r["tf"], "phia": ps, "p_tai": round(r["p_tai"] / 100.0, 4),
                                 "acc": round(wt["hits"] / tot, 3) if tot >= 3 else 0.5, "n": int(round(tot)),
                                 "trong_so": round(0.2 * min(1.0, r.get("w", 1.0) / 3.0), 4),
                                 "mo_ta": "trọng số %.2f · %s" % (r.get("w", 1.0), ("báo gãy: " + ",".join(r["pre_break"])) if r.get("pre_break") else "cầu đang chạy")})
        if d is not None and tfs:
            tangs = []
            for r in tfs:
                wt = self.dcp_state.get("weights", {}).get(r["tf"], {}); tot = wt.get("total", 0.0); ph = _dcp_side_of(r["p_tai"])
                okb = r["bridge"] not in ("unknown", None)
                tangs.append({"tang": r["tf"], "window": _DCP_NAMES.get(r["tf"], 0), "trang_thai": "OK" if okb else "THIẾU",
                              "chu_ky": r["bridge"] if okb else "—", "vanh": r["bridge"] if okb else "—", "phia": ph if okb else None,
                              "do_manh": round((r.get("conf") or 0) / 100.0, 3), "acc": round(wt["hits"] / tot, 3) if tot >= 3 else None, "run_hien_tai": rl,
                              "mo_ta": "%s %dp: cầu %s → %s" % (r["tf"], _DCP_NAMES.get(r["tf"], 0), r["bridge"] if okb else "chưa rõ", ph or "trung lập")})
        else:
            tangs = [{"tang": w["tang"], "window": w["w"], "trang_thai": "OK" if w["phia"] else "THIẾU", "chu_ky": w["loai"], "vanh": w["loai"], "phia": w["phia"],
                      "do_manh": 0.0, "acc": None, "run_hien_tai": rl, "mo_ta": "%s %dp: %s → %s (T%d/X%d)" % (w["tang"], w["w"], w["loai"], w["phia"] or "trung lập", w["tai"], w["xiu"])} for w in win_]

        cau_nhanh = {"cau": ({"ten": cau["ten"], "trang_thai": "RÕ" if cau["trang_thai"] == "VỮNG" else cau["trang_thai"], "streak": cau["streak"],
                              "hit": cau["hit8"], "n": cau["n8"], "do_ro": cau["do_ro"], "hanh_dong": cau["hanh_dong"], "phia": cau["phia"]} if cau else None)}
        cyc = {"da_du_du_lieu": n >= 12, "tangs": tangs, "side": side or lean, "p_tai": round(p, 4), "dong_thuan": agree, "so_tang_chot": len(tfs) or len(win_),
               "cau_so": _cau_so_str(seq), "goc_nhin": goc_nhin, "cau_nhanh": cau_nhanh, "mo_ta": nhan,
               "quet_cau": scan_cau_safe(seq, list(self.engine.sums)), "kiem_dinh": _bh}
        self.last_cycle = cyc
        # ── v27: CHỈ SỐ ỔN ĐỊNH DÀI HẠN — engine ổn định = ít lật kèo vô nghĩa ──
        _ps = [x for x in self.pred_sides if x in ("TAI", "XIU")]
        _flips = sum(1 for i in range(1, len(_ps)) if _ps[i] != _ps[i - 1])
        _keep = int(round(100 * (1 - _flips / (len(_ps) - 1)))) if len(_ps) >= 2 else None
        _maxkeep = 0; _curk = 0
        for i in range(len(_ps)):
            _curk = _curk + 1 if i and _ps[i] == _ps[i - 1] else 1
            if _curk > _maxkeep: _maxkeep = _curk
        on_dinh = {"so_lenh": len(_ps), "lat_keo": _flips, "giu_phia": _keep, "chuoi_giu_dai_nhat": _maxkeep}
        if _keep is not None:
            why += " · ổn định: giữ phía %d%% (%d lật / %d lệnh gần nhất) · chuỗi giữ dài nhất %d" % (_keep, _flips, len(_ps), _maxkeep)

        # ── v30: MỨC ĐÁNH — tách tỉ lệ thắng THẬT của kèo có bằng chứng vs kèo tham khảo ──
        _a = list(self.hit_tier["A"]); _c = list(self.hit_tier["C"])
        _a_r = int(round(100 * sum(_a) / len(_a))) if len(_a) >= 5 else None
        _c_r = int(round(100 * sum(_c) / len(_c))) if len(_c) >= 5 else None
        muc_danh = "A" if (side in ("TAI", "XIU") and not tham_khao) else "C"
        if muc_danh == "A":
            why += " · MỨC ĐÁNH: A — ĐÁNG ĐÁNH (kèo A gần nhất: %s)" % ((_a_r is not None and "%d%% ăn" % _a_r) or "chưa đủ chấm")
        else:
            why += " · MỨC ĐÁNH: C — QUAN SÁT, đánh nhẹ hoặc bỏ (kèo C gần nhất: %s)" % ((_c_r is not None and "%d%% ăn" % _c_r) or "chưa đủ chấm")

        pl, nhom_b = self._pl_nhom(sum_h=(self.engine.sums[-1] if self.engine.sums else None), run_len=rl)
        c_v32 = {"cau": cau, "phu": phu, "ung_vien": uv, "chu_ky": {"nhan_dien": 15, "phu": 120}, "so_mau": len(tfs), "nhan": nhan,
                 "do_do": {"xen_ke": round(alt, 2), "bet_max": mr12, "tai_12": sum(w12), "xiu_12": len(w12) - sum(w12)}}
        cau_chon = {"cau_chon": ({"ten": cau["ten"], "mo_ta": nhan, "hanh_dong": cau["hanh_dong"], "phia": cau["phia"], "hit": cau["hit8"], "n": cau["n8"],
                                  "muc": "ĐÁNG_TIN" if cau["trang_thai"] == "VỮNG" else "THAM_KHẢO"} if cau else None), "chu_ky": win_}
        mod = {"tong": len(tfs), "dang_dung": sum(1 for r in tfs if r["bridge"] not in ("unknown", None)), "tham_khao": 0, "da_tat": 0, "ten_da_tat": [],
               "manh_nhat": [r["tf"] for r in tfs if r["bridge"] not in ("unknown", None)][:5]}
        voted_t = sum(1 for g in goc_nhin if g["phia"] == "TAI"); voted_x = sum(1 for g in goc_nhin if g["phia"] == "XIU")
        result = {"side": side, "confidence": conf, "p_tai": round(p, 4), "lean": lean, "bo_phien": (bo and not tham_khao), "tham_khao": tham_khao,
                  "reasoning": "%s %s%% | p(Tài)=%.1f%% | %s" % (side or "—", conf, p * 100, why),
                  "cau_v32": c_v32, "cau_nhanh": cau_nhanh, "cau_chon": cau_chon, "module": mod,
                  "huong": (("THEO" if side == ("TAI" if last else "XIU") else "BẺ") if (side and last is not None) else None),
                  "chuoi": "".join("T" if x == "TAI" else "X" for x in seq[-24:]),
                  "experts": {g["ten"]: g["trong_so"] for g in goc_nhin}, "expert_sides": {g["ten"]: g["phia"] for g in goc_nhin},
                  "signal_detail": {}, "goc_nhin": goc_nhin, "forced_skip": (bo and not tham_khao), "cau_loan": loan, "dong_thuan_chu_ky": agree,
                  "regime": "ĐẢO" if alt >= 0.62 else "BỆT" if alt <= 0.38 else "LẪN", "khung_da_phien": [], "chu_ky_3_tang": cyc,
                  "loss_streak": self.engine.loss_streak, "run_len": rl, "acc30": acc, "on_dinh": on_dinh, "kiem_dinh": _bh,
                  "muc_danh": muc_danh, "ty_le_loai_keo": {"A": _a_r, "C": _c_r},
                  "total_signals": len(goc_nhin), "models_voted_tai": voted_t, "models_voted_xiu": voted_x,
                  "evaluation": self._evaluation(n_ev, acc), "baseline_side": None, "baseline_p_tai": None, "pl": pl, "nhom": nhom_b,
                  "hard_reset": False, "inverse_mode": False,
                  "governor": {"che_do": che, "suc_manh": round(abs(p - 0.5) * 2, 4), "acc30": acc, "he_so_hieu_chinh": round(wilson / 100.0, 2),
                               "ly_do": "DCP v2: chu kỳ nhịp 4 khung · 4 tín hiệu báo gãy cầu · trọng số học online · tin cậy theo Wilson tỉ lệ đúng thật"},
                  "no_edge": bo, "dcp": d, "dcp_tier": tier, "n_at": self.t, "cand": (cand if d is not None else None), "qc_pred": _qc_pred, "skip_reason": (gate if d is not None else "warmup")}
        self._last_prediction = result
        return result

    # ── học sau khi có kết quả ──
    def learn(self, pk, y: bool):
        if not isinstance(pk, dict) or pk.get("side") not in ("TAI", "XIU"): return
        actual = "TAI" if y else "XIU"; won = pk["side"] == actual
        try:
            lu = ((pk.get("cau_v32") or {}).get("cau") or {}).get("ten") or "—"
            self.calib.append({"conf": int(pk.get("confidence") or 0), "che_do": (pk.get("governor") or {}).get("che_do") or "—",
                               "n_tang": int(pk.get("dong_thuan_chu_ky") or 0), "regime": pk.get("regime") or "—",
                               "ls": int(self.loss_streak), "luat": lu, "side": pk["side"], "win": bool(won)})
        except Exception: pass
        self.engine.update(pk["side"], actual, pk)
        self.hit.append(1 if won else 0); self.pred_sides.append(pk["side"])
        try: self.hit_tier["C" if pk.get("tham_khao") else "A"].append(1 if won else 0)   # v30: tỉ lệ thật tách theo loại kèo
        except Exception: pass
        self.loss_streak = 0 if won else self.loss_streak + 1; self.win_streak = 1 if won else 0

    def _eval(self):
        hits = list(self.hit)
        return (None, 0) if not hits else (round(sum(hits) / len(hits), 4), len(hits))
    def _evaluation(self, n_ev, acc):
        return {"n": n_ev, "accuracy_30": acc, "random_baseline": 0.5, "has_evidence": n_ev >= 20, "warning": ("Chưa đủ dữ liệu" if n_ev < 20 else None)}
    def _pl_nhom(self, sum_h=None, run_len=0):
        nhom = (("L" if sum_h <= 9 else "M" if sum_h <= 11 else "H") if sum_h is not None else None)
        acc, _ = self._eval()
        return ({"so_phien": len(self.engine.seq), "tong_truoc": sum_h, "nhom": nhom, "bệt": run_len, "p_tai_diem": None, "p_tai_nhom": None},
                {"loss_streak": self.engine.loss_streak, "hard_reset": False, "loss_tu_hoc": (round(1.0 - acc, 4) if acc is not None else None), "loss_thuat_toan": None})


def _cau_so_str(seq, limit=10):
    r = _run_lengths(list(seq)[-max(1, limit * 3):])
    return "-".join(str(int(x)) for x in r[-limit:]) if r else "—"


# ═══════════════════════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════════════════════
#  QUÉT LOẠI CẦU (v1) — nhiều loại cầu, mỗi loại được BACKTEST WALK-FORWARD trên lịch sử thật.
#  Mỗi mẫu cầu chỉ được "tin" khi khoảng tin cậy Wilson 98% nằm hẳn một phía của 50%.
#  Không có mẫu nào đạt lợi thế → nói thẳng "không có lợi thế", không bịa dự đoán.
# ═══════════════════════════════════════════════════════════════════════════════
_QC_MIN_N = 25          # tối thiểu số lần mẫu cầu từng xuất hiện mới được kết luận
_QC_Z = 2.33            # ~98% một phía (nhiều mẫu được thử nên khắt khe hơn 90%)
_QC_NAMES = {
    "BET3": "Bệt 3–4 phiên", "BET5": "Bệt dài ≥5", "ALT4": "1-1 (đảo) ≥4", "ALT6": "1-1 dài ≥6",
    "CK1": "Chu kỳ đều (2-2, 3-3…)", "CK2": "Chu kỳ 2 nhịp (1-2-1-2, 2-3-2-3…)", "CK3": "Chu kỳ 3 nhịp (1-2-3-1-2-3…)",
    "UP": "Bậc thang lên (1-2-3…)", "DN": "Bậc thang xuống (3-2-1…)",
    "NG": "Ngữ cảnh lặp (chuỗi này từng ra → thường ra gì)", "NGH10": "Nghiêng 10 phiên (≥70%)",
    "NGH20": "Nghiêng 20 phiên (≥65%)", "DIEM": "Điểm cực (tổng ≥15 hoặc ≤6)",
}

def _qc_expect(L, runs, p_exp):
    """Run hiện tại đang dài c; kỳ vọng dài p_exp → chưa đủ thì ĐI TIẾP, đủ rồi thì ĐỔI."""
    v, c = runs[-1]
    if p_exp < 1: return None
    return v if c < p_exp else 1 - v

def _qc_signals(runs, ps, i, sums):
    """Tín hiệu mọi mẫu cầu tại thời điểm có i phiên (chỉ dùng dữ liệu TRƯỚC phiên i). → {mã: (phía_bit, nhãn)}"""
    out = {}
    if not runs: return out
    v, c = runs[-1]; L = [r[1] for r in runs[:-1]]
    if 3 <= c <= 4: out["BET3"] = (v, "bệt %d %s" % (c, "TÀI" if v else "XỈU"))
    if c >= 5: out["BET5"] = (v, "bệt %d %s" % (c, "TÀI" if v else "XỈU"))
    if len(runs) >= 4 and c == 1 and all(r[1] == 1 for r in runs[-4:]):
        k = 0
        for r in reversed(runs):
            if r[1] == 1: k += 1
            else: break
        out["ALT4"] = (1 - v, "xen kẽ %d phiên liền" % k)
        if k >= 6: out["ALT6"] = (1 - v, "xen kẽ %d phiên liền" % k)
    for p, key in ((1, "CK1"), (2, "CK2"), (3, "CK3")):
        if len(L) >= 2 * p and L[-p:] == L[-2 * p:-p]:
            cyc = L[-p:]
            if p == 1 and cyc[0] < 2: continue
            if p > 1 and len(set(cyc)) == 1: continue
            s = _qc_expect(L, runs, L[-p])
            if s is not None:
                out[key] = (s, "cầu %s lặp 2 vòng · run hiện tại %d/%d" % ("-".join(map(str, cyc)), c, L[-p]))
    if len(L) >= 3:
        a, b_, d = L[-3:]
        if b_ == a + 1 and d == b_ + 1:
            s = _qc_expect(L, runs, d + 1)
            if s is not None: out["UP"] = (s, "bậc thang %d-%d-%d → kỳ vọng %d" % (a, b_, d, d + 1))
        elif b_ == a - 1 and d == b_ - 1 and d > 1:
            s = _qc_expect(L, runs, d - 1)
            if s is not None: out["DN"] = (s, "bậc thang %d-%d-%d → kỳ vọng %d" % (a, b_, d, d - 1))
    if i >= 10:
        t = ps[i] - ps[i - 10]
        if t >= 7: out["NGH10"] = (1, "%d/10 phiên gần nhất là TÀI" % t)
        elif t <= 3: out["NGH10"] = (0, "%d/10 phiên gần nhất là XỈU" % (10 - t))
    if i >= 20:
        t = ps[i] - ps[i - 20]
        if t >= 13: out["NGH20"] = (1, "%d/20 phiên gần nhất là TÀI" % t)
        elif t <= 7: out["NGH20"] = (0, "%d/20 phiên gần nhất là XỈU" % (20 - t))
    if sums is not None and 0 < i <= len(sums):
        sm = sums[i - 1]
        if sm >= 15: out["DIEM"] = (1, "tổng điểm vừa ra %d" % sm)
        elif sm <= 6: out["DIEM"] = (0, "tổng điểm vừa ra %d" % sm)
    return out

def scan_cau(seq, sums=None):
    """Quét ~13 loại cầu. Trả về từng mẫu: đang chạy không · ra gì · từng đúng bao nhiêu · có lợi thế thống kê không · lý do."""
    seq = list(seq); n = len(seq)
    if n < 8:
        return {"da_du_du_lieu": False, "so_phien": n, "ghi_chu": "cần ≥ 8 phiên để nhận diện cầu (đang có %d)" % n}
    b = [1 if s == "TAI" else 0 for s in seq]
    sm = list(sums) if (sums is not None and len(sums) == n) else None
    ps = [0]
    for x in b: ps.append(ps[-1] + x)
    stat = {k: [0, 0] for k in _QC_NAMES}
    ng_ctx = {L: {} for L in (3, 4, 5, 6, 7, 8)}        # v31: ngữ cảnh lặp dài hơn → nhận cầu tốt hơn
    runs = []

    def ng_sig(i):
        for L in (8, 7, 6, 5, 4, 3):
            if i < L: continue
            cnt = ng_ctx[L].get(tuple(b[i - L:i]))
            if cnt and cnt[0] + cnt[1] >= 4:
                m = max(cnt)
                if m / (cnt[0] + cnt[1]) >= 0.65:
                    return (1 if cnt[1] > cnt[0] else 0, "chuỗi %s từng ra %d lần → %d lần ra TÀI / %d lần ra XỈU" % (
                        "".join("T" if x else "X" for x in b[i - L:i]), cnt[0] + cnt[1], cnt[1], cnt[0]))
        return None

    now = {}
    for i in range(0, n + 1):
        sg = _qc_signals(runs, ps, i, sm); g = ng_sig(i)
        if g: sg["NG"] = g
        if i == n: now = sg; break
        if i >= 24:
            for k, (pr, _lb) in sg.items():
                stat[k][1] += 1; stat[k][0] += 1 if pr == b[i] else 0
        for L in (3, 4, 5, 6, 7, 8):
            if i >= L:
                key = tuple(b[i - L:i]); ng_ctx[L].setdefault(key, [0, 0])[b[i]] += 1
        if runs and runs[-1][0] == b[i]: runs[-1][1] += 1
        else: runs.append([b[i], 1])

    mau = []; votes_t = votes_x = 0.0; kt = kx = 0
    wy_t = wy_x = 0.0                                   # v28: phiếu YẾU — mẫu đang chạy nhưng chưa đủ mẫu/không vượt 50%
    for k, nm in _QC_NAMES.items():
        h, m = stat[k]; act = k in now
        lo, hi = _wilson(h, m, _QC_Z) if m else (0.0, 1.0)
        if m < _QC_MIN_N: kl, ct = "CHƯA ĐỦ MẪU", "mới thấy %d lần (cần ≥ %d) — chưa kết luận" % (m, _QC_MIN_N)
        elif lo > 0.5: kl, ct = "THEO", "đúng %d/%d (%.0f%%), cận dưới tin cậy %.0f%% > 50%% → có lợi thế THỐNG KÊ" % (h, m, h / m * 100, lo * 100)
        elif hi < 0.5: kl, ct = "BẺ", "chỉ đúng %d/%d (%.0f%%), cận trên %.0f%% < 50%% → đánh NGƯỢC mẫu" % (h, m, h / m * 100, hi * 100)
        else: kl, ct = "NGANG MAY RỦI", "đúng %d/%d (%.0f%%), khoảng tin cậy %.0f–%.0f%% còn chứa 50%% → chưa chứng minh được gì" % (h, m, h / m * 100, lo * 100, hi * 100)
        row = {"ma": k, "ten": nm, "dang_chay": act, "hit": h, "n": m, "ti_le": round(h / m, 3) if m else None,
               "can_duoi": round(lo, 3), "can_tren": round(hi, 3), "ket_luan": kl, "co_loi_the": kl in ("THEO", "BẺ"), "ly_do": ct}
        if act:
            pr, lb = now[k]; row["nhan"] = lb; row["phia_mau"] = "TAI" if pr else "XIU"
            fin = pr if kl != "BẺ" else 1 - pr
            row["phia"] = ("TAI" if fin else "XIU") if kl in ("THEO", "BẺ") else None
            if kl in ("THEO", "BẺ"):
                w = (lo - 0.5) if kl == "THEO" else (0.5 - hi)
                if fin: votes_t += w; kt += 1
                else: votes_x += w; kx += 1
            else:
                w_y = (row["ti_le"] or 0.5) - 0.5          # v28: mẫu chưa chứng minh → phiếu yếu theo tỉ lệ đúng thật của nó
                if w_y:
                    if fin: wy_t += w_y
                    else: wy_x += w_y
        mau.append(row)
    mau.sort(key=lambda r: (not r["dang_chay"], not r["co_loi_the"], -(r["n"] or 0)))
    dang = [r for r in mau if r["dang_chay"]]
    if votes_t == votes_x:
        th = {"phia": None, "co_loi_the": False, "tai": kt, "xiu": kx,
              "ly_do": ("%d mẫu cầu đang chạy nhưng KHÔNG mẫu nào có lợi thế thống kê — kèo do engine nhịp DCP + phân tích v3 quyết" % len(dang)) if dang
                       else "hiện không mẫu cầu nào đang chạy — kèo do engine nhịp DCP + phân tích v3 quyết"}
    else:
        side = "TAI" if votes_t > votes_x else "XIU"
        th = {"phia": side, "co_loi_the": True, "tai": kt, "xiu": kx,
              "ly_do": "%d mẫu cầu CÓ lợi thế thống kê nghiêng %s (TÀI %d · XỈU %d)" % (kt + kx, "TÀI" if side == "TAI" else "XỈU", kt, kx)}
    ut = ["CK3", "CK2", "CK1", "UP", "DN", "ALT6", "ALT4", "BET5", "BET3", "NG", "NGH10", "NGH20", "DIEM"]
    cur = next((r for k in ut for r in dang if r["ma"] == k), None)
    w20 = b[-20:]; alt20 = sum(1 for j in range(1, len(w20)) if w20[j] != w20[j - 1]) / max(1, len(w20) - 1)
    mr20 = max(_run_lengths(seq[-20:])) if seq else 0
    if cur:
        cht = {"ten": cur["ten"], "chi_tiet": cur["nhan"], "nhan_dien_them": [r["ten"] for r in dang if r is not cur]}
    else:
        cht = {"ten": "Cầu loạn / chưa thành hình", "nhan_dien_them": [],
               "chi_tiet": "xen kẽ %d%% · bệt dài nhất %d · TÀI %d/%d phiên gần nhất — chưa khớp mẫu cầu nào" % (round(alt20 * 100), mr20, sum(w20), len(w20))}
    # v28: phía YẾU = đa số mẫu đang chạy (kể cả chưa đủ mẫu), chấm theo tỉ lệ đúng thật — tránh kẹt một phía khi chưa có bằng chứng mạnh
    th["phia_yeu"] = ("TAI" if wy_t > wy_x else "XIU") if abs(wy_t - wy_x) > 0.02 else None
    th["phieu_yeu"] = {"tai": round(wy_t, 3), "xiu": round(wy_x, 3)}
    return {"da_du_du_lieu": True, "so_phien": n, "cau_hien_tai": cht, "mau": mau, "tong_hop": th, "dang_chay": len(dang),
            "ghi_chu": "Mỗi mẫu được backtest walk-forward (chỉ dùng dữ liệu trước phiên đó). Kết quả xúc xắc là ngẫu nhiên: KHÔNG có thuật toán nào đúng 100%; "
                       "hệ thống chỉ báo cầu nào có bằng chứng thống kê và nói rõ khi không có."}


def scan_cau_safe(seq, sums=None):
    try:
        return scan_cau(seq, sums)
    except Exception as e:
        return {"da_du_du_lieu": False, "so_phien": len(seq), "ghi_chu": "quét cầu tạm lỗi (%s) — engine chính vẫn chạy" % type(e).__name__}





# ══════════════════════════════════════════════════════════════════════════════
#  v28 BIAS HUNTER — kiểm định xúc xắc có THẬT SỰ ngẫu nhiên không
#  Đây là lợi thế DUY NHẤT có thật trong cờ bạc online: nếu RNG của nhà cái bị
#  lệch (bẩn), thống kê bắt được → đánh theo phía lệch. Nếu sạch → nói thẳng
#  RANDOM, không bịa lợi thế, không thổi tin cậy.
# ══════════════════════════════════════════════════════════════════════════════
_3D6_P = [1, 3, 6, 10, 15, 21, 25, 27, 27, 25, 21, 15, 10, 6, 3, 1]   # 216 tổ hợp, tổng 3→18

def _bias_hunter(seq, sums=None):
    """3 phép thử trên ≥150 phiên: z-test tỉ lệ TÀI (chuẩn 3d6 = 48.61%),
    runs-test nhịp T/X, χ² phân bố tổng điểm. Trả verdict + phía nếu lệch thật."""
    b = [1 if s == "TAI" else 0 for s in seq]
    n = len(b)
    out = {"n": n, "verdict": "CHƯA ĐỦ DỮ LIỆU", "side": None, "manh": 0.0, "ghi_chu": "", "z_tai": None, "z_run": None, "chi2": None, "ti_le_tai": None}
    if n < 150:
        out["ghi_chu"] = "cần ≥ 150 phiên để kiểm định nghiêm túc (đang có %d)" % n
        return out
    p0 = 0.4861
    pt = sum(b) / n
    se = (p0 * (1 - p0) / n) ** 0.5
    z_tai = (pt - p0) / se
    R = 1 + sum(1 for i in range(1, n) if b[i] != b[i - 1])
    n1 = sum(b); n0 = n - n1
    if n1 and n0:
        mu = 2.0 * n1 * n0 / n + 1.0
        sd = (((mu - 1.0) * (mu - 2.0)) / (n - 1)) ** 0.5 if n > 2 else 0.0
        z_run = (R - mu) / sd if sd > 0 else 0.0
    else:
        z_run = 0.0
    chi2 = None
    if sums and len(sums) == n:
        sv = [s for s in sums[-300:] if isinstance(s, int)]
        if len(sv) >= 150:
            obs = Counter(sv)
            exp = {i + 3: p / 216.0 * len(sv) for i, p in enumerate(_3D6_P)}
            chi2 = sum((obs.get(k, 0) - e) ** 2 / e for k, e in exp.items() if e >= 5)
    side = None; manh = 0.0; nd = []
    if abs(z_tai) >= 2.33:                                  # p < 1% hai phía
        side = "TAI" if z_tai > 0 else "XIU"
        manh = min(0.12, (abs(z_tai) - 2.33) * 0.02)
        nd.append("tỉ lệ TÀI %d/%d = %.1f%% lệch %.1fσ khỏi chuẩn 3d6 48.6%%" % (n1, n, pt * 100, abs(z_tai)))
    if abs(z_run) >= 1.96:
        nd.append("nhịp T/X KHÔNG ngẫu nhiên (runs z=%.2f — chuỗi xen kẽ/bệt lệch hẳn mô hình)" % z_run)
    if chi2 is not None and chi2 >= 25.0:
        nd.append("phân bố tổng điểm 3–18 lệch chuẩn (χ²=%.1f, df=15)" % chi2)
    lech_that = side is not None or abs(z_run) >= 1.96 or (chi2 is not None and chi2 >= 25.0)
    if side:
        out["verdict"] = "LỆCH THẬT" if abs(z_tai) >= 2.33 else "NGHI BẬN"
    elif lech_that:
        out["verdict"] = "NGHI BẬN (chưa rõ phía)"
    else:
        out["verdict"] = "RANDOM"
    out["side"] = side; out["manh"] = manh
    out["ghi_chu"] = "; ".join(nd) if nd else "xúc xắc qua được cả 3 phép thử — không có lợi thế thật để thổi số"
    out["z_tai"] = round(z_tai, 2); out["z_run"] = round(z_run, 2)
    out["chi2"] = round(chi2, 1) if chi2 is not None else None
    out["ti_le_tai"] = round(pt, 4)
    return out


# ════════════════════════════════════════════════════════════════════════════════
#  v54 ADAPTER — bọc _DCPCore (engine DCP v2) vào ĐÚNG hợp đồng engine cũ của
#  web_ab: analyze(sessions) / feedback(actual) / record_bet / state / load_state /
#  report / tick. Class Brain phía dưới và AutoBet KHÔNG phải đổi gì.
# ════════════════════════════════════════════════════════════════════════════════
class Engine:
    MIN_N = 25

    def __init__(self, cfg=None):
        self.core = _DCPCore()
        self._last_pk = None
        self._fed_n = 0                       # số phiên đã nạp (list phiên cũ→mới)
        self._last_key = None                 # vân tay phiên cuối đã nạp — phát hiện API tua lại
        self._id_ctr = 0
        self.regime = "—"
        self.cur_base = 0.5
        self.cur_cau = None
        self.cur_nhip = None

    @staticmethod
    def _skey(s):
        return (s.get("resultTruyenThong"), s.get("point"),
                tuple(s.get("dices") or []) if isinstance(s.get("dices"), (list, tuple)) else None)

    def _feed(self, sessions):
        """Nạp chỉ những phiên MỚI (web_ab đưa list đầy đủ cũ→mới mỗi lần phân tích)."""
        if len(sessions) < self._fed_n or (self._fed_n and self._last_key != self._skey(sessions[self._fed_n - 1])):
            # API tua lại / reset dữ liệu → dựng lại engine từ đầu cho sạch
            self.core = _DCPCore()
            self._fed_n = 0; self._last_key = None; self._last_pk = None
        for s in sessions[self._fed_n:]:
            row = dict(s)
            self._id_ctr += 1
            row.setdefault("id", self._id_ctr)
            row.setdefault("dices", [])
            row.setdefault("result", row.get("resultTruyenThong"))   # DCP observe đọc key 'result'
            try:
                self.core.observe(row)        # observe tự chấm điểm dự đoán trước + học DCP
            except Exception:
                pass
        if sessions:
            self._fed_n = len(sessions)
            self._last_key = self._skey(sessions[-1])

    def analyze(self, sessions):
        """Trả dict đúng hợp đồng engine cũ để ab_predict dùng lại y nguyên."""
        ok = [s for s in sessions if isinstance(s, dict) and s.get("resultTruyenThong") in ("TAI", "XIU")]
        try:
            self._feed(ok)
        except Exception:
            pass
        try:
            pk = self.core.predict()
        except Exception as e:
            # không bao giờ chết: rơi về cửa dự phòng theo dữ liệu thật
            _fs, _fw = _ab_fallback_side([s.get("resultTruyenThong") for s in ok])
            pk = {"side": _fs, "lean": _fs, "confidence": 50, "p_tai": 0.5, "bo_phien": False,
                  "tham_khao": False, "regime": "—",
                  "reasoning": "engine DCP lỗi (%s) — dùng cửa dự phòng: %s" % (type(e).__name__, _fw)}
        self._last_pk = pk
        side = pk.get("side") if pk.get("side") in ("TAI", "XIU") else \
            (pk.get("lean") if pk.get("lean") in ("TAI", "XIU") else None)
        if side is None:
            _fs, _fw = _ab_fallback_side([s.get("resultTruyenThong") for s in ok])
            side = _fs
        try:
            p_tai = float(pk.get("p_tai") or 0.5)
        except (TypeError, ValueError):
            p_tai = 0.5
        p_tai = max(0.02, min(0.98, p_tai))
        try:
            conf = int(round(float(pk.get("confidence") or 50)))
        except (TypeError, ValueError):
            conf = 50
        d = pk.get("dcp") if isinstance(pk.get("dcp"), dict) else {}
        bo = bool(pk.get("bo_phien")) and not bool(pk.get("tham_khao"))
        tfs = d.get("tf_results") or []
        n_model = len(tfs)
        agree = (d.get("agreement") or 0.0) / 100.0
        gate_txt = pk.get("skip_reason")
        ly_do = ("DCP v2: %s" % _DCP_SKIP_TXT.get(gate_txt, "chưa đủ lợi thế")) if (bo and gate_txt) else \
                (pk.get("reasoning") or "")
        self.regime = pk.get("regime") or "—"
        self.cur_cau = ((pk.get("cau_v32") or {}).get("cau") or None)
        self.cur_nhip = (d.get("bridge"), d.get("main_tf"), d.get("p_change"), d.get("pre_break"))
        return {"predict": side, "confidence": conf,
                "p_tai": round(100 * p_tai, 2), "p_raw": round(100 * p_tai, 2),
                "bet": not bo, "stake": 0, "edge": round(abs(p_tai - 0.5), 4),
                "agree": round(agree, 3), "valid_models": n_model if not bo else 0,
                "regime": self.regime, "reason": pk.get("reasoning") or "",
                "raw_signals": {}, "models": [r.get("tf") for r in tfs],
                "ly_do_bo": ly_do, "calib_T": 1.0,
                "cau": self.cur_cau, "nhip": self.cur_nhip,
                "dcp": d, "dcp_tier": pk.get("dcp_tier"),
                "kiem_dinh": pk.get("kiem_dinh"), "on_dinh": pk.get("on_dinh"),
                "muc_danh": pk.get("muc_danh")}

    def feedback(self, actual, signals=None, p_final=None, base=None, cau=None):
        pk = self._last_pk
        self._last_pk = None
        if isinstance(pk, dict) and pk.get("side") in ("TAI", "XIU"):
            try:
                self.core.learn(pk, actual == "TAI")
            except Exception:
                pass

    def record_bet(self, won, stake=1):
        pass                                  # DCP v2 tự học qua learn(), không cần thêm

    def tick(self):
        pass

    def report(self):
        d = self.core.last_cycle or {}
        try:
            hits = list(self.core.hit)
            acc = round(sum(hits) / len(hits), 3) if hits else None
        except Exception:
            acc = None
        return {"engine": "DCP v2 · ALWAYS_PREDICT", "n_phien": self.core.t,
                "acc": acc, "on_dinh": d.get("on_dinh"), "kiem_dinh": d.get("kiem_dinh"),
                "chu_ky_3_tang": d.get("chu_ky_3_tang"), "goc_nhin": d.get("goc_nhin")}

    def state(self):
        c = self.core
        try:
            return {"v": 55, "id_ctr": self._id_ctr, "fed_n": self._fed_n,
                    "last_key": list(self._last_key) if self._last_key else None,
                    "sessions": list(c.sessions), "dcp_state": c.dcp_state, "t": c.t,
                    "history": list(c.history), "bits": list(c.bits), "points": list(c.points),
                    "core_seq": list(c.engine.seq), "core_sums": list(c.engine.sums),
                    "loss_streak": c.engine.loss_streak,
                    "hit": list(c.hit), "pred_sides": list(c.pred_sides), "chain": list(c.chain),
                    "shadow": list(c.shadow),
                    "tf_hit": {k: list(v) for k, v in c.tf_hit.items()},
                    "hit_tier": {k: list(v) for k, v in c.hit_tier.items()},
                    "qc_hit": list(c.qc_hit), "_bridge_now": c._bridge_now, "last_cycle": c.last_cycle}
        except Exception:
            return {"v": 55}

    def load_state(self, s):
        if not isinstance(s, dict) or s.get("v") != 55:
            return
        c = self.core
        try:
            c.dcp_state = s.get("dcp_state") if isinstance(s.get("dcp_state"), dict) else \
                {"weights": {}, "cycle_stats": {}, "hit_history": []}
            c.t = int(s.get("t") or 0)
            for x in (s.get("history") or []): c.history.append(int(x))
            for x in (s.get("bits") or []): c.bits.append(int(x))
            for x in (s.get("points") or []):
                if x is not None: c.points.append(int(x))
            for row in (s.get("sessions") or []):
                if isinstance(row, dict): c.sessions.append(row)
            for x in (s.get("core_seq") or []): c.engine.seq.append(x)
            for x in (s.get("core_sums") or []):
                if x is not None: c.engine.sums.append(x)
            c.engine.loss_streak = int(s.get("loss_streak") or 0)
            for x in (s.get("hit") or []): c.hit.append(int(x))
            for x in (s.get("pred_sides") or []): c.pred_sides.append(x)
            for x in (s.get("chain") or []): c.chain.append(x)
            for x in (s.get("shadow") or []): c.shadow.append(int(x))
            for k, v in (s.get("tf_hit") or {}).items(): c.tf_hit[k] = deque(v, maxlen=8)
            for k, v in (s.get("hit_tier") or {}).items(): c.hit_tier[k] = deque(v, maxlen=100)
            for x in (s.get("qc_hit") or []): c.qc_hit.append(int(x))
            c._bridge_now = s.get("_bridge_now")
            c.last_cycle = s.get("last_cycle")
            self._id_ctr = int(s.get("id_ctr") or 0)
            self._fed_n = int(s.get("fed_n") or 0)
            lk = s.get("last_key")
            if isinstance(lk, list) and len(lk) == 3:
                self._last_key = (lk[0], lk[1], tuple(lk[2]) if isinstance(lk[2], list) else lk[2])
        except Exception:
            pass


# v54 FIX NameError khi boot (Render): ENGINE_DIR nằm ở engine cũ đã bị thay
# → khai báo lại ngay đây, trước mọi chỗ dùng (Brain / PredStream / AutoBet).
ENGINE_DIR = os.getenv("AB_ENGINE_DIR", os.path.dirname(os.path.abspath(__file__)) or ".")
try:
    os.makedirs(ENGINE_DIR, exist_ok=True)
except OSError:
    pass

# tên hiển thị phía (DCE dùng khi ghép câu giải thích)
SIDE_VN = {"TAI": "TÀI", "XIU": "XỈU"}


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


# ════════════════════════════════════════════════════════════════════════════════
#  v55 SOI CẦU — nhận diện cầu đang chạy (bệt / 1-1 / 2-2 / 3-1 / xoay chu kỳ...)
#  Giống mục "Soi cầu" trong game: đọc chuỗi phiên gần nhất, thử từng mẫu cầu,
#  chấm điểm mẫu nào khớp nhiều nhất → đề xuất PHIÊN KẾ nên theo cầu nào.
# ════════════════════════════════════════════════════════════════════════════════

def _cau_runs(pat):
    """Độ dài các cụm của mẫu cầu (gộp cả đầu-cuối nếu giống nhau)."""
    p = list(pat)
    for _ in range(len(p)):
        if p[0] != p[-1]:
            break
        p = p[1:] + p[:1]
    runs, cur, c = [], None, 0
    for x in p:
        if x == cur:
            c += 1
        else:
            if cur is not None:
                runs.append(c)
            cur, c = x, 1
    runs.append(c)
    return runs


def _cau_name(pat):
    """Tên cầu thân thiện: (1,)→'Bệt TÀI' · (1,0)→'Cầu 1-1' · (1,1,0,0)→'Cầu 2-2'..."""
    runs = _cau_runs(pat)
    if len(runs) == 1:
        return "Bệt %s" % ("TÀI" if pat[0] else "XỈU")
    return "Cầu " + "-".join(str(r) for r in runs)


def _soi_cau_analyze(seq, window=36, min_samp=8):
    """Nhận diện cầu từ chuỗi phiên (cũ→mới, chỉ nhận 'TAI'/'XIU').
    Trả về {"n": số phiên, "best": cầu khớp nhất, "list": các cầu xếp theo điểm}.
    Mỗi cầu: name, score (0..1 — tỉ lệ khớp khi đi ngược lịch sử), tot (số điểm
    kiểm tra), next (phiên kế nghiêng phía nào theo cầu đó)."""
    s = [1 if x == "TAI" else 0 for x in (seq or []) if x in ("TAI", "XIU")]
    n = len(s)
    res = {"n": n, "best": None, "list": []}
    if n < 10:
        return res
    W = min(window, n - 1)
    out, seen = [], set()
    # 1) cầu CHU KỲ 1..4 phiên: mẫu = L phiên cuối lặp lại → phiên kế = giá trị L phiên trước
    for L in (1, 2, 3, 4):
        pat = tuple(s[n - L:])
        key = min(tuple(list(pat[i:]) + list(pat[:i])) for i in range(L))   # gộp các phase cùng chu kỳ
        if key in seen:
            continue
        ok = tot = 0
        for i in range(n - L, max(n - L - W, -1), -1):
            if i - L < 0:
                break
            tot += 1
            if s[i] == s[i - L]:
                ok += 1
        if tot < min_samp:
            continue
        seen.add(key)
        out.append({"name": _cau_name(pat), "score": round(ok / float(tot), 3),
                    "tot": tot, "next": "TAI" if s[n - L] else "XIU", "loai": "chu_ky_%d" % L})
    # 2) BỆT đang chạy: đang bệt bao nhiêu tay + tỉ lệ bệt chạy tiếp trong quá khứ
    cur = 1
    for i in range(n - 2, -1, -1):
        if s[i] == s[-1]:
            cur += 1
        else:
            break
    if cur >= 2:
        hit = tot2 = 0
        for i in range(1, n - 1):
            if s[i] == s[i - 1]:
                tot2 += 1
                if s[i + 1] == s[i]:
                    hit += 1
        if tot2 >= 6:
            out.append({"name": "Bệt đang chạy %d tay" % cur,
                        "score": round(hit / float(tot2), 3), "tot": tot2,
                        "next": "TAI" if s[-1] else "XIU", "loai": "bet", "hot": True})
    if not out:
        return res
    out.sort(key=lambda d: (d["score"], d["tot"]), reverse=True)
    res["list"] = out[:6]
    res["best"] = out[0]
    return res


def _cau_big_road(seq, max_col=18):
    """Dãy bệt kiểu big road: mỗi cụm cùng phía là 1 cột {side, n}."""
    cols = []
    for x in (seq or []):
        if x not in ("TAI", "XIU"):
            continue
        if cols and cols[-1]["side"] == x:
            cols[-1]["n"] += 1
        else:
            cols.append({"side": x, "n": 1})
    return cols[-max_col:]



# ════════════════════════════════════════════════════════════════════════════════
#  v58 ĐOÁN TRƯỚC LÚC GÃY CẦU — "hazard" của từng kiểu cầu
#  Mỗi kiểu cầu (bệt, 1-1, 2-2, 1-2, 3-1...) là một bộ dự đoán f. Trong CHÍNH chuỗi
#  đang xem, đo xem mỗi lần cầu đó chạy được bao nhiêu tay thì gãy (độ dài chuỗi
#  đúng liên tiếp). Cầu đang chạy tay thứ k → xác suất gãy ngay tay k+1 =
#  (số lần từng gãy đúng ở k) / (số lần từng chạy tới k). Gãy nhiều ≥ 55% thì phiếu
#  đảo NGAY TRƯỚC khi cầu gãy, không đợi cầu mới hình thành.
# ════════════════════════════════════════════════════════════════════════════════
def _v58_predictors():
    P = [("bệt", lambda s, i: s[i - 1]), ("1-1", lambda s, i: "XIU" if s[i - 1] == "TAI" else "TAI")]
    for k in (2, 3, 4, 5):
        P.append(("chu kỳ %d" % k, (lambda kk: (lambda s, i: s[i - kk]))(k)))
    return P

def _v58_break_votes(seq, window=160, min_streak=3):
    """→ list (tên, phía_phiên_kế, trọng_số, xác_suất_gãy, k)"""
    s = _clean_seq(seq)[-window:]
    n = len(s)
    out = []
    if n < 24:
        return out
    for name, f in _v58_predictors():
        lo = 6
        hits = []
        for i in range(lo, n):
            hits.append(1 if f(s, i) == s[i] else 0)
        # chuỗi đúng liên tiếp ở đuôi
        k = 0
        for h in reversed(hits):
            if h:
                k += 1
            else:
                break
        if k < min_streak:
            continue
        # các chuỗi đúng đã KẾT THÚC (gãy) trong quá khứ
        reach = {}
        brk = {}
        cur = 0
        for h in hits[:len(hits) - k]:
            if h:
                cur += 1
            else:
                # chuỗi độ dài cur vừa gãy
                for j in range(1, cur + 1):
                    reach[j] = reach.get(j, 0) + 1
                brk[cur] = brk.get(cur, 0) + 1
                cur = 0
        # số lần từng chạy TỚI k, và gãy đúng sau k tay
        r = sum(v for kk, v in brk.items() if kk >= k)
        b = brk.get(k, 0)
        if r < 2:
            continue
        # làm mượt về 0.5 (Beta(1,1))
        pbreak = (b + 1.0) / (r + 2.0)
        conf = min(1.0, r / 8.0)
        edge = (pbreak - 0.5)
        if abs(edge) < 0.08:
            continue
        nxt = f(s, n)
        if pbreak > 0.5:
            nxt = "XIU" if nxt == "TAI" else "TAI"
        out.append((name, nxt, 6.0 + 110.0 * abs(edge) * conf, pbreak, k))
    return out


# ════════════════════════════════════════════════════════════════════════════════
#  v58 TỰ KHAI PHÁ CẦU — không giới hạn vài kiểu cầu có sẵn
#  Với MỌI ngữ cảnh m phiên gần nhất (m = 1..8) và ngữ cảnh theo độ dài chuỗi bệt gần nhất,
#  tool tự đếm trong lịch sử "sau ngữ cảnh này thường ra gì", TỰ CHẤM điểm bằng đánh
#  walk-forward (dự đoán rồi mới biết kết quả), rồi chỉ cho những ngữ cảnh đang đúng
#  thật (cận dưới Wilson > 50%) bỏ phiếu. Cầu lạ chưa ai đặt tên vẫn bị bắt nếu nó lặp lại.
# ════════════════════════════════════════════════════════════════════════════════
def _v58_mine_votes(seq, window=220, max_order=8, pts=None):
    s = _clean_seq(seq)[-window:]
    n = len(s)
    if n < 30:
        return []
    P = None
    if pts and len(pts) >= n:
        _pp = list(pts)[-n:]
        if all(isinstance(x, (int, float)) for x in _pp):
            P = [int(x) for x in _pp]
    b = [1 if x == "TAI" else 0 for x in s]
    # chuỗi độ dài bệt (RLE) để làm ngữ cảnh kiểu "bệt 2, bệt 3, bệt 2 → ?"
    runs = []
    for x in b:
        if runs and runs[-1][0] == x:
            runs[-1][1] += 1
        else:
            runs.append([x, 1])
    out = []
    def evaluate(keyfn, label, start):
        cnt = {}
        hist = []
        for i in range(start, n):
            k = keyfn(i)
            if k is None:
                continue
            c = cnt.get(k)
            if c and (c[0] + c[1]) >= 2:
                p = (c[1] + 0.5) / (c[0] + c[1] + 1.0)
                if abs(p - 0.5) > 0.12:
                    hist.append(1 if (p > 0.5) == (b[i] == 1) else 0)
            if c is None:
                c = cnt[k] = [0, 0]
            # nén theo thời gian: dữ liệu cũ giảm dần
            c[b[i]] += 1
        kf = keyfn(n)
        if kf is None or kf not in cnt:
            return None
        c = cnt[kf]
        tot = c[0] + c[1]
        if tot < 3 or len(hist) < 10:
            return None
        h = hist[-60:]
        m = len(h)
        ph = sum(h) / float(m)
        z = 1.64
        lb = (ph + z * z / (2 * m) - z * math.sqrt((ph * (1 - ph) + z * z / (4 * m)) / m)) / (1 + z * z / m)
        if lb <= 0.5:
            return None
        p = (c[1] + 0.5) / (tot + 1.0)
        if abs(p - 0.5) < 0.15:
            return None
        return (label, "TAI" if p > 0.5 else "XIU", 6.0 + 120.0 * (lb - 0.5) * min(1.0, tot / 6.0) * abs(p - 0.5) * 2, lb, tot)
    for m in range(1, max_order + 1):
        r = evaluate((lambda mm: (lambda i: tuple(b[i - mm:i]) if i >= mm else None))(m), "ngữ cảnh %d phiên" % m, m)
        if r:
            out.append(r)
    # ── NGỮ CẢNH THEO ĐIỂM (biểu đồ lên/xuống): vùng điểm, biến động, đảo chiều sau điểm cực ──
    if P is not None:
        def bk(v):
            return 0 if v <= 7 else (1 if v <= 10 else (2 if v <= 13 else 3))
        def sg(d):
            return 0 if abs(d) <= 1 else (1 if d > 0 else -1)
        pk = [
            ("điểm phiên trước", lambda i: ("e", P[i - 1]) if i >= 1 else None),
            ("vùng điểm 2 phiên", lambda i: ("z", bk(P[i - 1]), bk(P[i - 2])) if i >= 2 else None),
            ("vùng điểm + xu hướng lên/xuống", lambda i: ("d", bk(P[i - 1]), sg(P[i - 1] - P[i - 2])) if i >= 2 else None),
            ("đà 3 nhịp điểm", lambda i: ("m", sg(P[i - 1] - P[i - 2]), sg(P[i - 2] - P[i - 3]), bk(P[i - 1])) if i >= 3 else None),
            ("biên độ dao động", lambda i: ("v", min(3, abs(P[i - 1] - P[i - 2]) // 3), min(3, abs(P[i - 2] - P[i - 3]) // 3), 1 if P[i - 1] > 10 else 0) if i >= 3 else None),
        ]
        for lab, kf in pk:
            r = evaluate(kf, lab, 4)
            if r:
                out.append(r)
    # ngữ cảnh theo 2-3 chuỗi bệt gần nhất (độ dài, cắt ≤4) + tay đang chạy
    runidx = {}
    pos = 0
    for ri, (_, ln) in enumerate(runs):
        for _j in range(ln):
            runidx[pos] = (ri, _j + 1)
            pos += 1
    def rkey(depth):
        def f(i):
            if i >= n:
                ri, cur = len(runs) - 1, runs[-1][1]
            else:
                if i == 0 or (i - 1) not in runidx:
                    return None
                ri, cur = runidx[i - 1]
            if ri < depth:
                return None
            return (tuple(min(4, runs[ri - d][1]) for d in range(1, depth + 1)), min(cur, 6))
        return f
    for depth in (1, 2, 3):
        r = evaluate(rkey(depth), "nhịp bệt %d chặng" % depth, 6)
        if r:
            out.append(r)
    out.sort(key=lambda x: -x[2])
    return out[:4]

_AB_PRED_ERR = {"n": 0, "last": "", "ts": 0.0, "ok": 0}


# ═══════════ v61 · LÕI PHÂN TÍCH THẬT (thay lõi cũ; AB_ENGINE=legacy để quay lại lõi cũ) ═══════════
# Nguyên tắc: game ~ngẫu nhiên nên KHÔNG có "cầu mặc định". Mỗi tín hiệu là một bảng "ngữ cảnh → tần suất
# phiên kế" học từ chính dữ liệu (có co về 50% + trí nhớ mờ dần). Tín hiệu chỉ được TIN khi tự đo
# walk-forward (dự đoán rồi mới nhìn kết quả) cho thấy lệch khỏi ngẫu nhiên có ý nghĩa thống kê.
# Không tín hiệu nào đủ bằng chứng → p≈50%, hướng chỉ là nghiêng nhẹ, KHÔNG gọi là cầu.
AB_ENGINE = os.environ.get("AB_ENGINE", "tx").strip().lower()
_TX_SIGS = (("m1", 20.0), ("m2", 24.0), ("m3", 30.0), ("m4", 40.0),
            ("run", 24.0), ("sh20", 24.0), ("sh60", 24.0), ("alt8", 24.0))
_TX_NAME = {"m1": "nối 1 phiên", "m2": "nối 2 phiên", "m3": "nối 3 phiên", "m4": "nối 4 phiên",
            "run": "bệt/đảo theo chuỗi", "sh20": "cân bằng 20 phiên", "sh60": "cân bằng 60 phiên",
            "alt8": "nhịp đảo 8 phiên"}
_TX_LAMBDA = 0.997      # trí nhớ mờ dần (~330 phiên): cầu lúc này lúc kia → tự thích nghi
_TX_MU = 0.996          # cửa sổ tự đo hiệu quả từng tín hiệu (~250 lần dự đoán) — đã chạy thử để cân bằng nhận cầu thật vs không bịa cầu
_TX_Z_ON = 2.5          # ngưỡng ý nghĩa thống kê (đã tính nhiều tín hiệu cùng thử)
_TX_MIN_HIST = 40
_TX_CACHE = {}

def _tx_ctx(ys, t, cs, nm):
    if nm[0] == "m":
        k = int(nm[1])
        return tuple(ys[t - k:t]) if t >= k else None
    if nm == "run":
        if t < 1: return None
        last = ys[t - 1]; r = 1
        while r < t and r < 7 and ys[t - 1 - r] == last: r += 1
        return (last, r)
    if nm == "sh20":
        return min(4, int((cs[t] - cs[t - 20]) / 20.0 * 5)) if t >= 20 else None
    if nm == "sh60":
        return min(6, int((cs[t] - cs[t - 60]) / 60.0 * 7)) if t >= 60 else None
    if nm == "alt8":
        if t < 9: return None
        seg = ys[t - 9:t]
        return (sum(1 for i in range(1, 9) if seg[i] != seg[i - 1]), ys[t - 1])
    return None

def _tx_engine(ys):
    """ys: list 1=TÀI/0=XỈU (cũ→mới). Trả dict kết quả phân tích cho phiên KẾ TIẾP + số đo thật."""
    n = len(ys)
    ck = (n, tuple(ys[-40:]))
    if ck in _TX_CACHE: return _TX_CACHE[ck]
    cs = [0] * (n + 1)
    for i, v in enumerate(ys): cs[i + 1] = cs[i] + v
    st = {nm: {} for nm, _ in _TX_SIGS}
    H = {nm: 0.0 for nm, _ in _TX_SIGS}; N = dict(H); N2 = dict(H)
    state = {"w": 1.0}
    taken_hits = []                                   # kết quả thật của các lần engine "xuống tay"
    log = math.log

    def zof(nm):
        return (H[nm] - 0.5 * N[nm]) / (0.5 * math.sqrt(N2[nm])) if N[nm] >= 30 and N2[nm] > 0 else 0.0

    def predict(t):
        w = state["w"]; ps = {}
        for nm, S in _TX_SIGS:
            c = _tx_ctx(ys, t, cs, nm)
            if c is None: continue
            d = st[nm].get(c)
            ps[nm] = 0.5 if d is None else (d[0] + 0.5 * S * w) / (d[1] + S * w)
        num = den = 0.0; act = []
        for nm, p in ps.items():
            if abs(p - 0.5) < 0.005: continue
            z = zof(nm)
            if z >= _TX_Z_ON:
                wt = min(1.0, (z - _TX_Z_ON + 1.0) / 2.0)
                num += wt * log(p / (1 - p)); den += wt; act.append((nm, z, p))
        L = num / max(1.0, den)
        pe = 1.0 / (1.0 + math.exp(-L))
        taken = bool(act) and abs(pe - 0.5) >= 0.015
        return ps, pe, taken, act

    for t in range(n):
        ps, pe, taken, act = predict(t)
        y = ys[t]
        if t >= _TX_MIN_HIST and taken:
            taken_hits.append(1 if (pe > 0.5) == (y == 1) else 0)
        for nm, S in _TX_SIGS:
            if nm not in ps: continue
            p = ps[nm]
            if abs(p - 0.5) >= 0.005:
                hit = 1.0 if (p > 0.5) == (y == 1) else 0.0
                H[nm] = _TX_MU * H[nm] + hit; N[nm] = _TX_MU * N[nm] + 1.0; N2[nm] = _TX_MU * _TX_MU * N2[nm] + 1.0
            c = _tx_ctx(ys, t, cs, nm)
            d = st[nm].setdefault(c, [0.0, 0.0])
            d[0] += state["w"] * y; d[1] += state["w"]
        state["w"] /= _TX_LAMBDA
    ps, pe, taken, act = predict(n)
    best = max(((nm, zof(nm), p) for nm, p in ps.items() if abs(p - 0.5) >= 0.005), key=lambda x: x[1], default=None)
    rec = taken_hits[-300:]
    res = {"p_tai": pe, "taken": taken, "active": act, "best": best, "n_ps": len(ps),
           "hits": sum(rec), "n_taken": len(rec), "ps": ps}
    if len(_TX_CACHE) > 6: _TX_CACHE.clear()
    _TX_CACHE[ck] = res
    return res

def _ab_predict_core_tx(seq, pts, wins_hist, pressure=0.0, gate=True, sig_score=None,
                        brain=None, rows=None, vao_tien="mo"):
    ys = [1 if s == "TAI" else 0 for s in (seq or []) if s in ("TAI", "XIU")][-1500:]
    base = {"so_goc": 0, "edge": 0.0, "engine_bet": False, "regime": "—", "calib_T": 1.0,
            "models": len(_TX_SIGS), "agree": 0.0, "valid": len(ys)}
    if len(ys) < _TX_MIN_HIST:
        fb, why = _ab_fallback_side(seq)
        d = dict(base); d.update({"p": round(AB_TRUE_P, 4), "side": fb, "conf": 50, "che_do": "THU THẬP DỮ LIỆU",
             "take": bool(not gate), "goc": "mới có %d/%d phiên để phân tích — %s" % (len(ys), _TX_MIN_HIST, why),
             "p_tai": 50.0, "p_raw": 50.0})
        return d
    r = _tx_engine(ys)
    pt = r["p_tai"]
    if r["taken"]:
        side = "TAI" if pt > 0.5 else "XIU"
    elif r["best"] is not None:
        side = "TAI" if r["best"][2] > 0.5 else "XIU"; pt = 0.5 + (r["best"][2] - 0.5) * 0.25     # nghiêng nhẹ, KHÔNG phải cầu
    else:
        side = _ab_fallback_side(seq)[0]; pt = 0.5
    pc = pt if side == "TAI" else 1.0 - pt                       # xác suất phía được chọn (trong TÀI/XỈU)
    agree = (sum(1 for a in r["active"] if (a[2] > 0.5) == (side == "TAI")) / float(len(r["active"]))) if r["active"] else 0.0
    if r["taken"]:
        nm = ", ".join("%s (z=%.1f)" % (_TX_NAME[a[0]], a[1]) for a in sorted(r["active"], key=lambda a: -a[1])[:3])
        meas = (" · đo thật gần đây %d/%d = %d%%" % (r["hits"], r["n_taken"], round(100.0 * r["hits"] / r["n_taken"]))) if r["n_taken"] >= 10 else " · chưa đủ lệnh để đo"
        goc = "tín hiệu lệch có ý nghĩa thống kê: %s%s" % (nm, meas)
        che = "PHÂN TÍCH · CÓ LỆCH"
        last = "TAI" if ys[-1] == 1 else "XIU"
        regime = "BỆT" if side == last else "ĐẢO"
    else:
        zb = ("%.1f" % r["best"][1]) if r["best"] else "—"
        goc = "chưa cầu nào lệch khỏi ngẫu nhiên có ý nghĩa (tốt nhất z=%s < %.1f) — hướng nghiêng nhẹ, độ tin cậy ≈ 50%%" % (zb, _TX_Z_ON)
        che = "PHÂN TÍCH · KHÔNG LỆCH"; regime = "NHIỄU"
    take = True if not gate else bool(r["taken"])
    d = dict(base)
    d.update({"p": round(pc * (1.0 - 6.0 / 216.0), 4), "side": side, "conf": int(round(pc * 100)), "che_do": che,
              "take": take, "goc": goc, "so_goc": len(r["active"]), "edge": round(pc - 0.5, 4),
              "engine_bet": bool(r["taken"]), "regime": regime, "p_tai": round(pt * 100, 1), "p_raw": round(r["p_tai"] * 100, 1),
              "agree": round(agree, 2)})
    return d


def ab_predict(seq, pts, wins_hist, pressure=0.0, gate=True, sig_score=None,
               brain=None, rows=None, vao_tien="mo"):
    """v60 LỚP BẢO VỆ: mọi lỗi bên trong lõi dự đoán đều KHÔNG được làm thẻ đứng ở 'CHỜ'.
    Lỗi được ghi lại (xem /adm/health) và trả về cửa dự phòng xác định thay vì nuốt im lặng."""
    try:
        r = (_ab_predict_core if AB_ENGINE == "legacy" else _ab_predict_core_tx)(seq, pts, wins_hist, pressure, gate, sig_score, brain, rows, vao_tien)
        _AB_PRED_ERR["ok"] += 1
        return r
    except Exception as e:
        _AB_PRED_ERR["n"] += 1
        _AB_PRED_ERR["ts"] = time.time()
        _AB_PRED_ERR["last"] = "%s: %s" % (type(e).__name__, e)
        try:
            print("[PREDICT] lỗi lõi dự đoán → cửa dự phòng:\n%s" % traceback.format_exc()[-1500:], flush=True)
        except Exception:
            pass
        fb, why = _ab_fallback_side(seq)
        always = (str(vao_tien or "mo") == "mo")
        return {"p": round(AB_TRUE_P, 4), "side": fb, "conf": 50, "che_do": "DỰ PHÒNG",
                "take": bool(always and not gate),
                "goc": "lõi dự đoán gặp lỗi (%s) — cửa dự phòng: %s" % (_AB_PRED_ERR["last"][:80], why),
                "so_goc": 0, "edge": 0.0, "engine_bet": False, "regime": "—",
                "p_tai": 50.0, "p_raw": 50.0, "calib_T": 1.0, "models": 0, "agree": 0.0, "valid": 0}


def _ab_predict_core(seq, pts, wins_hist, pressure=0.0, gate=True, sig_score=None,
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
                    "che_do": "DCP v2 · WARMUP", "take": True,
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

    base_txt = ("DCP v2 · %s %d%% · lợi thế %.1f%% · đồng thuận %.0f%% · %d mô hình kiểm chứng · chế độ %s"
                % (side, conf, edge * 100, agree * 100, vm, regime))
    if take:
        che = "DCP v2 · BIÊN ĐỦ" if eng_bet else "DCP v2 · LUÔN CƯỢC"
        goc = base_txt
        if not eng_bet and d.get("ly_do_bo"):
            goc += " · engine chưa đủ biên (%s) nhưng chốt đang để LUÔN CƯỢC" % d.get("ly_do_bo")
        if pressure >= 0.3:
            goc += " · đang siết nhẹ vì winrate gần đây thấp"
    else:
        che = "DCP v2 · BỎ PHIÊN"
        goc = "v37 BỎ PHIÊN: %s · (%s)" % (d.get("ly_do_bo") or "không đủ điều kiện", base_txt)
    # ══ v57: CỔNG ỔN ĐỊNH DÀI HẠN — tiền thật chỉ đi khi lợi thế ĐO ĐƯỢC không âm ══
    # wins_hist = kết quả thật do chính tool tự chấm (AutoBet: lệnh đã đánh;
    # PredStream: lệnh ảo bóng). Đo được ≥20 mẫu mà đang THUA là tự ngừng vào
    # tiền, chỉ phân tích + ghi rõ lý do, cho tới khi lấy lại lợi thế.
    _edge_stop = False
    if AB_EDGE_GATE and not gate and always and take:
        _sh = [1 if v else 0 for v in (wins_hist or [])][-20:]
        if len(_sh) >= 20:
            _acc = sum(_sh) / float(len(_sh))
            if _acc < AB_EDGE_MIN:
                take = False
                _edge_stop = True
                che = "DCP v2 · NGHỈ VÌ LỢI THẾ ÂM"
                goc += (" · CỔNG ỔN ĐỊNH: đúng %d%% trên %d lệnh gần nhất là DƯỚI %.0f%% → ngừng vào tiền, "
                        "chỉ phân tích cho tới khi thuật toán lấy lại nhịp (tắt cổng: AB_EDGE_GATE=0)"
                        % (round(_acc * 100), len(_sh), AB_EDGE_MIN * 100))
    res = {"p": round(AB_TRUE_P, 4), "side": side, "conf": conf, "che_do": che,
           "take": bool(take), "edge_gate": _edge_stop, "goc": goc, "so_goc": n_model,
           "edge": round(edge, 4), "engine_bet": eng_bet, "regime": regime,
           "p_tai": p_tai, "p_raw": p_raw, "calib_T": T, "models": n_model,
           "agree": round(agree, 3), "valid": vm}
    # ══ v56 HỘI ĐỒNG PHÂN TÍCH THẬT — không cho MỘT engine ôm chìa nằm im ══
    # Mỗi phiên bầu lại từ đầu bằng dữ liệu THẬT:
    #   · phiếu ENGINE DCP (trọng số = độ tự tin engine)
    #   · phiếu từng TÍN HIỆU mẫu cầu (trọng số theo độ chính xác THẬT đo được
    #     bằng walk-forward — tín hiệu đang sai nhiều bị ĐỔI CHIỀU phiếu, tính
    #     như tín hiệu ngược, không cho góp tiếng sai mãi)
    #   · phiếu SOI CẦU (cầu đang khớp nhiều nhất, trọng số = độ khớp)
    # Phía nào nặng phiếu hơn thì theo phía đó → chìa đổi theo phân tích, không cố định.
    _votes = {"TAI": [], "XIU": []}
    _votes[side].append(("ENGINE DCP", max(10.0, (float(conf) - 50.0) * 4.0 + 10.0)))   # v59: conf 50% ≈ 10 điểm, 60% ≈ 50 điểm
    try:
        _sigsc = sig_score or {}
        for _nm, (_t, _m) in _algo_signals(seq).items():
            if _m < AB_MIN_SUPPORT:
                continue
            _a = AB_SHRINK_A.get(_nm, 8.0)
            _vside = "TAI" if ((_t + _a * 0.5) / (_m + _a)) > 0.5 else "XIU"
            _acc_d = _sigsc.get(_nm)
            _acc = (sum(_acc_d) / float(len(_acc_d))) if (_acc_d and len(_acc_d) >= 8) else 0.5
            _inv = _acc < 0.45                       # tín hiệu đang SAI nhiều → đảo phiếu
            _eff = (1.0 - _acc) if _inv else _acc
            _w = max(8.0, min(60.0, (_eff - 0.5) * 300.0 + 12.0))   # v59: 50% ≈ 12 điểm, 60% ≈ 42 điểm
            if _inv:
                _vside = "XIU" if _vside == "TAI" else "TAI"
            _votes[_vside].append(("%s%s(%d%% đúng)" % (_nm, "↔đảo" if _inv else "", round(_eff * 100)), _w))
    except Exception:
        pass
    try:
        _sc = _soi_cau_analyze(seq)
    except Exception:
        _sc = None
    _scb = (_sc or {}).get("best")
    if _scb:
        res["soi_cau"] = _scb
        # _ab_wilson trả về (lo, hi) → chỉ lấy cận dưới [0], nếu không so sánh tuple với float sẽ nổ TypeError
        _lbc = _ab_wilson(int(round(_scb["score"] * _scb["tot"])), _scb["tot"])[0] if _scb.get("tot") else 0.0
        res["goc"] += " · soi cầu: %s khớp %.0f%% (%d phiên gần nhất) → phiên kế nghiêng %s" % (
            _scb["name"], _scb["score"] * 100, _scb["tot"], SIDE_VN.get(_scb["next"], _scb["next"]))
        # v59: cầu chỉ được bỏ phiếu khi THẬT SỰ lệch hơn tung đồng xu (cận dưới Wilson > 52%).
        # Trước đây khớp 50% vẫn nặng 50 điểm phiếu → nhiễu át hết, cầu loạn.
        if _scb.get("tot", 0) >= 14 and _lbc > 0.52:
            _votes[_scb["next"]].append(("cầu %s" % _scb["name"], max(20.0, min(78.0, 20.0 + (_lbc - 0.52) * 400.0))))
        else:
            res["goc"] += " (cầu chưa đủ chắc → không bỏ phiếu)"
    try:
        _mv = _v58_mine_votes(seq, pts=pts)
        for _lb, _sd, _w, _q, _t in _mv:
            _votes[_sd].append(("tự khai phá · %s (đúng ≥%.0f%%, %d mẫu)" % (_lb, _q * 100, _t), _w))
        if _mv:
            res["goc"] += " · tự khai phá: %s → %s (đúng ≥%.0f%% đo thật)" % (_mv[0][0], SIDE_VN.get(_mv[0][1], _mv[0][1]), _mv[0][3] * 100)
    except Exception:
        pass
    try:
        _bv = _v58_break_votes(seq)
        _bvs = sorted(_bv, key=lambda x: -x[2])[:3]
        for _nm, _sd, _w, _pb, _k in _bvs:
            _votes[_sd].append(("%s tay %d%s" % (_nm, _k, " ⚡sắp gãy" if _pb > 0.5 else " còn chạy"), _w))
        if _bvs:
            _t = _bvs[0]
            res["goc"] += " · đo vòng đời cầu: %s đang chạy tay %d, xác suất gãy tay kế %.0f%% → %s" % (
                _t[0], _t[4], _t[3] * 100, SIDE_VN.get(_t[1], _t[1]))
    except Exception:
        pass
    _wt = sum(w for _, w in _votes["TAI"])
    _wx = sum(w for _, w in _votes["XIU"])
    _final = "TAI" if _wt >= _wx else "XIU"
    # v59 HYSTERESIS: phiếu sát nhau (<10%) thì GIỮ phía lệnh trước, hết nhảy TÀI↔XỈU mỗi phiên
    try:
        _pv = getattr(br, "_v58_sides", None) or {}
        _last = _pv[max(k for k in _pv if k < n)] if any(k < n for k in _pv) else None
        if _last in ("TAI", "XIU") and _last != _final and abs(_wt - _wx) < 0.10 * ((_wt + _wx) or 1.0):
            _final = _last
    except Exception:
        pass
    _total = (_wt + _wx) or 1.0
    _share = max(_wt, _wx) / _total
    if _final != side and (max(_wt, _wx) - min(_wt, _wx)) >= max(12.0, 0.18 * _total):
        # phiếu ngược engine MẠNH HƠN RÕ RỆT → đảo theo hội đồng (phân tích thật thắng)
        res["side"] = _final
        res["conf"] = max(conf, min(AB_CONF_MAX, int(round(50 + (_share - 0.5) * 60))))
        res["goc"] += " · 🗳 HỘI ĐỒNG đảo chìa: %s nặng phiếu %.0f vs %.0f — engine một mình không đủ cà chớn" % (
            SIDE_VN.get(_final, _final), max(_wt, _wx), min(_wt, _wx))
    elif _final == side:
        res["conf"] = max(conf, min(AB_CONF_MAX, int(round(50 + (_share - 0.5) * 40))))
    # ══ v58 BỘ CÂN BẰNG PHÍA — chống "lệnh một phía" khi bằng chứng yếu ══
    # Không đoán bừa: chỉ chạm vào khi (a) dự đoán đã nghiêng một phía quá lâu/quá nhiều
    # VÀ (b) phiếu hội đồng phiên này sát nhau (không có cầu rõ). Cầu bệt/1-1 thật có
    # phiếu áp đảo nên KHÔNG bị đảo. Phía đảo là phía có phiếu cao hơn trong chính cuộc bầu.
    try:
        _hd = getattr(br, "_v58_sides", None)
        if _hd is None:
            _hd = {}
            br._v58_sides = _hd
        _prev = [_hd[k] for k in sorted(_hd) if k < n][-24:]
        _cur = res["side"]
        _oth = "XIU" if _cur == "TAI" else "TAI"
        _run = 0
        for _x in reversed(_prev):
            if _x == _cur:
                _run += 1
            else:
                break
        _skew = (_prev[-20:].count(_cur) / float(len(_prev[-20:]))) if len(_prev) >= 10 else 0.5
        _wc = _wt if _cur == "TAI" else _wx
        _wo = _wx if _cur == "TAI" else _wt
        _sh = _wc / float(_total)
        _flip = False
        # v59: KHÔNG ép đảo khi đang có cầu rõ. Chỉ đảo khi cùng phía ≥6 lệnh liền,
        # phiếu gần hoà (<55%) và KHÔNG có cầu bệt/1-1 đang khớp mạnh.
        _cau_manh = bool(_scb and _scb.get("tot", 0) >= 14 and _scb.get("score", 0) >= 0.62)
        if not _cau_manh and _run >= 6 and _sh < 0.55:
            _flip = True
        if _flip:
            res["side"] = _oth
            res["conf"] = max(50, min(res.get("conf") or 50, 56))
            res["goc"] += (" · ⚖ CÂN BẰNG PHÍA: %s đã ra %d lệnh liền / %.0f%% trong 20 lệnh gần nhất mà phiếu chỉ nghiêng %.0f%% → "
                           "bằng chứng yếu, chuyển sang %s" % (SIDE_VN.get(_cur, _cur), _run, _skew * 100, _sh * 100, SIDE_VN.get(_oth, _oth)))
        _hd[n] = res["side"]
        if len(_hd) > 400:
            for _k in sorted(_hd)[:-200]:
                _hd.pop(_k, None)
    except Exception:
        pass
    return res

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
        self.paused = False                            # SKIP: đang dừng cược chờ dự đoán bóng thắng
        self.ever_paused = False                       # đã từng vào SKIP trong ca chạy này
        self.shadow = None                             # dự đoán bóng đang đi: {"side": ...}
        self.pressure = 0.0                            # độ siết ngưỡng theo winrate gần đây (0..1)
        self.cred = None                               # (user, pw) game — chỉ trong RAM
        self.brain = _brain(self.ban, "runner")        # ENGINE v37: não riêng từng bàn (học + lưu đĩa)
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

    # ── tiền theo tay hiện tại (mode thang: chọn bậc theo số dư) ──
    def _plan_now(self):
        with self.lock:
            return _plan_of(self.settings, self.balance if self.balance is not None else self.initial)

    def _stake_for_tay(self):
        plan, _lv = self._plan_now()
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
                plan_now, _lvx = _plan_of(self.settings, self.balance if self.balance is not None else self.initial)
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
                pause_msg = (self.paused and "⏸ Gãy %d tay liên tiếp → chuyển SKIP: dừng cược, chờ DỰ ĐOÁN ĐÚNG rồi đánh tay %d" % (self.loss_streak, self.tay + 1)) or None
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
            self.say("🔮 Dự đoán bóng %s → phiên %s ra %s: %s" % (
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
                    self.say("⏸ SKIP · dự đoán bóng: %s (%d%%) — bóng THẮNG mới cược tay %d" % (
                        pr["side"], pr["conf"], self.tay + 1))
                else:
                    self.say("⏸ SKIP · phiên %s thuật toán tự BỎ (%s) — vẫn chờ bóng thắng" % (
                        newest, pr.get("goc", "")))
            elif pr.get("take"):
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
            plan, lv_idx = _plan_of(self.settings, self.balance if self.balance is not None else self.initial)
            lv = (self.settings.get("thang") or [None])[lv_idx] if (self.settings.get("mode") == "thang" and lv_idx is not None) else None
            return {
                "ban": self.ban, "running": self.running, "err": self.err,
                "nick": getattr(self.c, "nick", ""), "balance": self.balance,
                "initial": self.initial, "pl": round(self.pl),
                "tay": self.tay + 1, "so_tay": len(plan),
                "stake_next": plan[self.tay] if self.tay < len(plan) else None,
                "plan_tong": sum(plan),
                "bac": (lv_idx + 1) if lv else None,
                "bac_moc": (lv or {}).get("moc"),
                "mode": self.settings.get("mode"),
                "pred": self.pred_now, "pred_sid": self.pred_sid, "pending": self.pending,
                "paused": self.paused, "shadow": self.shadow,
                "pressure": round(self.pressure, 2),
                "ky_luat": str(self.settings.get("ky_luat") or "bet"),
                "skip_sau": int(self.settings.get("skip_sau") or 2),
                "n_bets": self.n_bets, "n_wins": self.n_wins, "n_losses": self.n_losses,
                "history": list(self.history)[:50], "logs": list(self.logs)[:30],
                "settings": {k: v for k, v in self.settings.items()},
            }

# ════════════════════════════════════════════════════════════════════════════════
#  API WEB — đăng ký / đăng nhập / key / game / auto cược
# ════════════════════════════════════════════════════════════════════════════════
_ab_settings_default = {"mode": "gap", "base": 10_000, "mult": 2.0, "max_tay": 6,
                        "custom": [], "chot_lai": 0, "chot_lo": 0,
                        "ky_luat": "bet", "skip_sau": 2}

def ab_norm_settings(j):
    mode = j.get("mode")
    if mode not in ("gap", "custom"):
        return None, "Chọn chế độ cược: gấp thép hoặc bảng tay"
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
                "ky_luat": ky_luat, "skip_sau": skip_sau}, None
    if mode == "thang":
        # CƯỢC BẬC THANG THEO SỐ DƯ: mỗi bậc = mốc số dư + ladder riêng.
        # Số dư lên tới mốc của bậc N → tự chuyển sang ladder bậc N.
        raw_t = j.get("thang")
        if not isinstance(raw_t, list) or not raw_t:
            return None, "Cần ít nhất 1 bậc cược"
        if len(raw_t) > 4:
            return None, "Tối đa 4 bậc cược"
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
                "ky_luat": ky_luat, "skip_sau": skip_sau}, None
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
            "ky_luat": ky_luat, "skip_sau": skip_sau}, None

def _ladder_plan(base, mult, n):
    """Bảng tay gấp thép: base, base*mult, ... làm tròn bội 1.000."""
    out, v = [], float(base)
    for _ in range(max(1, n)):
        out.append(max(1000, int(v) // 1000 * 1000))
        v *= mult
    return out

def _plan_of(st, bal):
    """Bảng tay đang dùng. Mode 'thang' → chọn bậc theo số dư hiện có:
    bậc cao nhất mà số dư ≥ mốc. Trả (plan, bậc_index hoặc None)."""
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
        r = AutoBet(user, ban, c, dict(st_saved) if st_saved else dict(_ab_settings_default))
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
        r.settings = st
        # đang gấp giữa chừng mà đổi bảng → giữ tay hiện tại nhưng chặn vượt bảng
        if r.tay >= len(_plan_of(st, r.balance if r.balance is not None else r.initial)[0]): r.tay = 0
    if _u:
        _ab_save_settings(_u, ban, st)                     # lưu luôn vào đĩa cho lần sau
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
                r = AutoBet(user, ban, c, dict(st_saved) if st_saved else dict(_ab_settings_default))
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
:root{--ink:#0a0a0a;--line:#e8e8e8;--muted:#6b7280;--r:16px;--ok:#065f46;--okbg:#ecfdf5;--bad:#b91c1c;--badbg:#fef2f2;--amber:#b45309}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{background:#f4f5f7;color:var(--ink);min-height:100vh;padding-bottom:70px}
.ic{width:1em;height:1em;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-.12em}
.wrap{max-width:1120px;margin:0 auto;padding:16px}
.top{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:2px solid var(--ink)}
.tin{max-width:1120px;margin:0 auto;display:flex;gap:10px;align-items:center;padding:12px 16px;flex-wrap:wrap}
.brand{font-weight:900;font-size:17px;display:flex;gap:8px;align-items:center}
.brand svg{width:22px;height:22px}
.sp{flex:1}
.card{border:2px solid var(--ink);border-radius:var(--r);padding:20px;background:#fff;box-shadow:5px 5px 0 var(--ink);margin-bottom:16px}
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
return tk+'<br>'+live+set+'<br><span class="'+plc+'">'+pltxt+'</span>';}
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
:root{--ink:#0a0a0a;--paper:#ffffff;--line:#e8e8e8;--muted:#6b7280;--ok:#065f46;--bad:#b91c1c;--blue:#1d4ed8;--r:18px}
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
<div class="marq"><span>PHÂN TÍCH ĐA GÓC NHÌN &nbsp;·&nbsp; ĐỘ TIN WILSON THẬT THỰ &nbsp;·&nbsp; TỰ ĐỘNG 2 BÀN HŨ + MD5 &nbsp;·&nbsp; AUTO CƯỢC / AUTO SKIP &nbsp;·&nbsp; THANG CƯỢC THEO SỐ DƯ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA &nbsp;&nbsp;&nbsp;&nbsp;PHÂN TÍCH ĐA GÓC NHÌN &nbsp;·&nbsp; ĐỘ TIN WILSON THẬT THỰ &nbsp;·&nbsp; TỰ ĐỘNG 2 BÀN HŨ + MD5 &nbsp;·&nbsp; AUTO CƯỢC / AUTO SKIP &nbsp;·&nbsp; THANG CƯỢC THEO SỐ DƯ &nbsp;·&nbsp; KỶ LUẬT VỐN LÀ VUA</span></div>
<div class="wrap">
<section class="hero">
<div class="tag"><svg class="ic"><use href="#i-bolt"/></svg> ALGO ENGINE v37 · 19 MÔ HÌNH + SOI CẦU + HỘI ĐỒNG · ỔN ĐỊNH DÀI HẠN · THANG CƯỢC</div>
<h1>SOI CẦU BẰNG DỮ LIỆU,<br><em>không bằng năng lực ter</em></h1>
<p>Thuật toán tự chấm điểm chính nó: đang thua thì tự siết ngưỡng, đang ổn thì đánh đều. Auto cược 2 bàn với kỷ luật vốn: auto skip khi gãy tay, thang cược theo số dư, chốt lãi, dừng lỗ.</p>
<div class="cta"><a class="btn big" href="#vao">Bắt đầu ngay</a><a class="btn ghost big" href="/tool"><svg class="ic"><use href="#i-play"/></svg> Mở tool</a></div>
<div class="diceRow"><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div></div>
</section>
<div class="stats rv" id="stStrip">
<div class="s"><svg><use href="#i-target"/></svg><div><b data-c="5">0</b><span>TÍN HIỆU DỮ LIỆU</span></div></div>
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
<div class="f rv"><svg><use href="#i-target"/></svg><b>Chốt lãi / dừng lỗ</b><span>Tự dừng khi đạt mục tiêu hoặc chạm giới hạn mất — kỷ luật đặt trước, không cảm xúc.</span></div>
<div class="f rv"><svg><use href="#i-ladder"/></svg><b>Gấp thép &amp; bảng tay</b><span>X2 chuẩn hoặc hệ số tùy chỉnh x2.1, x2.5... tối đa 7 tay; hoặc bảng tay tự nhập 2k3, 10k, 2.5tr...</span></div>
<div class="f rv"><svg><use href="#i-layers"/></svg><b>Thang cược theo số dư</b><span>Đặt mốc số dư cho từng bậc: đủ mốc là tự nâng ladder cao hơn, hiện tổng vốn cần đi đủ từng bậc.</span></div>
<div class="f rv"><svg><use href="#i-pause"/></svg><b>Auto skip thông minh</b><span>Gãy đủ N tay → ngừng cược, chờ dự đoán ĐÚNG (bóng, không tốn tiền) rồi mới đánh tiếp tay kế.</span></div>
</section>
<footer><svg class="ic"><use href="#i-info"/></svg> Sàn PAW TX · thuật toán ENGINE v37 · 19 mô hình + soi cầu + hội đồng · server Render nhớ bật keep-alive ping mỗi 5–10 phút để không ngủ.<br>Chơi có trách nhiệm: kết quả mỗi phiên ngẫu nhiên và độc lập.</footer>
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
:root{--ink:#0a0a0a;--paper:#fff;--line:#e8e8e8;--muted:#6b7280;--ok:#065f46;--bad:#b91c1c;--blue:#1d4ed8;--r:16px}
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',system-ui,sans-serif}
body{background:#fafafa;color:var(--ink);min-height:100vh;padding-bottom:60px}
.ic{width:18px;height:18px;vertical-align:-4px}
.ic.lg{width:22px;height:22px;vertical-align:-5px}
.top{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.95);backdrop-filter:blur(8px);border-bottom:2px solid var(--ink)}
.tin{max-width:1020px;margin:0 auto;display:flex;align-items:center;gap:12px;padding:12px 18px;flex-wrap:wrap}
.brand{font-weight:900;font-size:17px;display:flex;gap:8px;align-items:center}
.die{width:30px;height:30px;border:2.5px solid var(--ink);border-radius:8px;display:grid;place-items:center;animation:tilt 5s ease-in-out infinite;color:var(--ink)}
.die svg{width:17px;height:17px}
@keyframes tilt{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}
.sp{flex:1}
.chip{border:2px solid var(--ink);border-radius:999px;padding:6px 14px;font-weight:800;font-size:13px;background:#fff;display:inline-flex;align-items:center;gap:6px}
.chip.warn{background:var(--bad);color:#fff;border-color:var(--bad)}
.chip svg{width:14px;height:14px}
.wrap{max-width:1020px;margin:0 auto;padding:18px;position:relative}
.card{border:2px solid var(--ink);border-radius:var(--r);padding:20px;background:#fff;box-shadow:5px 5px 0 var(--ink);margin-bottom:16px}
.card h3{font-size:16px;font-weight:800;margin-bottom:12px;display:flex;align-items:center;gap:8px}
.sub{color:var(--muted);font-size:13px;margin-bottom:14px}
label{display:block;font-size:11.5px;font-weight:800;margin:10px 0 5px;letter-spacing:.4px;color:#374151}
input{width:100%;padding:11px 13px;border:2px solid var(--line);border-radius:11px;font-size:15px;outline:none;background:#fafafa}
input:focus{border-color:var(--ink);background:#fff}
input:disabled{opacity:.7}
.btn{border:2px solid var(--ink);background:var(--ink);color:#fff;padding:11px 20px;border-radius:12px;font-weight:800;cursor:pointer;font-size:14.5px;transition:.15s;display:inline-flex;align-items:center;gap:8px;justify-content:center}
.btn:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,0,0,.16)}
.btn:disabled{opacity:.45;cursor:not-allowed}
.btn.ghost{background:#fff;color:var(--ink)}
.btn.red{background:var(--bad);border-color:var(--bad)}
.btn.green{background:var(--ok);border-color:var(--ok)}
.btn.big{width:100%;padding:15px;font-size:16.5px}
.msg{margin-top:10px;font-size:13.5px;font-weight:700;min-height:18px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.row4{display:grid;grid-template-columns:2fr 1.2fr 1fr .8fr;gap:10px;align-items:end}
@media(max-width:720px){.row,.row3{grid-template-columns:1fr}.row4{grid-template-columns:1fr 1fr}}
.bans{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.ban{border:2px solid var(--ink);border-radius:14px;padding:16px;text-align:center;cursor:pointer;font-weight:900;font-size:16px;background:#fff;transition:.15s;user-select:none;display:flex;gap:10px;align-items:center;justify-content:center}
.ban small{display:block;font-weight:600;color:var(--muted);font-size:11.5px;margin-top:4px}
.ban svg{width:24px;height:24px}
.ban.on{background:var(--ink);color:#fff}
.ban.on small{color:#d1d5db}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
@media(max-width:640px){.kpi{grid-template-columns:repeat(2,1fr)}}
.k{border:2px solid var(--line);border-radius:13px;padding:12px;background:#fff}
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
.tabs{display:flex;border:2px solid var(--ink);border-radius:11px;overflow:hidden;margin:8px 0}
.tabs button{flex:1;padding:9px;border:0;background:#fff;font-weight:800;cursor:pointer;font-size:13px;display:flex;align-items:center;justify-content:center;gap:6px}
.tabs button svg{width:14px;height:14px}
.tabs button.on{background:var(--ink);color:#fff}
.badge{display:inline-flex;align-items:center;gap:5px;border:2px solid var(--ok);color:var(--ok);border-radius:999px;padding:3px 10px;font-size:11px;font-weight:800}
.badge svg{width:12px;height:12px}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:2px solid var(--ink);background:#fff;padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:4px 4px 0 var(--ink);animation:pop .2s;max-width:320px}
.toast.good{border-color:var(--ok);color:var(--ok)}
.toast.bad{border-color:var(--bad);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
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
<div class="adv" id="advBar"><svg><use href="#i-layers"/></svg><span id="advTxt"></span></div>

<div class="card">
<h3><svg class="ic lg"><use href="#i-bot"/></svg> Dự đoán phiên kế tiếp</h3>
<div class="pred">
<div class="big" id="pSide">—</div>
<div>
<div><span class="pill" id="pKl"><svg><use href="#i-play"/></svg><span id="pKlTxt">Auto cược</span></span></div>
<div><span class="pill" id="pConf">--</span><span class="pill" id="pMode">--</span><span class="pill" id="pSid">--</span></div>
<div class="sub" style="margin:8px 0 0" id="pGoc">đang chờ dữ liệu...</div>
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
<div class="tabs"><button id="mGap" class="on" onclick="pm('gap')"><svg><use href="#i-ladder"/></svg> Gấp thép xN</button><button id="mCus" onclick="pm('custom')"><svg><use href="#i-doc"/></svg> Bảng tay tùy chỉnh</button><button id="mThang" onclick="pm('thang')"><svg><use href="#i-layers"/></svg> Thang số dư</button></div>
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
var ban='hu', mode='gap', kl='bet', keyOk=false, timer=null, remain=null, myKey='', setBan=null;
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
// ── THANG CƯỢC ──
function bacRow(i,lv){
var moc=i===0?'<input value="0" disabled>':'<input id="tMoc'+i+'" placeholder="100k" inputmode="numeric" value="'+(lv&&lv.moc?lv.moc:'')+'">';
var base='<input id="tBase'+i+'" placeholder="10k" inputmode="numeric" value="'+(lv&&lv.base?lv.base:'')+'">';
var mult='<input id="tMult'+i+'" placeholder="2" inputmode="decimal" value="'+(lv&&lv.mult?lv.mult:'')+'">';
var mt='<input id="tMt'+i+'" placeholder="6" inputmode="numeric" value="'+(lv&&lv.max_tay?lv.max_tay:'')+'">';
var tot='<div style="font-size:11.5px;font-weight:800;color:#1e3a8a;padding:8px 2px" id="tTot'+i+'">tổng: —</div>';
return '<div class="row4" style="margin-bottom:8px"><div><label>BẬC '+(i+1)+' — MỐC SỐ DƯ TỪ'+(i===0?' 0Đ (KHỞI ĐẦU)':'')+'</label>'+moc+'</div><div><label>TIỀN TAY 1</label>'+base+'</div><div><label>HỆ SỐ</label>'+mult+'</div><div><label>SỐ TAY</label>'+mt+'</div></div>'+tot;}
function renderThang(lvs){
lvs=lvs||[];var h='';
for(var i=0;i<4;i++){h+=bacRow(i,lvs[i]);}
$('thRows').innerHTML=h;
for(var j=0;j<4;j++){['tMoc','tBase','tMult','tMt'].forEach(function(p){var e=$(p+j);if(e)e.addEventListener('input',function(){thTotals()})});}
thTotals();}
function addBac(){toast('Đã có sẵn 4 bậc — điền bậc nào dùng bậc đó, bỏ trống bậc không dùng','good')}
function ladder(base,mult,n){var out=[],v=Number(base)||0;for(var i=0;i<n;i++){out.push(Math.max(1000,Math.floor(v/1000)*1000));v*=Number(mult)||2;}return out;}
function thTotals(){
for(var i=0;i<4;i++){var b=$('tBase'+i);var t=$('tTot'+i);if(!b||!t)continue;
if(!b.value.trim()){t.textContent='bậc trống — không dùng';continue}
var m=parseFloat(($('tMult'+i)||{}).value||'2')||2;var n=parseInt(($('tMt'+i)||{}).value||'6',10)||6;
var p=ladder(b.value.replace(/[.,]/g,''),m,n);var s=p.reduce(function(a,c){return a+c},0);
t.textContent='tổng vốn đi đủ '+n+' tay: '+s.toLocaleString('vi-VN')+'đ';}}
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
if(mode==='gap'){$('base').value=s.base;$('mult').value=s.mult;$('mt').value=s.max_tay;}
else if(mode==='thang'){renderThang(s.thang||[]);}
else for(var i=0;i<7;i++){var e=$('c'+(i+1));if(e)e.value=s.custom&&s.custom[i]!=null?s.custom[i]:'';}}
async function saveSet(){
var m=$('sm');m.className='msg';m.textContent='Đang lưu...';
var body={ban:ban,mode:mode,chot_lai:$('tp').value,chot_lo:$('sl').value,ky_luat:kl,skip_sau:$('skipSau').value||2};
if(mode==='gap'){body.base=$('base').value;body.mult=$('mult').value;body.max_tay=$('mt').value;}
else if(mode==='thang'){body.thang=[];for(var i=0;i<4;i++){var b=$('tBase'+i);if(b&&b.value.trim()!=='')body.thang.push({moc:i===0?'0':(($('tMoc'+i)||{}).value||'0'),base:b.value,mult:($('tMult'+i)||{}).value||'2',max_tay:($('tMt'+i)||{}).value||'6'});}
if(!body.thang.length){m.className='msg bad';m.textContent='Thang cược cần ít nhất bậc 1 có tiền tay 1';return}}
else{body.custom=[];for(var i2=0;i2<7;i2++){var e=$('c'+(i2+1));if(e&&e.value.trim()!=='')body.custom.push(e.value.trim());}}
var j=await post('/ab/settings',body);
if(j.ok){m.className='msg good';m.textContent='✅ '+j.thong_bao+' — lưu luôn vào server';$('setBadge').className='badge';}
else{m.className='msg bad';m.textContent=j.thong_bao;}}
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
$('savedInfo').className='';$('savedNick').textContent=j.nick||$('savedNick').textContent;
$('btnSaved').classList.remove('hide');
if(j.mode==='thang'&&j.bac){$('advBar').className='adv on';
$('advTxt').innerHTML='BẬC CƯỢC HIỆN TẠI: <span class="hl">#'+j.bac+' · từ '+fmt(j.bac_moc||0)+'đ</span> Tổng vốn đi đủ <span class="hl">'+j.so_tay+' tay</span> ở bậc này: <span class="hl">'+fmt(j.plan_tong)+'đ</span>';}
else $('advBar').className='adv';
var p=j.pred;
var tk=p&&p.take;
$('pSide').textContent=p?(tk?p.side:(p.che_do==='NGHỈ NGUỘI'?'NGHỈ':'BỎ')):'—';
$('pSide').style.color=tk?(p.side==='TAI'?'#b91c1c':'#1d4ed8'):'#9ca3af';
$('pConf').textContent=tk?(p.conf+'% tự đo'):'—';
$('pMode').textContent=j.paused?'SKIP':(p?p.che_do:'--');
$('pKlTxt').textContent=j.paused?'Đang SKIP · chờ dự đoán đúng':(j.ky_luat==='skip'?'Auto skip · gãy '+j.skip_sau+' tay':(j.ky_luat==='ken'?'Kén lệnh · chỉ đánh khi đồng thuận':'Auto cược · luôn đánh phiên kế'));
$('pSid').textContent='phiên '+(j.pred_sid||'--');
$('pGoc').textContent=(j.paused&&j.shadow?('bóng đang đi: '+j.shadow.side+' — '):'')+(p?p.goc:'đang chờ dữ liệu...');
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
