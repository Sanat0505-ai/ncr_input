# Digital NCR Streamlit Input App

## Files
- `app.py`: Streamlit NCR entry form
- `requirements.txt`: dependencies

## Run locally
```bash
pip install -r requirements.txt
```
Set `DATABASE_URL` to your Neon PostgreSQL connection string (include `sslmode=require`).

Windows PowerShell:
```powershell
$env:DATABASE_URL="postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
streamlit run app.py
```

macOS/Linux:
```bash
export DATABASE_URL="postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Upload `app.py` and `requirements.txt` to a GitHub repository.
2. Deploy the repository at https://share.streamlit.io/
3. Open app Settings → Secrets and add:
```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
```
4. Save and reboot the app.

## Database expectation
The app inserts into an existing `ncr_records` table using the 32 column names in `app.py`.
`quantity`, `total_affected_bundle`, and `penalty_amount` are treated as text to retain blank text values. `man_days` and `cost_of_quality` are numeric; `show_record` is boolean.

The app's NCR number suggestion is convenient for a prototype, but simultaneous users could receive the same suggestion. Use a database sequence or transaction-safe number generator before production deployment.

This starter version does not yet upload photos/documents. Add company-approved object storage before enabling attachments.
Never commit database credentials to GitHub. Use dummy data until company IT/security approves the hosting and data handling.
