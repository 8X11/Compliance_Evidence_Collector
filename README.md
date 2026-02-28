# Compliance Evidence Collector

A simple tool that helps you collect and organize compliance evidence for audits like SOC2 and ISO 27001.

## What It Does

- **Collects Evidence**: Automatically gathers information from your systems
- **Tracks Compliance**: Shows how ready you are for audits
- **Creates Reports**: Generates professional compliance reports
- **Easy to Use**: Simple web interface - no complex setup needed

## Quick Start (Docker - Recommended)

1. **Download the code**
   ```bash
   git clone <repository>
   cd compliance-evidence-collector
   ```

2. **Start the application**
   ```bash
   docker compose up -d
   ```

3. **Open your browser**
   - Go to: http://localhost:5000
   - Login with: `admin` / `admin`

That's it! The app sets up everything automatically.

## Manual Setup (Without Docker)

1. **Install Python and run**
   ```bash
   pip install -r requirements.txt
   python app.py
   ```

2. **Open your browser**
   - Go to: http://localhost:5000
   - Login with: `admin` / `admin`

## How to Use

1. **Login** with your credentials
2. **Run Collectors** - Click buttons to gather evidence from your systems
3. **View Results** - See all collected evidence in one place
4. **Select Evidence** - Choose specific items for your reports
5. **Generate Reports** - Create professional compliance documents

## What Collectors Do

- **Database Backup**: Checks your database backup status
- **Access Logs**: Shows who accessed your systems
- **System Audit**: Collects system information
- **Test Collector**: For testing and validation

## Reports You Can Create

- **HTML Reports**: Professional-looking documents for stakeholders
- **JSON Reports**: Data files for other systems
- **Custom Reports**: Include only the evidence you select

## Adding Your Own Collectors

Want to collect something else? Just add a Python file in the `collectors/` folder:

```python
def collect():
    return {
        "status": "success",
        "data": "your evidence here"
    }
```

## What's Included

- **Web Interface**: Clean, easy-to-use dashboard
- **Database**: Stores all your evidence safely
- **Security**: Simple login protection
- **Reports**: Professional compliance documents
- **Docker Support**: One-command setup

## Need Help?

**Login Issues:**
- Default login: `admin` / `admin`
- Change credentials in the `.env` file

**Docker Problems:**
- Make sure Docker is installed
- Try `docker compose down -v` then `docker compose up -d`

**General Issues:**
- Check the application logs
- Make sure port 5000 is available

## Why This Matters

Compliance audits can be stressful. This tool makes it easier to:
- Keep track of your evidence
- Show auditors you're prepared
- Generate professional reports quickly
- Stay organized and ready for reviews

## License

MIT License
