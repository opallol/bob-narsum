# BOB-Narsum WhatsApp AI Agent - Manual Book

## Daftar Isi
1. [Pengenalan](#pengenalan)
2. [Fitur Utama](#fitur-utama)
3. [Instalasi & Setup](#instalasi--setup)
4. [Cara Penggunaan](#cara-penggunaan)
5. [Contoh Percakapan](#contoh-percakapan)
6. [Analisis IKPA](#analisis-ikpa)
7. [Troubleshooting](#troubleshooting)
8. [FAQ](#faq)

---

## Pengenalan

BOB-Narsum (Budget Operations Bot - Narrative Summary) adalah AI agent WhatsApp yang dirancang khusus untuk membantu analisis anggaran KPPN (Kantor Pelayanan Perbendaharaan Negara). Bot ini menggunakan teknologi AI DeepSeek untuk memberikan respons natural dalam bahasa Indonesia dan mampu menganalisis file Excel berisi data anggaran.

### Keunggulan BOB-Narsum:
- 🤖 **AI Responsif**: Memberikan jawaban natural dalam bahasa Indonesia
- 📊 **Analisis Excel**: Otomatis menganalisis file Excel anggaran
- 📈 **Kalkulasi IKPA**: Menghitung Indikator Kinerja Pelaksanaan Anggaran
- 📱 **WhatsApp Integration**: Bekerja langsung di WhatsApp
- 🎯 **Context Aware**: Memahami konteks percakapan sebelumnya

---

## Fitur Utama

### 1. Analisis File Excel
- Mendukung format .xlsx, .xls, .csv
- Otomatis mendeteksi struktur data anggaran
- Menganalisis kolom Pagu, Realisasi, Bagian Anggaran
- Menghasilkan ringkasan yang mudah dipahami

### 2. Kalkulasi IKPA (Indikator Kinerja Pelaksanaan Anggaran)
- **Basic IKPA**: Persentase realisasi terhadap target
- **Weighted IKPA**: Kalkulasi berbobot berdasarkan nilai anggaran
- **Performance Category**: Klasifikasi kinerja (Sangat Baik, Baik, Cukup, Kurang)

### 3. AI Response Natural
- Respons dalam bahasa Indonesia yang natural
- Memahami konteks KPPN dan istilah anggaran
- Dapat menjawab pertanyaan umum tentang anggaran
- Memberikan insight dan rekomendasi

### 4. WhatsApp Integration
- Monitoring pesan WhatsApp real-time
- Respons otomatis dengan delay natural
- Session management yang persistent
- QR Code authentication

---

## Instalasi & Setup

### Persyaratan Sistem
- Python 3.11+ 
- Google Chrome browser
- WhatsApp Web access
- Internet connection

### Langkah Instalasi

#### 1. Clone Repository
```bash
git clone <repository-url>
cd bob-narsum
```

#### 2. Setup Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# atau
venv\Scripts\activate     # Windows
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Configure Environment
Buat file `.env` dengan konfigurasi berikut:
```bash
# WhatsApp AI Agent Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
WHATSAPP_NUMBER=your_whatsapp_number
BOT_NAME=BOB-Narsum

# WhatsApp Web API Configuration
WHATSAPP_SESSION_PATH=./session
WEBHOOK_PORT=8080
WEBHOOK_HOST=localhost

# AI Configuration
MAX_TOKENS=2048
TEMPERATURE=0.7
MODEL_NAME=deepseek-chat

# File Processing
UPLOAD_FOLDER=./uploads
MAX_FILE_SIZE=50MB
ALLOWED_EXTENSIONS=xlsx,xls,csv
```

#### 5. Test Installation
```bash
python test_simple.py
```

#### 6. Run BOB-Narsum
```bash
python run_bob.py
```

---

## Cara Penggunaan

### 1. Menjalankan BOB-Narsum

```bash
# Aktifkan virtual environment
source venv/bin/activate

# Jalankan BOB-Narsum
python run_bob.py
```

### 2. WhatsApp Authentication
1. Bot akan membuka Chrome browser
2. Scan QR code dengan WhatsApp di hp Anda
3. Tunggu hingga koneksi tersambung
4. Bot siap menerima pesan

### 3. Mengirim File Excel
1. Kirim file Excel (.xlsx/.xls/.csv) ke WhatsApp BOB-Narsum
2. Bot akan otomatis menganalisis file
3. Tunggu respons analisis dari bot

### 4. Bertanya tentang Data
Setelah mengirim file, Anda bisa bertanya:
- "Bagaimana IKPA bagian 001?"
- "Mana yang realisasinya rendah?"
- "Berapa total pagu dan realisasi?"
- "Buat analisis performa tiap bagian"

---

## Contoh Percakapan

### Skenario 1: Upload dan Analisis File

**User:** *[Upload file IKPA_2024.xlsx]*

**BOB-Narsum:** 
```
Hai! 👋 Saya BOB-Narsum, asisten analisis anggaran KPPN.

Saya sudah menerima file Excel Anda: IKPA_2024.xlsx

📊 HASIL ANALISIS:
- Jenis: Data IKPA (Indikator Kinerja Pelaksanaan Anggaran)
- Total Bagian Anggaran: 12 bagian
- Total Pagu: Rp 15.500.000.000
- Total Realisasi: Rp 13.200.000.000
- Persentase Realisasi: 85.16%

💡 HIGHLIGHTS:
- Bagian 001: IKPA 95.2% (Sangat Baik)
- Bagian 005: IKPA 67.8% (Cukup) - perlu perhatian
- Bagian 009: IKPA 103.4% (Sangat Baik)

Ada yang ingin Anda tanyakan tentang data ini? 😊
```

**User:** "Bagian mana yang perlu perhatian khusus?"

**BOB-Narsum:**
```
Berdasarkan analisis IKPA, berikut bagian yang perlu perhatian khusus:

🔴 PERHATIAN TINGGI:
1. Bagian 005 - IKPA 67.8% (Cukup)
   • Pagu: Rp 2.100.000.000
   • Realisasi: Rp 1.423.800.000
   • Selisih: Rp 676.200.000 (32.2% belum terealisasi)

2. Bagian 003 - IKPA 72.1% (Cukup)
   • Pagu: Rp 1.800.000.000
   • Realisasi: Rp 1.297.800.000
   • Selisih: Rp 502.200.000 (27.9% belum terealisasi)

⚡ REKOMENDASI:
• Lakukan percepatan pelaksanaan untuk bagian tersebut
• Evaluasi kendala yang mungkin menghambat realisasi
• Pertimbangkan revisi anggaran jika diperlukan

Butuh analisis lebih detail untuk bagian tertentu? 📊
```

### Skenario 2: Pertanyaan Umum

**User:** "Apa itu IKPA?"

**BOB-Narsum:**
```
IKPA (Indikator Kinerja Pelaksanaan Anggaran) adalah metrik untuk mengukur efektivitas pelaksanaan anggaran di KPPN 📊

🔍 DEFINISI:
IKPA mengukur seberapa baik realisasi anggaran dibandingkan dengan target yang ditetapkan.

📐 CARA HITUNG:
IKPA = (Realisasi ÷ Target) × 100%

🎯 KATEGORI PERFORMA:
• 100%+ = Sangat Baik ⭐⭐⭐
• 80-99% = Baik ⭐⭐
• 60-79% = Cukup ⭐
• <60% = Kurang ❗

💡 FUNGSI:
- Monitoring pelaksanaan anggaran
- Evaluasi kinerja tiap bagian
- Dasar pengambilan keputusan
- Perencanaan anggaran periode berikutnya

Ada pertanyaan lain tentang IKPA? 😊
```

---

## Analisis IKPA

### Jenis-jenis Kalkulasi IKPA

#### 1. Basic IKPA
Formula sederhana untuk mengukur realisasi terhadap pagu:
```
IKPA = (Realisasi ÷ Pagu) × (100 ÷ Target%) × 100%
```

#### 2. Weighted IKPA  
Kalkulasi berbobot berdasarkan nilai anggaran:
```
Weighted IKPA = Σ(IKPA_i × Weight_i) ÷ Σ(Weight_i)
```

### Kategori Performa
| Skor IKPA | Kategori | Deskripsi |
|-----------|----------|-----------|
| ≥ 100% | Sangat Baik | Target tercapai atau terlampaui |
| 80-99% | Baik | Mendekati target, performa solid |
| 60-79% | Cukup | Perlu perbaikan dan perhatian |
| < 60% | Kurang | Memerlukan tindakan korektif segera |

### Parameter Analisis
BOB-Narsum menganalisis:
- **Pagu**: Anggaran yang dialokasikan
- **Realisasi**: Anggaran yang telah digunakan
- **Target**: Persentase target realisasi (default 95%)
- **Periode**: Waktu pelaksanaan anggaran
- **Bagian**: Unit organisasi yang bertanggung jawab

---

## Troubleshooting

### Masalah Umum dan Solusi

#### 1. Bot Tidak Merespons
**Gejala**: Pesan dikirim tapi bot tidak merespons
**Solusi**:
- Periksa koneksi internet
- Restart bot dengan `python run_bob.py`
- Periksa log di folder `logs/`

#### 2. Error Reading Excel File
**Gejala**: "Error reading Excel file"
**Solusi**:
- Pastikan format file .xlsx, .xls, atau .csv
- Periksa struktur data (harus ada kolom Pagu/Realisasi)
- Coba export ulang dari Excel

#### 3. WhatsApp Session Expired
**Gejala**: QR code muncul terus menerus
**Solusi**:
- Hapus folder `session/`
- Restart bot dan scan QR code baru
- Pastikan WhatsApp di hp aktif

#### 4. API Key Error
**Gejala**: "DeepSeek API key not found"
**Solusi**:
- Periksa file `.env`
- Pastikan `DEEPSEEK_API_KEY` sudah diisi
- Verifikasi API key masih valid

#### 5. Import Error
**Gejala**: "ModuleNotFoundError"
**Solusi**:
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Atau install individual package
pip install pandas openpyxl selenium loguru
```

### Logs dan Debugging

#### Lokasi Log Files
- **Application logs**: `logs/bob_narsum.log`
- **Console output**: Terminal tempat bot dijalankan
- **WhatsApp logs**: `logs/whatsapp_handler.log`

#### Debug Mode
Untuk debugging lebih detail:
```bash
# Set log level ke DEBUG
export LOG_LEVEL=DEBUG
python run_bob.py
```

---

## FAQ

### Q: Apakah BOB-Narsum bisa bekerja 24/7?
**A**: Ya, BOB-Narsum dirancang untuk berjalan kontinyu. Namun pastikan:
- Komputer/server tidak sleep/hibernate
- Koneksi internet stabil
- WhatsApp Web session tetap aktif

### Q: Format Excel seperti apa yang didukung?
**A**: BOB-Narsum mendukung:
- File .xlsx (Excel 2007+)
- File .xls (Excel 97-2003) 
- File .csv (Comma Separated Values)
- Struktur minimal: kolom Pagu, Realisasi, Bagian Anggaran

### Q: Bisakah menganalisis multiple file sekaligus?
**A**: Saat ini BOB-Narsum menganalisis satu file per pesan. Untuk multiple files, kirim satu per satu dengan jeda beberapa detik.

### Q: Apakah data aman?
**A**: Ya, BOB-Narsum:
- Berjalan lokal di server/komputer Anda
- Tidak menyimpan data ke cloud eksternal
- File diproses dan dianalisis secara lokal
- Hanya metadata yang dikirim ke DeepSeek API

### Q: Bagaimana cara backup data?
**A**: Backup folder berikut secara berkala:
- `devfile/` - File Excel yang dianalisis
- `session/` - WhatsApp session data
- `logs/` - Log files untuk troubleshooting

### Q: Bisakah dikustomisasi untuk KPPN lain?
**A**: Ya, BOB-Narsum dapat dikustomisasi:
- Ganti nama bot di `.env`
- Sesuaikan struktur kolom Excel di `excel_analyzer.py`
- Modifikasi prompt AI di `deepseek_client.py`
- Tambah logic bisnis di `business_logic.py`

### Q: Apa yang dilakukan jika ada error?
**A**:
1. Lihat pesan error di terminal
2. Periksa log file di `logs/`
3. Restart bot dengan `python run_bob.py`
4. Jika masih error, periksa troubleshooting section

### Q: Apakah butuh internet terus menerus?
**A**: Ya, BOB-Narsum membutuhkan internet untuk:
- WhatsApp Web connection
- DeepSeek AI API calls
- Download file dari WhatsApp

### Q: Bagaimana cara update BOB-Narsum?
**A**:
```bash
# Backup current installation
cp -r bob-narsum bob-narsum-backup

# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt

# Test updated version
python test_simple.py
```

---

## Support & Contact

Untuk bantuan lebih lanjut:
- 📧 Email: support@kppn-balige.go.id
- 📱 WhatsApp: +62-896-1115-5155
- 📚 Documentation: [GitHub Repository]
- 🐛 Bug Reports: [GitHub Issues]

---

**BOB-Narsum v1.0**  
Developed for KPPN Balige  
© 2024 - KPPN Budget Operations Bot
