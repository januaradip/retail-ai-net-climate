# carr_edge_bench.py
# MaixCAM 2: video uji CARR (15 fps) -> deteksi orang YOLO -> ByteTrack
# Mencatat fps dan waktu tiap tahap; daya diukur terpisah dengan FNB48P.

from maix import video, image, nn, tracker, display, app, time
import os

# ===== PENGATURAN (hanya bagian ini yang diubah) =====
MODE = "realtime"        # "realtime" = 15 fps seperti kamera toko; "max" = secepat mungkin
RUN_SECONDS = 300        # lama satu fase (5 menit; foto FNB48P diambil di dalamnya)
VIDEO = "/root/carr_cs1_test_15fps.mp4"
TARGET_FPS = 15
CONF_TH, IOU_TH = 0.5, 0.45
LOG = "/root/edge_bench.csv"
SHOW_VIDEO = False       # True = tampilkan video + kotak di layar (HANYA untuk cek, bukan saat ukur daya)
# =====================================================

CANDIDATES = ["/root/models/yolo11n.mud", "/root/models/yolov8n.mud",
              "/root/models/yolo11s.mud", "/root/models/yolov5s.mud"]
model_path = None
for p in CANDIDATES:
    if os.path.exists(p):
        model_path = p
        break
if model_path is None:
    print("Isi /root/models:", os.listdir("/root/models"))
    raise SystemExit("Model YOLO tidak ditemukan, kirim daftar di atas")

if "yolo11" in model_path:
    det = nn.YOLO11(model=model_path, dual_buff=True)
elif "yolov8" in model_path:
    det = nn.YOLOv8(model=model_path, dual_buff=True)
else:
    det = nn.YOLOv5(model=model_path, dual_buff=True)
print("MODEL", model_path, "input", det.input_width(), "x", det.input_height())

trk = tracker.ByteTracker(60, 0.5, 0.6, 0.8, 20)

# --- pilih jalur konversi frame -> RGB yang didukung perangkat ---
dec = None
for fmt_name in ("FMT_RGB888", None):
    try:
        if fmt_name:
            d_try = video.Decoder(VIDEO, getattr(image.Format, fmt_name))
        else:
            d_try = video.Decoder(VIDEO)
        ctx = d_try.decode_video()
        f = ctx.image()
        print("decoder output format:", f.format())
        dec = d_try
        break
    except Exception as ex:
        print("decoder", fmt_name, "tidak bisa:", ex)
dec.seek(0)
print("VIDEO", dec.width(), "x", dec.height(), "fps", dec.fps())

CONVERT = None
f = dec.decode_video().image()
dec.seek(0)
if f.format() == image.Format.FMT_RGB888:
    CONVERT = "none"
if CONVERT is None:
    try:
        det.detect(f, conf_th=CONF_TH, iou_th=IOU_TH)
        CONVERT = "none"               # detektor menerima NV21 langsung
    except Exception as ex:
        print("detect NV21 langsung tidak bisa:", ex)
