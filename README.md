# Domain Admin UI

Simple Streamlit-based admin UI for managing domain registrations.

## Features

- **Auth protected** - Simple username/password login
- **Edit domains** - Update phone, GTM ID, email, company name, template style
- **Bulk update** - Apply GTM ID or phone to all domains at once
- **Filter by industry** - Update domains for specific industries
- **Add new domains** - Register new domains

## Setup

```bash
cd admin-ui

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure .env (already created with defaults)
# Edit .env to change admin credentials
```

## Run

```bash
# Activate venv if not already
source venv/bin/activate

# Run Streamlit
streamlit run app.py
```

Opens at http://localhost:8501

## Default Login

- Username: `admin`
- Password: `admin123`

**Change these in `.env` for production!**

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DATASTORE_URL | Datastore API URL | http://192.168.3.116/api/v1 |
| DATASTORE_API_KEY | API key for datastore | (required) |
| ADMIN_USERNAME | Admin login username | admin |
| ADMIN_PASSWORD | Admin login password | admin123 |
