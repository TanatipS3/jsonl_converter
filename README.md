# JSONL to TXT Converter สำหรับ Dify

เครื่องมือแปลงไฟล์ JSONL ที่มีข้อมูลหนังสือให้เป็นไฟล์ TXT ที่จัดรูปแบบแล้ว ออกแบบมาเพื่ออำนวยความสะดวกในการอัปโหลดแบบ manual ไปยัง Dify โดยรักษาความแม่นยำของแต่ละหน้า และฝัง metadata ไว้ในเนื้อหาโดยตรง

## ความสามารถ

- **แบ่ง Chunk ตามหน้าอย่างแม่นยำ**: รักษาขอบเขตของแต่ละหน้าจาก JSONL ต้นฉบับ
- **ฝัง Metadata**: แทรกหมายเลขหน้าและชื่อไฟล์ต้นฉบับเข้าไปในเนื้อหาของแต่ละหน้าโดยอัตโนมัติ เพื่อให้มี context ที่ดีขึ้นใน RAG (Retrieval-Augmented Generation)
- **ปรับแต่ง Boundary ได้**: กำหนด page separator ของคุณเองได้ใน configuration
- **ประมวลผลแบบ Bulk**: แปลงไฟล์ JSONL ทั้ง directory พร้อมกันได้

---

## เริ่มต้นใช้งาน

### 1. Clone Repository

```bash
git clone https://github.com/your-username/jsonl_converter.git
cd jsonl_converter
```

### 2. ความต้องการของระบบ

- Python 3.6 ขึ้นไป
- ไม่ต้องติดตั้ง dependency เพิ่มเติม (ใช้ standard library เท่านั้น)

### 3. วิธีใช้งาน

วางไฟล์ `.jsonl` ของคุณในโฟลเดอร์ `input/` แล้วรัน:

```bash
python convert.py
```

ไฟล์ `.txt` ที่แปลงแล้วจะปรากฏในโฟลเดอร์ `output/`

#### ตัวเลือก Command Line

- `--file <filename>`: แปลงเฉพาะไฟล์ที่ระบุ (เช่น `python convert.py --file book1.jsonl`)
- `--output-dir <path>`: กำหนด output directory แบบกำหนดเอง

---

## การตั้งค่า

คุณสามารถปรับแต่งการทำงานได้โดยแก้ไขไฟล์ `config.py`:

```python
# Input/Output Directories
INPUT_DIRECTORY = "input"
OUTPUT_DIRECTORY = "output"

# Logging Level (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL = "INFO"

# Page Formatting
PAGE_SEPARATOR = "\n\n---PAGE_BREAK---\n\n"
```

---

## รูปแบบ Input

เครื่องมือนี้รับไฟล์ `.jsonl` (JSON Lines) โดยแต่ละบรรทัดเป็น JSON object ที่แทนหนึ่งหน้า

**Key ที่จำเป็น:**

- `text`: เนื้อหาจริงของหน้านั้น
- `page`: (ไม่บังคับ) หมายเลขหน้า หากไม่มี จะใช้หมายเลขบรรทัดในไฟล์ JSONL แทน

**ตัวอย่าง (`input/sample.jsonl`):**

```json
{"page": 1, "text": "เนื้อหาของหน้าแรก..."}
{"page": 2, "text": "เนื้อหาของหน้าที่สอง..."}
```

---

## รูปแบบ Output

ผลลัพธ์จะเป็นไฟล์ `.txt` หนึ่งไฟล์สำหรับแต่ละไฟล์ `.jsonl` ที่ input เข้ามา แต่ละหน้าจะถูกห่อด้วย separator และมี metadata header

**ตัวอย่าง Output:**

```text
---PAGE_BREAK---

[หน้า 1 | ไฟล์: sample.jsonl]

เนื้อหาของหน้าแรก...

---PAGE_BREAK---

[หน้า 2 | ไฟล์: sample.jsonl]

เนื้อหาของหน้าที่สอง...
```

### ทำไมถึงใช้รูปแบบนี้?

เมื่อคุณอัปโหลดไปยัง Dify:

1. ใช้โหมด **"Custom" segmentation**
2. ตั้งค่า **Segment Identifier** เป็น `---PAGE_BREAK---`
3. วิธีนี้จะทำให้แต่ละ segment ใน Dify ตรงกับหนึ่งหน้าในเอกสารต้นฉบับของคุณพอดี พร้อมกับมี metadata ของต้นฉบับฝังอยู่ในข้อความเพื่อให้ LLM เห็นผ่าน RAG