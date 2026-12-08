#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
════════════════════════════════════════════════════════════════════════════════
PAW TX WEB v50 · SÀN AUTO CƯỢC 2 BÀN (HŨ + MD5) — 1 FILE DUY NHẤT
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

v57 FIX "KHỞI ĐỘNG SERVER XONG KHÔNG PHÂN TÍCH GÌ CẢ" + ỔN ĐỊNH DÀI HẠN
 1) TỰ KIỂM TRA DỮ LIỆU NGAY LÚC BOOT: lúc server vừa lên, tool gọi thẳng API
    lịch sử từng bàn và IN KẾT QUẢ RA LOG SERVER (✅ nạp được N phiên / ❌ lý do
    cụ thể + cách sửa). Trước đây nếu API game chặn IP máy chủ thì tool im lặng
    hoàn toàn — user chỉ thấy "không phân tích gì cả" mà không biết tại sao.
 2) API NHIỀU MIRROR TỰ CHUYỂN: biến môi trường API_URL_HU / API_URL_MD5 giờ
    nhận NHIỀU URL phân cách bằng dấu phẩy. API chính bị chặn/treo là tool tự
    thử mirror kế tiếp và NHỚ mirror đang sống. Không có mirror nào sống → nhật
    ký trong trang nói rõ từng mirror đã thử.
 3) FIX BUG BÓNG (shadow) KHÔNG BAO GIỜ ĐƯỢC CHẤM: điều kiện cũ `oldest >
    pred_sid` đúng ra phải là `>=` — số phiên liên tiếp nên oldest LUÔN BẰNG
    pred_sid, nên độ chính xác tự đo của dự đoán không bao giờ được ghi lại.
    Hệ quả: mọi cơ chế "ổn định dài hạn" dựa trên độ chính xác đo được đều mù.
 4) CỔNG ỔN ĐỊNH DÀI HẠN (AB_EDGE_GATE, mặc định TẮT từ v58): khi tool tự đo được
    ≥20 lệnh gần nhất mà đang THUA (<47%) là TỰ NGỪNG VÀO TIỀN — chỉ phân tích
    và ghi rõ lý do, cho tới khi lấy lại lợi thế. Muốn luôn cược bất chấp thì
    đặt AB_EDGE_GATE=0. (Nói thật: 3 xúc xắc là random — lợi thế dài hạn thật
    của MỌI thuật toán là ÂM 3.75%/lệnh; cổng này giúp không đốt tiền khi
    thuật toán đang thua, không phải phép biến random thành chắc thắng.)
 5) Luồng dự đoán chết vì lỗi lạ giờ IN RA NGUYÊN LỖI (traceback) vào nhật ký
    thay vì chỉ 1 câu cụt, và sleep nằm trong try — thread không thể chết vì
    lý do ngoài vòng dự đoán.

v56 HỘI ĐỒNG PHÂN TÍCH THẬT — HẾT ÔM CHÌA CỐ ĐỊNH
  · Bệnh đúng như người dùng chê: engine DCP một mình quyết định phía, các tín
    hiệu mẫu cầu (bệt · đảo 1-1 · cầu 3) TỰ HỌC được độ chính xác thật từng
    phiên (walk-forward) nhưng bị bỏ quên → engine kêu 1 phía là nằm im cả đêm.
  · Nay MỖI PHIÊN bầu lại từ đầu bằng dữ liệu thật, bỏ phiếu CÓ TRỌNG SỐ:
      1) ENGINE DCP (trọng số = độ tự tin)
      2) từng tín hiệu mẫu cầu — trọng số theo độ chính xác THẬT của chính nó;
         tín hiệu đang sai nhiều (đúng <45%) bị ĐẢO CHIỀU phiếu (tính như tín
         hiệu ngược) — không cho góp tiếng sai mãi
      3) SOI CẦU — cầu đang khớp nhiều nhất, trọng số = độ khớp
    Phía nào nặng phiếu hơn thì theo; phiếu ngược engine phải thắng RÕ RỆT
    (cách nhau ≥8 điểm) mới đảo → chống lắc lư, nhưng cầu đổi thật là chìa
    đổi theo NGAY, không cố định 1 phía.
  · Giữ nguyên các phanh v55.1: engine kêu 1 phía mà sai ≥4/5 lệnh là bị tước
    quyền, theo cầu thực tế; state não học lại sạch (v55).

v55.1 FIX "KẸT 1 PHÍA / FULL XỈU"
  · Chấm engine bằng LỆNH THẬT: ≥5 lệnh gần nhất cùng phía mà đúng ≤1 → engine
    đang kẹt 1 phía, tool TỰ ĐẢO CHÌA: theo cầu soi cầu đang khớp nhất (không
    có thì theo số đông 8 phiên cuối), ghi rõ 🔁 vào nhật ký. Hết kêu 1 phía
    mãi mãi dù cầu đã đổi.
  · Soi cầu được quyền lội ngược engine sớm hơn: cầu khớp ≥65% (≥16 phiên) +
    engine chưa chắc (<62%) là nghe theo cầu, khỏi chờ engine yếu hẳn.
  · NÂNG CẤP NÃO: state engine cũ (v54) bị bỏ — engine HỌC LẠI SẠCH từ đầu,
    xoá luôn phần học lệch đã tích tụ (muốn giữ state cũ thì không có cách nào
    riêng hiệu chỉnh — đây là reset chủ động 1 lần).

v55 SOI CẦU + BÀNG CẦU + CHỌN BÀN THÔNG MINH
 1) SOI CẦU (nhận diện cầu như mục "Soi cầu" trong game): tool tự đọc chuỗi
    phiên gần nhất, thử từng mẫu cầu (Bệt · Cầu 1-1 · 2-2 · 3-1 · 1-3 · 2-1...
    chu kỳ 1-4 phiên + bệt đang chạy), chấm độ khớp từng cầu bằng cách đi ngược
    lịch sử, rồi CHỐT: cầu nào khớp nhiều nhất là cầu nên theo + phiên kế
    nghiêng TÀI hay XỈU. Cầu hiển thị ngay trong lý do dự đoán ("soi cầu: ...").
    Cầu rất mạnh (khớp ≥70% trên ≥15 phiên) mà engine còn chưa chắc (<58%) và
    kêu ngược phía → tool NGHE THEO CẦU, không cãi cầu.
 2) BÀNG CẦU TRONG GIAO DIỆN (mỗi bàn một bảng, thiết kế như game LC79):
    · BÀNG HẠT: mỗi viên 1 phiên — vàng = TÀI, tím = XỈU, kèm số điểm xúc xắc.
    · DÃY BỆT (big road): mỗi cột 1 cụm bệt, nhìn phát biết cầu bệt hay đảo.
    · BẢNG XẾP CẦU: liệt kê các cầu đang chạy, thanh % độ khớp, cầu tốt nhất
      gắn 👑 — trả lời thẳng "nên theo cầu nào".
 3) CHỌN BÀN THÔNG MINH (setting mới, lưu server — LƯU SETTING là nhớ):
    bật ở THIẾT LẬP CƯỢC. Khi 2 bàn cùng bật auto: mỗi phiên tool chấm điểm cầu
    cả 2 bàn (60% độ tự tin engine + 40% độ khớp cầu đang chạy), bàn điểm thấp
    hơn rõ rệt TỰ NHƯỜNG phiên đó và ghi vào nhật ký, tiền chỉ chảy vào bên
    có cầu tốt hơn.
 4) Dãy cược / setting vẫn lưu server như cũ — reload, restart không mất.

v54 THAY THUẬT TOÁN = DCP v2 + FIX "BÀN HŨ BẤM CƯỢC MÀ KHÔNG VÀO LỆNH"
 1) THAY ENGINE: bỏ engine v37 (ensemble 21 mô hình) — thay bằng DCP v2 lấy
    nguyên khối từ app (8).py (bản v36/v37):
    · Chu kỳ nhịp 4 khung S15/S30/M60/L120 + BASE rate; 4 tín hiệu báo gãy cầu
      (age/decay/boundary/dice-shift); trọng số từng khung HỌC ONLINE theo tỉ
      lệ đúng thật; độ tin cậy theo cận dưới Wilson.
    · ALWAYS_PREDICT: LUÔN ra kèo mọi phiên (hết CHỜ); kèo chưa đủ bằng chứng
      tự ghi rõ là phân tích "chưa đủ lợi thế" thay vì bỏ phiên.
    · Kèo dự phòng = phân tích thật DCP v3 (cầu lag fixed-share + Markov bậc
      1-6 + hazard nhịp) + hội đồng ~13 mẫu cầu backtest walk-forward + kiểm
      định xúc xắc 3 phép thử (z-test / runs-test / χ²) — hết kèo không nguồn.
    · Gắn qua adapter: class Engine giữ nguyên hợp đồng cũ nên AutoBet, bảng
      tay, chốt mức, kỷ luật, watchdog... KHÔNG đổi gì. Trạng thái học vẫn lưu
      đĩa, sống qua restart.
 2) FIX HŨ KHÔNG CƯỢC:
    · place_bet HŨ trước đây bắt tay WS + xác thực lại TỪ ĐẦU cho từng lệnh —
      mạng chậm là lệnh rơi. Nay: bắt tay kỹ hơn (chờ ack tới 6s, trả ping
      socket.io), kết nối chết là TỰ NỐI LẠI ngay trong cửa sổ cược.
    · XÁC MINH LỆNH THẬT: đặt xong đối chiếu số dư — game lặng lẽ không nhận
      lệnh (số dư không đổi) là TỰ THỬ LẠI ngay, hết cảnh tool báo "đã cược"
      mà game không có gì. Không nhận được thì ghi rõ lý do vào nhật ký.
    · Nhật ký chẩn đoán ❓ nói rõ thêm riêng cho bàn HŨ.

v54.1 FIX CRASH DEPLOY (Render "Exited with status 1"):
  · NameError: name 'ENGINE_DIR' is not defined (web_ab.py dòng ~2208, lúc boot
    PredStream → Brain) — ENGINE_DIR nằm ở engine v37 cũ đã bị thay mà quên
    khai báo lại. Nay khai báo lại ngay trước Brain/PredStream/AutoBet
    (chỉnh được qua biến môi trường AB_ENGINE_DIR).
  · Quét lại TOÀN BỘ tên cấp module: mọi thứ dùng lúc boot (Engine, _DCPCore,
    _sessions_of, SIDE_VN, Brain, _brain, PredStream...) đều khai báo TRƯỚC
    vòng boot `for _b in ("hu","md5")`.
  · Fix kèm 1 bug tiềm ẩn cũ (từ v52.2): `newest` chưa khai báo trong
    PredStream._tick → luồng dự đoán bị văng "lỗi poll: name 'newest'" mỗi khi
    có phiên mới và không cập nhật dự đoán. Đã gán newest = max(fin).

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

v53 NÂNG CẤP NHẬN DIỆN CẦU — CẦU NHỊP (RUN-CYCLE)
  · Nhận diện cầu cũ (_detect_cau) chỉ biết 5 mẫu cố định (lặp 1-3 / bệt /
    tăng / giảm / nghiêng) → cầu phức tạp (1-2-1, 2-1-2-1, 3-2, bậc thang lệch
    pha...) là "không pattern nào khớp" → đứng ở CHỜ CẦU.
  · Thêm mô hình CẦU NHỊP vào ensemble (lấy tinh thần hệ nhịp run ở app tham
    khảo, nhưng GIA CỐ để KHÔNG LOẠN):
      + Dò chu kỳ run CĂN PHA trên các run HOÀN THÀNH — 1-2 và 2-1 là MỘT cầu
        (xoay chuẩn), hết cảnh mất cầu khi số run lẻ/chẵn.
      + Chỉ nhận cầu khi khớp ≥ 85% trên ≥ 6 run hoàn thành, ưu tiên chu kỳ
        ngắn khi bằng điểm → ít bắt nhầm nhiễu.
      + p MỀM 0.5 ± biên theo độ thuần (tối đa ±0.22) — hết cảnh nhảy
        TÀI↔XỈU mỗi phiên khi cầu đổi (bệnh "loạn" của hệ cũ).
      + 3 tín hiệu báo gãy: age (chỉ tính khi ĐÃ HỌC tuổi thọ thật của cầu
        đó, ≥3 mẫu) · decay (điểm khớp đang tụt) · boundary (run vượt nhịp).
        Có tín hiệu gãy → KHÔNG đoán theo cầu cũ, chỉ theo nhẹ cầu mới.
      + HỌC TUỔI THỌ từng loại cầu khi cầu đổi (lifespan) → báo "già" đúng hơn.
      + HAI KHUNG 40 / 100 phiên: cùng phía mới bỏ phiếu, mâu thuẫn → im
        lặng (không đoán bừa).
  · Nhận diện cầu cũ cũng được nâng: chu kỳ lặp được xoay chuẩn vào một key
    thống kê (1-2 ≡ 2-1 dùng chung bảng tỉ lệ đúng, mẫu đông hơn, verdict
    ĐÁNG THEO / NÊN BẺ ra quyết định sớm hơn).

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
  AB_NO_KEY         "1" = chế độ CHỦ SERVER: hết yêu cầu key, đăng nhập web là
                    dùng tool luôn (bỏ gate key + bỏ chặn BẮT ĐẦU vì key)
  SECRET_KEY        chuỗi random ≥16 ký tự — ĐẶT CỐ ĐỊNH trên Render, nếu không
                    mỗi lần deploy là .ab_secret mới → tk game đã lưu đọc không được
  API_URL_HU / API_URL_MD5
                    v57: được phép NHIỀU URL phân cách bằng dấu phẩy — API chính
                    bị chặn IP là tự chuyển mirror kế, nhớ mirror đang sống
  AB_EDGE_GATE      "1" (mặc định TẮT từ v58) = tự ngừng vào tiền khi lợi thế đo được âm
                    (<47% đúng trên 20 lệnh gần nhất); đặt "0" để luôn cược
  AB_COOKIE_SECURE  "0" nếu chạy HTTP nội bộ (mặc định 1 = chỉ cookie qua HTTPS)
                    · LƯU Ý: chạy localhost/VPS bằng HTTP mà không đặt "0" là
                    cookie không lưu được → đăng nhập mãi không xong
  AB_VERIFY_SSL_WS  "1" nếu WS game lỗi chứng chỉ
  AB_POLL_SEC / AB_BET_DELAY  nhịp poll và độ trễ đặt cược

CHẠY
  gunicorn web_ab:app --timeout 120 --workers 1 --threads 8
