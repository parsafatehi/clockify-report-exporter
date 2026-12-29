# Clockify Report Exporter

> Export Clockify detailed reports to CSV/Excel — even on the free plan.

A lightweight browser-based tool that lets you export your Clockify time tracking reports to CSV or Excel format.

---

## Features

- **Export to CSV & Excel** — Download your report data in both formats
- **Select Columns** — Choose exactly which columns you want to export
- **Drag & Drop Reorder** — Arrange columns in any order you like
- **Custom Labels** — Rename column headers to whatever you need
- **Local Storage** — Your column settings and labels are saved automatically
- **Date/Time Split** — Start and end dates are separated from times
- **Live Preview** — See your data in a table before downloading
- **Totals Summary** — View summary statistics alongside your data
- **Works Offline** — Everything runs in your browser, no server required

---

## How to Use

### Step 1: Generate Your Report in Clockify

1. Go to [Clockify Reports](https://app.clockify.me/reports/detailed)
2. Apply your desired filters (date range, projects, clients, etc.)
3. Increase the page size if needed. Even `&pageSize=500` may cover only part of a large report.
4. Open Developer Tools (`F12` → Network tab)
5. Find the request to: `https://app.clockify.me/report/workspaces/*/async/reports/detailed/*`
6. Copy the JSON response

### Step 2: Paste & Export

1. Open the `Clockify_Exporter.html` file in your browser
2. Paste the JSON into the textarea
3. Click **"Apply & Preview"**
4. Select/deselect columns as needed
5. Drag the handle (**⠿**) to reorder columns
6. Click **CSV** or **Excel** to download

---

## Installation

Just download the `Clockify_Exporter.html` file and open it in your browser. No installation, no dependencies, no API keys.

```bash
git clone https://github.com/parsafatehi/clockify-report-exporter.git
```

---

## How It Works

1. Clockify's detailed report endpoint returns data in JSON format
2. The tool parses this JSON and flattens the nested structure
3. Date/time fields are split into separate columns
4. You can customize columns, labels, and order
5. Data is exported as CSV or Excel-compatible XLS

---

## Important Notes

- The tool reads the JSON response from Clockify's API — you need to copy it manually from the browser's Network tab
- When a single report total gives an entry count, the exporter compares it with the loaded rows. If the counts differ, check the report filters and pagination or use smaller date ranges. Select **Export only the loaded rows** to download a partial report intentionally.
- If the count is missing, invalid, or ambiguous, the exporter shows a notice and leaves downloads available for nonempty reports. It cannot fetch missing pages or detect duplicate entries from counts alone.
- Everything runs client-side; no data is sent to any server
- Column settings and labels are stored in your browser's localStorage

---

## Contributing

Run the offline browser tests from the repository root (Python and Playwright are only needed for testing):

```bash
python -m pip install playwright
python -m playwright install chromium
python -m unittest discover -s tests -v
```

Contributions are welcome! Feel free to:

- Report bugs
- Suggest new features
- Submit pull requests

---

## Acknowledgments

Built for the Clockify community who need export functionality on the free plan.

---

## Contact

For issues or questions, please open an issue on GitHub.

---