if CONVERT is None:
    import numpy as np, cv2
    W, H = f.width(), f.height()
    # Maix: FMT_YUV420SP = NV12 (U lalu V), FMT_YVU420SP = NV21 (V lalu U)
    CV_CODE = cv2.COLOR_YUV2RGB_NV12 if f.format() == image.Format.FMT_YUV420SP else cv2.COLOR_YUV2RGB_NV21
    print("cv2 code", "NV12" if CV_CODE == cv2.COLOR_YUV2RGB_NV12 else "NV21")
    def nv21_to_rgb(img):
        yuv = np.frombuffer(img.to_bytes(), dtype=np.uint8).reshape(H * 3 // 2, W)
        rgb = cv2.cvtColor(yuv, CV_CODE)
        return image.cv2image(rgb, bgr=False, copy=False)
    det.detect(nv21_to_rgb(f), conf_th=CONF_TH, iou_th=IOU_TH)
    CONVERT = "opencv"
print("CONVERT", CONVERT)

disp = display.Display()
screen = image.Image(disp.width(), disp.height(), image.Format.FMT_RGB888)

def next_frame():
    ctx = dec.decode_video()
    if not ctx:                      # video habis -> ulang dari awal
        dec.seek(0)
        ctx = dec.decode_video()
    return ctx.image() if ctx else None

new_file = not os.path.exists(LOG)
log = open(LOG, "a")
if new_file:
    log.write("mode,t_s,frames_window,fps_window,frames_total,ms_decode,ms_convert,ms_detect,ms_track,late_frames,tracks,dets_per_frame\n")

period_ms = 1000.0 / TARGET_FPS
t0 = time.ticks_ms()
next_t = t0
win_t, win_n = t0, 0
total = 0
late = 0
sum_dec = sum_cv = sum_det = sum_trk = 0.0
w_dec = w_cv = w_det = w_trk = 0.0
n_tracks = 0
w_dets = 0

while not app.need_exit():
    now = time.ticks_ms()
    if now - t0 >= RUN_SECONDS * 1000:
        break

    a = time.ticks_us()
    frame = next_frame()
    if frame is None:
        continue
    b = time.ticks_us()
    rgb = nv21_to_rgb(frame) if CONVERT == "opencv" else frame
    c = time.ticks_us()
    objs = det.detect(rgb, conf_th=CONF_TH, iou_th=IOU_TH)
    d = time.ticks_us()
    people = [tracker.Object(o.x, o.y, o.w, o.h, o.class_id, o.score)
              for o in objs if o.class_id == 0]
    tracks = trk.update(people)
    e = time.ticks_us()
    n_tracks = sum(1 for t in tracks if not t.lost)
    w_dets += len(people)
    if SHOW_VIDEO:
        for o in people:
            rgb.draw_rect(o.x, o.y, o.w, o.h, image.COLOR_RED, 3)
        rgb.draw_string(10, 10, "deteksi %d  track %d" % (len(people), n_tracks), image.COLOR_RED, scale=3)
        disp.show(rgb)

    w_dec += (b - a) / 1000; w_cv += (c - b) / 1000
    w_det += (d - c) / 1000; w_trk += (e - d) / 1000
    total += 1
    win_n += 1

    if MODE == "realtime":
        next_t += period_ms
        wait = next_t - time.ticks_ms()
        if wait > 0:
            time.sleep_ms(int(wait))
        else:
            late += 1
            if wait < -period_ms:       # tertinggal jauh: jangan menumpuk antrean
                next_t = time.ticks_ms()

    now = time.ticks_ms()
    if now - win_t >= 10000:            # ringkasan tiap 10 detik
        fps = win_n * 1000.0 / (now - win_t)
        t_s = (now - t0) / 1000
        row = "%s,%.0f,%d,%.2f,%d,%.1f,%.1f,%.1f,%.1f,%d,%d,%.2f" % (
            MODE, t_s, win_n, fps, total, w_dec / win_n, w_cv / win_n,
            w_det / win_n, w_trk / win_n, late, n_tracks, w_dets / win_n)
        log.write(row + "\n"); log.flush()
        print(row)
        sum_dec += w_dec; sum_cv += w_cv; sum_det += w_det; sum_trk += w_trk
        w_dec = w_cv = w_det = w_trk = 0.0
        w_dets = 0
        if SHOW_VIDEO:
            win_t, win_n = now, 0
            continue
        screen.clear()
        screen.draw_string(10, 10, "MODE %s" % MODE, image.COLOR_WHITE, scale=2)
        screen.draw_string(10, 50, "t = %d s / %d" % (t_s, RUN_SECONDS), image.COLOR_WHITE, scale=2)
        screen.draw_string(10, 90, "fps %.1f   orang %d" % (fps, n_tracks), image.COLOR_WHITE, scale=2)
        disp.show(screen)
        win_t, win_n = now, 0

el = (time.ticks_ms() - t0) / 1000
n = max(total, 1)
print("SELESAI mode=%s detik=%.0f frame=%d fps_rata=%.2f late=%d" % (MODE, el, total, total / el, late))
print("ms/frame decode=%.1f convert=%.1f detect=%.1f track=%.1f" % (
    (sum_dec + w_dec) / n, (sum_cv + w_cv) / n, (sum_det + w_det) / n, (sum_trk + w_trk) / n))
log.close()
