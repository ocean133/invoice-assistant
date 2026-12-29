import os, sqlite3, re
from decimal import Decimal, InvalidOperation
from flask import Flask, request, render_template, redirect, url_for, abort
from pypdf import PdfReader
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
app.config['DATABASE'] = os.environ.get('INVOICE_DB', 'invoices.db')

def connect():
    db = sqlite3.connect(app.config['DATABASE']); db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, vendor TEXT, number TEXT, date TEXT, amount TEXT, status TEXT, issues TEXT)')

def extract(text):
    patterns = {'vendor': r'^Vendor:\s*([^\n]+)', 'number': r'^Invoice\s*(?:Number|#):\s*([^\n]+)', 'date': r'^Date:\s*([^\n]+)', 'amount': r'^(?:Grand Total|Total Due|Total):\s*\$?([\d,.]+)'}
    return {k: (m.group(1).strip() if (m := re.search(p, text, re.I | re.M)) else '') for k,p in patterns.items()}

def validate(data):
    issues = [f'Missing {k}' for k in ('vendor','number','date') if not data.get(k)]
    try:
        amount = Decimal(str(data.get('amount','')).replace(',',''))
        if not amount.is_finite() or amount <= 0: raise ValueError()
    except (InvalidOperation, ValueError): issues.append('Amount must be positive and numeric')
    return issues

@app.get('/')
def index():
    init_db()
    with connect() as db: rows = db.execute('SELECT * FROM invoices ORDER BY id DESC').fetchall()
    return render_template('index.html', rows=rows)

@app.post('/upload')
def upload():
    file = request.files.get('invoice')
    if not file or not file.filename.lower().endswith('.pdf'): abort(400, 'Select a PDF file')
    try:
        reader = PdfReader(file.stream)
        if len(reader.pages) > 30: abort(400, 'Maximum 30 pages')
        text = '\n'.join(p.extract_text() or '' for p in reader.pages)
    except Exception: abort(400, 'Unable to read PDF')
    data = extract(text); issues = validate(data)
    init_db()
    with connect() as db:
        db.execute('INSERT INTO invoices(vendor,number,date,amount,status,issues) VALUES(?,?,?,?,?,?)', (*[data[k] for k in ('vendor','number','date','amount')], 'Needs review' if issues else 'Pending', '; '.join(issues)))
    return redirect(url_for('index'))

@app.post('/decision/<int:id>')
def decision(id):
    status = request.form.get('status')
    if status not in ('Approved','Rejected'): abort(400)
    with connect() as db:
        row = db.execute('SELECT * FROM invoices WHERE id=?',(id,)).fetchone()
        if row is None: abort(404)
        if row['status'] not in ('Pending','Needs review') or (status == 'Approved' and row['issues']): abort(409)
        db.execute('UPDATE invoices SET status=? WHERE id=?',(status,id))
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db(); app.run()
