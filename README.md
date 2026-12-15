# JFET Analyzer (Lab 05)

โปรเจกต์เดี่ยวรายวิชา ENG29 2121 (Computer Programming for Electrical Engineers)  
หัวข้อ: **N-channel JFET DC Transfer Characteristic และ Self-Bias (Shockley model)**

- ผู้จัดทำ: รุจาภา หงส์พนัส (B6821821)
- รูปแบบโปรแกรม: Python CLI (รันใน Terminal)
- หน่วยที่ใช้ในระบบ: **mA, kΩ, V** (สอดคล้องกันทั้งโปรแกรม)

## ขอบเขต (Lab 5)
- วิเคราะห์ DC Transfer Characteristic: `ID = IDSS * (1 - VGS/VP)^2` ในช่วง `VP <= VGS <= 0`
- หาจุดทำงาน Self-Bias (N-channel, gate grounded): `VGS = -ID*RS`
- ตรวจช่วงทางฟิสิกส์/เงื่อนไขโมเดล และแสดง Warning เมื่ออยู่นอกขอบเขต
- ไม่รวม: AC analysis, MOSFET, Web UI, SPICE/ngspice

## โครงสร้างโปรเจกต์
```text
jfet-analyzer/
├── README.md
├── requirements.txt
├── main.py
├── src/
│   ├── __init__.py
│   ├── jfet_model.py    # transfer current + curve samples
│   ├── self_bias.py     # self-bias Q-point + region check
│   └── main.py          # CLI
├── docs/
│   ├── ideas.md
│   ├── design.md
│   └── validation.md
└── outputs/
    └── transfer_curve.png
```

## การติดตั้ง
ต้องมี Python 3.10+ (ทดสอบด้วย Python 3.14)

```bash
python -m pip install -r requirements.txt
```

## วิธีรัน

### 1) สร้างกราฟ Transfer Curve + แสดงจุดตัวอย่าง
```bash
python -m src.main transfer --idss 8 --vp -4
```

### 2) คำนวณ Self-Bias Q-point
```bash
python -m src.main self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
```

### 3) รันทั้งสองส่วนพร้อมกัน (ค่าเริ่มต้น J4/J1)
```bash
python -m src.main demo
```

### 4) ตัวอย่างกรณีที่โมเดลไม่ครอบคลุม (ควรมี WARNING)
```bash
python -m src.main self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ผลกราฟจะถูกบันทึกที่ `outputs/transfer_curve.png` (หรือไฟล์ที่ระบุด้วย `--out`)

## ตัวอย่างผลลัพธ์ (ย่อ)
```text
Transfer: IDSS=8.000 mA, VP=-4.000 V
VGS=0.000 V -> ID=8.000 mA
VGS=-2.000 V -> ID=2.000 mA
VGS=-4.000 V -> ID=0.000 mA

Self-Bias Q-point (valid)
IDQ   = 2.595 mA
VGSQ  = -2.595 V
VDSQ  = 7.216 V
Region: Saturation (model applicable)
```

## หมายเหตุทางวิศวกรรม
- ใช้สมการ Shockley สำหรับ N-channel JFET ในช่วง `VP <= VGS <= 0` เท่านั้น
- `VGS > 0` หรือ `VP >= 0` จะถูกปฏิเสธ (invalid for this lab model)
- จุดตัดโหลด Self-Bias ต้องเลือก **รากที่อยู่ในช่วงทางฟิสิกส์** (`VP <= VGS <= 0`)
- ถ้า `VDS < VGS - VP` โปรแกรมจะแสดง WARNING ว่าโมเดล saturation ไม่ครอบคลุม

## การตรวจสอบ
ดูกรณีทดสอบและการคำนวณอ้างอิงใน `docs/validation.md`
