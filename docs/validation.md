# validation.md — JFET Analyzer (Lab 05)

**Student:** รุจาภา หงส์พนัส (B6821821)  
**Date:** 2026-12-15  
**Tool:** Python CLI (`python -m src.main ...`) + manual calculation (Shockley / KVL)

## วิธีตรวจ
- รันคำสั่งจริงใน Terminal แล้วบันทึกค่า Observed
- คำนวณ Expected ด้วยสมการ Shockley และสมการ self-bias
- PASS = ตรงตามค่าคำนวณ/พฤติกรรมที่คาดไว้, FAIL = ไม่ตรง

## Manual reference calculations (แสดงการแทนค่า)

### Transfer (J3) — ใช้ Shockley
สูตร: `ID = IDSS * (1 - VGS/VP)^2`, ช่วง `VP <= VGS <= 0`  
ให้ `IDSS=8 mA, VP=-4 V, VGS=-2 V`  
`ID = 8 * (1 - (-2)/(-4))^2 = 8 * (1 - 0.5)^2 = 8 * (0.5)^2 = 8 * 0.25 = 2.0 mA` ✓

ตรวจจุดปลายด้วย:
- J1: `VGS=0` => `ID = 8*(1-0)^2 = 8 mA`
- J2: `VGS=VP=-4 V` => `ID = 8*(1-(-4)/(-4))^2 = 8*(1-1)^2 = 0 mA` (cutoff boundary)

### Self-Bias (J4) — แสดงการแก้และเลือก physical root
สูตรวงจร: `VG≈0`, `VS=ID*RS`, `VGS=-ID*RS`  
สูตรอุปกรณ์: `ID = IDSS*(1 - VGS/VP)^2`  
ให้ `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V`

แทน `VGS = -ID*RS = -ID*1 = -ID` ลงใน Shockley:  
`ID = 8*(1 - (-ID)/(-4))^2 = 8*(1 - ID/4)^2`  
ให้ `x = ID/4` => `4x = 8*(1-x)^2` => `x = 2*(1 - 2x + x^2)`  
=> `2x^2 - 5x + 2 = 0` => `(2x-1)(x-2)=0`  
=> `x=0.5` หรือ `x=2`  
=> `ID=2 mA` หรือ `ID=8 mA`

เลือก physical root:
- ถ้า `ID=8 mA` => `VGS=-8 V` แต่ช่วงโมเดลต้อง `VP <= VGS <= 0` คือ `-4 <= VGS <= 0` ดังนั้น `-8 V` **ไม่ใช่รากทางฟิสิกส์**
- ถ้า `ID=2 mA` => `VGS=-2 V` ซึ่งอยู่ในช่วง `-4 <= -2 <= 0` **จึงเลือกค่านี้**

คำนวณต่อ:
- `VS = ID*RS = 2*1 = 2 V`
- `VD = VDD - ID*RD = 15 - 2*2 = 11 V`
- `VDS = VD - VS = 11 - 2 = 9 V`
- เงื่อนไข saturation (N-JFET): `VDS >= VGS - VP` => `9 >= (-2) - (-4)` => `9 >= 2` ✓ ผ่าน

### Self-Bias warning case (J5)
เปลี่ยนเฉพาะ `VDD=6 V` (พารามิเตอร์อื่นเหมือน J4) จะได้รากเดียวกันทางสมการโหลดเส้นตรง/ช็อกลีย์ `ID=2 mA, VGS=-2 V` แต่:
- `VD = 6 - 2*2 = 2 V`
- `VS = 2 V`
- `VDS = 0 V`
- ตรวจ `VDS >= VGS-VP` => `0 >= 2` **ไม่ผ่าน**  
ดังนั้นต้องแสดง **WARNING / model not applicable** ไม่ใช่รายงานว่า Q-point ใช้งานได้ปกติ

## Test cases (Observed จากการรันจริง)

| Case | Input | Expected (manual/reference) | Observed (program) | PASS/FAIL |
|---|---|---|---|---|
| J1 Transfer | `IDSS=8 mA, VP=-4 V, VGS=0 V` | `ID = 8.0 mA` | `VGS=0.000 V -> ID=8.000 mA` (`python -m src.main demo`) | PASS |
| J2 Transfer | `IDSS=8 mA, VP=-4 V, VGS=-4 V` | `ID = 0.0 mA` (cutoff boundary) | `VGS=-4.000 V -> ID=0.000 mA` (cutoff boundary) | PASS |
| J3 Transfer | `IDSS=8 mA, VP=-4 V, VGS=-2 V` | `ID = 2.0 mA` | `VGS=-2.000 V -> ID=2.000 mA` (Shockley) | PASS |
| J4 Self-Bias normal | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | physical root `IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V`; saturation ผ่าน (`9>=2`) | `Status OK`, `IDQ=2.0000 mA`, `VGSQ=-2.0000 V`, `VD=11.0000 V`, `VS=2.0000 V`, `VDSQ=9.0000 V`, `VGS-VP=2.0000 V` | PASS |
| J5 Low VDD warning | `VDD=6 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | คำนวณได้ `VDS=0 V` แต่ `0 >= 2` ไม่ผ่าน => ต้อง WARNING | `Status WARNING_NOT_SATURATION`, `VDSQ=0.0000 V`, message: `VDS=0.0000 V < VGS-VP=2.0000 V ... not reliable` | PASS |
| J6 Invalid input | `VP=+4 V` (invalid for this lab) | ต้อง reject ด้วย error ชัดเจน ไม่คำนวณต่อ | `INPUT ERROR: VP (VGS(off)) must be < 0 V for an N-channel JFET in this lab (got 4.0).` | PASS |

## Command log (หลักฐานรันจริง)
```text
python -m src.main demo
python -m src.main self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
python -m src.main self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp 4   (invalid input test)
python -m src.main transfer --idss 8 --vp -4 --out outputs/transfer_curve.png
```

## Notes / limitations
- โมเดลเป็น DC Shockley ideal model สำหรับ N-channel JFET (Lab 5) เท่านั้น
- กรณี `VDS < VGS-VP` ไม่ถือว่าอยู่ใน saturation ที่โมเดลนี้รับประกัน โปรแกรมจึงเตือน
- หน่วยที่ใช้ทั้งระบบคือ mA, kΩ, V