"""
import base64, hashlib, hmac, json, math, os, re, secrets, threading, time, traceback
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
    return out({"ok": True, "svc": "paw-tx-web", "v": "v60"})

VN = timezone(timedelta(hours=7))

def now_iso():
    return datetime.now(VN).replace(microsecond=0).isoformat()

def md5_hash(text):
    return hashlib.md5(str(text or "").encode("utf-8")).hexdigest()

URLS = {"hu":  os.getenv("API_URL_HU",  "https://wtx.tele68.com/v1/tx/sessions"),
        "md5": os.getenv("API_URL_MD5", "https://wtxmd52.tele68.com/v1/txmd5/sessions")}

# v57: NHIỀU MIRROR API — đặt biến môi trường API_URL_HU / API_URL_MD5 thành
# nhiều URL phân cách bằng dấu phẩy, ví dụ:
#   API_URL_HU="https://wtx.tele68.com/v1/tx/sessions,https://mirror1.example/v1/tx/sessions"
# API chính bị chặn IP (Render) / treo là tự thử mirror kế, NHỚ mirror đang sống.
_URL_MIRRORS = {k: [u.strip() for u in v.split(",") if u.strip()] or [v]
                for k, v in URLS.items()}
_URL_ALIVE = {}                                        # ban -> mirror đang sống

def fetch_sessions_ban(ban):
    """v57: đọc lịch sử qua danh sách mirror của 1 bàn — mirror sống được nhớ,
    mirror chết bị bỏ qua cho tới khi duyệt lại từ đầu. Lỗi toàn bộ → [] và
    _FETCH_DIAG ghi rõ mirror cuối đã thử."""
    urls = _URL_MIRRORS.get(ban) or list(URLS.values())
    alive = _URL_ALIVE.get(ban)
    for u in ([alive] if alive else []) + [x for x in urls if x != alive]:
        rows = fetch_sessions(u)
        if rows:
            _URL_ALIVE[ban] = u
            return rows
    return []

_API_HDR = {"User-Agent": "Mozilla/5.0 (PAW-TX-WEB)", "Accept": "application/json"}
_API_HDR_NC = dict(_API_HDR, **{"Cache-Control": "no-cache", "Pragma": "no-cache"})  # v60: chống CDN giữ bản cũ → kết quả về trễ  # mỗi call tạo kết nối riêng — AN TOÀN LUỒNG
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
            d = _HTTP.get(url, timeout=10 if _attempt else 6, headers=_API_HDR_NC,
                          params=({"_": int(time.time() * 1000)} if _attempt == 0 else None)).json()
            rows = d.get("list") if isinstance(d, dict) else d
            if not rows:
                _FETCH_DIAG[url] = "API trả DANH SÁCH RỖNG — hết dữ liệu / sai URL / game đổi host?"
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
                _FETCH_DIAG[url] = "OK: %d phiên" % len(_rows)
                return _rows
            _FETCH_DIAG[url] = ("API trả %d dòng nhưng 0 dòng ĐỌC ĐƯỢC (cần id + kết quả TÀI/XỈU) "
                                "— định dạng API đã đổi? Dòng đầu: %s"
                                % (len(rows or []), str((rows or [{}])[0])[:160]))
        except Exception as e:
            _FETCH_DIAG[url] = "lỗi gọi API: %s %s" % (type(e).__name__, str(e)[:80])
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
AB_NO_KEY = os.getenv("AB_NO_KEY", "0") == "1"   # v57.1: "1" = CHỦ SERVER không cần key — hết gate, vào tool dùng luôn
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

# v52.1: bộ nhớ đệm lịch sử phiên — API lỗi tạm thời vẫn còn bản tốt gần nhất
_FETCH_CACHE = {}                                       # url -> ([rows], timestamp)
_FETCH_CACHE_LOCK = threading.Lock()
_FETCH_DIAG = {}                                        # url -> mô tả lần đọc API gần nhất (chẩn đoán hiện lên nhật ký)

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
        return fetch_sessions_ban("hu")

    def place_bet(self, side, amount):
        """v54 FIX 'bàn HŨ bấm cược mà không vào lệnh':
        · KẾT NỐI DÀI: dùng lại connection WS còn sống (hết cảnh bắt tay TLS +
          xác thực lại từ đầu TỪNG lệnh — nguyên nhân chính khiến lệnh HŨ hay
          rơi lúc mạng chậm / Render lạnh). Chết là tự nối lại trong lúc đặt.
        · ĐỌC XÁC NHẬN KỸ: trả lời ping "2" → "3" để server không cắt giữa chừng,
          chờ ack xác thực tới 6s, đọc đủ khung phản hồi sau khi gửi lệnh.
        · Không bao giờ báo thành công 'mù': không thấy khung nào sau lệnh →
          trả (True, 'không rõ') để AutoBet xác minh bằng số dư ở _hu_fire."""
        if _ws_lib is None:
            return False, "server thiếu websocket-client (pip install websocket-client)"

        def _connect():
            sslopt = {} if VERIFY_SSL_WS else {"cert_reqs": 0}
            ws = _ws_lib.create_connection(AB_HU_WS, header=AB_WS_HEADERS, sslopt=sslopt,
                                           timeout=6, enable_multithread=True)
            ws.settimeout(2.0)
            ws.recv()                                     # handshake 0{"sid":...}
            ws.send("40/tx," + json.dumps({"token": self.jwt}, separators=(",", ":")))
            deadline = time.time() + 6
            while time.time() < deadline:
                try:
                    m = ws.recv()
                except _ws_lib.WebSocketTimeoutException:
                    continue
                if isinstance(m, str):
                    if m.startswith("40/tx") or m.startswith("40"): 
                        return ws
                    if m[:2] in ("44", "41"):
                        try: ws.close()
                        except Exception: pass
                        raise RuntimeError("game từ chối xác thực: %s" % m[:100])
                    if m == "2":                          # ping socket.io → trả pong giữ kết nối
                        try: ws.send("3")
                        except Exception: pass
            try: ws.close()
            except Exception: pass
            raise RuntimeError("không nhận được xác nhận xác thực từ game")

        ws = getattr(self, "_ws", None)
        # socket.io cắt kết nối nằm im ~45s; lệnh cược cách nhau vài phút →
        # kết nối cũ hơn 30s coi như CHẾT: đóng, nối mới luôn cho chắc
        if ws is not None and time.time() - getattr(self, "_ws_ts", 0.0) > 30:
            try: ws.close()
            except Exception: pass
            ws = None; self._ws = None
        try:
            if ws is None:
                ws = _connect()
                self._ws_ts = time.time()
            self._ws = ws
            ws.settimeout(1.0)
            ws.send("42/tx," + json.dumps(["bet", {"type": side, "amount": int(amount)}], separators=(",", ":")))
            frames = []; deadline = time.time() + 2.0
            while time.time() < deadline:
                try:
                    m = ws.recv(); frames.append(m)
                    if isinstance(m, str) and m == "2":
                        try: ws.send("3")
                        except Exception: pass
                except _ws_lib.WebSocketTimeoutException:
                    break
                except _ws_lib.WebSocketConnectionClosedException:
                    self._ws = None
                    break
            for f in frames:
                if isinstance(f, str) and f[:2] in ("44", "41"):
                    self._ws = None
                    return False, "game từ chối lệnh cược: %s" % f[:100]
            return True, ""
        except Exception as e:
            # kết nối cũ chết → thử NỐI MỚI đúng 1 lần ngay trong cửa sổ cược
            try:
                if ws: ws.close()
            except Exception:
                pass
            self._ws = None
            try:
                ws2 = _connect()
                self._ws = ws2
                self._ws_ts = time.time()
                ws2.settimeout(1.0)
                ws2.send("42/tx," + json.dumps(["bet", {"type": side, "amount": int(amount)}], separators=(",", ":")))
                frames = []; deadline = time.time() + 2.0
                while time.time() < deadline:
                    try:
                        m = ws2.recv(); frames.append(m)
                        if isinstance(m, str) and m == "2":
                            try: ws2.send("3")
                            except Exception: pass
                    except _ws_lib.WebSocketTimeoutException:
                        break
                    except _ws_lib.WebSocketConnectionClosedException:
                        self._ws = None
                        break
                for f in frames:
                    if isinstance(f, str) and f[:2] in ("44", "41"):
                        self._ws = None
                        return False, "game từ chối lệnh cược: %s" % f[:100]
                return True, ""
            except Exception as e2:
                self._ws = None
                return False, "%s: %s" % (type(e2).__name__, e2)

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
        return fetch_sessions_ban("md5")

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
    t = t.replace("triệu", "tr").replace("trieu", "tr")
    t = re.sub(r"(?<=[0-9])m$", "tr", t)                   # v59: 1m / 2.5m = triệu (1m → 1.000.000)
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

def _ab_other_betting(ban):
    """v55: runner auto cược ĐANG CHẠY của bàn kia (nếu có)."""
    other = "md5" if ban == "hu" else "hu"
    try:
        with _ab_runners_lock:
            rs = [r for (_u, b), r in _ab_runners.items() if b == other]
        for r in rs:
            with r.lock:
                if r.betting and not r.stop_req:
                    return r
    except Exception:
        pass
    return None


def _ab_smart_score(ban):
    """v55: điểm chất lượng cầu hiện tại của 1 bàn (0..100) để so 2 bàn.
    = 60% độ tự tin engine + 40% độ khớp của cầu đang chạy (soi cầu)."""
    try:
        pr = None
        with _ab_runners_lock:
            rs = [r for (_u, b), r in _ab_runners.items() if b == ban]
        for r in rs:
            with r.lock:
                if r.pred_now is not None:
                    pr = r.pred_now
                    break
        if pr is None:
            pr = _pred_stream(ban).snapshot().get("pred")
        if not pr or not pr.get("take"):
            return 0.0
        sc = float(pr.get("conf") or 50)
        scb = pr.get("soi_cau")
        if isinstance(scb, dict) and scb.get("score"):
            sc = sc * 0.6 + float(scb["score"]) * 100 * 0.4
        return max(0.0, min(100.0, sc))
    except Exception:
        return 0.0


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
        self._pred_correct = deque(maxlen=12)          # v55.1: lệnh cược gần đây ĐÚNG=1/SAI=0 (chấm engine)
        self._pred_sides_hist = deque(maxlen=12)       # v55.1: phía engine kêu gần đây — phát hiện KẸT 1 PHÍA
        self._last_empty_warn = 0.0                    # lần cuối cảnh báo API lịch sử trả rỗng
        # ── v37: bộ nhớ phiên đầy đủ (kết quả + điểm + xúc xắc) cho engine 19 mô hình ──
        self.rows = deque(maxlen=400)
        self.brain = _brain(ban, "runner")             # não riêng của runner (học độc lập với luồng dự đoán)
        self.vao_tien = str((settings or {}).get("vao_tien") or "mo")
        # ── CHỐT MỨC: bậc/mức đang dùng được GIỮ NGUYÊN cả chuỗi, không nhảy loạn ──
        self.lv_cur = None                             # mức đang chốt (index)
        self.lv_hi = 0                                 # mức cao nhất từng chạm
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
            elif self.tay == 0:                       # chỉ đổi ở ĐẦU chuỗi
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
            if self.ban == "hu" and not self._is_sim():
                _why.append("bàn HŨ đặt sau phiên mới kết thúc + trễ %ds — nếu game từ chối sẽ ghi rõ 'Lỗi đặt cược HŨ'" % int(AB_BET_DELAY))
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
            with self.lock:
                self._pred_correct.append(1 if won else 0)   # v55.1: chấm engine bằng lệnh thật
                self._pred_sides_hist.append(p.get("side"))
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
                try:
                    _mm = int(profit // 1_000_000) if profit > 0 else 0
                    if _mm > getattr(self, "_m_hi", 0):
                        self._m_hi = _mm
                        self.say("🏆 Lãi đã vượt %dm (%+d)" % (_mm, profit))
                except Exception: pass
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
                                if pr.get("edge_gate"):
                                    # v57: cổng ổn định đang chặn vì lợi thế đo được âm → KHÔNG ép cược
                                    self.say("🛡 %d phiên không vào tiền vì CỔNG ỔN ĐỊNH (lợi thế đo được âm) — KHÔNG ép cược, chờ thuật toán lấy lại nhịp" % self._no_bet_run)
                                    self._no_bet_run = 0
                                else:
                                    pr = dict(pr, take=True, che_do="DCP v2 · ÉP CƯỢC")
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
            # ── v55.1 CHỐNG KẸT 1 PHÍA: engine cứ kêu MỘT phía mà liên tục SAI
            #    (≥5 lệnh gần nhất cùng phía + đúng ≤1) → ngừng tin mù, đảo chìa theo
            #    cầu thực tế: ưu tiên cầu soi cầu đang khớp nhất, không thì theo số
            #    đông kết quả thật 8 phiên cuối. Có ghi rõ lý do vào nhật ký. ──
            if pr.get("take") and not self.paused:
                _pc = list(self._pred_correct)[-5:]
                _ps = list(self._pred_sides_hist)[-5:]
                if len(_pc) >= 5 and len(set(_ps)) == 1 and sum(_pc) <= 1:
                    try:
                        _scb2 = _soi_cau_analyze(list(self.seq)).get("best")
                    except Exception:
                        _scb2 = None
                    _seq8 = list(self.seq)[-8:]
                    _maj = "TAI" if _seq8.count("TAI") >= _seq8.count("XIU") else "XIU"
                    _new_side = (_scb2 or {}).get("next") or _maj
                    _src = ("%s (khớp %.0f%%)" % (_scb2["name"], _scb2["score"] * 100)) if _scb2 \
                        else "số đông 8 phiên cuối"
                    if _new_side != pr.get("side"):
                        pr = dict(pr, side=_new_side,
                                  conf=max(int(pr.get("conf") or 50), 58),
                                  che_do="DCP v2 · ĐẢO CHÌA THEO CẦU")
                        pr["goc"] = ("🔁 engine kêu %s mà sai %d/%d lệnh gần nhất → tạm theo cầu thực tế: %s"
                                     % (_ps[0], 5 - sum(_pc), 5, _src))
                        with self.lock:
                            self.pred_now = pr
                        self.say("🔁 CHỐNG KẸT 1 PHÍA · phiên %s: engine kêu %s hoài mà sai %d/5 → đổi theo %s (%s)"
                                 % (newest, _ps[0], 5 - sum(_pc), SIDE_VN.get(_new_side, _new_side), _src))
            # ── v55 CHỌN BÀN THÔNG MINH: 2 bàn cùng bật auto → chỉ cược bên cầu tốt hơn ──
            if pr.get("take") and self.betting and not self.paused \
                    and bool((self.settings or {}).get("chon_ban")):
                _oth = _ab_other_betting(self.ban)
                if _oth is not None:
                    _mine = _ab_smart_score(self.ban)
                    _them = _ab_smart_score("md5" if self.ban == "hu" else "hu")
                    if _them > _mine + 3.0:
                        _bn = "MD5" if self.ban == "hu" else "HŨ"
                        pr = dict(pr, take=False, che_do="CHỌN BÀN THÔNG MINH")
                        pr["goc"] = ("🧠 bàn %s đang có cầu tốt hơn (%.0f%% so với %.0f%%) "
                                     "→ nhường phiên này, chỉ cược vào bên tốt nhất"
                                     % (_bn, _them, _mine))
                        with self.lock:
                            self.pred_now = pr
                        self.say("🧠 CHỌN BÀN THÔNG MINH · phiên %s: bên %s cầu tốt hơn — bỏ phiên bên này, đánh %s"
                                 % (newest, _bn, _bn))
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
            pre = self.c.balance()                        # số dư NGAY TRƯỚC lúc đặt — mốc xác minh
            try:
                with self.lock:
                    if pre is not None: self.balance = pre
            except Exception:
                pass
            ok, err = self.c.place_bet(pr["side"], stake)
            if ok and not self._hu_bet_verified(pre):
                # v54 FIX: HŨ từng báo OK mà game lặng lẽ không nhận lệnh (số dư
                # không đổi) → người dùng thấy "đã cược" trên tool nhưng game không có lệnh.
                # Xác minh bằng số dư + TỰ THỬ LẠI ngay còn kịp cửa sổ cược.
                self.say("⚠ HŨ: lệnh %s %s không thấy game nhận (số dư không đổi) → tự thử lại ngay" % (stake, pr["side"]))
                ok, err = self.c.place_bet(pr["side"], stake)
                if ok and not self._hu_bet_verified(pre):
                    ok, err = False, "game KHÔNG nhận lệnh sau 2 lần thử (số dư không đổi — kiểm tra lại tk game / mức cược tối thiểu)"
            if ok:
                self._bet_fail = 0
                self.pending = {"sid": self.pred_sid, "side": pr["side"], "amount": stake, "ts": time.time()}
                self.say("Đã đặt cược HŨ: %s vào %s (tay %d)" % (stake, pr["side"], self.tay + 1))
            else:
                self._bet_fail += 1
                self.say("Lỗi đặt cược HŨ (%d lần liền): %s" % (self._bet_fail, err))

    def _hu_bet_verified(self, pre_balance, wait=2.5):
        """Xác minh lệnh HŨ thật sự vào game: đặt xong số dư PHẢI giảm so với mốc pre.
        Trả True nếu không đọc được số dư (không khẳng định sai)."""
        try:
            time.sleep(wait)
            b2 = self.c.balance()
            if b2 is not None:
                with self.lock:
                    self.balance = b2
            if b2 is None or pre_balance is None:
                return True                     # không đọc được → không khẳng định, coi như OK
            return b2 < pre_balance             # đã trừ tiền → lệnh có thật
        except Exception:
            return True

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
                "ban": self.ban, "v": "v60", "running": self.running, "betting": self.betting, "err": self.err,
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
                "pred": self.pred_now, "pred_sid": (self.pred_sid + 1 if isinstance(self.pred_sid, int) else self.pred_sid), "pending": self.pending,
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
                        "reset_flip": False, "khoa_auto": True, "chon_ban": False}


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
        _err_n = 0
        while True:
            try:
                self._tick()
                _err_n = 0
            except Exception as e:
                _err_n += 1
                # v57: lỗi lặp lại thì in nguyên traceback vào nhật ký — hết cảnh
                # "lỗi poll: ..." cụt mà không biết chết ở dòng nào
                _tb = traceback.format_exc(limit=3).replace("\n", " | ") if _err_n >= 3 else ""
                self.say("lỗi poll: %s %s" % (e, _tb))
            try:
                time.sleep(min(AB_POLL_SEC, 1.0))          # v60: luồng dự đoán hỏi API mỗi 1s để bắt kết quả sớm nhất
            except Exception:
                time.sleep(2)

    def _tick(self):
        rows = fetch_sessions_ban(self.ban) or []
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
            # v56: CHẨN ĐOÁN DỮ LIỆU — chưa có phiên nào từ trước tới nay thì nói
            # THẲNG lý do API trả về (lỗi gọi / rỗng / trả dòng không đọc được)
            if not self.seq:
                self._diag_n = getattr(self, "_diag_n", 0) + 1
                if self._diag_n % 30 == 1:
                    _dg = _FETCH_DIAG.get(URLS[self.ban])
                    self.say("⚠ dữ liệu: %s — kiểm tra biến môi trường API_URL_%s"
                             % (_dg or "chưa đọc được phiên hợp lệ nào", self.ban.upper()))
            # v52.1: API chưa trả phiên mới — nếu đã có dữ liệu mà CHƯA từng có dự
            # đoán thì tính ngay từ dữ liệu đang có, không đứng ở CHỜ vô thời hạn
            if self.pred is None and len(self.seq) >= 1:
                self._predict_now(max(self.seen) if self.seen else 0)
            return
        # 1) chấm dự đoán SHADOW trước đó bằng phiên cũ nhất vừa kết thúc
        # v57 FIX: trước đây là `oldest > self.pred_sid` — id phiên liên tiếp nên
        # oldest LUÔN BẰNG pred_sid → bóng không bao giờ được chấm → mọi cơ chế
        # tự đo độ chính xác (ổn định dài hạn) đều mù. Đổi thành `>=`.
        self.last_new_ts = time.time()                # v60: đo độ tươi của dữ liệu
        oldest = min(fin)
        if self.pred_sid is not None and oldest >= self.pred_sid and self.pred is not None:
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
        newest = max(fin)                          # v54.1 fix: `newest` chưa khai báo → lỗi poll mỗi tick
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
            _lt = getattr(self, "last_new_ts", None)
            return {"pred": self.pred, "pred_sid": self.pred_sid, "sig_acc": acc,
                    "data_age_s": (int(time.time() - _lt) if _lt else None),
                    "so_phien": len(self.seq),
                    "pred_reason": (logs[-1]["msg"] if logs else ""),
                    "logs": logs}


_pred_streams = {}

def _pred_stream(ban):
    """Lấy (hoặc tạo) luồng dự đoán toàn cục của một bàn.
    v56: thread chết ngầm (lỗi ngoài ý muốn) là TỰ HỒI SINH ngay — dự đoán
    không bao giờ được phép nằm im vĩnh viễn."""
    s = _pred_streams.get(ban)
    if s is None:
        s = PredStream(ban)
        _pred_streams[ban] = s
    _t = getattr(s, "_thread", None)
    if _t is None or not _t.is_alive():
        s._thread = threading.Thread(target=s.run, daemon=True, name="pred-%s" % ban)
        s._thread.start()
    return s


for _b in ("hu", "md5"):
    _pred_stream(_b)                               # BẬT NGAY KHI BOOT — dự đoán luôn chạy


def _boot_selfcheck():
    """v57: FIX "khởi động server xong không phân tích gì cả" — KHÔNG CHO IM LẶNG.
    Ngay lúc boot, gọi thẳng API lịch sử từng bàn 1 lần (đồng bộ) và IN KẾT QUẢ
    RA LOG SERVER: nạp được phiên là có dự đoán trong vài giây đầu; không nạp
    được thì log ghi rõ từng mirror đã thử + cách sửa, thay vì để user tự mò."""
    try:                                            # v60: tự kiểm lõi dự đoán bằng chuỗi giả — lỗi là in ra log ngay lúc boot
        _tseq = (["TAI", "TAI", "XIU", "TAI", "XIU", "XIU", "TAI"] * 8)[:50]
        _tp = _ab_predict_core(_tseq, [11] * 50, [], 0.0, gate=False, brain=_brain("hu", "selftest"))
        print("[BOOT] ✅ lõi dự đoán chạy sạch (side=%s, chế độ=%s)" % (_tp.get("side"), _tp.get("che_do")), flush=True)
    except Exception as _e:
        print("[BOOT] ❌ LÕI DỰ ĐOÁN LỖI: %s: %s\n%s" % (type(_e).__name__, _e, traceback.format_exc()[-1200:]), flush=True)
    for _b in ("hu", "md5"):
        try:
            _rows = fetch_sessions_ban(_b)
            _ps = _pred_streams.get(_b)
            if _rows:
                if _ps is not None:
                    try:                            # có dữ liệu là có dự đoán NGAY, không đợi tick
                        _ps._predict_now(int(_rows[-1].get("id") or 0))
                    except Exception:
                        pass
                print("[BOOT] ✅ API %-3s: nạp %d phiên — dự đoán đã sẵn sàng (mirror: %s)"
                      % (_b, len(_rows), _URL_ALIVE.get(_b) or _URL_MIRRORS.get(_b, ["?"])[0]), flush=True)
            else:
                _tried = ", ".join("%s→%s" % (u, (_FETCH_DIAG.get(u) or "?")[:70]) for u in _URL_MIRRORS.get(_b, []))
                print("[BOOT] ❌ API %-3s: KHÔNG nạp được phiên nào — vì vậy không có dự đoán." % _b, flush=True)
                print("[BOOT]    Đã thử: %s" % (_tried or "không có URL nào"), flush=True)
                print("[BOOT]    → API game đang chặn IP máy chủ này / URL sai / game đổi host.", flush=True)
                print("[BOOT]    Sửa: đặt biến môi trường API_URL_%s gồm nhiều mirror cách nhau bằng dấu phẩy, "
                      "hoặc chạy tool trên server/VPS khác (máy bị chặn thì bao nhiêu thuật toán cũng không có dữ liệu)." % _b.upper(), flush=True)
        except Exception as _e:
            print("[BOOT] ⚠ self-check %s lỗi: %s: %s" % (_b, type(_e).__name__, _e), flush=True)


# v57: self-check chạy NỀN (thread) để không chậm quá trình boot gunicorn —
# kết quả ✅/❌ hiện ra log server trong vài giây đầu, song song luồng dự đoán
threading.Thread(target=_boot_selfcheck, daemon=True, name="boot-selfcheck").start()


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
    cbn = j.get("chon_ban")                                # v55: CHỌN BÀN THÔNG MINH (mặc định TẮT)
    if cbn is None:
        cbn = False
    cbn = bool(cbn) and str(cbn).lower() not in ("0", "false", "off", "no")
    return {"vao_tien": vt, "chot_muc": cm, "muc_bien": mb, "tu_dong_cuoc": tdc,
            "reset_flip": rf, "khoa_auto": ka, "chon_ban": cbn}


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

# ── v60.5: CỔNG KEY phía server — chưa kích hoạt key thì KHÔNG trả dự đoán/cầu/setting/cược ──
_AB_KEY_GATED = ("/ab/status", "/ab/cau", "/ab/game_login", "/ab/settings", "/ab/start", "/ab/datacheck")

@app.before_request
def _ab_key_gate():
    if request.path not in _AB_KEY_GATED or AB_NO_KEY:
        return None
    user = ab_get_user()
    if not user:
        return None                                    # handler tự trả 401 như cũ
    with _ab_users_lock:
        key = ((_ab_users.get(user) or {}).get("key") or "").strip().upper()
    k = KEYS.get(key) if key else None
    if k and not k.get("locked") and (not k.get("expires_ts") or k["expires_ts"] > time.time()):
        return None
    return out({"ok": False, "need_key": True,
                "thong_bao": "Cần kích hoạt key trước khi dùng tool"}, 403)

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
    # v57.1: chế độ CHỦ SERVER (AB_NO_KEY=1) — không cần key, tool mở ngay
    if AB_NO_KEY:
        return out({"ok": True, "key": "NO-KEY-MODE", "ten": "Chủ server", "goi": "no-key",
                    "het_han": "Vĩnh viễn", "con_lai_giay": None})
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
    # v58: bước đăng nhập vừa trả số dư (lobby) → KHÔNG gọi thêm 1 vòng HTTP lấy số dư nữa
    # (trước đây tốn thêm tới 6s khi API game chậm). Chỉ gọi lại khi phiên cũ lấy từ cache.
    _sess = getattr(c, "_sess", None) or {}
    if c._bal is not None and (time.time() - float(_sess.get("ts", 0) or 0)) < 15:
        b = c._bal
    else:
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
    if not key and not AB_NO_KEY:                        # v57.1: chủ server (AB_NO_KEY=1) bỏ qua gate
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
    _pred_stream(ban)                          # v56: mỗi lần UI hỏi trạng thái = nhịp hồi sinh luồng dự đoán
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
                    "so_phien": ps.get("so_phien"), "pred_reason": ps.get("pred_reason") or "", "data_age_s": ps.get("data_age_s"),
                    "data_stale": bool(ps.get("data_age_s") is not None and ps.get("data_age_s") > (75 if ban == "md5" else 100)),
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
    try:
        s["data_age_s"] = _pred_stream(ban).snapshot().get("data_age_s")
        s["data_stale"] = bool(s["data_age_s"] is not None and s["data_age_s"] > (75 if ban == "md5" else 100))
    except Exception: pass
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
    # v56: nhật ký DỮ LIỆU của luồng dự đoán (cảnh báo API) phải hiện cả khi ĐÃ
    # đăng nhập game — trước đây chỉ hiện khi chưa login nên lỗi API vô hình
    try:
        _pslogs = _pred_stream(ban).snapshot()["logs"]
        s["logs"] = ([{"ts": x.get("ts", ""), "msg": "[dữ liệu] " + str(x.get("msg", ""))}
                      for x in _pslogs[-8:]] + list(s.get("logs") or []))[-40:]
    except Exception:
        pass
    return out(s)

@app.route("/ab/cau", methods=["GET"])
def ab_cau():
    """v55: dữ liệu BÀNG CẦU cho giao diện — chuỗi phiên gần nhất + nhận diện cầu."""
    if not ab_get_user(): return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    ban = request.args.get("ban") or "hu"
    if ban not in ("hu", "md5"): ban = "hu"
    ps = _pred_stream(ban)
    with ps.lock:
        seq = list(ps.seq)[-96:]
        rows = list(ps.rows)[-96:]
    # điểm xúc xắc lấy theo rows để ĐÚNG vị trí từng viên bàng hạt
    pts = [(r.get("point") if isinstance(r, dict) else None) for r in rows]
    dices = []
    for r in rows:
        d3 = r.get("dices") if isinstance(r, dict) else None
        try: dices.append([int(x) for x in d3][:3] if d3 and len(d3) >= 3 else None)
        except (TypeError, ValueError): dices.append(None)
    return out({"ok": True, "ban": ban, "seq": seq, "pts": pts, "dices": dices,
                "so_phien": len(ps.seq), "soi_cau": _soi_cau_analyze(seq),
                "big_road": _cau_big_road(seq)})

@app.route("/ab/datacheck", methods=["GET"])
def ab_datacheck():
    """v56: bấm 1 nút là biết NGAY server đọc được API không — URL đang dùng,
    kết quả lần gọi thật, số phiên API trả vs số phiên tool đã nhận."""
    if not ab_get_user(): return out({"ok": False, "thong_bao": "Chưa đăng nhập"}, 401)
    ban = request.args.get("ban") or "hu"
    if ban not in ("hu", "md5"): ban = "hu"
    url = URLS[ban]
    try:
        rows = fetch_sessions(url)
    except Exception as e:
        rows = []
    ps = _pred_stream(ban)                     # gọi = tự hồi sinh nếu thread đã chết
    with ps.lock:
        n_seq = len(ps.seq)
    return out({"ok": True, "ban": ban, "url": url,
                "diag": _FETCH_DIAG.get(url) or "chưa có lần đọc nào được ghi",
                "mirrors": _URL_MIRRORS.get(ban) or [url],
                "mirror_dang_song": _URL_ALIVE.get(ban),
                "n_rows": len(rows), "so_phien_da_nhan": n_seq,
                "sample": ({"id": rows[0]["id"], "result": rows[0]["result"],
                            "dices": rows[0]["dices"]} if rows else None)})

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
                "━━━━━━━━━━━━━━━━━━\n"
                "✅ PAW TX · KEY KÍCH HOẠT\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "👤 Khách: %s\n📦 Gói: %s\n⏰ Hiệu lực: %s (tính từ lúc kích hoạt)\n\n"
                "🔑 KEY CỦA BẠN:\n%s\n\n"
                "📌 Cách dùng:\n1️⃣ Đăng nhập tool\n2️⃣ Dán key vào ô «Nhập Key kích hoạt»\n3️⃣ Vào game → Thiết lập cược → Bắt đầu\n\n"
                "🔒 Giữ kín key, không gửi cho người khác. Cảm ơn bạn!" % (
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

@app.route("/adm/health", methods=["GET"])
def adm_health():
    """v60: sức khoẻ hệ thống dự đoán — thấy ngay luồng nào chết, lỗi gì, bao lâu chưa có dự đoán."""
    if not _adm_ok():
        return out({"ok": False, "thong_bao": "Chưa đăng nhập admin"}, 401)
    streams = {}
    for b, s in list(_pred_streams.items()):
        t = getattr(s, "_thread", None)
        with s.lock:
            p = s.pred or {}
            streams[b] = {"thread_song": bool(t and t.is_alive()), "so_phien": len(s.seq),
                          "co_du_doan": bool(s.pred), "side": p.get("side"), "che_do": p.get("che_do"),
                          "phien_du_doan": s.pred_sid,
                          "tu_do_n": len(s.shadow), "tu_do_trung": sum(s.shadow),
                          "tu_do_ti_le": (round(100.0 * sum(s.shadow) / len(s.shadow), 1) if len(s.shadow) else None),
                          "log_cuoi": (list(s.logs)[-1]["msg"] if s.logs else "")}
    e = _AB_PRED_ERR
    return out({"ok": True, "streams": streams,
                "du_doan_ok": e["ok"], "du_doan_loi": e["n"], "loi_cuoi": e["last"],
                "loi_cuoi_cach_day_s": (int(time.time() - e["ts"]) if e["ts"] else None)})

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

AB_ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Admin</title>
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;800&family=Be+Vietnam+Pro:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#0b0820;--sf:#16113a;--sf2:#1d1750;--line:#30286a;--line2:#43398c;--ink:#f0ecff;--mut:#9c94c8;--acc:#8b6cf0;--gold:#f5b942;--ok:#34d399;--bad:#ff6378;--warn:#fbbf24}
*{box-sizing:border-box;margin:0;padding:0}
body{font:14px/1.5 'Be Vietnam Pro',system-ui,sans-serif;color:var(--ink);background:radial-gradient(900px 480px at 85% -10%,rgba(139,108,240,.28),transparent 60%),var(--bg);min-height:100vh}
h1,h2,.num{font-family:'Unbounded','Be Vietnam Pro',sans-serif}
.hide{display:none!important}
#login{min-height:100vh;display:grid;place-items:center;padding:16px}
.card{background:linear-gradient(160deg,#201959,var(--sf));border:1px solid var(--line);border-radius:16px;padding:18px;box-shadow:0 1px 0 rgba(255,255,255,.07) inset,0 2px 0 #0a0720,0 22px 38px -24px #000}
.lg{width:min(380px,100%)}.lg h1{font-size:20px;margin-bottom:4px}.lg p{color:var(--mut);font-size:12.5px;margin-bottom:12px}
input,select,textarea{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:#120d2c;color:var(--ink);font:inherit;outline:none}
input:focus,select:focus{border-color:var(--acc);box-shadow:0 0 0 3px rgba(139,108,240,.2)}
label{display:block;font-size:10.5px;font-weight:700;letter-spacing:.8px;color:var(--mut);margin:12px 0 5px;text-transform:uppercase}
.btn{border:0;cursor:pointer;font:700 13px 'Be Vietnam Pro';color:#fff;padding:9px 14px;border-radius:10px;background:linear-gradient(#a58aff,var(--acc));box-shadow:0 4px 0 #3d2a8a,0 8px 14px rgba(0,0,0,.3);transition:transform .1s,box-shadow .1s;white-space:nowrap}
.btn:active{transform:translateY(3px);box-shadow:0 1px 0 #3d2a8a}
.btn.g{background:linear-gradient(#52e0ac,#12a06f);box-shadow:0 4px 0 #0a6b4a;color:#04281c}.btn.r{background:linear-gradient(#ff8798,#d72f47);box-shadow:0 4px 0 #8c1426}
.btn.o{background:linear-gradient(#ffd370,var(--gold));box-shadow:0 4px 0 #9a6a0a;color:#2b1c00}.btn.s{background:var(--sf2);box-shadow:0 3px 0 #0a0720;color:var(--ink);border:1px solid var(--line2)}
.btn.xs{padding:5px 9px;font-size:11.5px;box-shadow:0 3px 0 #0a0720}
.btn.xs:active{transform:translateY(2px);box-shadow:0 1px 0 #0a0720}
.msg{font-size:12.5px;font-weight:700;min-height:18px;margin-top:8px}.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
#app{display:grid;grid-template-columns:210px minmax(0,1fr);gap:16px;max-width:1500px;margin:auto;padding:16px}
nav{position:sticky;top:16px;align-self:start;display:flex;flex-direction:column;gap:8px}
nav .brand{font:800 17px 'Unbounded';padding:6px 4px 12px}nav .brand small{display:block;font:500 11px 'Be Vietnam Pro';color:var(--mut)}
nav button{display:flex;align-items:center;gap:10px;text-align:left;padding:11px 12px;border-radius:12px;border:1px solid var(--line);background:var(--sf);color:var(--ink);font:700 13px 'Be Vietnam Pro';cursor:pointer;box-shadow:0 4px 0 #0a0720}
nav button.on{background:linear-gradient(#ffd370,var(--gold));color:#2b1c00;border-color:transparent;transform:translateY(3px);box-shadow:0 1px 0 #9a6a0a}
nav .b{margin-left:auto;font-size:10.5px;padding:1px 7px;border-radius:99px;background:rgba(255,99,120,.2);color:var(--bad)}
.top{display:flex;align-items:center;gap:10px;margin-bottom:14px;flex-wrap:wrap}.top h2{font-size:17px}.top .sp{flex:1}
.top label.sw{display:flex;align-items:center;gap:6px;margin:0;font-size:12px;text-transform:none;letter-spacing:0}.top input[type=checkbox]{width:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:16px}
.k{padding:14px;border-radius:14px;background:var(--sf);border:1px solid var(--line);box-shadow:0 4px 0 #0a0720}
.k b{display:block;font-size:10px;letter-spacing:1px;color:var(--mut);font-weight:700;text-transform:uppercase}
.k .num{font-size:22px;font-weight:800;margin-top:4px}.k small{color:var(--mut);font-size:11.5px}
.ok{color:var(--ok)}.bad{color:var(--bad)}.warn{color:var(--warn)}.mut{color:var(--mut)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:16px}
.alert{padding:11px 14px;border-radius:12px;margin-bottom:12px;font-weight:700;font-size:13px;border:1px solid}
.alert.bad{background:rgba(255,99,120,.12);border-color:rgba(255,99,120,.4);color:var(--bad)}.alert.warn{background:rgba(251,191,36,.1);border-color:rgba(251,191,36,.4);color:var(--warn)}
.tools{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.tools input{flex:1 1 200px;width:auto}.tools select{width:auto}
.tw{overflow-x:auto;border-radius:12px;border:1px solid var(--line)}
table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:760px}
th{font-size:10px;letter-spacing:1px;color:var(--mut);text-align:left;padding:10px 8px;background:#120d2c;white-space:nowrap;text-transform:uppercase}
td{padding:9px 8px;border-top:1px solid var(--line);vertical-align:middle}tbody tr:hover td{background:rgba(139,108,240,.07)}
.bd{display:inline-block;padding:2px 9px;border-radius:99px;font-size:11px;font-weight:700;border:1px solid}
.bd.ok{background:rgba(52,211,153,.12);border-color:rgba(52,211,153,.4)}.bd.bad{background:rgba(255,99,120,.12);border-color:rgba(255,99,120,.4)}.bd.warn{background:rgba(251,191,36,.1);border-color:rgba(251,191,36,.4)}.bd.mut{background:rgba(156,148,200,.12);border-color:var(--line2)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:#51477f}.dot.on{background:var(--ok);box-shadow:0 0 8px var(--ok)}
code.kc{font:700 12px ui-monospace,Menlo,Consolas,monospace;letter-spacing:.5px;user-select:all}
.acts{display:flex;gap:5px;flex-wrap:wrap}
.kchip{display:flex;gap:10px;align-items:center;justify-content:space-between;border:1px solid var(--line2);border-radius:12px;padding:10px 12px;margin:6px 0;background:var(--sf2)}.kchip code{font:800 15px ui-monospace,Menlo,Consolas,monospace;letter-spacing:1px;user-select:all;word-break:break-all}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
#modal{position:fixed;inset:0;background:rgba(5,3,18,.8);display:grid;place-items:center;z-index:50;padding:14px}
#modal .card{width:min(760px,100%);max-height:88vh;overflow:auto}
.log{font:12px/1.7 ui-monospace,Menlo,monospace;color:var(--mut);max-height:240px;overflow:auto}.log b{color:var(--gold);margin-right:6px}
#toasts{position:fixed;right:14px;top:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{padding:10px 14px;border-radius:12px;font-weight:700;font-size:13px;background:var(--sf);border:1px solid var(--line2);box-shadow:0 12px 30px rgba(0,0,0,.4)}.toast.good{border-color:var(--ok);color:var(--ok)}.toast.bad{border-color:var(--bad);color:var(--bad)}
@media(max-width:900px){#app{grid-template-columns:1fr}nav{position:static;flex-direction:row;overflow-x:auto;padding-bottom:6px}nav .brand{display:none}nav button{white-space:nowrap}.two{grid-template-columns:1fr}}
</style></head><body>
<div id="toasts"></div>
<div id="login"><div class="card lg"><h1>PAW TX · Admin</h1><p>Khu quản trị — nhập mật khẩu admin để tiếp tục.</p>
<input id="pw" type="password" placeholder="Mật khẩu admin" autocomplete="current-password" onkeydown="if(event.key==='Enter')doLogin()">
<button class="btn o" style="width:100%;margin-top:12px" onclick="doLogin()">Đăng nhập</button><div class="msg" id="lm"></div></div></div>

<div id="app" class="hide">
<nav><div class="brand">PAW TX<small>Trung tâm quản trị</small></div>
<button id="n_ov" onclick="tab('ov')">📊 Tổng quan <span class="b hide" id="nbAl"></span></button>
<button id="n_us" onclick="tab('us')">👥 Người dùng</button>
<button id="n_ky" onclick="tab('ky')">🔑 Danh sách key</button>
<button id="n_mk" onclick="tab('mk')">➕ Tạo key</button>
<button id="n_au" onclick="tab('au')">🧾 Nhật ký admin</button>
<button id="n_sy" onclick="tab('sy')">⚙️ Hệ thống</button></nav>
<main>
<div class="top"><h2 id="ttl">Tổng quan</h2><span class="sp"></span><span class="mut" id="upd" style="font-size:12px"></span><label class="sw"><input type="checkbox" id="autoRef" checked> Tự làm mới</label><button class="btn s xs" onclick="loadAll()">↻ Làm mới</button></div>

<section id="p_ov"><div id="alerts"></div><div class="grid" id="kpis"></div><h2 style="font-size:13px;color:var(--mut);margin:4px 0 10px">SỨC KHỎE LUỒNG PHÂN TÍCH</h2><div class="two" id="hlth"></div><div class="card"><h2 style="font-size:13px;margin-bottom:8px">Đọc số "tự đo"</h2><div class="mut" style="font-size:12.5px">Mỗi lệnh thắng thật chỉ khoảng <b class="warn">48.6%</b> (bão ba con giống nhau tính thua cả hai phía). Tỉ lệ tự đo của luồng dự đoán nằm quanh mức này là <b>bình thường</b> khi game ngẫu nhiên. Chỉ khi lệch rõ và ổn định trên nhiều phiên mới đáng kể — đừng quảng cáo con số cao hơn thực đo.</div></div></section>

<section id="p_us" class="hide"><div class="tools"><input id="uq" placeholder="Tìm tên / key / tk game..." oninput="rUsers()"><select id="uf" onchange="rUsers()"><option value="">Tất cả</option><option value="online">Đang online</option><option value="run">Đang chạy auto</option><option value="nokey">Chưa có key</option><option value="bad">Key lỗi / hết hạn / khoá</option></select></div><div class="tw"><table><thead><tr><th>Người dùng</th><th>Key</th><th>Bàn HŨ</th><th>Bàn MD5</th><th>Đăng nhập cuối</th><th>Thao tác</th></tr></thead><tbody id="ubody"></tbody></table></div><div class="mut" id="ucnt" style="margin-top:8px;font-size:12px"></div></section>

<section id="p_ky" class="hide"><div class="tools"><input id="kq" placeholder="Tìm key / tên / gói / ghi chú..." oninput="rKeys()"><select id="kf" onchange="rKeys()"><option value="">Mọi trạng thái</option><option>hoạt động</option><option>chưa kích hoạt</option><option>hết hạn</option><option>khóa</option></select><button class="btn s" onclick="copyFresh()">Copy key chưa kích hoạt</button></div><div class="tw"><table><thead><tr><th>Key</th><th>Khách / gói</th><th>Trạng thái</th><th>Còn lại</th><th>Lượt dùng</th><th>Người dùng cuối</th><th>Thao tác</th></tr></thead><tbody id="kbody"></tbody></table></div><div class="mut" id="kcnt" style="margin-top:8px;font-size:12px"></div></section>

<section id="p_mk" class="hide"><div class="two"><div class="card"><h2 style="font-size:14px;margin-bottom:4px">Tạo key mới</h2>
<label>Tên khách</label><input id="kName" placeholder="nguyenvanA">
<label>Gói</label><input id="kPkg" placeholder="tuần · tháng · test"><div class="chips"><button class="btn s xs" onclick="$('kPkg').value='test'">test</button><button class="btn s xs" onclick="$('kPkg').value='tuần'">tuần</button><button class="btn s xs" onclick="$('kPkg').value='tháng'">tháng</button></div>
<label>Số ngày hiệu lực (0 = vĩnh viễn, tính từ lúc kích hoạt)</label><input id="kDays" inputmode="numeric" placeholder="30"><div class="chips"><button class="btn s xs" onclick="$('kDays').value=1">1</button><button class="btn s xs" onclick="$('kDays').value=7">7</button><button class="btn s xs" onclick="$('kDays').value=30">30</button><button class="btn s xs" onclick="$('kDays').value=90">90</button><button class="btn s xs" onclick="$('kDays').value=0">Vĩnh viễn</button></div>
<label>Số lượng (1–100)</label><input id="kSl" inputmode="numeric" placeholder="1"><div class="chips"><button class="btn s xs" onclick="$('kSl').value=1">1</button><button class="btn s xs" onclick="$('kSl').value=5">5</button><button class="btn s xs" onclick="$('kSl').value=10">10</button><button class="btn s xs" onclick="$('kSl').value=50">50</button></div>
<label>Ghi chú</label><input id="kNote" placeholder="...">
<button class="btn g" style="width:100%;margin-top:14px" onclick="createKey()">TẠO KEY</button><div class="msg" id="km"></div></div>
<div class="card" id="doneBox" style="display:none"><h2 style="font-size:14px;margin-bottom:8px">Key vừa tạo</h2><div class="mut" style="font-size:12px;margin-bottom:6px">Bấm Sao chép để lấy đúng mã key</div><div id="keyChips"></div><button class="btn s" style="margin-top:6px" onclick="copyAllKeys()">Sao chép tất cả key</button>
<label style="margin-top:16px">Tin nhắn gửi khách</label><textarea id="doneMsg" readonly style="min-height:230px;line-height:1.6"></textarea><button class="btn g" style="margin-top:8px" onclick="copyDone()">COPY TIN NHẮN</button></div></div></section>

<section id="p_au" class="hide"><div id="auAl"></div><div class="tw"><table><thead><tr><th>Lúc</th><th>IP</th><th>Hành động</th><th>Chi tiết</th></tr></thead><tbody id="abody"></tbody></table></div></section>

<section id="p_sy" class="hide"><div class="two"><div class="card"><h2 style="font-size:14px;margin-bottom:6px">Sao lưu dữ liệu</h2><div class="mut" style="font-size:12.5px;margin-bottom:10px">Host miễn phí thường <b class="warn">mất file khi deploy lại</b>. Hãy tải bản sao lưu (key + người dùng) trước mỗi lần cập nhật.</div><button class="btn o" onclick="location.href='/adm/export'">⬇ Tải bản sao lưu</button></div>
<div class="card"><h2 style="font-size:14px;margin-bottom:6px">Khôi phục từ bản sao lưu</h2><div class="mut" style="font-size:12.5px;margin-bottom:10px">Chọn file JSON đã tải ở trên để nạp lại key và người dùng.</div><input type="file" id="impF" accept=".json,application/json"><button class="btn s" style="margin-top:10px" onclick="doImport()">Nạp dữ liệu</button><div class="msg" id="im"></div></div></div></section>
</main></div>
<div id="modal" class="hide" onclick="if(event.target===this)closeM()"><div class="card" id="mbody"></div></div>

<script>
var $=function(i){return document.getElementById(i)};
var E=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var S={ov:{},hl:{},us:[],ky:[],au:[],ipb:0,online:0},cur='ov',V={us:[],ky:[]},SYNC=null,lastKeys=[];
function CST(){var m=document.cookie.match(/(?:^|; )ab_csrf=([^;]+)/);return m?m[1]:''}
function toast(msg,cls){var d=document.createElement('div');d.className='toast '+(cls||'');d.textContent=msg;$('toasts').appendChild(d);setTimeout(function(){d.remove()},3400)}
async function post(u,b){var r=await fetch(u,{method:'POST',credentials:'include',headers:{'Content-Type':'application/json','X-CSRF':CST()},body:JSON.stringify(b||{})});return r.json()}
async function get(u){var r=await fetch(u,{credentials:'include',cache:'no-store'});if(r.status===401){showLogin();return null}return r.json()}
function showLogin(){$('login').classList.remove('hide');$('app').classList.add('hide')}
async function doLogin(){var j=await post('/adm/login',{pass:$('pw').value});if(j.ok){$('login').classList.add('hide');$('app').classList.remove('hide');tab('ov');loadAll();startSync()}else{$('lm').className='msg bad';$('lm').textContent=j.thong_bao||'Lỗi'}}
function startSync(){if(SYNC)clearInterval(SYNC);SYNC=setInterval(function(){if($('autoRef').checked&&!document.hidden)loadAll(true)},10000)}
var TT={ov:'Tổng quan',us:'Người dùng',ky:'Danh sách key',mk:'Tạo key',au:'Nhật ký admin',sy:'Hệ thống'};
function tab(t){cur=t;['ov','us','ky','mk','au','sy'].forEach(function(x){$('p_'+x).classList.toggle('hide',x!==t);$('n_'+x).classList.toggle('on',x===t)});$('ttl').textContent=TT[t]}
function fl(sec){if(sec==null)return 'Vĩnh viễn';if(sec<=0)return 'Hết hạn';var d=Math.floor(sec/86400),h=Math.floor(sec%86400/3600);return d?d+'d '+h+'h':h+'h '+Math.floor(sec%3600/60)+'m'}
function fm(n){n=Math.round(n||0);return (n<0?'-':n>0?'+':'')+Math.abs(n).toLocaleString('vi-VN')}
function kbd(st){return st==='hoạt động'?'ok':(st==='chưa kích hoạt'?'warn':(st==='khóa'?'bad':(st==='hết hạn'?'bad':'mut')))}
async function loadAll(silent){
 try{var r=await Promise.all([get('/adm/overview'),get('/adm/health'),get('/adm/users'),get('/adm/keys'),get('/adm/audit')]);
 if(r.some(function(x){return x===null}))return;
 S.ov=r[0]||{};S.hl=r[1]||{};S.us=(r[2]||{}).users||[];S.online=(r[2]||{}).dang_online||0;S.ky=(r[3]||{}).keys||[];S.au=(r[4]||{}).audit||[];S.ipb=(r[4]||{}).ip_dang_bi_khoa||0;
 renderAll();$('upd').textContent='cập nhật '+new Date().toLocaleTimeString('vi-VN')}catch(e){if(!silent)toast('Không tải được dữ liệu: '+e,'bad')}}
function renderAll(){rOv();rUsers();rKeys();rAudit()}
function kpi(l,v,sub,cls){return '<div class="k"><b>'+E(l)+'</b><div class="num '+(cls||'')+'">'+E(v)+'</div><small>'+E(sub||'')+'</small></div>'}
function rOv(){var o=S.ov,h=S.hl,al=[],streams=h.streams||{};
 Object.keys(streams).forEach(function(b){var s=streams[b];if(!s.thread_song)al.push(['bad','Luồng dự đoán bàn '+b.toUpperCase()+' đã DỪNG — cần khởi động lại dịch vụ']);else if(!s.so_phien)al.push(['warn','Bàn '+b.toUpperCase()+' chưa nạp được phiên nào (API game chặn IP hoặc sai URL)'])});
 if(h.du_doan_loi>0)al.push(['warn','Lõi dự đoán đã gặp '+h.du_doan_loi+' lỗi'+(h.loi_cuoi?' · gần nhất: '+h.loi_cuoi:'')+(h.loi_cuoi_cach_day_s!=null?' ('+h.loi_cuoi_cach_day_s+'s trước)':'')]);
 if(S.ipb>0)al.push(['warn','IP của bạn đang bị khoá do nhập sai mật khẩu ('+Math.ceil(S.ipb/60)+' phút)']);
 $('alerts').innerHTML=al.map(function(a){return '<div class="alert '+a[0]+'">'+E(a[1])+'</div>'}).join('');
 var nb=$('nbAl');nb.textContent=al.length;nb.classList.toggle('hide',!al.length);
 var pl=o.tong_pl||0;
 $('kpis').innerHTML=kpi('Người dùng',o.so_user||0,(S.online||0)+' đang online · '+(o.so_user_co_key||0)+' có key')+kpi('Key hoạt động',o.key_hoat_dong||0,'trên tổng '+(o.so_key||0)+' key','ok')+kpi('Chưa kích hoạt',o.key_chua_kich_hoat||0,'key chờ khách dùng','warn')+kpi('Đang chạy auto',o.runners_dang_chay||0,'runner đang hoạt động',(o.runners_dang_chay?'ok':''))+kpi('Tổng lệnh',(o.tong_lenh||0).toLocaleString('vi-VN'),'của các runner hiện có')+kpi('Lãi/lỗ cộng dồn',fm(pl),'gồm cả sổ ảo mô phỏng',pl>0?'ok':(pl<0?'bad':''))+kpi('Lượt dùng key',(o.tong_luot_cuoc||0).toLocaleString('vi-VN'),'tổng lượt tính theo key');
 $('hlth').innerHTML=Object.keys(streams).map(function(b){var s=streams[b],n=s.tu_do_n||0,t=s.tu_do_trung||0,r=s.tu_do_ti_le,tag='';
  if(n>=30){var se=Math.sqrt(.25/n)*100,dv=r-48.6;tag=Math.abs(dv)<2*se?'<span class="bd mut">≈ ngẫu nhiên</span>':(dv>0?'<span class="bd ok">cao hơn kỳ vọng</span>':'<span class="bd bad">thấp hơn kỳ vọng</span>')}else tag='<span class="bd mut">chưa đủ mẫu</span>';
  return '<div class="card"><div style="display:flex;gap:8px;align-items:center;margin-bottom:8px"><b class="num" style="font-size:14px">Bàn '+E(b.toUpperCase())+'</b><span class="bd '+(s.thread_song?'ok':'bad')+'">'+(s.thread_song?'luồng sống':'luồng chết')+'</span></div>'
  +'<div style="font-size:12.5px;line-height:1.9">Phiên đã nạp: <b>'+(s.so_phien||0)+'</b><br>Dự đoán: <b>'+E(s.co_du_doan?(s.side+' · '+(s.che_do||'')):'chưa có')+'</b> '+(s.phien_du_doan?'<span class="mut">(phiên '+E(s.phien_du_doan)+')</span>':'')+'<br>Tự đo: <b>'+t+'/'+n+(r!=null?' = '+r+'%':'')+'</b> '+tag+'<br><span class="mut">'+E(s.log_cuoi||'')+'</span></div></div>'}).join('')||'<div class="card mut">Chưa có dữ liệu luồng.</div>'}
function bancell(b){if(!b||!b.da_luu)return '<span class="mut">—</span>';return '<div><b>'+E(b.tk||'?')+'</b></div><div style="font-size:11.5px">'+(b.dang_chay?'<span class="bd ok">đang chạy</span> ':'')+(b.setting?'<span class="bd mut">đã setup</span> ':'')+(b.n_bets?'<span class="'+(b.pl>0?'ok':(b.pl<0?'bad':'mut'))+'">'+fm(b.pl)+'</span> · '+b.n_bets+' lệnh':'')+'</div>'}
function rUsers(){var q=($('uq').value||'').toLowerCase(),f=$('uf').value;
 V.us=S.us.filter(function(u){var run=['hu','md5'].some(function(b){return u.ban&&u.ban[b]&&u.ban[b].dang_chay});
  var hay=(u.name+' '+(u.key||'')+' '+['hu','md5'].map(function(b){return u.ban&&u.ban[b]&&u.ban[b].tk||''}).join(' ')).toLowerCase();
  if(q&&hay.indexOf(q)<0)return false;
  if(f==='online')return u.online;if(f==='run')return run;if(f==='nokey')return !u.key;if(f==='bad')return u.key&&u.key_tt!=='hoạt động'&&u.key_tt!=='chưa kích hoạt';return true});
 $('ubody').innerHTML=V.us.map(function(u,i){return '<tr><td><span class="dot '+(u.online?'on':'')+'"></span><b>'+E(u.name)+'</b><div class="mut" style="font-size:11px">tạo '+E((u.created||'').slice(0,10))+'</div></td><td>'+(u.key?'<code class="kc">'+E(u.key)+'</code><div><span class="bd '+kbd(u.key_tt)+'">'+E(u.key_tt)+'</span> <span class="mut" style="font-size:11px">'+fl(u.key_con_lai)+'</span></div>':'<span class="bd mut">chưa có key</span>')+'</td><td>'+bancell(u.ban&&u.ban.hu)+'</td><td>'+bancell(u.ban&&u.ban.md5)+'</td><td class="mut" style="font-size:12px">'+E((u.last_login||'—').replace('T',' ').slice(0,16))+'</td><td><div class="acts"><button class="btn s xs" onclick="uLog('+i+')">Nhật ký</button><button class="btn o xs" onclick="uAct('+i+',\'stopauto\')">Dừng auto</button><button class="btn s xs" onclick="uAct('+i+',\'kick\')">Đá ra</button><button class="btn s xs" onclick="uAct('+i+',\'resetset\')">Reset setup</button><button class="btn r xs" onclick="uAct('+i+',\'delete\')">Xoá</button></div></td></tr>'}).join('')||'<tr><td colspan="6" class="mut" style="padding:20px;text-align:center">Không có người dùng phù hợp</td></tr>';
 $('ucnt').textContent=V.us.length+' / '+S.us.length+' người dùng · '+S.online+' đang online'}
var UA={stopauto:['/adm/user/stopauto','Dừng auto của'],kick:['/adm/user/kick','Đá ra khỏi hệ thống'],resetset:['/adm/user/resetset','Reset setup cược của'],delete:['/adm/user/delete','XOÁ HẲN tài khoản']};
async function uAct(i,a){var u=V.us[i];if(!u)return;if(!confirm(UA[a][1]+' "'+u.name+'"?'))return;var j=await post(UA[a][0],{name:u.name});toast(j.thong_bao||(j.ok?'Xong':'Lỗi'),j.ok?'good':'bad');loadAll(true)}
async function uLog(i){var u=V.us[i];if(!u)return;var out='';
 for(var b of ['hu','md5']){var j=await post('/adm/user/logs',{name:u.name,ban:b});
  out+='<h2 style="font-size:13px;margin:12px 0 6px">Bàn '+b.toUpperCase()+(j.chay?' <span class="bd ok">đang chạy</span>':'')+(j.n_bets!=null?' <span class="mut" style="font-size:12px">· '+j.n_bets+' lệnh · '+fm(j.pl)+'</span>':'')+'</h2>';
  if(!j.ok||(!(j.logs||[]).length&&!(j.hist||[]).length)){out+='<div class="mut" style="font-size:12.5px">'+E(j.thong_bao||'Chưa có dữ liệu')+'</div>';continue}
  if((j.hist||[]).length)out+='<div class="tw"><table style="min-width:0"><thead><tr><th>Phiên</th><th>Chọn</th><th>Tiền</th><th>Ra</th><th>Lãi/lỗ</th></tr></thead><tbody>'+j.hist.map(function(x){return '<tr><td>'+E(x.sid)+'</td><td>'+E(x.side)+'</td><td>'+E(x.amount)+'</td><td>'+E(x.kq)+'</td><td class="'+(x.pl>0?'ok':(x.pl<0?'bad':''))+'">'+fm(x.pl)+'</td></tr>'}).join('')+'</tbody></table></div>';
  out+='<div class="log" style="margin-top:8px">'+(j.logs||[]).map(function(x){return '<div><b>'+E(x.ts)+'</b>'+E(x.msg)+'</div>'}).join('')+'</div>'}
 $('mbody').innerHTML='<div style="display:flex;align-items:center"><h2 style="font-size:15px">Nhật ký · '+E(u.name)+'</h2><span style="flex:1"></span><button class="btn s xs" onclick="closeM()">Đóng</button></div>'+out;$('modal').classList.remove('hide')}
function closeM(){$('modal').classList.add('hide')}
function rKeys(){var q=($('kq').value||'').toLowerCase(),f=$('kf').value;
 V.ky=S.ky.filter(function(k){var hay=[k.key,k.name,k.package,k.note,k.last_user].join(' ').toLowerCase();return(!q||hay.indexOf(q)>=0)&&(!f||k.trang_thai===f)});
 $('kbody').innerHTML=V.ky.map(function(k,i){return '<tr><td><code class="kc">'+E(k.key)+'</code> <button class="btn s xs" onclick="copyKeyRow('+i+')">Copy</button></td><td><b>'+E(k.name||'—')+'</b><div class="mut" style="font-size:11.5px">'+E(k.package||'')+(k.note?' · '+E(k.note):'')+'</div></td><td><span class="bd '+kbd(k.trang_thai)+'">'+E(k.trang_thai)+'</span></td><td>'+(k.activated?fl(k.con_lai_giay):'<span class="mut">chưa tính</span>')+'</td><td>'+(k.ab_calls||0)+'</td><td class="mut" style="font-size:12px">'+E(k.last_user||'—')+(k.last_seen?'<div style="font-size:11px">'+E(String(k.last_seen).replace('T',' ').slice(0,16))+'</div>':'')+'</td><td><div class="acts"><button class="btn '+(k.trang_thai==='khóa'?'g':'o')+' xs" onclick="kAct('+i+',\'lock\')">'+(k.trang_thai==='khóa'?'Mở khoá':'Khoá')+'</button><button class="btn s xs" onclick="kAct('+i+',\'extend\')">+ Ngày</button><button class="btn r xs" onclick="kAct('+i+',\'delete\')">Xoá</button></div></td></tr>'}).join('')||'<tr><td colspan="7" class="mut" style="padding:20px;text-align:center">Không có key phù hợp</td></tr>';
 $('kcnt').textContent=V.ky.length+' / '+S.ky.length+' key · '+S.ky.filter(function(k){return k.trang_thai==='hoạt động'}).length+' đang hoạt động'}
function copyKeyRow(i){copyText(V.ky[i].key,'Đã copy key '+V.ky[i].key)}
function copyFresh(){var l=S.ky.filter(function(k){return k.trang_thai==='chưa kích hoạt'}).map(function(k){return k.key});if(!l.length){toast('Không có key chưa kích hoạt','bad');return}copyText(l.join('\n'),'Đã copy '+l.length+' key chưa kích hoạt')}
async function kAct(i,a){var k=V.ky[i];if(!k)return;var body={key:k.key},url='/adm/key/'+a;
 if(a==='extend'){var d=parseInt(prompt('Gia hạn thêm bao nhiêu ngày cho '+k.key+'?','30'));if(!d||d<1)return;body.days=d}
 else if(a==='delete'){if(!confirm('XOÁ key '+k.key+'? Không khôi phục được.'))return}
 else if(a==='lock'&&k.trang_thai!=='khóa'&&!confirm('Khoá key '+k.key+'? Người dùng sẽ bị chặn ngay.'))return;
 var j=await post(url,body);toast(j.thong_bao||(j.ok?'Xong':'Lỗi'),j.ok?'good':'bad');loadAll(true)}
async function createKey(){var j=await post('/adm/key/create',{name:$('kName').value,package:$('kPkg').value,days:$('kDays').value,note:$('kNote').value,sl:$('kSl').value||1});
 if(j.ok){toast('Đã tạo '+(j.keys?j.keys.length:1)+' key','good');$('km').className='msg good';$('km').textContent='✅ '+j.thong_bao;$('doneBox').style.display='';lastKeys=(j.keys&&j.keys.length)?j.keys:[j.key];renderChips();$('doneMsg').value=j.tin_nhan||('🔑 Key: '+j.key);loadAll(true)}
 else{$('km').className='msg bad';$('km').textContent=j.thong_bao||'Lỗi';toast(j.thong_bao||'Lỗi','bad')}}
function copyText(t,okmsg){function fb(){var a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');toast(okmsg,'good')}catch(e){toast('Không copy được — bôi đen rồi copy tay','bad')}document.body.removeChild(a)}
 if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(function(){toast(okmsg,'good')},fb)}else fb()}
function renderChips(){$('keyChips').innerHTML=lastKeys.map(function(k,i){return '<div class="kchip"><code>'+E(k)+'</code><button class="btn xs" onclick="copyKey('+i+')">Sao chép</button></div>'}).join('')}
function copyKey(i){copyText(lastKeys[i],'Đã copy key '+lastKeys[i])}
function copyAllKeys(){copyText(lastKeys.join('\n'),'Đã copy '+lastKeys.length+' key')}
function copyDone(){copyText($('doneMsg').value,'Đã copy tin nhắn gửi khách')}
function rAudit(){$('auAl').innerHTML=S.ipb>0?'<div class="alert warn">IP hiện tại đang bị khoá '+Math.ceil(S.ipb/60)+' phút do sai mật khẩu</div>':'';
 $('abody').innerHTML=(S.au||[]).map(function(a){var bad=/SAI|XOA|DELETE|LOCK|KICK/.test(a.action||'');return '<tr><td class="mut" style="white-space:nowrap">'+E(a.ts)+'</td><td>'+E(a.ip)+'</td><td><span class="bd '+(bad?'warn':'mut')+'">'+E(a.action)+'</span></td><td>'+E(a.detail)+'</td></tr>'}).join('')||'<tr><td colspan="4" class="mut" style="padding:20px;text-align:center">Chưa có hoạt động</td></tr>'}
async function doImport(){var f=$('impF').files[0];if(!f){$('im').className='msg bad';$('im').textContent='Chọn file JSON trước';return}
 if(!confirm('Nạp dữ liệu từ file này? Key/người dùng trùng tên sẽ bị ghi đè.'))return;
 try{var d=JSON.parse(await f.text());var j=await post('/adm/import',{keys:d.keys||{},users:d.users||{}});$('im').className='msg '+(j.ok?'good':'bad');$('im').textContent=j.thong_bao||(j.ok?'Đã nạp':'Lỗi');if(j.ok)loadAll(true)}catch(e){$('im').className='msg bad';$('im').textContent='File không hợp lệ'}}
(async function(){try{var r=await fetch('/adm/keys',{credentials:'include'});if(r.status!==401){var j=await r.json();if(j.ok){$('login').classList.add('hide');$('app').classList.remove('hide');tab('ov');loadAll();startSync()}}}catch(e){}})();
</script></body></html>
"""

