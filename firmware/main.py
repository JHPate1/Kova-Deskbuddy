import time, math, struct
import lvgl as lv
from machine import Pin, SPI, I2C, ADC, I2S

led = Pin(3, Pin.OUT, value=1)
btn = Pin(0, Pin.IN, Pin.PULL_UP)
Pin(41, Pin.OUT, value=1)

spi = SPI(1, baudrate=40_000_000, sck=Pin(12), mosi=Pin(11), miso=Pin(15))
cs, dc, rst = Pin(16, Pin.OUT, value=1), Pin(17, Pin.OUT), Pin(18, Pin.OUT, value=1)

i2c_imu = I2C(0, scl=Pin(5), sda=Pin(4), freq=400_000)
i2c_env = I2C(1, scl=Pin(7), sda=Pin(6), freq=400_000)
co_adc  = ADC(Pin(1), atten=ADC.ATTN_11DB)

def cmd(c, d=b""):
    cs(0); dc(0); spi.write(bytes([c]))
    if d: dc(1); spi.write(d)
    cs(1)

rst(0); time.sleep_ms(50); rst(1); time.sleep_ms(120)
cmd(0x01); time.sleep_ms(120)
cmd(0x11); time.sleep_ms(120)
cmd(0x3A, b"\x55")
cmd(0x36, b"\x28")
cmd(0x29)

lv.init()
buf1 = bytearray(480 * 40 * 2)

def flush_cb(disp, area, color_p):
    w = area.x2 - area.x1 + 1
    h = area.y2 - area.y1 + 1
    cmd(0x2A, struct.pack(">HH", area.x1, area.x2))
    cmd(0x2B, struct.pack(">HH", area.y1, area.y2))
    cmd(0x2C, memoryview(color_p.__dereference__(w * h * 2)))
    if hasattr(disp, "flush_ready"): disp.flush_ready()

if hasattr(lv, "display_create"):
    disp = lv.display_create(480, 320)
    disp.set_buffers(buf1, None, len(buf1), lv.DISPLAY_RENDER_MODE.PARTIAL)
    disp.set_flush_cb(flush_cb)
    scr = lv.screen_active()
