# Invoice Assistant
A local Flask prototype for extracting structured fields from text-based PDF invoices and routing them through a human approval workflow.

## Run locally (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000 and upload `sample_invoice.pdf`.

## Architecture
PDF upload → pypdf text extraction → regular-expression field extraction → validation → SQLite → Flask review dashboard.

Valid invoices enter Pending; incomplete invoices enter Needs review and cannot be approved. Reviewers can approve or reject eligible invoices. Decisions persist locally.

## Tests
```powershell
.\venv\Scripts\python.exe -m pytest
```

## Limitations
This is a local demonstration, not a production finance system. Extraction supports labeled text PDFs, not OCR or arbitrary layouts. No AI model, authentication, CSRF protection, duplicate detection, or correction workflow is implemented. Use synthetic invoices only. No deployment or accuracy benchmark is claimed.
## Application Demo

![Invoice Assistant Dashboard](demo.png)

The dashboard demonstrates PDF invoice extraction,
structured data review, and approval and rejection workflows.

## Testing

All three automated pytest tests passed locally.
