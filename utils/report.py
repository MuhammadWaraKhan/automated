import base64
import webbrowser
from datetime import datetime
from pathlib import Path

REPORTS_DIR = Path("reports")


def _mask_email(email: str) -> str:
    if "@" not in email:
        return email
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        masked_local = local[0] + "*"
    else:
        masked_local = local[0] + "*" * (len(local) - 2) + local[-1]
    return f"{masked_local}@{domain}"


def _encode_screenshot(screenshot_path: Path) -> str:
    image_data = screenshot_path.read_bytes()
    return base64.b64encode(image_data).decode("utf-8")


def generate_login_report(
    test_name: str,
    status: str,
    base_url: str,
    email: str,
    screenshot_path: Path,
    duration_seconds: float,
    report_dir: Path,
    page_url: str = "",
    browser: str = "Google Chrome",
    environment: str = "Development",
) -> Path:
    timestamp = datetime.now()
    report_id = report_dir.name.replace("login_", "")
    report_path = report_dir / "report.html"

    status_upper = status.upper()
    is_passed = status_upper == "PASSED"
    status_color = "#059669" if is_passed else "#dc2626"
    status_bg = "#ecfdf5" if is_passed else "#fef2f2"
    screenshot_b64 = _encode_screenshot(screenshot_path)
    screenshot_filename = screenshot_path.name

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>3PL Next — Login Test Report | {status_upper}</title>
  <style>
    :root {{
      --primary: #1e3a5f;
      --primary-light: #2d5a87;
      --accent: #0ea5e9;
      --text: #1f2937;
      --text-muted: #6b7280;
      --border: #e5e7eb;
      --bg: #f8fafc;
      --card: #ffffff;
      --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.07), 0 2px 4px -2px rgb(0 0 0 / 0.05);
      --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.08), 0 4px 6px -4px rgb(0 0 0 / 0.05);
    }}

    * {{ margin: 0; padding: 0; box-sizing: border-box; }}

    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      min-height: 100vh;
    }}

    .header {{
      background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%);
      color: white;
      padding: 2rem 2.5rem;
      box-shadow: var(--shadow-lg);
    }}

    .header-inner {{
      max-width: 1100px;
      margin: 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 1rem;
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 1rem;
    }}

    .brand-icon {{
      width: 48px;
      height: 48px;
      background: rgba(255,255,255,0.15);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1.5rem;
      font-weight: 700;
    }}

    .brand h1 {{
      font-size: 1.5rem;
      font-weight: 700;
      letter-spacing: -0.02em;
    }}

    .brand p {{
      font-size: 0.875rem;
      opacity: 0.85;
      margin-top: 0.15rem;
    }}

    .status-badge {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.625rem 1.25rem;
      border-radius: 9999px;
      font-weight: 700;
      font-size: 0.875rem;
      letter-spacing: 0.05em;
      background: {status_bg};
      color: {status_color};
      border: 2px solid {status_color};
    }}

    .status-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: {status_color};
      animation: pulse 2s infinite;
    }}

    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.5; }}
    }}

    .container {{
      max-width: 1100px;
      margin: 0 auto;
      padding: 2rem 2.5rem 3rem;
    }}

    .summary-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 1rem;
      margin-bottom: 2rem;
    }}

    .summary-card {{
      background: var(--card);
      border-radius: 12px;
      padding: 1.25rem;
      box-shadow: var(--shadow);
      border: 1px solid var(--border);
    }}

    .summary-card label {{
      display: block;
      font-size: 0.75rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
      margin-bottom: 0.35rem;
    }}

    .summary-card span {{
      font-size: 1rem;
      font-weight: 600;
      color: var(--text);
      word-break: break-all;
    }}

    .section {{
      background: var(--card);
      border-radius: 12px;
      box-shadow: var(--shadow);
      border: 1px solid var(--border);
      margin-bottom: 2rem;
      overflow: hidden;
    }}

    .section-header {{
      padding: 1rem 1.5rem;
      background: #f1f5f9;
      border-bottom: 1px solid var(--border);
      font-weight: 700;
      font-size: 0.9375rem;
      color: var(--primary);
    }}

    .section-body {{
      padding: 1.5rem;
    }}

    table.details {{
      width: 100%;
      border-collapse: collapse;
    }}

    table.details tr {{
      border-bottom: 1px solid var(--border);
    }}

    table.details tr:last-child {{
      border-bottom: none;
    }}

    table.details td {{
      padding: 0.875rem 0;
      vertical-align: top;
    }}

    table.details td:first-child {{
      width: 180px;
      font-weight: 600;
      color: var(--text-muted);
      font-size: 0.875rem;
    }}

    table.details td:last-child {{
      font-size: 0.9375rem;
      color: var(--text);
    }}

    .screenshot-wrapper {{
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      background: #f1f5f9;
    }}

    .screenshot-wrapper img {{
      display: block;
      width: 100%;
      height: auto;
    }}

    .screenshot-caption {{
      padding: 0.75rem 1rem;
      font-size: 0.8125rem;
      color: var(--text-muted);
      background: #f8fafc;
      border-top: 1px solid var(--border);
    }}

    .footer {{
      text-align: center;
      padding: 1.5rem;
      font-size: 0.8125rem;
      color: var(--text-muted);
      border-top: 1px solid var(--border);
      margin-top: 1rem;
    }}

    .footer strong {{
      color: var(--primary);
    }}

    @media print {{
      body {{ background: white; }}
      .header {{ print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
      .section {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <header class="header">
    <div class="header-inner">
      <div class="brand">
        <div class="brand-icon">3PL</div>
        <div>
          <h1>3PL Next QA Automation</h1>
          <p>Login Flow — Test Execution Report</p>
        </div>
      </div>
      <div class="status-badge">
        <span class="status-dot"></span>
        {status_upper}
      </div>
    </div>
  </header>

  <main class="container">
    <div class="summary-grid">
      <div class="summary-card">
        <label>Test Case</label>
        <span>{test_name}</span>
      </div>
      <div class="summary-card">
        <label>Environment</label>
        <span>{environment}</span>
      </div>
      <div class="summary-card">
        <label>Duration</label>
        <span>{duration_seconds:.2f}s</span>
      </div>
      <div class="summary-card">
        <label>Executed At</label>
        <span>{timestamp.strftime("%b %d, %Y · %I:%M:%S %p")}</span>
      </div>
    </div>

    <section class="section">
      <div class="section-header">Test Details</div>
      <div class="section-body">
        <table class="details">
          <tr>
            <td>Application URL</td>
            <td><a href="{base_url}" target="_blank">{base_url}</a></td>
          </tr>
          <tr>
            <td>Post-Login URL</td>
            <td>{page_url or "—"}</td>
          </tr>
          <tr>
            <td>Test Account</td>
            <td>{_mask_email(email)}</td>
          </tr>
          <tr>
            <td>Browser</td>
            <td>{browser}</td>
          </tr>
          <tr>
            <td>Result</td>
            <td style="color: {status_color}; font-weight: 700;">Login successful — user authenticated and redirected</td>
          </tr>
          <tr>
            <td>Report ID</td>
            <td>login_{report_id}</td>
          </tr>
        </table>
      </div>
    </section>

    <section class="section">
      <div class="section-header">Evidence — Post-Login Screenshot</div>
      <div class="section-body">
        <div class="screenshot-wrapper">
          <img src="data:image/png;base64,{screenshot_b64}" alt="Post-login screenshot">
          <div class="screenshot-caption">
            Captured immediately after successful login · {screenshot_filename}
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    Generated by <strong>3PL Automation Framework</strong> · Playwright + pytest<br>
    Report ID: login_{report_id}
  </footer>
</body>
</html>"""

    report_path.write_text(html, encoding="utf-8")
    return report_path


def open_report(report_path: Path) -> None:
    webbrowser.open(report_path.resolve().as_uri())
