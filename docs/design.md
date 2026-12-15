# design.md — JFET Analyzer (Lab 05)

**Project:** jfet-analyzer (N-channel JFET DC Analyzer)  
**Student:** รุจาภา หงส์พนัส (B6821821)  
**Interface:** Python CLI  
**Unit system:** mA, kΩ, V (consistent; V = mA × kΩ)

## 1) Problem Statement
นักศึกษาวิศวกรรมไฟฟ้าต้องการเครื่องมือ CLI สำหรับคำนวณ DC Transfer Characteristic ของ N-channel JFET และหาจุดทำงาน Self-Bias จากพารามิเตอร์วงจร เพื่อให้ได้ค่าที่ตรวจสอบย้อนกลับได้ (มีหน่วย กราฟ และสถานะความถูกต้องของโมเดล) ลดความผิดพลาดจากการแทนสมการ Shockley ด้วยมือและการเลือกคำตอบที่อยู่นอกช่วงทางฟิสิกส์

## 2) Scope
### In-Scope (Minimum features)
- คำนวณและแสดงกราฟ Transfer Characteristic (`ID` vs `VGS`) ด้วยสมการ Shockley
- คำนวณ Self-Bias Q-point (`IDQ, VGSQ, VDSQ`) และตรวจ operating region
- ตรวจ validation ของอินพุตและแจ้ง Warning/Error เมื่อโมเดลไม่ครอบคลุม

### Out-of-Scope
- AC small-signal analysis, gain/frequency response
- MOSFET/BJT analysis
- Web UI/Flask, database, Playwright/ngspice integration
- Temperature effects, device non-ideal SPICE model

## 3) Functional Requirements (FR)
| ID | Requirement | Input | Output |
|---|---|---|---|
| FR-01 | โปรแกรมคำนวณ Transfer Characteristic ด้วย Shockley สำหรับ N-channel JFET | `IDSS (mA)`, `VP (V)`, ช่วง/จุด `VGS (V)` | ตารางค่าจุดสำคัญและชุดข้อมูล `VGS, ID` (พร้อมหน่วย) |
| FR-02 | โปรแกรมสร้างกราฟ Transfer Curve และบันทึกไฟล์ภาพ | ผลลัพธ์จาก FR-01, path เอาต์พุต | ไฟล์กราฟ `ID (mA) vs VGS (V)` (เช่น `outputs/transfer_curve.png`) |
| FR-03 | โปรแกรมคำนวณ Self-Bias Q-point โดยใช้ `VGS = -ID*RS` และสมการ Shockley พร้อมเลือก physical root | `VDD (V)`, `RD (kΩ)`, `RS (kΩ)`, `IDSS (mA)`, `VP (V)` | `IDQ, VGSQ, VS, VD, VDSQ`, สถานะ Valid/Warning |
| FR-04 | โปรแกรมตรวจความถูกต้องของอินพุต/ช่วงโมเดล | ค่าพารามิเตอร์ทั้งหมด | ข้อความ Error สำหรับ input invalid และ Warning สำหรับกรณีโมเดลไม่ครอบคลุม |

## 4) Non-functional Requirements (NFR)
| ID | Requirement |
|---|---|
| NFR-01 | ผลลัพธ์ทุกค่าต้องระบุหน่วยชัดเจน (mA, kΩ, V) และใช้หน่วยสอดคล้องทั้งระบบ |
| NFR-02 | โปรแกรมต้องไม่แสดงผล Q-point เป็น “ปกติ/สำเร็จ” เมื่อเงื่อนไขโมเดลไม่ผ่าน (ต้องมี Warning/Error ชัดเจน) |
| NFR-03 | รันซ้ำได้ด้วยคำสั่งที่ระบุใน README บนเครื่องที่มี Python + matplotlib |

## 5) Input / Output Contract
### Inputs
| Name | Meaning | Unit | Valid range / rule |
|---|---|---:|---|
| `IDSS` | Drain current at VGS=0 | mA | `IDSS > 0` |
| `VP` | VGS(off), pinch-off | V | `VP < 0` (N-channel convention ในแลปนี้) |
| `VGS` | Gate-source voltage (transfer) | V | ใช้โมเดลเมื่อ `VP <= VGS <= 0`; `VGS <= VP` = cutoff (`ID=0`); `VGS > 0` = invalid (นอกขอบเขต) |
| `VDD` | Supply voltage | V | `VDD > 0` |
| `RD` | Drain resistor | kΩ | `RD >= 0` |
| `RS` | Source resistor (self-bias) | kΩ | `RS > 0` |

