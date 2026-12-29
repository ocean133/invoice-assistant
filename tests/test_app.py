from app import extract, validate, app, init_db, connect

def test_extract():
    assert extract('Vendor: Acme\nInvoice Number: A1\nDate: 2026-12-29\nTotal: $120.50')['amount'] == '120.50'

def test_validation():
    assert validate(dict(vendor='Acme',number='A1',date='2026-12-29',amount='120')) == []
    assert validate(dict(vendor='Acme',number='A1',date='2026-12-29',amount='0'))

def test_workflow(tmp_path):
    app.config.update(TESTING=True,DATABASE=str(tmp_path/'test.db'))
    init_db()
    with connect() as db: db.execute("INSERT INTO invoices(status,issues) VALUES('Pending','')")
    client=app.test_client()
    assert client.get('/').status_code == 200
    assert client.post('/decision/1',data={'status':'Approved'}).status_code == 302
    with connect() as db: assert db.execute('SELECT status FROM invoices').fetchone()[0]=='Approved'
