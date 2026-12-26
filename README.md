## Two-email access policy (strict)

Regular-user registration and sign-in are enforced on the Flask server and are
restricted to these two email addresses only (case-insensitive, with surrounding
whitespace ignored):

- `ankitaa.patil@ritindia.edu`
- `mahadev.dige@ritindia.edu`

Every other email is rejected before registration or sign-in account lookup. The
separate administrator username/password login remains available as `admin` /
`admin`. The HTML validation is only a convenience; the server-side guard is the
actual security boundary. Legacy regular-user records outside the allowlist are
removed at application startup.

For local testing, extract this ZIP into a **new folder** named
`SchedulerX_Two_Email_Only_FINAL`, open that folder in VS Code, and run
`python app.py`. Do not launch an older extracted copy of SchedulerX.

# Re-Exam Scheduler

Flask app that builds a conflict-free re-exam timetable from an uploaded Excel
registration file (graph colouring), exporting a timetable workbook.

## Run
```
pip install -r requirements.txt
python app.py          # http://127.0.0.1:5000
```
First start creates `instance/` (account files and secret key; never commit or share it) and
the administrator account **admin / admin** (or `ADMIN_USERNAME` / `ADMIN_PASSWORD` from the
environment/`.env`). Change the default password after the first sign in
(sidebar -> *Change Password*). Set `FLASK_DEBUG=1` only for local development.

## Accounts, sign in and password recovery

Only these two RIT email addresses can create regular user accounts or sign in as regular users:

- `ankitaa.patil@ritindia.edu`
- `mahadev.dige@ritindia.edu`

Each person creates their own password during registration. There is no uppercase/lowercase/number
requirement; any non-empty password up to 128 characters is accepted. The backend saves the account
in `instance/registered_users.json` and stores only a Werkzeug password hash. Other email addresses
are rejected by the server for registration and regular-user sign-in. On startup, legacy user accounts outside this allowlist are removed and their sessions/reset links are revoked.

The administrator sign-in remains separate: enter username `admin` and password `admin` in the Sign In
tab (unless the administrator credentials were previously changed through the existing configuration).
Public registration cannot create an administrator account.

Code: `auth.py` (routes under `/auth/...`), UI in `templates/index.html`. Storage is in JSON files in
`instance/` (`admin_credentials.json`, `registered_users.json`, `active_sessions.json`, and
`password_reset_tokens.json`).

- **Register** – full name, one of the two approved emails, password, and confirmation. A registered
  email cannot be registered a second time; sign in with its saved password instead.
- **Sign in** – either an approved registered email and its chosen password, or the separate admin
  username/password above. Regular-user access is restricted by the backend before account lookup as well as in the form. The browser landing page is sent with no-cache headers, and the service-worker cache version is bumped so an older cached form cannot be reused.
- **Forgot password** – when SMTP is configured, the user enters their registered email and receives a
  single-use, time-limited reset link. New passwords follow the same no-complexity-rule policy.
- **Local recovery without SMTP** – from the project folder, the operator can create a one-time link:
  `python manage.py reset-link ankitaa.patil@ritindia.edu` (or the other approved registered email).
  The command prints the link in the terminal. Configure `SMTP_HOST`, `MAIL_FROM`, `APP_BASE_URL`, and
  the optional SMTP credentials in `.env` for email delivery.
- **Change password** – signed-in users can choose any non-empty password up to 128 characters.
  Passwords are always stored as hashes.

## Student Capacity-Based Scheduling (new)
On the generator form, below *Morning/Afternoon Papers Per Day*, set:

- **Morning Student Capacity** and **Afternoon Student Capacity** – the maximum
  number of registered students in that slot on one day.
  Must be a positive whole number (1–100000). **Blank = no student limit**, which
  keeps the original exam-count-only behaviour exactly.

Priority rules (both are hard limits):
1. **Student capacity (first)** – each slot is filled with the combination of exams
   whose unique registered-student total is as close as possible to the capacity
   without exceeding it.
2. **Exam capacity (second)** – a slot never holds more than *Papers Per Day* exams.

Details
- Student counts = unique roll numbers registered per subject in the uploaded Excel
  (a roll number repeated within a subject counts once).
- Exact dynamic-programming selection per slot; ties go to fewer exams (keeps small
  exams free for later slots), then alphabetical code, so results are deterministic.
- Conflict-free grouping (graph colouring) and year-based Morning/Afternoon placement
  are unchanged; packing is applied inside each conflict-free group.
- An exam whose own student count exceeds its slot's capacity is **not scheduled** and
  is reported in the result message (code, students, capacity). Nothing is silently dropped.
- The timetable shows each subject's student count and each slot's total.

## Tests
```
python -m unittest discover -s tests -v
```
`tests/test_auth.py` covers registration, sign in, logout, CSRF, forgot/reset password and rate limits.
`tests/test_production_email_allowlist.py` verifies that only the two approved addresses can register/sign in and that admin/admin remains available.


## Supported input formats

The upload field accepts Excel (`.xlsx`, `.xls`), PDF (`.pdf`), PNG (`.png`), and JPEG (`.jpg`, `.jpeg`) files. Excel is recommended for best accuracy. PDF and image inputs must be clear tables with subject/course code, subject/course name, and student roll-number columns. Text-based PDF tables are extracted directly; scanned PDFs and images use OCR and may need manual checking.

Install Python dependencies from this project folder:

```powershell
pip install -r requirements.txt
```

For scanned PDFs and PNG/JPEG OCR, install the **Tesseract OCR application** on Windows as well, and make sure `tesseract.exe` is available on PATH. OCR quality depends on image clarity, resolution, and table alignment. If OCR cannot identify the required columns, use the Excel version of the database for reliable scheduling.


## Draft / Final timetable title
The administrator can choose **Draft Time Table** or **Final Time Table** in the generator dashboard. The selected title is saved with the generated schedule and is applied to both PDF and Word exports. Older schedules default to Draft. Non-administrator accounts cannot publish a timetable as Final.
# SchedulerX
Re-Exam Timetable generator

## Important when replacing an older copy

Stop any running SchedulerX server with `Ctrl+C`. Extract this ZIP into a new folder, open the inner `SchedulerX-main` folder in VS Code, and run `python app.py` from that folder. Do not start an older extracted copy. If testing a hosted Render deployment, deploy this updated source to Render as well; changing a local ZIP does not update an already deployed website.
