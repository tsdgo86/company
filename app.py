from flask import Flask, jsonify, render_template, request, redirect, url_for, flash
from pathlib import Path
import pandas as pd
import csv, os, smtplib, json
from email.message import EmailMessage
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'change-me')

BASE_DIR = Path(__file__).resolve().parent
EXCEL = BASE_DIR / 'TSDGO.xlsx'
CONTACTS = BASE_DIR / 'contacts.csv'
DATA_DIR = BASE_DIR / 'data'
PACKAGES_FILE = DATA_DIR / 'packages.json'

# Hàm load nội dung từ Excel
def load_content():
    content = {'company_name': 'TSDGO', 'packages': [], 'roadmap': []}
    if not EXCEL.exists():
        return content
    xls = pd.ExcelFile(EXCEL)

    # Load PACKAGE
    if 'PACKAGE' in xls.sheet_names:
        dfp = pd.read_excel(xls, 'PACKAGE', header=0).fillna('')
        for _, r in dfp.iterrows():
            content['packages'].append(r.to_dict())

    # Load ROADMAP
    roadmap_name = None
    for s in xls.sheet_names:
        if 'ROADMAP' in s.upper() or '🚀' in s:
            roadmap_name = s
            break
    if roadmap_name:
        dfr = pd.read_excel(xls, roadmap_name, header=None).fillna('')
        lines = dfr.iloc[:,0].astype(str).tolist()
        current = None
        for ln in lines:
            ln = ln.strip()
            if not ln:
                continue
            if ln.startswith('🟦') or ln.upper().startswith('NĂM') or ln.upper().startswith('Q') or ln.startswith('Year'):
                if current:
                    content['roadmap'].append(current)
                current = {'title': ln, 'items': []}
            else:
                if current is None:
                    current = {'title': 'General', 'items': []}
                current['items'].append(ln)
        if current:
            content['roadmap'].append(current)
    return content

# SMTP config
SMTP_HOST = os.environ.get('SMTP_HOST')
SMTP_PORT = int(os.environ.get('SMTP_PORT') or 587)
SMTP_USER = os.environ.get('SMTP_USER')
SMTP_PASS = os.environ.get('SMTP_PASS')
FROM_EMAIL = os.environ.get('FROM_EMAIL') or SMTP_USER
TO_EMAIL = os.environ.get('TO_EMAIL') or os.environ.get('ADMIN_EMAIL')

def send_email(subject, body, reply_to=None):
    if not (SMTP_HOST and SMTP_USER and SMTP_PASS and TO_EMAIL):
        app.logger.warning('SMTP not fully configured - skipping send')
        return False
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = FROM_EMAIL
    msg['To'] = TO_EMAIL
    if reply_to:
        msg['Reply-To'] = reply_to
    msg.set_content(body)
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
        return True
    except Exception as e:
        app.logger.exception('Email send failed: %s', e)
        return False

# Route chính
@app.route('/')
def index():
    content = load_content()
    contact = {
        'hanoi': 'Tầng 7 - 302 Nguyễn Trãi, Phường Trung Văn, Quận Nam Từ Liêm, Thành phố Hà Nội',
        'hcm': '43 đường 5A, Phường Bình Trị Đông B, Quận Bình Tân, TP.HCM',
        'phone': '(024) 3552 7406 – (028) 6282 3228',
        'email': 'sales1@tsdgo.com'
    }
    return render_template('index.html', content=content, contact=contact)

# Route API trả JSON packages
@app.route('/api/packages')
def get_packages():
    os.makedirs(DATA_DIR, exist_ok=True)
    # Tạo JSON mẫu nếu chưa tồn tại
    if not PACKAGES_FILE.exists():
        sample_data = {
            "packages": [
                {
                    "title": "GÓI 5 – RETAINER TSDGO AI TEAM (25 – 80 triệu/tháng)",
                    "Description": "Tạo dòng tiền ổn định, bán năng lực đội ngũ theo tháng. Đây là gói giúp công ty sống khỏe.",
                    "Include": [
                        "1–3 dev + AI engineer part-time",
                        "30–120 giờ dev/automation/tháng",
                        "Ưu tiên xử lý yêu cầu",
                        "Bảo trì hệ thống",
                        "Tối ưu AI định kỳ",
                        "Training nội bộ",
                        "Có thể bán dưới dạng “thuê CTO ảo” hoặc “thuê đội AI”"
                    ],
                    "Price": "25 – 80 triệu/tháng"
                }
            ]
        }
        with open(PACKAGES_FILE, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)
    # Đọc JSON
    with open(PACKAGES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return jsonify(data)

# Submit contact
@app.route('/submit-contact', methods=['POST'])
def submit_contact():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    org = request.form.get('organization')
    message = request.form.get('message')
    ts = datetime.utcnow().isoformat()
    if not (name and email and message):
        flash('Vui lòng điền họ tên, email và nội dung.', 'error')
        return redirect(url_for('index') + '#contact')
    # save CSV
    write_header = not CONTACTS.exists()
    with open(CONTACTS, 'a', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(['timestamp','name','email','phone','organization','message'])
        writer.writerow([ts, name, email, phone, org, message])
    # email
    subject = f'New contact from {name}'
    body = f'Name: {name}\nEmail: {email}\nPhone: {phone}\nOrg: {org}\nMessage:\n{message}\n\nTimestamp: {ts}'
    sent = send_email(subject, body, reply_to=email)
    flash('Cảm ơn! Thông tin đã gửi.' + (' Email đã được gửi.' if sent else ' (Email thông báo chưa cấu hình).'), 'success')
    return redirect(url_for('index') + '#contact')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)