else:
    disp_buf = lv.disp_draw_buf_t()
    disp_buf.init(buf1, None, len(buf1) // 2)
    disp_drv = lv.disp_drv_t()
    disp_drv.init()
    disp_drv.draw_buf = disp_buf
    disp_drv.flush_cb = flush_cb
    disp_drv.hor_res = 480
    disp_drv.ver_res = 320
    disp_drv.register()
    scr = lv.scr_act()

def lv_tick(ms=20):
    if hasattr(lv, "tick_inc"): lv.tick_inc(ms)
    (lv.timer_handler if hasattr(lv, "timer_handler") else lv.task_handler)()

scr.set_style_bg_opa(lv.OPA.COVER, 0)
lbl_flash = lv.label(scr)
lbl_flash.center()

for hex_c, name in ((0xFF0000, "RED"), (0x00FF00, "GREEN"), (0x0000FF, "BLUE"), (0xFFFFFF, "WHITE"), (0x000000, "BLACK")):
    scr.set_style_bg_color(lv.color_hex(hex_c), 0)
    lbl_flash.set_style_text_color(lv.color_hex(0x000000 if hex_c == 0xFFFFFF else 0xFFFFFF), 0)
    lbl_flash.set_text(name)
    lv_tick(350)
    time.sleep_ms(350)
lbl_flash.delete()

def play_chime():
    try:
        spk = I2S(0, sck=Pin(8), ws=Pin(9), sd=Pin(10), mode=I2S.TX,
                  bits=16, format=I2S.MONO, rate=16000, ibuf=2048)
        for freq in (523, 659, 784):
            spk.write(struct.pack("<" + "h"*800, *[int(3000 * math.sin(2*math.pi*freq*i/16000)) for i in range(800)]))
        spk.deinit()
        return True
    except Exception:
        return False

try:
    mic = I2S(1, sck=Pin(13), ws=Pin(14), sd=Pin(21), mode=I2S.RX,
              bits=32, format=I2S.MONO, rate=16000, ibuf=2048)
    mic_ok = True
except Exception:
    mic_ok = False

def read_mic_peak():
    if not mic_ok: return 0
    raw = bytearray(512)
    n = mic.readinto(raw)
    vals = struct.unpack("<" + "i"*(n // 4), raw[:n])
    return max(abs(v >> 8) for v in vals) if vals else 0

spk_ok = play_chime()
imu_ok = (0x6A in i2c_imu.scan()) and (i2c_imu.readfrom_mem(0x6A, 0x0F, 1)[0] == 0x6A)
bme_ok = (0x76 in i2c_env.scan()) and (i2c_env.readfrom_mem(0x76, 0xD0, 1)[0] == 0x61)

if imu_ok:
    i2c_imu.writeto_mem(0x6A, 0x10, b"\x40")
    i2c_imu.writeto_mem(0x6A, 0x11, b"\x40")

if bme_ok:
    par_t1 = struct.unpack("<H", i2c_env.readfrom_mem(0x76, 0xE9, 2))[0]
    par_t2, par_t3 = struct.unpack("<hb", i2c_env.readfrom_mem(0x76, 0x8A, 3))

def calibrate():
    ax_b = ay_b = az_b = gx_b = gy_b = gz_b = 0.0
    if imu_ok:
        for _ in range(50):
            gx, gy, gz, ax, ay, az = struct.unpack("<6h", i2c_imu.readfrom_mem(0x6A, 0x22, 12))
            ax_b += ax; ay_b += ay; az_b += az; gx_b += gx; gy_b += gy; gz_b += gz
            time.sleep_ms(10)
        ax_b /= 50; ay_b /= 50; az_b = (az_b / 50) - 16384.0
        gx_b /= 50; gy_b /= 50; gz_b /= 50
    co_b = sum(co_adc.read_uv() // 1000 for _ in range(32)) // 32
    return (ax_b, ay_b, az_b, gx_b, gy_b, gz_b), co_b

imu_bias, co_base = calibrate()

scr.set_style_bg_color(lv.color_hex(0x101418), 0)

def mk_lbl(x, y, txt, color=0xFFFFFF):
    l = lv.label(scr)
    l.set_pos(x, y)
    l.set_style_text_color(lv.color_hex(color), 0)
    l.set_text(txt)
    return l

mk_lbl(16, 12, "KOVA HARDWARE TEST", 0x00E5FF)
status_txt = f"LCD:OK  IMU:{'OK' if imu_ok else 'ERR'}  BME:{'OK' if bme_ok else 'ERR'}  MIC:{'OK' if mic_ok else 'ERR'}  SPK:{'OK' if spk_ok else 'ERR'}"
mk_lbl(16, 40, status_txt, 0x00FF88 if (imu_ok and bme_ok and mic_ok and spk_ok) else 0xFFCC00)

lbl_bme = mk_lbl(16, 80,  "BME: ...")
lbl_acc = mk_lbl(16, 115, "ACC: ...")
lbl_gyr = mk_lbl(16, 145, "GYR: ...")
lbl_co  = mk_lbl(16, 185, "CO : ...")
lbl_mic = mk_lbl(16, 225, "MIC: ...")

mic_bar = lv.bar(scr)
mic_bar.set_size(448, 20)
mic_bar.set_pos(16, 255)
mic_bar.set_range(0, 100)

while True:
    if btn.value() == 0:
        lbl_bme.set_text("Calibrating...")
        lv_tick(10)
        imu_bias, co_base = calibrate()

    led(not led())

    if bme_ok:
        i2c_env.writeto_mem(0x76, 0x72, b"\x01")
        i2c_env.writeto_mem(0x76, 0x74, b"\x25")
        time.sleep_ms(20)
        d = i2c_env.readfrom_mem(0x76, 0x1F, 8)
        t_raw = (d[3] << 12) | (d[4] << 4) | (d[5] >> 4)
        v1 = ((t_raw / 16384.0) - (par_t1 / 1024.0)) * par_t2
        v2 = (((t_raw / 131072.0) - (par_t1 / 8192.0)) ** 2) * (par_t3 * 16.0)
        lbl_bme.set_text(f"BME: {(v1+v2)/5120.0:5.1f}C   P:{(d[0]<<12)|(d[1]<<4)|(d[2]>>4)}   H:{(d[6]<<8)|d[7]}")
    else:
        lbl_bme.set_text("BME: NOT FOUND")

    if imu_ok:
        gx, gy, gz, ax, ay, az = struct.unpack("<6h", i2c_imu.readfrom_mem(0x6A, 0x22, 12))
        lbl_acc.set_text(f"ACC: {(ax-imu_bias[0])*0.000061:+5.2f}  {(ay-imu_bias[1])*0.000061:+5.2f}  {(az-imu_bias[2])*0.000061:+5.2f} g")
        lbl_gyr.set_text(f"GYR: {(gx-imu_bias[3])*0.0087:+5.1f}  {(gy-imu_bias[4])*0.0087:+5.1f}  {(gz-imu_bias[5])*0.0087:+5.1f} dps")
    else:
        lbl_acc.set_text("IMU: NOT FOUND")

    co_mv = co_adc.read_uv() // 1000
    lbl_co.set_text(f"CO : {co_mv:4d} mV  (delta: {co_mv - co_base:+4d} mV)")

    peak = read_mic_peak()
    lbl_mic.set_text(f"MIC: peak {peak}")
    mic_bar.set_value(min(100, peak // 50000), lv.ANIM.OFF)

    lv_tick(120)
    time.sleep_ms(120)