### Outputs
| Output | Unit | Description |
|---|---:|---|
| `ID` | mA | กระแส drain จาก Shockley |
| `IDQ, VGSQ, VDSQ, VD, VS` | mA, V | จุดทำงาน self-bias |
| `Status/Region` | - | `OK` / `WARNING_NOT_SATURATION` / `ERROR` |
| Plot image | - | กราฟ `ID (mA) vs VGS (V)` |

### Error/Warning contract
- Invalid input (`VP>=0`, `IDSS<=0`, `VGS>0`, `RS<=0`, ฯลฯ) => แสดง `INPUT ERROR` และไม่คำนวณผลต่อ
- Q-point ได้รากนอกช่วง `VP <= VGS <= 0` => ไม่รายงานเป็น valid Q-point
- `VDS < VGS - VP` => รายงาน `WARNING_NOT_SATURATION` (model not applicable) พร้อมค่าเพื่อการตรวจสอบ แต่ไม่ claim ว่าเป็น Q-point ที่เชื่อถือได้ในโมเดล saturation

## 6) Acceptance Criteria
| Case | Input | Expected behavior |
|---|---|---|
| AC-01 (J1) | `IDSS=8 mA, VP=-4 V, VGS=0 V` | ได้ `ID = 8.0 mA` |
| AC-02 (J2) | `IDSS=8 mA, VP=-4 V, VGS=-4 V` | ได้ `ID = 0.0 mA` (cutoff boundary) |
| AC-03 (J3) | `IDSS=8 mA, VP=-4 V, VGS=-2 V` | ได้ `ID = 2.0 mA` ตาม Shockley |
| AC-04 (J4) | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | ได้ physical root ในช่วง `VP<=VGS<=0`; แสดง `IDQ,VGSQ,VDSQ` และสถานะ saturation OK |
| AC-05 (J5) | เปลี่ยนจาก J4 เป็น `VDD=6 V` | โปรแกรมตรวจพบ `VDS < VGS-VP` และแสดง WARNING (ไม่ใช่ success ปลอม) |
| AC-06 (J6) | `VP=+4 V` หรือ `VGS=+1 V` | โปรแกรมปฏิเสธ input/model-out-of-scope พร้อมข้อความชัดเจน |

## 7) Architecture / Data Flow

```mermaid
flowchart LR
    A[CLI Input\nIDSS,VP,VGS,VDD,RD,RS,mode] --> B[Validate\nunits/ranges/model scope]
    B -->|invalid| E[Error Message\nno fake result]
    B -->|valid transfer| C[Transfer Model\njfet_model.py\nShockley ID-VGS loop]
    B -->|valid self-bias| D[Self-Bias Solver\nself_bias.py\nf(ID)=0, physical root]
    C --> F[Result Table + Plot\nID(mA) vs VGS(V)]
    D --> G[Q-point Result\nIDQ,VGSQ,VDSQ + Region/Warning]
    F --> H[Student Verification\nmanual calc + validation.md]
    G --> H
```

### Module responsibilities
- `src/jfet_model.py`: ตรวจพารามิเตอร์ JFET, คำนวณ `ID` ด้วย Shockley, สร้างจุดกราฟ transfer
- `src/self_bias.py`: แก้สมการ self-bias (`VGS=-ID*RS`) ด้วย bisection บนช่วง `[0, IDSS]`, เลือกรากทางฟิสิกส์, ตรวจ `VDS >= VGS-VP`
- `src/main.py` (CLI): รับ argument, เรียกโมเดล/solver, แสดงผล, บันทึกกราฟ
- `docs/validation.md`: บันทึกผลคำนวณอ้างอิงเทียบผลโปรแกรม

## 8) Design Decision / Approval
Design reviewed and approved by me (Rujapha Hongphanas, B6821821).  
เหตุผลที่อนุมัติ: โครงสร้างแยก validation/model/solver/CLI ชัดเจน ทำให้ตรวจสมการและหน่วยได้ง่าย อยู่ในขอบเขต Lab 05 (CLI+matplotlib) และมีเงื่อนไขกันผลปลอมเมื่ออยู่นอกช่วงโมเดล