@app.route("/admin", methods=["GET"])
def ab_admin_page():
    return Response(AB_ADMIN_HTML, mimetype="text/html")

# ════════════════════════════════════════════════════════════════════════════════
#  GIAO DIỆN — TRANG CHỦ (nền trắng · chữ đen · xúc xắc)
# ════════════════════════════════════════════════════════════════════════════════
AB_HOME_HTML = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Sàn phân tích &amp; auto cược</title>
<style>
:root{--bg:#f3f5fb;--sf:#fff;--sf2:#f4f6fb;--line:#dde3ee;--line2:#c9d2e2;--ink:#0d1426;--mut:#64708a;--muted:#64708a;--acc:#5a5af0;--acc2:#16b6d1;--accsoft:rgba(90,90,240,.1);--ok:#0b9a6b;--bad:#dd3148;--warn:#cf8100;--r:18px;--shadow:0 1px 2px rgba(13,20,38,.05),0 10px 30px rgba(13,20,38,.06)}
body.dark{--bg:#080c14;--sf:#101624;--sf2:#161e30;--line:#222d44;--line2:#2f3d5c;--ink:#e8edf8;--mut:#8996b1;--muted:#8996b1;--acc:#7f7eff;--acc2:#3ad2ea;--accsoft:rgba(127,126,255,.14);--ok:#34d399;--bad:#ff6378;--warn:#fbbf24;--shadow:0 1px 0 rgba(255,255,255,.03) inset,0 12px 34px rgba(0,0,0,.4)}
*{margin:0;padding:0;box-sizing:border-box;font-family:Inter,'Segoe UI',system-ui,-apple-system,sans-serif}
html{scroll-behavior:smooth}
body{color:var(--ink);min-height:100vh;overflow-x:hidden;-webkit-font-smoothing:antialiased;background:radial-gradient(1000px 520px at 88% -6%,rgba(127,126,255,.18),transparent 60%),radial-gradient(800px 460px at -6% 12%,rgba(58,210,234,.12),transparent 60%),var(--bg);background-attachment:fixed}
.ic{width:18px;height:18px;vertical-align:-4px;flex:none}.ic.lg{width:22px;height:22px;vertical-align:-5px}
.spinner{width:16px;height:16px;border:2.5px solid rgba(255,255,255,.35);border-top-color:#fff;border-radius:50%;animation:spin .7s linear infinite;display:inline-block;vertical-align:-3px}
@keyframes spin{to{transform:rotate(360deg)}}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px;position:relative;z-index:2}
.bgfx{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.bgfx .fd{position:absolute;opacity:.05;color:var(--acc);animation:floaty 14s ease-in-out infinite}
.bgfx .fd:nth-child(1){top:8%;left:3%;width:120px}.bgfx .fd:nth-child(2){top:62%;left:8%;width:90px;animation-delay:-4s}.bgfx .fd:nth-child(3){top:18%;right:4%;width:140px;animation-delay:-7s}.bgfx .fd:nth-child(4){top:72%;right:12%;width:80px;animation-delay:-2s}.bgfx .fd:nth-child(5){top:42%;left:46%;width:70px;animation-delay:-9s}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-26px) rotate(14deg)}}
nav{position:sticky;top:0;z-index:9;background:color-mix(in srgb,var(--bg) 80%,transparent);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.nav{display:flex;justify-content:space-between;align-items:center;padding:12px 0;gap:10px;flex-wrap:wrap}
.nav>div:last-child{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.logo{display:flex;gap:10px;align-items:center;font-weight:800;font-size:17px;letter-spacing:.4px}
.die{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;color:#fff;background:linear-gradient(135deg,var(--acc),var(--acc2));box-shadow:0 6px 18px color-mix(in srgb,var(--acc) 45%,transparent)}
.die svg{width:20px;height:20px}
.navlink{color:var(--mut);font-weight:700;text-decoration:none;font-size:14px;margin-right:10px}
.navlink:hover{color:var(--ink)}
.btn{border:1px solid transparent;background:linear-gradient(135deg,var(--acc),color-mix(in srgb,var(--acc) 55%,var(--acc2)));color:#fff;padding:11px 20px;border-radius:12px;font-weight:700;cursor:pointer;font-size:14.5px;transition:transform .12s,filter .15s;text-decoration:none;display:inline-flex;align-items:center;gap:8px;justify-content:center;box-shadow:0 8px 20px color-mix(in srgb,var(--acc) 30%,transparent)}
.btn:hover:not(:disabled){transform:translateY(-1px);filter:brightness(1.08)}
.btn:disabled{opacity:.6;cursor:wait}
.btn.ghost{background:var(--sf);color:var(--ink);border-color:var(--line);box-shadow:none}
.btn.ghost:hover{border-color:var(--acc)}
.btn.big{padding:14px 26px;font-size:15.5px}
.marq{overflow:hidden;border-bottom:1px solid var(--line);padding:9px 0;white-space:nowrap;font-weight:800;font-size:11.5px;letter-spacing:1.6px;color:var(--mut);background:color-mix(in srgb,var(--sf) 60%,transparent);position:relative;z-index:2}
.marq span{display:inline-block;animation:mq 60s linear infinite;padding-left:100%}
@keyframes mq{to{transform:translateX(-100%)}}
.top2{display:grid;grid-template-columns:1.15fr .85fr;gap:36px;align-items:center;padding:58px 0 30px}
@media(max-width:900px){.top2{grid-template-columns:1fr;gap:26px;padding:34px 0 20px}}
.hero{position:relative}
.tag{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-size:11px;font-weight:800;background:var(--sf);margin-bottom:18px;letter-spacing:.5px;color:var(--mut);max-width:100%}
.tag svg{color:var(--acc);flex:none}
.hero h1{font-size:clamp(34px,5.4vw,60px);line-height:1.04;font-weight:900;letter-spacing:-1.4px}
.hero h1 em{font-style:normal;background:linear-gradient(90deg,var(--acc),var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{margin-top:16px;color:var(--mut);font-size:16px;max-width:560px;line-height:1.65}
.cta{display:flex;gap:12px;margin-top:26px;flex-wrap:wrap}
.diceRow{display:flex;gap:12px;margin-top:30px}
.diceRow .d{width:48px;height:48px;border:1px solid var(--line);border-radius:14px;display:grid;place-items:center;background:var(--sf);color:var(--acc);box-shadow:var(--shadow)}
.diceRow .d svg{width:24px;height:24px}
.diceRow .d:nth-child(2){animation:hop 2.4s ease-in-out infinite}.diceRow .d:nth-child(3){animation:hop 2.4s .3s ease-in-out infinite}.diceRow .d:nth-child(4){animation:hop 2.4s .6s ease-in-out infinite}
@keyframes hop{0%,100%{transform:translateY(0) rotate(0)}40%{transform:translateY(-12px) rotate(8deg)}}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:26px 0 30px}
@media(max-width:720px){.stats{grid-template-columns:repeat(2,1fr)}}
.s{border:1px solid var(--line);border-radius:16px;padding:16px;background:var(--sf);display:flex;gap:12px;align-items:center;box-shadow:var(--shadow)}
.s svg{width:34px;height:34px;padding:7px;border-radius:11px;background:var(--accsoft);color:var(--acc);flex:none}
.s b{display:block;font-size:22px;font-weight:900;line-height:1.1;font-family:ui-monospace,Menlo,Consolas,monospace}
.s span{font-size:10.5px;color:var(--mut);font-weight:800;letter-spacing:.8px}
.grid{display:grid;grid-template-columns:1fr;gap:14px;padding:0}
.card{border:1px solid var(--line);border-radius:var(--r);padding:24px;background:var(--sf);box-shadow:var(--shadow);position:relative;overflow:hidden}
.card.login{border-color:color-mix(in srgb,var(--acc) 45%,var(--line))}
.card.login::before{content:'';position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,transparent,var(--acc),var(--acc2),transparent)}
.card h3{font-size:18px;font-weight:800;margin-bottom:4px;display:flex;align-items:center;gap:10px}
.card h3 svg{width:32px;height:32px;padding:7px;border-radius:10px;background:var(--accsoft);color:var(--acc)}
.card .sub{color:var(--mut);font-size:13.5px;margin-bottom:16px;line-height:1.6}
.tabs{display:flex;gap:4px;padding:4px;border:1px solid var(--line);border-radius:13px;margin-bottom:14px;background:var(--sf2)}
.tabs button{flex:1;padding:10px;border:0;border-radius:9px;background:transparent;font-weight:700;cursor:pointer;font-size:14px;color:var(--mut);transition:.15s}
.tabs button.on{background:var(--acc);color:#fff;box-shadow:0 4px 12px color-mix(in srgb,var(--acc) 35%,transparent)}
label{display:block;font-size:10.5px;font-weight:800;margin:12px 0 6px;letter-spacing:.9px;color:var(--mut)}
input{width:100%;padding:13px 14px;border:1px solid var(--line);border-radius:12px;font-size:16px;outline:none;transition:.15s;background:var(--sf2);color:var(--ink)}
input:focus{border-color:var(--acc);box-shadow:0 0 0 3px var(--accsoft);background:var(--sf)}
.msg{margin-top:12px;font-size:13.5px;font-weight:700;min-height:20px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.feat{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:34px 0 60px}
@media(max-width:900px){.feat{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.feat{grid-template-columns:1fr}}
.f{border:1px solid var(--line);border-radius:16px;padding:20px;background:var(--sf);transition:.2s}
.f:hover{border-color:var(--acc);transform:translateY(-3px);box-shadow:var(--shadow)}
.f svg{width:34px;height:34px;padding:7px;border-radius:11px;background:var(--accsoft);color:var(--acc);margin-bottom:12px}
.f b{display:block;font-size:15px;margin-bottom:6px}
.f span{color:var(--mut);font-size:13.5px;line-height:1.55}
footer{border-top:1px solid var(--line);padding:20px 0 40px;color:var(--mut);font-size:12.5px;line-height:1.7}
.rv{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s}.rv.vis{opacity:1;transform:none}
#toasts{position:fixed;right:14px;bottom:14px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:1px solid var(--line);background:var(--sf);color:var(--ink);padding:11px 15px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 12px 30px rgba(0,0,0,.3);animation:pop .2s}
.toast.good{border-color:var(--ok);color:var(--ok)}.toast.bad{border-color:var(--bad);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
::-webkit-scrollbar{width:8px}::-webkit-scrollbar-thumb{background:var(--line2);border-radius:99px}
@media(max-width:560px){.wrap{padding:0 14px}.navlink{display:none}.card{padding:18px}}
@media(prefers-reduced-motion:reduce){*{animation-duration:.001s!important}}
</style></head><body class="dark">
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
<div class="top2"><section class="hero">
<div class="tag"><svg class="ic"><use href="#i-bolt"/></svg> ALGO v54 · ENGINE DCP v2 · LUÔN RA KÈO · HỘI ĐỒNG MẪU CẦU + KIỂM ĐỊNH XÚC XẮC · FIX CƯỢC HŨ</div>
<h1>SOI CẦU BẰNG DỮ LIỆU,<br><em>không bằng năng lực ter</em></h1>
<p>Thuật toán tự chấm điểm chính nó: đang thua thì tự siết ngưỡng, đang ổn thì đánh đều. Auto cược 2 bàn với kỷ luật vốn: auto skip khi gãy tay, thang cược theo số dư, chốt lãi, dừng lỗ.</p>
<div class="cta"><a class="btn big" href="#vao">Bắt đầu ngay</a><a class="btn ghost big" href="/tool"><svg class="ic"><use href="#i-play"/></svg> Mở tool</a></div>
<div class="diceRow"><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div><div class="d"><svg><use href="#i-dice"/></svg></div></div>
</section>
<section class="grid" id="vao">
<div class="card rv login">
<h3><svg class="ic lg"><use href="#i-key"/></svg> Chào mừng trở lại</h3><div class="sub">Đăng nhập để vào tool auto cược</div>
<div class="tabs"><button id="tL" class="on" onclick="tab('l')">Đăng nhập</button><button id="tR" onclick="tab('r')">Đăng ký</button></div>
<label>TÊN ĐĂNG NHẬP</label><input id="u" placeholder="ví dụ: paw_master" maxlength="24">
<label>MẬT KHẨU</label><input id="p" type="password" placeholder="tối thiểu 6 ký tự">
<button class="btn" style="width:100%;margin-top:18px" id="go" onclick="go()">Đăng nhập</button>
<div class="msg" id="m"></div>
</div>
</section></div>
<div class="stats rv" id="stStrip">
<div class="s"><svg><use href="#i-target"/></svg><div><b data-c="9">0</b><span>TÍN HIỆU DỮ LIỆU</span></div></div>
<div class="s"><svg><use href="#i-layers"/></svg><div><b data-c="2">0</b><span>BÀN AUTO SONG SONG</span></div></div>
<div class="s"><svg><use href="#i-ladder"/></svg><div><b data-c="7">0</b><span>TAY GẤP TỐI ĐA</span></div></div>
<div class="s"><svg><use href="#i-clock"/></svg><div><b data-c="24">0</b><span>GIỜ TREO SERVER</span></div></div>
</div>
<div class="grid rv" style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">
<div class="card rv" style="margin-bottom:14px"><h3><svg class="ic lg"><use href="#i-shield"/></svg> Admin</h3><div class="sub">Tạo key · khóa/gia hạn · quản lý người dùng · backup &amp; nạp lại data</div>
<button class="btn ghost" onclick="location.href='/admin'">Vào trang admin</button></div>
<div class="card rv"><h3><svg class="ic lg"><use href="#i-warn"/></svg> Nói thật trước</h3><div class="sub" style="line-height:1.65">3 xúc xắc = P(Tài) 48,61% · kỳ vọng −3,75% mỗi lệnh. Không thuật toán nào thắng random dài hạn. Tool giúp đánh ÍT hơn, chọn lọc hơn, kỷ luật hơn. Số % hiển thị là mức tin tự đo, không phải lời hứa. Cược bằng tiền anh chấp nhận mất được.</div></div>
</div>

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
applyTheme((localStorage.getItem('pawtx_theme'))||'dark');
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
AB_TOOL_HTML = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Tool auto cược</title>
<style>
/* ═════════ PAW TX · CONTROL DECK — hệ giao diện mới (tool) ═════════ */
:root{
--bg:#eef1f7;--bg2:#e4e9f2;--sf:#ffffff;--sf2:#f4f6fb;--line:#dde3ee;--line2:#c9d2e2;
--ink:#0d1426;--mut:#64708a;--acc:#5a5af0;--acc2:#16b6d1;--accsoft:rgba(90,90,240,.10);
--ok:#0b9a6b;--bad:#dd3148;--warn:#cf8100;--tai:#e0344b;--xiu:#2c68f5;
--okSoft:rgba(11,154,107,.12);--badSoft:rgba(221,49,72,.10);--warnSoft:rgba(207,129,0,.12);
--bead:#e9edf6;--r:16px;--shadow:0 1px 2px rgba(13,20,38,.05),0 8px 24px rgba(13,20,38,.05);
--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}
body.dark{
--bg:#080c14;--bg2:#0c111d;--sf:#101624;--sf2:#161e30;--line:#222d44;--line2:#2f3d5c;
--ink:#e8edf8;--mut:#8996b1;--acc:#7f7eff;--acc2:#3ad2ea;--accsoft:rgba(127,126,255,.14);
--ok:#34d399;--bad:#ff6378;--warn:#fbbf24;--tai:#ff5f75;--xiu:#6a97ff;
--okSoft:rgba(52,211,153,.13);--badSoft:rgba(255,99,120,.13);--warnSoft:rgba(251,191,36,.13);
--bead:#0a0f1b;--shadow:0 1px 0 rgba(255,255,255,.03) inset,0 10px 30px rgba(0,0,0,.35);
}
*{margin:0;padding:0;box-sizing:border-box;font-family:Inter,'Segoe UI',system-ui,-apple-system,Roboto,sans-serif}
html{scroll-behavior:smooth}
body{color:var(--ink);min-height:100vh;padding-bottom:84px;
background:radial-gradient(1100px 520px at 85% -8%,rgba(127,126,255,.16),transparent 60%),radial-gradient(900px 480px at -8% 4%,rgba(58,210,234,.10),transparent 60%),var(--bg);
background-attachment:fixed;-webkit-font-smoothing:antialiased}
.ic{width:18px;height:18px;vertical-align:-4px;flex:none}.ic.lg{width:20px;height:20px;vertical-align:-5px}
.hide{display:none!important}
.sp{flex:1}
/* ── thanh trên ── */
.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);border-bottom:1px solid var(--line)}
.tin{max-width:1180px;margin:0 auto;display:flex;align-items:center;gap:10px;padding:10px 20px;flex-wrap:wrap}
.brand{font-weight:800;font-size:16px;letter-spacing:.2px;display:flex;gap:10px;align-items:center}
.brand::after{content:'CONTROL DECK';font-size:9.5px;font-weight:800;letter-spacing:1.6px;color:var(--mut);border:1px solid var(--line);border-radius:6px;padding:2px 6px}
.die{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;color:#fff;background:linear-gradient(135deg,var(--acc),var(--acc2));box-shadow:0 6px 18px color-mix(in srgb,var(--acc) 45%,transparent)}
.die svg{width:19px;height:19px}
.chip{border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-weight:700;font-size:12.5px;background:var(--sf);color:var(--ink);display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
.chip svg{width:14px;height:14px;color:var(--acc)}
.chip.warn{background:var(--badSoft);color:var(--bad);border-color:transparent}
.wrap{max-width:1180px;margin:0 auto;padding:20px;position:relative}
/* ── thẻ ── */
.card{background:var(--sf);border:1px solid var(--line);border-radius:var(--r);padding:18px;box-shadow:var(--shadow);margin-bottom:16px;position:relative;overflow:hidden}
.card h3{font-size:14px;font-weight:800;letter-spacing:.2px;margin-bottom:14px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.card h3>svg.ic{width:30px;height:30px;padding:6px;border-radius:9px;background:var(--accsoft);color:var(--acc)}
.card h3 .pill{margin-left:auto;margin-bottom:0}
.sub{color:var(--mut);font-size:12.5px;line-height:1.55;margin-bottom:12px}
.sech{font-size:10.5px;font-weight:800;letter-spacing:1.3px;color:var(--mut);margin:22px 0 8px;display:flex;align-items:center;gap:10px}
.sech::after{content:'';flex:1;height:1px;background:var(--line)}
.sech:first-of-type{margin-top:14px}
label{display:block;font-size:10.5px;font-weight:800;margin:10px 0 6px;letter-spacing:.8px;color:var(--mut);text-transform:uppercase}
input{width:100%;padding:11px 13px;border:1px solid var(--line);border-radius:11px;font-size:14.5px;outline:none;background:var(--sf2);color:var(--ink);transition:border-color .15s,box-shadow .15s}
input::placeholder{color:color-mix(in srgb,var(--mut) 70%,transparent)}
input:focus{border-color:var(--acc);box-shadow:0 0 0 3px var(--accsoft);background:var(--sf)}
input:disabled{opacity:.55}
/* ── nút ── */
.btn{border:1px solid transparent;background:linear-gradient(135deg,var(--acc),color-mix(in srgb,var(--acc) 60%,var(--acc2)));color:#fff;padding:11px 18px;border-radius:12px;font-weight:700;cursor:pointer;font-size:14px;display:inline-flex;align-items:center;gap:8px;justify-content:center;transition:transform .12s,filter .15s,box-shadow .15s;box-shadow:0 6px 16px color-mix(in srgb,var(--acc) 30%,transparent)}
.btn:hover:not(:disabled){filter:brightness(1.08);transform:translateY(-1px)}
.btn:active:not(:disabled){transform:scale(.98)}
.btn:disabled{opacity:.5;cursor:not-allowed}
.btn.ghost{background:var(--sf2);color:var(--ink);border-color:var(--line);box-shadow:none}
.btn.ghost:hover:not(:disabled){border-color:var(--acc);filter:none}
.btn.red{background:linear-gradient(135deg,#f0506a,#d6283f);box-shadow:0 6px 16px rgba(214,40,63,.3)}
.btn.green{background:linear-gradient(135deg,#19c28c,#0b9a6b);box-shadow:0 6px 16px rgba(11,154,107,.3)}
.btn.big{width:100%;padding:15px;font-size:15px;letter-spacing:.6px;border-radius:14px}
.btn svg{width:17px;height:17px}
.msg{margin-top:10px;font-size:13px;font-weight:700;min-height:18px}
.msg.bad{color:var(--bad)}.msg.good{color:var(--ok)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.row4{display:grid;grid-template-columns:1.6fr 1fr 1fr .8fr;gap:10px;align-items:end}
@media(max-width:720px){.row{grid-template-columns:1fr}.row4{grid-template-columns:1fr 1fr}}
/* ── chọn bàn ── */
.bans{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.ban{border:1px solid var(--line);border-radius:14px;padding:14px 16px;cursor:pointer;font-weight:800;font-size:15px;background:var(--sf);display:flex;gap:12px;align-items:center;user-select:none;transition:border-color .15s,background .15s,transform .12s;position:relative}
.ban svg{width:36px;height:36px;padding:8px;border-radius:11px;background:var(--sf2);color:var(--mut);flex:none;transition:.15s}
.ban small{display:block;font-weight:600;color:var(--mut);font-size:11.5px;margin-top:3px}
.ban:hover{border-color:var(--line2);transform:translateY(-1px)}
.ban.on{border-color:var(--acc);background:linear-gradient(180deg,var(--accsoft),transparent),var(--sf);box-shadow:0 0 0 1px var(--acc) inset}
.ban.on svg{background:linear-gradient(135deg,var(--acc),var(--acc2));color:#fff}
.ban.on::after{content:'ĐANG XEM';position:absolute;right:12px;top:10px;font-size:9px;font-weight:800;letter-spacing:1.2px;color:var(--acc)}
/* ── KPI ── */
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:14px}
.k{border:1px solid var(--line);border-radius:13px;padding:12px 14px;background:var(--sf)}
.k b{display:block;font-size:10px;letter-spacing:1px;color:var(--mut);font-weight:800;margin-bottom:4px}
.k span{font-size:18px;font-weight:800;font-family:var(--mono);letter-spacing:-.3px;display:inline-block;word-break:break-word}
.adv{border:1px solid color-mix(in srgb,var(--acc) 45%,var(--line));border-radius:13px;padding:11px 14px;background:var(--accsoft);margin-bottom:14px;font-weight:700;font-size:13px;color:var(--ink);display:none;align-items:center;gap:9px;flex-wrap:wrap}
.adv svg{width:18px;height:18px;color:var(--acc)}
.adv.on{display:flex}
.adv .hl{border-radius:999px;padding:2px 10px;font-size:12px;background:var(--sf);border:1px solid var(--line)}
/* ── dự đoán (hero) ── */
.pred{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:center}
.big{font-size:64px;line-height:1;font-weight:900;letter-spacing:1px;min-width:190px;text-align:center;padding:20px 16px;border-radius:18px;background:var(--sf2);border:1px solid var(--line);text-shadow:0 0 34px currentColor;font-family:var(--mono)}
.pill{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);background:var(--sf2);border-radius:999px;padding:4px 11px;font-size:11.5px;font-weight:700;margin:0 6px 6px 0;color:var(--ink)}
.pill svg{width:12px;height:12px;color:var(--acc)}
#pTT{border-color:var(--warn)!important;color:var(--warn)!important;background:var(--warnSoft)!important}
#pGoc{color:var(--acc2)}
#pEng{color:var(--ok)}
#pSig{color:var(--acc)}
#pStake{font-family:var(--mono);font-size:15px}
.card.glow{border-color:color-mix(in srgb,var(--acc) 50%,var(--line))}
.card.glow::before{content:'';position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,transparent,var(--acc),var(--acc2),transparent);background-size:200% 100%;animation:slide 3s linear infinite}
@keyframes slide{to{background-position:200% 0}}
/* ── tab phân đoạn ── */
.tabs{display:flex;gap:4px;padding:4px;border:1px solid var(--line);border-radius:13px;margin:8px 0;background:var(--sf2);flex-wrap:wrap}
.tabs button{flex:1 1 auto;padding:9px 12px;border:0;border-radius:9px;background:transparent;font-weight:700;cursor:pointer;font-size:12.5px;display:flex;align-items:center;justify-content:center;gap:6px;color:var(--mut);transition:.15s;white-space:nowrap}
.tabs button:hover{color:var(--ink)}
.tabs button svg{width:14px;height:14px}
.tabs button.on{background:var(--acc);color:#fff;box-shadow:0 4px 12px color-mix(in srgb,var(--acc) 35%,transparent)}
.modeBox{border:1px dashed var(--line2);border-radius:13px;padding:14px;margin-top:10px;background:color-mix(in srgb,var(--sf2) 55%,transparent)}
.badge{display:inline-flex;align-items:center;gap:5px;background:var(--okSoft);color:var(--ok);border-radius:999px;padding:3px 10px;font-size:10.5px;font-weight:800;letter-spacing:.4px}
.badge svg{width:12px;height:12px}
/* ── bảng ── */
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-size:10px;letter-spacing:1px;color:var(--mut);text-align:left;padding:9px 8px;border-bottom:1px solid var(--line2);font-weight:800;white-space:nowrap}
td{padding:9px 8px;border-bottom:1px solid var(--line);font-weight:600;font-family:var(--mono);font-size:12px;white-space:nowrap}
tbody tr:hover td{background:var(--sf2)}
.w{color:var(--ok)}.l{color:var(--bad)}
.log{max-height:220px;overflow-y:auto;font-size:12px;line-height:1.75;color:var(--mut);font-family:var(--mono)}
.log b{color:var(--acc);font-weight:700;margin-right:6px}
/* ── toast ── */
#toasts{position:fixed;right:16px;top:72px;z-index:99;display:flex;flex-direction:column;gap:8px}
.toast{border:1px solid var(--line);background:var(--sf);color:var(--ink);padding:11px 15px;border-radius:12px;font-weight:700;font-size:13px;box-shadow:0 12px 30px rgba(0,0,0,.3);animation:pop .2s;max-width:320px}
.toast.good{border-color:var(--ok);color:var(--ok)}.toast.bad{border-color:var(--bad);color:var(--bad)}
@keyframes pop{from{transform:translateY(8px);opacity:0}}
/* ── nổ hũ ── */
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
/* ── bảng cầu ── */
.cauWrap{display:grid;grid-template-columns:1.15fr 1fr;gap:14px}
@media(max-width:700px){.cauWrap{grid-template-columns:1fr}}
.cauTt{font-size:10px;font-weight:800;letter-spacing:1px;color:var(--mut);margin-bottom:7px}
.bead{background:var(--bead);border:1px solid var(--line);border-radius:12px;padding:8px;display:grid;grid-template-rows:repeat(6,20px);grid-auto-flow:column;grid-auto-columns:20px;gap:3px;overflow-x:auto;max-height:150px}
.beadRoad{grid-template-rows:repeat(6,20px)}
.bead:has(.cauEmpty){display:block}
.cauEmpty{grid-column:1/-1;align-self:center;justify-self:center;color:var(--mut);font-size:11.5px;font-weight:700;text-align:center;padding:6px;line-height:1.6}
.be{width:18px;height:18px;border-radius:50%;display:grid;place-items:center;font-size:9px;font-weight:900;align-self:center;justify-self:center}
.be.t{background:var(--tai);color:#fff}
.be.x{background:var(--xiu);color:#fff}
.be.bt{background:transparent;border:2.5px solid var(--tai);color:var(--tai)}
.be.xt{background:transparent;border:2.5px solid var(--xiu);color:var(--xiu)}
.cauList{display:flex;flex-direction:column;gap:6px}
.cauIt{display:grid;grid-template-columns:minmax(110px,1.3fr) 2fr 48px 56px;gap:10px;align-items:center;border:1px solid var(--line);border-radius:11px;padding:8px 12px;font-size:12.5px;font-weight:700;background:var(--sf2)}
.cauIt.top{border-color:var(--warn);background:var(--warnSoft)}
.cBar{height:7px;border-radius:99px;background:var(--line);overflow:hidden}
.cBar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--acc),var(--acc2))}
.cPc{color:var(--mut);text-align:right;font-family:var(--mono)}
.cNx{text-align:center;border-radius:7px;padding:3px 0;font-size:11px;font-weight:800}
.cTai{color:var(--tai);background:var(--badSoft)}
.cXiu{color:var(--xiu);background:var(--accsoft)}
.hl2{color:var(--warn)}
/* ── bố cục 2 cột ── */
#cols{display:grid;gap:18px;grid-template-columns:minmax(0,1.12fr) minmax(0,.88fr);grid-template-areas:"colL colR" "colB colR";align-items:start}
#colL{grid-area:colL;min-width:0}#colR{grid-area:colR;min-width:0}#colB{grid-area:colB;min-width:0}
@media(min-width:1000px){#colR{position:sticky;top:76px;max-height:calc(100vh - 92px);overflow-y:auto;padding-right:4px;scrollbar-width:thin}}
@media(max-width:999px){#cols{grid-template-columns:1fr;grid-template-areas:"colL" "colR" "colB"}}
#cols>*{animation:fadeUp .45s cubic-bezier(.2,.8,.3,1) both}
@keyframes fadeUp{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
/* ── thanh Bắt đầu/Dừng dính đáy ── */
.actbar{position:sticky;bottom:12px;z-index:10;display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:10px;border:1px solid var(--line);border-radius:18px;background:color-mix(in srgb,var(--sf) 88%,transparent);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);box-shadow:0 14px 40px rgba(0,0,0,.28);margin-bottom:16px}
.actbar .btn.big{padding:13px}
/* ── hiệu ứng nhỏ ── */
.flashUp{animation:fUp .9s ease}.flashDown{animation:fDn .9s ease}
@keyframes fUp{0%{color:var(--ok);transform:scale(1.15)}100%{transform:none}}
@keyframes fDn{0%{color:var(--bad);transform:scale(1.15)}100%{transform:none}}
.card.logging{animation:logPulse 1s ease-in-out infinite}
@keyframes logPulse{0%,100%{box-shadow:var(--shadow)}50%{box-shadow:0 0 0 3px var(--accsoft),0 0 30px color-mix(in srgb,var(--acc) 40%,transparent)}}
.spinner{width:16px;height:16px;border:2.5px solid rgba(255,255,255,.35);border-top-color:#fff;border-radius:50%;animation:spin .7s linear infinite;display:inline-block}
.spinner.dark{border-color:var(--line2);border-top-color:var(--ink)}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes blink{0%,100%{opacity:.25}50%{opacity:1}}
#bNoti.on{background:var(--warnSoft);color:var(--warn);border-color:var(--warn)}
.mbox{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-bottom:8px;background:var(--sf2)}
.tot{font-size:11.5px;font-weight:800;color:var(--acc);padding:6px 2px;font-family:var(--mono)}
::-webkit-scrollbar{width:8px;height:8px}::-webkit-scrollbar-thumb{background:var(--line2);border-radius:99px}::-webkit-scrollbar-track{background:transparent}
#service{position:relative;z-index:1}
@media(max-width:700px){
.wrap{padding:12px}.tin{padding:9px 12px;gap:8px}.brand::after{display:none}
.card{padding:14px;border-radius:14px}
.pred{grid-template-columns:1fr;gap:12px;text-align:center}.big{font-size:52px;min-width:0}
.bans{gap:8px}.ban{padding:11px;font-size:13.5px;gap:9px}.ban svg{width:30px;height:30px;padding:6px}.ban small{display:none}.ban.on::after{display:none}
.tabs button{flex:1 1 44%;font-size:12px;padding:9px 6px}
.chip{font-size:11.5px;padding:5px 10px}.k span{font-size:15px}
.actbar{bottom:8px;border-radius:16px}
#toasts{top:64px;right:10px}
}
@media(prefers-reduced-motion:reduce){*{animation-duration:.001s!important;transition-duration:.001s!important}}

:root{--muted:var(--mut)}body.dark{--muted:var(--mut)}

/* ── v58 BẢNG ĐIỂM + BIỂU ĐỒ ĐIỂM (giống bảng trong game) ── */
.board{border:1px solid #6b1d4f;border-radius:14px;padding:10px 10px 8px;background:radial-gradient(120% 140% at 0% 0%,#3a1030 0%,#1d0a1e 55%,#150817 100%);box-shadow:inset 0 0 0 1px rgba(255,200,120,.10),0 8px 24px rgba(0,0,0,.25);--cs:32px}
.boardHd{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;color:#f5d28a;font-size:11px;letter-spacing:1px}
.boardHd b{font-size:12px;letter-spacing:1.4px}
.boardHd span{display:inline-flex;align-items:center;gap:7px;color:#d8b9c9;font-weight:700;font-size:11px;letter-spacing:.3px;flex-wrap:wrap}
.boardHd i.lg{display:inline-block;width:12px;height:12px;border-radius:50%}
.boardHd i.lg.t{background:#0b0b10;border:1.5px solid #fff}
.boardHd i.lg.x{background:#fff;border:1.5px solid #888}
.scrollx{overflow-x:auto;overflow-y:hidden;scrollbar-width:thin;scrollbar-color:#8a2c68 transparent;-webkit-overflow-scrolling:touch}
.scGrid{display:grid;grid-template-rows:repeat(6,var(--cs));grid-auto-flow:column;grid-auto-columns:var(--cs);width:max-content;min-width:100%;
background-image:linear-gradient(#a3267c 1px,transparent 1px),linear-gradient(90deg,#a3267c 1px,transparent 1px);background-size:var(--cs) var(--cs);border:1px solid #a3267c;border-radius:4px;background-color:rgba(10,3,12,.35)}
.sc{width:calc(var(--cs) - 6px);height:calc(var(--cs) - 6px);margin:3px;border-radius:50%;display:grid;place-items:center;font-size:calc(var(--cs) * .36);font-weight:800;font-family:var(--mono);box-shadow:0 2px 6px rgba(0,0,0,.5)}
.sc.t{background:radial-gradient(circle at 35% 30%,#3a3a44,#050508 70%);color:#fff;border:1.5px solid #cfcfd8}
.sc.x{background:radial-gradient(circle at 35% 30%,#fff,#d9d9e2 80%);color:#111;border:1.5px solid #fff}
.sc.last{animation:lastPulse 1.4s ease-in-out infinite}
@keyframes lastPulse{0%,100%{box-shadow:0 0 0 0 rgba(245,210,138,.0),0 2px 6px rgba(0,0,0,.5)}50%{box-shadow:0 0 0 4px rgba(245,210,138,.55),0 2px 6px rgba(0,0,0,.5)}}
.legend{gap:6px!important}
.lgb{display:inline-flex;align-items:center;gap:6px;border:1px solid rgba(245,210,138,.25);background:rgba(255,255,255,.04);color:#e9d3c0;border-radius:999px;padding:4px 10px;font-weight:700;font-size:11px;cursor:pointer;opacity:.55;transition:.15s}
.lgb i{width:9px;height:9px;border-radius:50%;display:inline-block}
.lgb.on{opacity:1;border-color:#f5d28a;background:rgba(245,210,138,.12)}
.lgb:hover{opacity:1}
.chartBox{display:flex;align-items:stretch}
.chAxis{flex:none;display:block}
.chScroll{flex:1;min-width:0}
.chScroll svg{display:block}
.boardEmpty{padding:26px 14px;text-align:center;color:#d8b9c9;font-weight:700;font-size:12.5px;line-height:1.7}
@media(max-width:700px){.board{--cs:28px;padding:8px 6px 6px}}

/* ── v62 · GIAO DIỆN 3D + LUỒNG 4 BƯỚC ── */
body.dark{--bg:#0b0820;--bg2:#0e0a28;--sf:#16113a;--sf2:#1d1750;--line:#30286a;--line2:#43398c;--acc:#8b6cf0;--acc2:#f5b942;--accsoft:rgba(139,108,240,.16);--tai:#ffc247;--xiu:#a68bff;--ink:#f0ecff;--mut:#9c94c8}
body{background:radial-gradient(1000px 520px at 80% -10%,rgba(139,108,240,.28),transparent 60%),radial-gradient(800px 460px at -10% 8%,rgba(245,185,66,.10),transparent 60%),var(--bg)!important;background-attachment:fixed}
.card{background:linear-gradient(160deg,#201959,var(--sf));border-color:var(--line);box-shadow:0 1px 0 rgba(255,255,255,.08) inset,0 2px 0 #0a0720,0 24px 40px -24px #000}
.btn{box-shadow:0 5px 0 rgba(0,0,0,.38),0 12px 20px rgba(0,0,0,.3);transition:transform .1s,box-shadow .1s,filter .15s}
.btn:active:not(:disabled){transform:translateY(4px)!important;box-shadow:0 1px 0 rgba(0,0,0,.4)}
.btn.ghost{box-shadow:0 4px 0 rgba(0,0,0,.28)}
.btn.green{background:linear-gradient(#52e0ac,#12a06f)}.btn.red{background:linear-gradient(#ff8798,#d72f47)}
.ban{background:linear-gradient(160deg,#241c63,var(--sf));box-shadow:0 5px 0 #0a0720,0 14px 22px -10px #000}
.ban.on{box-shadow:0 1px 0 #0a0720,0 0 0 1px var(--acc) inset,0 0 24px rgba(139,108,240,.35);transform:translateY(4px)}
.tabs button.on{background:linear-gradient(#a58aff,var(--acc));box-shadow:0 4px 0 #4a2fa8}
.big{text-shadow:0 1px 0 rgba(0,0,0,.5),0 2px 0 rgba(0,0,0,.45),0 3px 0 rgba(0,0,0,.4),0 4px 0 rgba(0,0,0,.35),0 5px 0 rgba(0,0,0,.3),0 14px 26px rgba(0,0,0,.55)!important;transform:perspective(500px) rotateX(8deg)}
.be,.sc{box-shadow:0 3px 5px rgba(0,0,0,.45),inset 0 -2px 3px rgba(0,0,0,.25),inset 0 2px 3px rgba(255,255,255,.35)}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}
.stp{position:relative;display:grid;grid-template-columns:auto 1fr;column-gap:10px;align-items:center;padding:11px 12px;border-radius:14px;background:var(--sf);border:1px solid var(--line);box-shadow:0 4px 0 #0a0720;cursor:default;opacity:.55;transition:.15s}
.stp i{grid-row:span 2;width:30px;height:30px;border-radius:50%;display:grid;place-items:center;font:800 13px Inter,sans-serif;font-style:normal;background:var(--sf2);color:var(--mut);box-shadow:inset 0 -3px 0 rgba(0,0,0,.3)}
.stp b{font-size:12.5px}.stp small{font-size:10.5px;color:var(--mut)}
.stp.done{opacity:1;cursor:pointer}.stp.done i{background:linear-gradient(#52e0ac,#12a06f);color:#04281c}
.stp.cur{opacity:1;border-color:var(--acc);box-shadow:0 4px 0 #0a0720,0 0 22px rgba(139,108,240,.35);cursor:pointer}.stp.cur i{background:linear-gradient(#ffd370,var(--acc2));color:#2b1c00}
.stp.lock{opacity:.4}
#cols.v-setup{grid-template-columns:minmax(0,860px);justify-content:center;grid-template-areas:"colR"}
#cols.v-setup #colL,#cols.v-setup #colB{display:none!important}
#cols.v-setup #colR{position:static;max-height:none;overflow:visible}
.hint{margin:6px 0 4px;padding:9px 12px;border-radius:11px;background:rgba(245,185,66,.09);border:1px solid rgba(245,185,66,.28);color:#f3e3bd;font-size:12.5px;line-height:1.6}
.hint b{color:#ffd978}
.risk{margin:8px 0 2px;padding:10px 12px;border-radius:11px;background:var(--badSoft);border:1px solid rgba(255,99,120,.35);font-size:12.5px;line-height:1.6;display:none}
.risk.on{display:block}.risk b{color:var(--bad)}
details.guide{margin:2px 0 14px;border:1px solid var(--line2);border-radius:13px;background:rgba(139,108,240,.08);padding:10px 14px}
details.guide summary{cursor:pointer;font-weight:800;font-size:13px}
details.guide ol{margin:10px 0 4px 18px;font-size:12.5px;line-height:1.75;color:var(--ink)}
details.guide .warn{margin-top:8px;color:var(--warn);font-size:12px;font-weight:700}
@media(max-width:700px){.steps{grid-template-columns:1fr 1fr}.big{transform:none}}
</style></head><body class="dark">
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
<symbol id="i-ladder" viewBox="0 0 24 24"><path d="M7 3v18M17 3v18M7 7h10M7 12h10M7 17h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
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
<div class="steps" id="steps"><div class="stp done" id="st1"><i>1</i><b>Kích hoạt key</b><small>Đã xong</small></div><div class="stp cur" id="st2"><i>2</i><b>Vào game</b><small>Tài khoản game</small></div><div class="stp lock" id="st3" onclick="setView('setup')"><i>3</i><b>Thiết lập cược</b><small>Chọn cách đánh</small></div><div class="stp lock" id="st4" onclick="setView('monitor')"><i>4</i><b>Theo dõi</b><small>Dự đoán &amp; lệnh</small></div></div>
<div class="bans">
<div class="ban on" id="bHu" onclick="pickBan('hu')"><svg><use href="#i-dice"/></svg><span>BÀN HŨ<small>wtx.tele68 · cược qua WebSocket</small></span></div>
<div class="ban" id="bMd5" onclick="pickBan('md5')"><svg><use href="#i-dice"/></svg><span>BÀN MD5<small>wtxmd52 · cược qua Socket.IO</small></span></div>
</div>

<div id="cols" class="v-setup">
<div id="colL">
<div class="card glow" id="predCard">
<h3><svg class="ic lg"><use href="#i-bot"/></svg> Dự đoán phiên kế tiếp <span class="pill" style="font-size:11px">TỰ ĐỘNG · chạy từ lúc mở tool</span></h3>
<div class="pred">
<div class="big" id="pSide">—</div>
<div>
<div><span class="pill" id="pKl"><svg><use href="#i-play"/></svg><span id="pKlTxt">Dự đoán tự do</span></span></div>
<div><span class="pill" id="pConf">--</span><span class="pill" id="pMode">--</span><span class="pill" id="pSid">--</span><span class="pill hide" id="pTT">🧪 MÔ PHỎNG</span></div>
<div class="sub" style="margin:8px 0 0" id="pGoc">đang chờ dữ liệu...</div>
<div class="sub" style="margin:4px 0 0;font-size:11.5px" id="pEng"></div>
<div class="sub" style="margin:4px 0 0;font-size:11.5px" id="pSig"></div>
<div style="margin-top:8px;font-weight:800" id="pStake">Tiền tay kế: —</div>
</div>
</div>
</div>
<div class="card" id="cauCard">
<h3><svg class="ic lg"><use href="#i-bot"/></svg> 🀄 Bàng cầu · Soi cầu phiên kế <span class="pill" style="font-size:11px">TỰ ĐỘNG NHẬN CẦU</span></h3>
<div class="sub" id="cauBest">đang đọc cầu...</div>
<div class="board">
<div class="boardHd"><b>BẢNG ĐIỂM</b><span><i class="lg t"></i> Tài <i class="lg x"></i> Xỉu · mỗi cột là một cụm bệt</span></div>
<div class="scrollx" id="beadPlate"></div>
</div>
<div class="board" style="margin-top:12px">
<div class="boardHd"><b>BIỂU ĐỒ ĐIỂM</b>
<span class="legend" id="chLegend">
<button type="button" class="lgb on" data-k="s" onclick="cauSeries('s')"><i style="background:#fff"></i>Tổng</button>
<button type="button" class="lgb" data-k="d1" onclick="cauSeries('d1')"><i style="background:#f59e0b"></i>Xúc xắc 1</button>
<button type="button" class="lgb" data-k="d2" onclick="cauSeries('d2')"><i style="background:#ef4444"></i>Xúc xắc 2</button>
<button type="button" class="lgb" data-k="d3" onclick="cauSeries('d3')"><i style="background:#22c55e"></i>Xúc xắc 3</button>
</span></div>
<div class="chartBox"><svg class="chAxis" id="chAxis" width="30" height="236"></svg><div class="scrollx chScroll" id="bigRoad"></div></div>
</div>
<div class="cauTt" style="margin-top:16px">CÁC CẦU ĐANG CHẠY — NÊN THEO CẦU NÀO? (xếp theo độ khớp)</div>
<div id="cauList" class="cauList"></div>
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
<details class="guide" open><summary>📖 Hướng dẫn thiết lập — đọc 30 giây trước khi chạy</summary><ol>
<li>Đặt <b>Dừng lỗ</b> và <b>Chốt lãi</b> trước — đây là hai chốt chặn bảo vệ vốn.</li>
<li>Để <b>🧪 Cược mô phỏng</b> chạy vài trăm phiên, xem lãi/lỗ ảo rồi mới cân nhắc 💰 Tiền thật.</li>
<li>Chọn cách tính tiền tay (Gấp thép / Bảng tay / Thang số dư / Thanh cược) — ô đỏ bên dưới cho biết <b>vốn tối đa</b> nếu gãy hết thang.</li>
<li>Chọn kiểu vào lệnh: Auto cược · Kén lệnh · Auto skip.</li>
<li>Bấm <b>LƯU SETTING</b> rồi <b>BẮT ĐẦU</b> — trang theo dõi sẽ tự mở.</li></ol>
<div class="warn">⚠ Game ngẫu nhiên: mọi cách gấp tiền đều không đổi được xác suất — mỗi lệnh thắng khoảng 48.6% (bão ba con giống nhau tính thua cả hai phía). Chỉ chơi số tiền bạn chấp nhận mất.</div></details>
<div class="row3">
<div><label>CHỐT LÃI (lãi tới mức này thì dừng)</label><div class="hint">🎯 Lãi cộng dồn chạm mức này thì auto <b>tự dừng</b> để giữ lãi. Nên đặt, đừng để lãi quay lại thành lỗ.</div><input id="tp" placeholder="50k · 1m · 2.5m"><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px"><button type="button" class="chip" onclick="$('tp').value='500k'">0.5m</button><button type="button" class="chip" onclick="$('tp').value='1m'">1m</button><button type="button" class="chip" onclick="$('tp').value='2m'">2m</button><button type="button" class="chip" onclick="$('tp').value='5m'">5m</button><button type="button" class="chip" onclick="$('tp').value='10m'">10m</button></div></div>
<div><label>DỪNG LỖ (lỗ tới mức này thì dừng)</label><div class="hint">🛑 Lỗ cộng dồn chạm mức này thì auto <b>tự dừng</b>. Đặt đúng số tiền bạn <b>chấp nhận mất</b>, không phải số muốn gỡ.</div><input id="sl" placeholder="100k · 1m"></div>
<div><label>&nbsp;</label><input value="Tự dừng khi vốn dưới tiền tay kế" disabled></div>
</div>
<div class="sech">CHẾ ĐỘ TIỀN</div>
<div class="tabs"><button id="ttSim" class="on" onclick="ptt('sim')">🧪 Cược mô phỏng</button><button id="ttReal" onclick="ptt('real')">💰 Tiền thật</button></div>
<div class="sub" id="ttNote" style="margin-top:2px">Mô phỏng: auto chạy ĐỦ logic + tự học, ghi sổ ảo theo kết quả thật — không gửi lệnh vào game, không mất đồng nào. Chọn TIỀN THẬT khi đã tin chế độ của mình.</div>
<div class="tabs"><button id="mGap" class="on" onclick="pm('gap')"><svg><use href="#i-ladder"/></svg> Gấp thép xN</button><button id="mCus" onclick="pm('custom')"><svg><use href="#i-doc"/></svg> Bảng tay tùy chỉnh</button><button id="mThang" onclick="pm('thang')"><svg><use href="#i-layers"/></svg> Thang số dư</button><button id="mMuc" onclick="pm('muc')"><svg><use href="#i-play"/></svg> Thanh cược</button></div>
<div class="hint"><b>Gấp thép xN:</b> thua thì tay sau = tay trước × hệ số. <b>Bảng tay tùy chỉnh:</b> tự nhập tiền từng tay. <b>Thang số dư / Thanh cược:</b> chia mức tiền theo số dư hoặc theo các mức bạn tự đặt ở bảng bên dưới. Gấp càng mạnh, chuỗi gãy càng đốt vốn nhanh.</div><div class="risk" id="riskBox"></div>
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
<div class="hint"><b>Auto cược:</b> đánh mọi phiên theo dự đoán. <b>Kén lệnh:</b> chỉ đánh khi có cầu. <b>Auto skip:</b> gãy đủ số tay thì ngừng cược, chờ dự đoán ĐÚNG rồi đánh tiếp.</div>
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
<div class="sech">CHỐT VẬN HÀNH</div>
<div class="tabs"><button id="vMo" class="on" onclick="pv('mo')">⚡ Luôn cược</button><button id="vCach" onclick="pv('cach')">🎯 Chỉ khi đủ lợi thế</button></div>
<div class="sub" id="vNote" style="margin-top:2px">LUÔN CƯỢC: bật auto dự đoán là auto đặt tiền mọi phiên (đúng yêu cầu "dự đoán phải cược"). CHỈ KHI ĐỦ LỢI THẾ: engine v61 chỉ đánh khi phân tích thấy tín hiệu lệch khỏi ngẫu nhiên có ý nghĩa thống kê.</div>
<div class="row3" style="margin-top:12px">
<div><label>CHỐT MỨC (thanh cược / thang số dư)</label>
<div class="tabs" style="margin:0"><button id="cLock" class="on" onclick="pc('lock')">🔒 Giữ mức</button><button id="cBand" onclick="pc('band')">↕ Có biên</button><button id="cOff" onclick="pc('off')">Tắt chốt</button></div>
<div class="sub" id="cNote" style="margin-top:4px">Giữ mức: đã lên mức 2 là ở mức 2, không tụt về mức 1 giữa chuỗi.</div></div>
<div><label>BIÊN AN TOÀN (%)</label><input id="mucBien" inputmode="numeric" placeholder="70" value="70">
<div class="sub" style="margin-top:4px">Chỉ dùng khi chọn "Có biên": tụt dưới 70% mốc mức đang dùng mới hạ 1 bậc.</div></div>
<div><label>THUA MÀ CẦU VỪA ĐỔI CHIỀU</label><div class="hint">↩ <b>Về tay 1</b>: quay lại tiền tay 1 để giảm rủi ro. ↑ <b>Gấp tiếp</b>: cứ gấp theo bảng.</div>
<div class="tabs" style="margin:0"><button id="rfOn" onclick="prf(1)">↩ Về tay 1</button><button id="rfOff" class="on" onclick="prf(0)">↑ Gấp tiếp theo bảng</button></div>
<div class="sub" id="rfNote" style="margin-top:4px">Gấp tiếp: thua là đi đúng dãy bảng tay (2k→3k→7k→15k...) dù cầu vừa đổi chiều — cầu đảo liên tục vẫn gấp đều. Về tay 1: an toàn hơn nhưng cầu đảo liên tục thì không bao giờ gấp lên.</div></div>
<div><label>TỰ BẬT CƯỢC KHI VÀO GAME</label><div class="hint">⚠ Bật = vào game xong auto chạy luôn. Chỉ bật khi bạn đã chắc setup.</div>
<div class="tabs" style="margin:0"><button id="tdOn" class="on" onclick="ptd(true)">Bật</button><button id="tdOff" onclick="ptd(false)">Tắt</button></div>
<div class="sub" style="margin-top:4px">Bật: đăng nhập game xong là vừa dự đoán vừa cược luôn, khỏi bấm BẮT ĐẦU.</div></div>
<div><label>CHỐT KHOÁ TỰ ĐỘNG (chốt lãi / dừng lỗ)</label>
<div class="tabs" style="margin:0"><button id="kaOn" class="on" onclick="pka(true)">🔐 Khoá cứng</button><button id="kaOff" onclick="pka(false)">⛔ Chỉ ngừng</button></div>
<div class="sub" id="kaNote" style="margin-top:4px">Khoá cứng: chạm CHỐT LÃI hoặc DỪNG LỖ là auto bị KHOÁ HẲN — không tự cược lại, bấm BẮT ĐẦU để mở khoá chạy ca mới.</div></div>
<div><label>🧠 CHỌN BÀN THÔNG MINH (2 bàn cùng bật auto)</label>
<div class="tabs" style="margin:0"><button id="cbOn" onclick="pcb(true)">Bật</button><button id="cbOff" class="on" onclick="pcb(false)">Tắt</button></div>
<div class="sub" id="cbNote" style="margin-top:4px">Bật: mỗi phiên tool chấm cầu cả 2 bàn, chỉ tự cược vào bên có cầu tốt hơn — bên kia tự nhường.</div></div>
</div>
<button class="btn ghost" style="margin-top:14px" onclick="saveSet()"><svg class="ic"><use href="#i-save"/></svg> LƯU SETTING</button>
<div class="msg" id="sm"></div>
</div>

<div class="actbar">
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
<div class="card"><h3><svg class="ic lg"><use href="#i-doc"/></svg> Nhật ký hệ thống <button class="btn ghost" style="padding:5px 12px;font-size:12px;margin-left:auto" onclick="dataCheck()">🔄 KIỂM TRA NGUỒN DỮ LIỆU</button></h3>
<div class="sub" id="dcOut" style="display:none;white-space:pre-wrap;font-weight:700"></div>
<div class="log" id="log">—</div></div>
</div>
</div>

</div>
</div>
<div id="toasts"></div>
<script>
// v57.1: ĐÃ XOÁ HẲN MÀN HÌNH LOAD (#pre) — trang vào là hiện tool ngay.
// Nếu sau này cần màn chờ thì trả lại div#pre + khối fail-safe bên dưới.
var ban='hu', mode='gap', kl='bet', tt='sim', vt='mo', cm='lock', tdc=true, ka=true, cb=false, rf=0, keyOk=false, timer=null, remain=null, myKey='', setLoadedBan=null, _plInit=false, lastNoti=null, notiOn=false;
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
$('vNote').textContent=v==='mo'?'LUÔN CƯỢC: bật auto dự đoán là auto đặt tiền mọi phiên (đúng yêu cầu "dự đoán phải cược"). CHỈ KHI ĐỦ LỢI THẾ: engine v61 chỉ đánh khi phân tích thấy tín hiệu lệch khỏi ngẫu nhiên có ý nghĩa thống kê.':'CHỈ KHI ĐỦ LỢI THẾ: engine v61 chỉ vào tiền khi có tín hiệu lệch khỏi ngẫu nhiên đạt ý nghĩa thống kê (tự đo walk-forward). Phiên nào không đủ bằng chứng sẽ BỎ — đó là chủ đích.';}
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
function pcb(v){cb=!!v;try{localStorage.setItem('pawtx_cb',v?'1':'0')}catch(e){}
$('cbOn').className=v?'on':'';$('cbOff').className=v?'':'on';
$('cbNote').textContent=v?'🧠 BẬT: mỗi phiên tool chấm cầu CẢ 2 bàn, chỉ tự cược vào bên có cầu tốt hơn — bên kia tự nhường phiên đó (cần bật auto cả 2 bàn trong 2 tab/thẻ bàn).':'Tắt: mỗi bàn tự cược độc lập theo engine của bàn đó.';}
function pk(k){kl=k;try{localStorage.setItem('pawtx_kl',kl)}catch(e){}$('kB').className=k==='bet'?'on':'';$('kK').className=k==='ken'?'on':'';$('kS').className=k==='skip'?'on':'';
$('boxSkip').className=k==='skip'?'modeBox':'modeBox hide';$('boxKen').className=k==='ken'?'modeBox':'modeBox hide';}
function fmt(n){return n==null?'—':Number(n).toLocaleString('vi-VN')}
function fmM(n){var v=Number(n)||0;return (v>=0?'+':'−')+(Math.abs(v)/1e6).toFixed(2)+'m'}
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
var tot='<div style="font-size:11.5px;font-weight:800;color:var(--acc);padding:8px 2px" id="tTot'+i+'">tổng: —</div>';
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
return '<div style="border:2px solid var(--line);border-radius:12px;padding:10px 12px;margin-bottom:8px;background:var(--sf2)">'
+'<label>MỨC '+(i+1)+' — BẢNG TAY CƯỢC (cách nhau dấu cách hoặc phẩy)</label>'
+'<input id="muCua'+i+'" placeholder="3k 5k 11k 22k 55k 130k" value="'+cua+'">'
+'<div style="font-size:11.5px;font-weight:800;color:var(--acc);padding:6px 2px" id="muTot'+i+'">tổng: —</div></div>';}
function muTotals(){
for(var i=0;i<mucN;i++){var c=$('muCua'+i),t=$('muTot'+i);if(!c||!t)continue;
if(!c.value.trim()){t.textContent='mức trống — không dùng';continue}
var parts=c.value.replace(/,/g,' ').split(/\s+/).filter(function(x){return x!==''});
var s=0,bad=false;
for(var j=0;j<parts.length;j++){var v=mucMoney(parts[j]);if(v==null){bad=true;break}s+=v;}
t.textContent=bad?'⚠ có tay không hiểu — viết kiểu 3k · 2k3 · 1.2tr':('tổng: '+s.toLocaleString('vi-VN')+'đ — đủ tổng mức kế là tự nâng');}}
function mucMoney(x){
x=String(x).trim().toLowerCase();
var m=x.match(/^([0-9]+(?:\.[0-9]+)?)\s*(k[0-9]?|tr|triệu|)$/);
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
$('panel').className='';loggedG=true;_autoMon=false;setView('setup');loadSet();refresh();startPoll();}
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
vt=s.vao_tien||'mo';pv(vt);cm=s.chot_muc||'lock';pc(cm);tdc=(s.tu_dong_cuoc===undefined?true:!!s.tu_dong_cuoc);ptd(tdc);rf=(s.reset_flip===undefined?0:(s.reset_flip?1:0));prf(rf);ka=(s.khoa_auto===undefined?true:!!s.khoa_auto);pka(ka);cb=(s.chon_ban===undefined?false:!!s.chon_ban);pcb(cb);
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
vao_tien:vt,chot_muc:cm,muc_bien:($('mucBien').value||70),tu_dong_cuoc:tdc,reset_flip:!!rf,khoa_auto:ka,chon_ban:cb};
if(mode==='gap'){body.base=$('base').value;body.mult=$('mult').value;body.max_tay=$('mt').value;}
else if(mode==='thang'){body.thang=[];for(var i=0;i<6;i++){var b=$('tBase'+i);if(b&&b.value.trim()!=='')body.thang.push({moc:i===0?'0':(($('tMoc'+i)||{}).value||'0'),base:b.value,mult:($('tMult'+i)||{}).value||'2',max_tay:($('tMt'+i)||{}).value||'6'});}
if(!body.thang.length){m.className='msg bad';m.textContent='Thang cược cần ít nhất bậc 1 có tiền tay 1';return}}
else if(mode==='muc'){body.muc=[];for(var i3=0;i3<mucN;i3++){var c3=$('muCua'+i3);if(c3&&c3.value.trim()!=='')body.muc.push({cua:c3.value.trim()});}
if(!body.muc.length){m.className='msg bad';m.textContent='Thanh cược cần ít nhất 1 mức có bảng tay';return}}
else{body.custom=[];for(var i2=0;i2<7;i2++){var e=$('c'+(i2+1));if(e&&e.value.trim()!=='')body.custom.push(e.value.trim());}}
var j=await post('/ab/settings',body);
if(j.ok){m.className='msg good';m.textContent='✅ '+j.thong_bao+' — lưu luôn vào server';$('setBadge').className='badge';}
else{m.className='msg bad';m.textContent=j.thong_bao;}}
var view='setup',loggedG=false,runningG=false,_autoMon=false;
function setView(v){
 if(v==='monitor'&&!loggedG){toast('Vào game và thiết lập cược trước đã nhé','bad');return}
 if(v==='setup'&&!loggedG){return}
 view=v;var c=$('cols');c.classList.toggle('v-setup',v!=='monitor');updSteps();window.scrollTo({top:0,behavior:'smooth'})}
function updSteps(){
 var s2=loggedG?'done':'cur',s3=!loggedG?'lock':(view==='setup'?'cur':'done'),s4=!loggedG?'lock':(view==='monitor'?'cur':'');
 var m={st2:s2,st3:s3,st4:s4};for(var k in m){var e=$(k);if(e)e.className='stp '+m[k]}
 var e4=$('st4');if(e4)e4.querySelector('small').textContent=runningG?'Đang chạy':'Dự đoán & lệnh'}
var _rr0=_refreshRender;
_refreshRender=async function(j){await _rr0(j);try{loggedG=!!j.logged;runningG=!!j.running;
 if(loggedG&&runningG&&!_autoMon){_autoMon=true;setView('monitor')}
 if(!loggedG&&view==='monitor'){view='setup';$('cols').classList.add('v-setup')}
 updSteps()}catch(e){}};
function _pmny(s){s=String(s||'').trim().toLowerCase().replace(/,/g,'.');var m=s.match(/^([\d.]+)\s*(k|m|tr|nghìn|triệu)?$/);if(!m)return 0;var v=parseFloat(m[1]);if(isNaN(v))return 0;var u=m[2];return Math.round(v*((u==='k'||u==='nghìn')?1e3:((u==='m'||u==='tr'||u==='triệu')?1e6:1)))}
function _fmny(n){return n>=1e6?(n/1e6).toFixed(2).replace(/\.?0+$/,'')+'tr':(n>=1e3?Math.round(n/1e3)+'k':String(n))}
function riskCalc(){var b=$('riskBox');if(!b)return;var arr=[];
 try{if(mode==='gap'){var base=_pmny($('base').value),mu=parseFloat(String($('mult').value||'2').replace(',','.'))||2,mt=Math.max(1,Math.min(7,parseInt($('mt').value)||6));
  if(base>0)for(var i=0;i<mt;i++)arr.push(Math.round(base*Math.pow(mu,i)))}
 else if(mode==='custom'){for(var i=1;i<=7;i++){var e=$('c'+i);var v=e?_pmny(e.value):0;if(v>0)arr.push(v);else break}}}catch(e){}
 if(!arr.length){b.className='risk';return}
 var tot=arr.reduce(function(a,c){return a+c},0),sl=_pmny($('sl').value);
 b.innerHTML='⚠ <b>Vốn tối đa cho 1 chuỗi gãy</b>: '+arr.length+' tay liên tiếp trượt = mất <b>'+_fmny(tot)+'</b> (tay cuối '+_fmny(arr[arr.length-1])+').'+(sl&&tot>sl?' Con số này <b>lớn hơn mức Dừng lỗ</b> bạn đặt ('+_fmny(sl)+') — hãy giảm hệ số/số tay hoặc nâng vốn.':(sl?'':' Hãy đặt <b>Dừng lỗ</b> thấp hơn con số này.'));
 b.className='risk on'}
document.addEventListener('input',riskCalc);document.addEventListener('click',function(){setTimeout(riskCalc,60)});
async function toggle(on){
if(on){var b=$('bGo');b.disabled=true;}
var j=await post(on?'/ab/start':'/ab/stop',{ban:ban});
if(!j.ok)toast('❌ '+j.thong_bao,'bad');else if(on)setView('monitor');
$('bGo').disabled=false;
refresh();}
var _pc=null;
function renderPred(j){                                    // dự đoán hiện ở MỌI trạng thái: chưa login game, đã login, đang cược
var p=j.pred, tk=p&&p.take;
_pc=$('predCard');if(_pc)_pc.className=(j.running&&tk)?'card glow':'card';
$('pSide').textContent=p?(tk?p.side:(p.che_do==='NGHỈ NGUỘI'?'NGHỈ':(p.che_do==='WARMUP'?'...':'BỎ'))):'—';
$('pSide').style.color=tk?(p.side==='TAI'?'var(--tai)':'var(--xiu)'):'var(--mut)';
$('pConf').textContent=tk?((p.conf!=null?(p.conf+'% tự đo'):'đang tự đo...')):'—';
$('pMode').textContent=j.paused?'SKIP':(p?p.che_do:(j.pred_reason?'CHỜ':'--'));
$('pKlTxt').textContent=!j.logged?'Dự đoán tự do · chưa bật cược':(j.paused?'Đang SKIP · chờ dự đoán đúng':(j.ky_luat==='skip'?'Auto skip · gãy '+j.skip_sau+' tay':(j.ky_luat==='ken'?'Kén lệnh · chỉ đánh khi có cầu':'Auto cược · luôn đánh phiên kế')));
$('pSid').textContent='phiên '+(j.pred_sid||'--')+((j.data_stale)?' ⚠ dữ liệu cũ '+j.data_age_s+'s':'');
$('pGoc').textContent=(j.paused&&j.shadow?('bóng đang đi: '+j.shadow.side+' — '):'')+(p?p.goc:((j.pred_reason||'đang chờ dữ liệu...')+(j.so_phien!=null?(' · đã thu thập '+j.so_phien+' phiên'):'')));
var _en=$('pEng');
if(_en){if(p&&p.edge!=null){_en.textContent='ENGINE v61 · phân tích thật · lợi thế '+(p.edge*100).toFixed(1)+'% · đồng thuận '+Math.round((p.agree||0)*100)+'% · '+p.valid+' mô hình kiểm chứng · '+p.regime+' · p TÀI '+(p.p_tai||50).toFixed(1)+'% (thô '+(p.p_raw||50).toFixed(1)+'% · T='+(p.calib_T||1)+') · '+(p.models||0)+' mô hình · đã nạp '+(j.n_phien!=null?j.n_phien:(j.so_phien!=null?j.so_phien:'?'))+' phiên';}else{_en.textContent='';}}
var _sa=j.sig_acc||{};var _sat=Object.keys(_sa).map(function(k){return k+' '+Math.round(_sa[k]*100)+'%'}).join(' · ');
$('pSig').textContent=_sat?('🎯 TỰ HỌC (độ chính xác thật của từng tín hiệu): '+_sat):'';
var _tt=$('pTT');
if(j.logged){_tt.className='pill';_tt.textContent=j.thuc_te==='sim'?'🧪 MÔ PHỎNG':'💰 TIỀN THẬT';
var _s=j.thuc_te==='sim';_tt.style.borderColor=_s?'var(--warn)':'var(--ok)';_tt.style.color=_s?'var(--warn)':'var(--ok)';_tt.style.background=_s?'var(--warnSoft)':'var(--okSoft)';}
else _tt.className='pill hide';
$('pStake').textContent=j.logged?('Tiền tay kế: '+(j.stake_next?fmt(j.stake_next):'—')+(j.tay?' · tay '+j.tay+'/'+j.so_tay:'')+(j.mode==='thang'&&j.plan_tong?' · tổng ladder '+fmt(j.plan_tong):'')):'Tiền tay kế: — (chưa bật cược)';
}
// ── v55 BÀNG CẦU: vẽ bảng hạt + dãy bệt + bảng xếp cầu (giống mục Soi cầu trong game) ──

// ── v58 vẽ BẢNG ĐIỂM + BIỂU ĐỒ ĐIỂM như trong game ──
var _chShow={s:1,d1:0,d2:0,d3:0};
function cauSeries(k){_chShow[k]=_chShow[k]?0:1;if(!(_chShow.s||_chShow.d1||_chShow.d2||_chShow.d3))_chShow.s=1;
var bs=document.querySelectorAll('#chLegend .lgb');for(var i=0;i<bs.length;i++){bs[i].classList.toggle('on',!!_chShow[bs[i].getAttribute('data-k')]);}
renderChart();}
function renderBoards(){renderScore();renderChart();}
function _scrollEnd(el){setTimeout(function(){el.scrollLeft=el.scrollWidth;},30);}
function renderScore(){
var d=window._cauData||{seq:[]},seq=d.seq||[],pts=d.pts||[],el=$('beadPlate');if(!el)return;
if(!seq.length){el.innerHTML='<div class="boardEmpty">⏳ CHƯA CÓ PHIÊN NÀO — tool đọc cầu từ LỊCH SỬ PHIÊN. Nếu API trả rỗng, xem Nhật ký hệ thống (có thể server API chặn IP / sai URL).</div>';return;}
var cells=[],col=0,row=0,maxc=0,occ={},prev=null;
for(var i=0;i<seq.length;i++){var s=seq[i];
if(prev===null){col=0;row=0;}
else if(s===prev){if(row<5&&!occ[col+','+(row+1)])row++;else col++;}
else{col=maxc+1;row=0;}
occ[col+','+row]=1;if(col>maxc)maxc=col;cells.push([col,row,i]);prev=s;}
var ncol=Math.max(maxc+2,Math.ceil((el.clientWidth||320)/30)),h='';
for(var k=0;k<cells.length;k++){var c=cells[k],ix=c[2];
h+='<span class="sc '+(seq[ix]==='TAI'?'t':'x')+(ix===seq.length-1?' last':'')+'" style="grid-column:'+(c[0]+1)+';grid-row:'+(c[1]+1)+'">'+(pts[ix]!=null?pts[ix]:(seq[ix]==='TAI'?'T':'X'))+'</span>';}
el.innerHTML='<div class="scGrid" style="grid-template-columns:repeat('+ncol+',var(--cs))">'+h+'</div>';
_scrollEnd(el);}
function renderChart(){
var d=window._cauData||{seq:[]},seq=d.seq||[],pts=d.pts||[],dc=d.dices||[],el=$('bigRoad'),ax=$('chAxis');if(!el)return;
var n=0;for(var q=0;q<pts.length;q++)if(pts[q]!=null)n=q+1;
if(!seq.length||!pts.some(function(v){return v!=null;})){el.innerHTML='<div class="boardEmpty">⏳ chưa có điểm xúc xắc để vẽ biểu đồ</div>';if(ax)ax.innerHTML='';return;}
var H=236,T=14,B=14,st=34,W=Math.max(el.clientWidth||300,n*st+24);
var LO=(_chShow.d1||_chShow.d2||_chShow.d3)?0:3;function Y(v){return T+(18-v)/(18-LO)*(H-T-B);}function X(i){return 20+i*st;}
var g='',ya='';
(LO?[0,3,6,9,12,15,18]:[3,6,9,12,15,18]).forEach(function(v){g+='<line x1="0" x2="'+W+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="#a3267c" stroke-opacity=".75"/>';ya+='<text x="24" y="'+(Y(v)+4)+'" text-anchor="end" fill="#f5d28a" font-size="12" font-weight="800">'+v+'</text>';});
for(var i=0;i<n;i++)g+='<line y1="'+T+'" y2="'+(H-B)+'" x1="'+X(i)+'" x2="'+X(i)+'" stroke="#a3267c" stroke-opacity=".35"/>';
g+='<line x1="0" x2="'+W+'" y1="'+Y(10.5)+'" y2="'+Y(10.5)+'" stroke="#f5d28a" stroke-opacity=".5" stroke-dasharray="4 4"/>';
function line(vals,col,dots){var p=[],o='';for(var i=0;i<n;i++){if(vals[i]!=null){p.push(X(i)+','+Y(vals[i]));}}
if(p.length>1)o+='<polyline points="'+p.join(' ')+'" fill="none" stroke="'+col+'" stroke-width="2" stroke-linejoin="round" opacity=".92"/>';
if(dots)for(var i2=0;i2<n;i2++)if(vals[i2]!=null)o+='<circle cx="'+X(i2)+'" cy="'+Y(vals[i2])+'" r="4" fill="'+col+'" stroke="#150817" stroke-width="1.5"/>';return o;}
var dcol={d1:'#f59e0b',d2:'#ef4444',d3:'#22c55e'},li='',pt='';
['d1','d2','d3'].forEach(function(k,ki){if(_chShow[k]){var v=[];for(var i=0;i<n;i++)v.push(dc[i]&&dc[i][ki]!=null?+dc[i][ki]:null);li+=line(v,dcol[k],true);}});
if(_chShow.s){li+=line(pts,'#f3f3f7',false);
for(var i3=0;i3<n;i3++){if(pts[i3]==null)continue;var tai=seq[i3]==='TAI',cx=X(i3),cy=Y(pts[i3]);
pt+='<g'+(i3===n-1?' class="lastpt"':'')+'><circle cx="'+cx+'" cy="'+cy+'" r="12" fill="'+(tai?'#08080c':'#fff')+'" stroke="'+(tai?'#d8d8e2':'#9a9aa8')+'" stroke-width="1.6"/><text x="'+cx+'" y="'+(cy+4)+'" text-anchor="middle" font-size="11" font-weight="800" fill="'+(tai?'#fff':'#111')+'">'+pts[i3]+'</text></g>';}}
el.innerHTML='<svg width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'">'+g+li+pt+'</svg>';
if(ax)ax.innerHTML=ya;
_scrollEnd(el);}
async function loadCau(){
try{
var j=await (await fetch('/ab/cau?ban='+ban)).json();
if(!j.ok)return;
var seq=j.seq||[],pts=j.pts||[];
var _sg=seq.length+':'+(seq[seq.length-1]||'')+':'+(pts[pts.length-1]);if(_sg!==window._cauSig){window._cauSig=_sg;window._cauData={seq:seq,pts:pts,dices:j.dices||[]};renderBoards();}
var sc=j.soi_cau||{},best=sc.best;
$('cauBest').innerHTML=best?('🔎 Cầu đang chạy tốt nhất: <b class="hl2">'+best.name+'</b> — khớp <b>'+Math.round(best.score*100)+'%</b> trên '+best.tot+' phiên gần nhất → phiên kế theo <b class="'+(best.next==='TAI'?'cTai':'cXiu')+'">'+(best.next==='TAI'?'TÀI':'XỈU')+'</b>'):(seq.length?('⏳ Chưa đủ dữ liệu để nhận cầu (cần khoảng 10 phiên — hiện có '+seq.length+')'):'⛔ Không có PHIÊN nào từ API lịch sử → không có gì để phân tích. Xem Nhật ký hệ thống ngay bên dưới.');
var html='';
(sc.list||[]).forEach(function(c,i){
var pct=Math.round(c.score*100);
html+='<div class="cauIt'+(i===0?' top':'')+'"><span class="cNm">'+(i===0?'👑 ':'')+c.name+'</span><span class="cBar"><i style="width:'+pct+'%"></i></span><span class="cPc">'+pct+'%</span><span class="cNx '+(c.next==='TAI'?'cTai':'cXiu')+'">'+(c.next==='TAI'?'TÀI':'XỈU')+'</span></div>';});
$('cauList').innerHTML=html||'<div class="sub">'+(seq.length?('chưa đủ dữ liệu — cần khoảng 10 phiên để nhận cầu (hiện có '+seq.length+')'):'chưa có phiên nào — API lịch sử đang trả rỗng, xem Nhật ký hệ thống')+'</div>';
}catch(e){}}
// ── v56: KIỂM TRA NGUỒN DỮ LIỆU — gọi thẳng API lịch sử TỪ SERVER, hiện kết quả
//    ngay tại chỗ: URL đang dùng · API trả gì · tool đã nhận được bao nhiêu phiên ──
async function dataCheck(){
var o=$('dcOut');o.style.display='block';o.style.color='var(--acc)';o.textContent='⏳ đang gọi API từ server...';
try{
var j=await (await fetch('/ab/datacheck?ban='+ban)).json();
if(!j.ok){o.style.color='var(--bad)';o.textContent='⛔ '+(j.thong_bao||'lỗi');return;}
var ok=j.n_rows>0;
o.style.color=ok?(j.so_phien_da_nhan>0?'var(--ok)':'var(--warn)'):'var(--bad)';
o.textContent=(ok?'✅ ':'⛔ ')+'API: '+j.url+'\n'+j.diag+'\nAPI trả: '+j.n_rows+' phiên · tool đã nhận: '+j.so_phien_da_nhan+' phiên'+(j.sample?('\nPhiên mới nhất: #'+j.sample.id+' '+j.sample.result+' '+JSON.stringify(j.sample.dices)):'');
}catch(e){o.style.color='var(--bad)';o.textContent='⛔ lỗi gọi /ab/datacheck: '+e;}}
var _rb=false,_rfail=0,_rwarn=false;
async function refresh(){
if(_rb)return;_rb=true;
var ac=(window.AbortController?new AbortController():null),to=setTimeout(function(){try{ac&&ac.abort()}catch(e){}},9000);
try{
var r=await fetch('/ab/status?ban='+ban,ac?{signal:ac.signal,cache:'no-store'}:{cache:'no-store'});
if(r.status===401){location.href='/';return;}
var j=await r.json();
_rfail=0;if(_rwarn){_rwarn=false;toast('✅ Đã kết nối lại server','good');}
await _refreshRender(j);
}catch(e){_rfail++;if(_rfail>=3&&!_rwarn){_rwarn=true;toast('⚠ Mất kết nối server — tool tự thử lại','bad');}
}finally{clearTimeout(to);_rb=false;}
}
async function _refreshRender(j){
if(!j.ok)return;
loadCau();                                                // v55: bàng cầu tự cập nhật cùng vòng refresh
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
var pl=j.pl||0;$('sPl').textContent=(pl>=0?'+':'')+fmt(pl)+(Math.abs(pl)>=100000?' ('+fmM(pl)+')':'');$('sPl').style.color=pl>=0?'var(--ok)':'var(--bad)';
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
return '<tr><td>'+x.sid+'</td><td><b style="color:'+(x.side==='TAI'?'var(--tai)':'var(--xiu)')+'">'+x.side+'</b></td><td>'+fmt(x.amount)+'</td><td><b style="color:'+(x.kq==='TAI'?'var(--tai)':'var(--xiu)')+'">'+x.kq+'</b></td><td class="'+(x.win?'w':'l')+'">'+(x.win?'WIN':'LOSE')+'</td><td class="'+(x.win?'w':'l')+'">'+(x.win?'+':'')+fmt(x.amount*(x.win?0.98:0)-(x.win?0:x.amount))+'</td><td class="'+(x.pl>=0?'w':'l')+'">'+(x.pl>=0?'+':'')+fmt(x.pl)+'</td><td>'+x.ts+'</td></tr>'
}).join(''):'<tr><td colspan="8" style="color:var(--muted)">chưa có lệnh nào</td></tr>';
var lg=j.logs||[];$('log').innerHTML=lg.length?lg.map(function(x){return '<div><b>'+x.ts+'</b>'+x.msg+'</div>'}).join(''):'—';
(j.nohu||[]).forEach(function(x){if(x&&x.sid!=null){if(!nohuInit){seenNohu[x.sid]=1;return}
if(!seenNohu[x.sid]){seenNohu[x.sid]=1;showNohu(x);}}});
nohuInit=true;
}
function startPoll(){if(timer)clearInterval(timer);timer=setInterval(refresh,2000);refresh();}
// ── KHỞI ĐỘNG: khôi phục bàn + chế độ + cấu hình trước đó ngay khi mở trang ──
// v57: bọc try/catch — lỗi init không còn giết cả script (trước đây 1 lỗi là
// màn hình load kẹt vĩnh viễn vì listener tắt load nằm phía dưới)
(function init(){
try{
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
ptt(tt);pv(vt);pc(cm);ptd(tdc);pka(ka);pcb(cb);
pm(mode);pk(kl);
if(mode==='thang')renderThang([]);
if(mode==='muc')renderMuc([]);
applyDraft();
loadInfo();
paintNoti();
startPoll();
applyTheme(lsGet('pawtx_theme', null)||'dark');
}catch(e){
try{alert('Lỗi khởi động giao diện: '+e.message+' — tải lại trang (F5). Tool vẫn thử chạy tiếp.')}catch(_e){}
if(window.console)console.error('init lỗi:',e);
}
})();
// v57.1: màn hình load đã xoá — không còn listener tắt load
// v58: tự làm mới liền khi quay lại tab / mở lại màn hình / có mạng lại (điện thoại hay đóng băng timer)
document.addEventListener('visibilitychange',function(){if(!document.hidden)refresh();});
window.addEventListener('focus',function(){refresh();});
window.addEventListener('pageshow',function(){refresh();});
window.addEventListener('online',function(){refresh();});
// CHỐNG BẤM LỜI: chặn chuột phải + F12/DevTools/U (lớp chắn sơ — bảo mật thật nằm ở server: pass hash pbkdf2, cookie HttpOnly, rate-limit, CSRF theo Origin)
document.addEventListener('contextmenu',function(e){e.preventDefault()});
document.addEventListener('keydown',function(e){var k=(e.key||'').toUpperCase();
if(k==='F12'||(e.ctrlKey&&e.shiftKey&&(k==='I'||k==='J'||k==='C'))||(e.ctrlKey&&k==='U'))e.preventDefault()});
</script>
</body></html>"""

AB_TOOL3_HTML = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PAW TX · Bàn 3D</title>
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;800&family=Be+Vietnam+Pro:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root{--ink:#0e0a1f;--panel:#19133a;--edge:#2d2556;--tai:#f5b942;--xiu:#9b7bff;--ok:#4fd6a0;--bad:#ff6b7a;--tx:#efeaff;--mut:#9a92c4;--r:18px}
*{box-sizing:border-box;margin:0}
body{font:14px/1.5 'Be Vietnam Pro',system-ui,sans-serif;color:var(--tx);min-height:100vh;
background:radial-gradient(1200px 600px at 60% -10%,#2a1f63 0,transparent 60%),var(--ink);padding:16px}
h1,h2,.num,.big{font-family:'Unbounded','Be Vietnam Pro',sans-serif}
.app{display:grid;grid-template-columns:250px minmax(0,1fr) 330px;gap:16px;max-width:1380px;margin:auto}
.box{background:linear-gradient(160deg,#1f1846,var(--panel));border:1px solid var(--edge);border-radius:var(--r);padding:16px;
box-shadow:0 1px 0 #4a3f90 inset,0 18px 40px -18px #000}
.rail{display:flex;flex-direction:column;gap:14px}
.logo{font-size:20px;font-weight:800;letter-spacing:.5px}.logo small{display:block;font:500 12px 'Be Vietnam Pro';color:var(--mut)}
.tabs{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.key{border:0;cursor:pointer;color:var(--tx);font:700 14px 'Be Vietnam Pro';padding:12px;border-radius:12px;background:#2a2260;
box-shadow:0 6px 0 #130e33,0 10px 14px #0008;transition:transform .12s,box-shadow .12s}
.key:active,.key.on{transform:translateY(5px);box-shadow:0 1px 0 #130e33}
.key.on{background:linear-gradient(#ffd370,var(--tai));color:#2b1c00}
.key.go{background:linear-gradient(#6cf0bd,var(--ok));color:#032a1d}.key.stop{background:linear-gradient(#ff95a0,var(--bad));color:#35000a}
.key:disabled{opacity:.45;cursor:not-allowed}
.stats{display:grid;gap:10px}.stat{display:flex;justify-content:space-between;align-items:baseline;padding:10px 12px;border-radius:12px;background:#120d2c;border:1px solid var(--edge)}
.stat span{color:var(--mut);font-size:12px}.stat b{font:800 15px 'Unbounded'}
.pill{display:inline-block;padding:3px 10px;border-radius:99px;font-weight:700;font-size:12px;border:1px solid}
input{width:100%;padding:10px 12px;margin:6px 0;border-radius:10px;border:1px solid var(--edge);background:#120d2c;color:var(--tx);font:inherit}
a.lnk{color:var(--tai);font-weight:700;text-decoration:none}
/* sân khấu 3D */
.stage{perspective:1100px;text-align:center;padding-bottom:22px}
.table{margin:14px auto 0;max-width:620px;padding:34px 20px 26px;border-radius:30px;transform:rotateX(24deg);transform-style:preserve-3d;
background:radial-gradient(ellipse at 50% 30%,#3b2f86,#1c1545 70%);border:2px solid #5a4ab8;box-shadow:0 40px 60px -20px #000,0 0 0 10px #130e33,0 0 0 12px #3a2f78}
.dice{display:flex;gap:46px;justify-content:center;height:110px;align-items:center;transform:translateZ(40px)}
.die{width:64px;height:64px;transform-style:preserve-3d;transform:rotateX(-22deg) rotateY(28deg)}
.cube{width:64px;height:64px;position:relative;transform-style:preserve-3d;transition:transform 1.2s cubic-bezier(.2,.8,.2,1)}
.f{position:absolute;inset:0;border-radius:11px;background:linear-gradient(135deg,#fff,#d9d2f5);display:grid;grid-template:repeat(3,1fr)/repeat(3,1fr);padding:9px;gap:2px;backface-visibility:hidden}
.f i{width:11px;height:11px;border-radius:50%;background:#1a1233;place-self:center;box-shadow:inset 0 2px 3px #000a}.f i.r{background:#d6263e}
.f1{transform:translateZ(32px)}.f6{transform:rotateY(180deg) translateZ(32px)}.f3{transform:rotateY(90deg) translateZ(32px)}
.f4{transform:rotateY(-90deg) translateZ(32px)}.f2{transform:rotateX(90deg) translateZ(32px)}.f5{transform:rotateX(-90deg) translateZ(32px)}
.pt{margin-top:6px;color:var(--mut)}
.slab{margin:34px auto 0;width:min(440px,92%);padding:22px 10px 18px;border-radius:24px;background:#120d2c;border:1px solid var(--edge);transition:transform .15s}
.big{font-size:clamp(54px,11vw,96px);font-weight:800;line-height:1;letter-spacing:2px}
.big.tai{color:#ffd978;text-shadow:0 1px 0 #d99a1c,0 2px 0 #c68a14,0 3px 0 #b47b0e,0 4px 0 #a26c08,0 5px 0 #8f5d04,0 14px 24px #f5b94255}
.big.xiu{color:#c9b6ff;text-shadow:0 1px 0 #7d5ee0,0 2px 0 #6e4fd0,0 3px 0 #5f41c0,0 4px 0 #5034ac,0 5px 0 #412898,0 14px 24px #9b7bff55}
.big.none{color:#52497e}
.slab.flip{animation:fl .6s}@keyframes fl{from{transform:rotateX(90deg)}to{transform:none}}
.sub{color:var(--mut);margin-top:8px;min-height:20px;padding:0 12px}
.row{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-top:12px}
/* bảng hạt 3D */
h2{font-size:13px;margin-bottom:10px;font-weight:500;color:var(--mut)}
.beads{display:grid;grid-template-rows:repeat(6,26px);grid-auto-flow:column;grid-auto-columns:26px;gap:4px;overflow-x:auto;padding:4px}
.b{width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font:700 9px 'Be Vietnam Pro';color:#1a1233}
.b.T{background:radial-gradient(circle at 32% 28%,#fff3c8,var(--tai) 45%,#a8730b);box-shadow:0 3px 5px #000a}
.b.X{background:radial-gradient(circle at 32% 28%,#eee6ff,var(--xiu) 45%,#4a2fa8);box-shadow:0 3px 5px #000a;color:#fff}
.cau{display:grid;grid-template-columns:1fr 70px 38px 42px;gap:8px;align-items:center;padding:6px 0;font-size:12px;border-bottom:1px solid #2d2556}
.cau .bar{height:8px;border-radius:9px;background:#120d2c;overflow:hidden}.cau .bar i{display:block;height:100%;background:linear-gradient(90deg,var(--xiu),var(--tai))}
.T{color:var(--tai)}.X{color:var(--xiu)}
.low{grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;gap:16px}
table{width:100%;border-collapse:collapse;font-size:12px}td,th{padding:6px 4px;text-align:left;border-bottom:1px solid #2d2556}th{color:var(--mut);font-weight:500}
.w{color:var(--ok)}.l{color:var(--bad)}
#log{max-height:260px;overflow:auto;font-size:12px;color:var(--mut)}#log b{color:var(--tx);margin-right:6px}
#gate{position:fixed;inset:0;background:#0e0a1fee;display:none;place-items:center;z-index:9}#gate .box{width:min(360px,92vw)}
.hide{display:none!important}
@media(max-width:1000px){.app{grid-template-columns:1fr}.low{grid-template-columns:1fr}.table{transform:rotateX(14deg)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style></head><body>
<div id="gate"><div class="box"><h1 class="logo">Đăng nhập tool</h1>
<input id="lu" placeholder="Tài khoản tool" autocomplete="username"><input id="lp" type="password" placeholder="Mật khẩu" autocomplete="current-password">
<button class="key go" style="width:100%;margin-top:10px" onclick="login()">Đăng nhập</button><div class="sub" id="lm"></div></div></div>

<div class="app">
<aside class="rail">
 <div class="box"><div class="logo">PAW TX<small>Bàn 3D · <span id="ver">—</span></small></div></div>
 <div class="box"><div class="tabs"><button class="key on" id="bHu" onclick="setBan('hu')">Bàn HŨ</button><button class="key" id="bMd5" onclick="setBan('md5')">Bàn MD5</button></div></div>
 <div class="box stats">
  <div class="stat"><span>Nick</span><b id="sNick">—</b></div>
  <div class="stat"><span>Số dư</span><b id="sBal">—</b></div>
  <div class="stat"><span>Lãi / lỗ</span><b id="sPl">—</b></div>
  <div class="stat"><span>Lệnh · thắng/thua</span><b id="sCnt">—</b></div>
  <div><span class="pill" id="sMode" style="border-color:var(--mut);color:var(--mut)">chưa vào game</span></div>
 </div>
 <div class="box" id="gameBox">
  <div id="gLogin"><h2>Đăng nhập game</h2><input id="gu" placeholder="Tài khoản game"><input id="gp" type="password" placeholder="Mật khẩu game">
  <button class="key" style="width:100%;margin-top:8px" onclick="gameLogin(false)">Vào game</button>
  <button class="key hide" id="bSaved" style="width:100%;margin-top:12px" onclick="gameLogin(true)">Dùng tk đã lưu</button></div>
  <div id="gCtl" class="hide"><div class="tabs"><button class="key go" id="bGo" onclick="act('start')">Bắt đầu</button><button class="key stop" id="bStop" onclick="act('stop')">Dừng</button></div>
  <div class="sub" style="padding:10px 0 0">Chỉnh mức cược: <a class="lnk" href="/tool">Thiết lập cược</a></div></div>
  <div class="sub" id="gm"></div>
 </div>
</aside>

<main class="box stage">
 <h2>Phiên <span id="pSid">--</span></h2>
 <div class="table"><div class="dice" id="dice"></div><div class="pt" id="pts">chờ kết quả phiên gần nhất</div></div>
 <div class="slab" id="slab"><div class="big none" id="pSide">—</div>
  <div class="sub" id="pConf">chưa có dự đoán</div></div>
 <div class="sub" id="pGoc"></div>
 <div class="sub" id="pStake"></div>
</main>

<aside class="rail">
 <div class="box"><h2>Bảng hạt · vàng TÀI, tím XỈU</h2><div class="beads" id="beads"></div></div>
 <div class="box"><h2>Soi cầu</h2><div class="sub" id="cauBest" style="padding:0 0 8px;text-align:left"></div><div id="cauList"></div></div>
</aside>

<section class="low">
 <div class="box"><h2>Lệnh gần đây</h2><table><thead><tr><th>Phiên</th><th>Chọn</th><th>Tiền</th><th>Ra</th><th>Lãi/lỗ</th></tr></thead><tbody id="hist"></tbody></table></div>
 <div class="box"><h2>Nhật ký</h2><div id="log"></div></div>
</section>
</div>

<script>
var API=window.API_BASE||'';
var $=function(i){return document.getElementById(i)},ban='hu',lastPred='',diceRot=[0,0,0];
var CST=function(){var m=document.cookie.match(/(?:^|; )ab_csrf=([^;]+)/);return m?m[1]:''};
var fmt=function(n){return Number(n||0).toLocaleString('vi-VN')};
async function get(u){var r=await fetch(API+u,{credentials:'include',cache:'no-store'});if(r.status===401){$('gate').style.display='grid';return null}$('gate').style.display='none';return r.json()}
async function post(u,b){var r=await fetch(API+u,{method:'POST',credentials:'include',headers:{'Content-Type':'application/json','X-CSRF':CST()},body:JSON.stringify(b||{})});return r.json()}
async function login(){var j=await post('/ab/login',{user:$('lu').value.trim(),pass:$('lp').value});$('lm').textContent=j.thong_bao||'';if(j.ok){$('gate').style.display='none';tick()}}
function setBan(b){ban=b;$('bHu').className='key'+(b==='hu'?' on':'');$('bMd5').className='key'+(b==='md5'?' on':'');lastPred='';tick()}
async function gameLogin(saved){$('gm').textContent='Đang vào game...';var b={ban:ban};if(!saved){b.user=$('gu').value.trim();b.pw=$('gp').value}else b.use_saved=true;
var j=await post('/ab/game_login',b);$('gm').textContent=j.thong_bao||'';tick()}
async function act(w){var j=await post('/ab/'+w,{ban:ban});$('gm').textContent=j.thong_bao||'';tick()}
// xúc xắc 3D
var PIPS={1:[4],2:[2,6],3:[2,4,6],4:[0,2,6,8],5:[0,2,4,6,8],6:[0,2,3,5,6,8]};
(function(){var h='';for(var d=0;d<3;d++){h+='<div class="die"><div class="cube" id="c'+d+'">';for(var f=1;f<=6;f++){h+='<div class="f f'+f+'">';for(var c=0;c<9;c++){var on=PIPS[f].indexOf(c)>=0;h+=on?'<i'+((f===1)?' class="r"':'')+'></i>':'<span></span>'}h+='</div>'}h+='</div></div>'}$('dice').innerHTML=h})();
var FACE={1:[0,0],6:[0,180],3:[0,-90],4:[0,90],2:[-90,0],5:[90,0]};
function showDice(d){if(!d)return;for(var i=0;i<3;i++){var f=FACE[d[i]];if(!f)continue;diceRot[i]+=360;$('c'+i).style.transform='rotateX('+f[0]+'deg) rotateY('+(f[1]+diceRot[i])+'deg)'}$('pts').textContent='Phiên gần nhất: '+d.join(' + ')+' = '+(d[0]+d[1]+d[2])+(d[0]+d[1]+d[2]>=11?' · TÀI':' · XỈU')}
var diceSig='';
async function loadCau(){var j=await get('/ab/cau?ban='+ban);if(!j||!j.ok)return;
var seq=j.seq||[],pts=j.pts||[],dc=j.dices||[],last=dc.length?dc[dc.length-1]:null,sg=seq.length+':'+(last||[]).join('');
if(sg!==diceSig){diceSig=sg;showDice(last)}
var s=seq.slice(-66),p=pts.slice(-66);$('beads').innerHTML=s.map(function(v,i){var t=String(v).toUpperCase().charAt(0)==='T'?'T':'X';return '<div class="b '+t+'">'+(p[i]!=null?p[i]:'')+'</div>'}).join('');
var sc=j.soi_cau||{},b=sc.best;$('cauBest').innerHTML=b?('Nên theo <b>'+b.name+'</b>: khớp '+Math.round(b.score*100)+'% trên '+b.tot+' phiên → phiên kế <b class="'+(b.next==='TAI'?'T':'X')+'">'+(b.next==='TAI'?'TÀI':'XỈU')+'</b>'):(seq.length?'Chưa đủ dữ liệu để nhận cầu ('+seq.length+' phiên)':'Chưa có phiên nào từ API lịch sử — xem nhật ký');
$('cauList').innerHTML=(sc.list||[]).map(function(c,i){var pc=Math.round(c.score*100);return '<div class="cau"><span>'+(i?'':'👑 ')+c.name+'</span><span class="bar"><i style="width:'+pc+'%"></i></span><span>'+pc+'%</span><b class="'+(c.next==='TAI'?'T':'X')+'">'+(c.next==='TAI'?'TÀI':'XỈU')+'</b></div>'}).join('')}
function render(j){
 if(j.v)$('ver').textContent=j.v;
 var p=j.pred,tk=p&&p.take,el=$('pSide'),side=tk?p.side:'';
 el.textContent=p?(tk?(p.side==='TAI'?'TÀI':'XỈU'):'BỎ'):'—';el.className='big '+(side==='TAI'?'tai':side?'xiu':'none');
 var sig=(j.pred_sid||'')+side;if(sig!==lastPred){lastPred=sig;var sl=$('slab');sl.classList.remove('flip');void sl.offsetWidth;sl.classList.add('flip')}
 $('pSid').textContent=(j.pred_sid||'--')+((j.data_stale)?' ⚠ dữ liệu cũ '+j.data_age_s+'s':'');
 $('pConf').textContent=tk?(p.conf!=null?p.conf+'% tự đo · '+p.che_do:'đang tự đo...'):(p?p.che_do:(j.pred_reason?'đang chờ dữ liệu':'chưa có dự đoán'));
 $('pGoc').textContent=p?p.goc:(j.pred_reason||'');
 if(!j.logged){$('gLogin').classList.remove('hide');$('gCtl').classList.add('hide');$('bSaved').classList.toggle('hide',!j.saved);$('sMode').textContent='chưa vào game';
  $('pStake').textContent='Dự đoán tự do — chưa bật cược';
  $('log').innerHTML=(j.logs||[]).map(function(x){return '<div><b>'+x.ts+'</b>'+x.msg+'</div>'}).join('');return}
 $('gLogin').classList.add('hide');$('gCtl').classList.remove('hide');
 $('sNick').textContent=j.nick||'—';$('sBal').textContent=fmt(j.balance);
 var pl=j.pl||0;$('sPl').textContent=(pl>=0?'+':'')+fmt(pl);$('sPl').style.color=pl>=0?'var(--ok)':'var(--bad)';
 $('sCnt').textContent=j.n_bets+' · '+j.n_wins+'/'+j.n_losses;
 var sim=j.thuc_te==='sim',m=$('sMode');m.textContent=sim?'🧪 Mô phỏng':'💰 Tiền thật';m.style.color=m.style.borderColor=sim?'var(--tai)':'var(--ok)';
 $('bGo').textContent=j.betting?'Đang cược':'Bắt đầu';$('bStop').disabled=!j.betting;
 $('pStake').textContent='Tiền tay kế: '+(j.stake_next?fmt(j.stake_next):'—')+(j.tay?' · tay '+j.tay+'/'+j.so_tay:'');
 var h=j.history||[];$('hist').innerHTML=h.length?h.map(function(x){return '<tr><td>'+x.sid+'</td><td class="'+(x.side==='TAI'?'T':'X')+'">'+x.side+'</td><td>'+fmt(x.amount)+'</td><td class="'+(x.kq==='TAI'?'T':'X')+'">'+x.kq+'</td><td class="'+(x.pl>=0?'w':'l')+'">'+(x.pl>=0?'+':'')+fmt(x.pl)+'</td></tr>'}).join(''):'<tr><td colspan="5">chưa có lệnh nào</td></tr>';
 $('log').innerHTML=(j.logs||[]).map(function(x){return '<div><b>'+x.ts+'</b>'+x.msg+'</div>'}).join('')||'—'}
var busy=false;async function tick(){if(busy)return;busy=true;try{var j=await get('/ab/status?ban='+ban);if(j&&j.ok){render(j);loadCau()}}catch(e){}busy=false}
setInterval(tick,2000);tick();
document.addEventListener('visibilitychange',function(){if(!document.hidden)tick()});
// nghiêng nhẹ tấm dự đoán theo chuột
$('slab').addEventListener('pointermove',function(e){var r=this.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;this.style.transform='rotateY('+x*14+'deg) rotateX('+-y*14+'deg)'});
$('slab').addEventListener('pointerleave',function(){this.style.transform=''});
</script></body></html>
"""

@app.route("/tool3", methods=["GET"])
def ab_tool3():
    if not ab_get_user():
        return redirect("/")
    return redirect("/tool")                           # v60.5: trang 3D cũ bị bỏ — đi đúng luồng /tool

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
