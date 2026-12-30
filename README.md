# Automated CV Duplicate Detection System

A web-based recruitment tool that automatically identifies duplicate CVs and similar candidate profiles. Recruitment teams upload a batch of CVs, the system compares every CV with every other one using NLP and text similarity (TF-IDF and Cosine Similarity), flags potential duplicates, and lets HR review the matches and download a PDF or Excel report.

## Features

- **Multi-file upload** of PDF and DOCX CVs, with drag and drop and a preview list of the selected files
- **Text and candidate extraction**: full text, name, email and phone number from each CV
- **Duplicate detection** using TF-IDF vectors and Cosine Similarity, combined with name, email and phone matching
- **Similarity percentages** shown for every pair of CVs
- **Colour-coded flags**: red for likely duplicates, yellow for similar profiles
- **HR review workflow**: confirm a pair as a duplicate, dismiss it, or undo the decision
- **PDF report** with a summary, a colour-coded table of CV pairs and the extracted candidate details
- **Excel report** with a summary sheet, a colour-coded sheet of CV pairs (with filters) and a candidates sheet
- **Report scope**: flagged pairs only, or all pairs when "Show all pairs" is active
- **PostgreSQL storage** of candidates, scores and review decisions
- **Input handling** for unsupported file types, unreadable files and scanned PDFs without text

## How It Works

1. **Upload**: HR uploads one or more PDF or DOCX files.
2. **Extract**: text is read from each file with `pdfplumber` (PDF) or `python-docx` (DOCX).
3. **Candidate details**: regular expressions find the email and phone number, and the name is taken from the top line of the CV.
4. **Preprocess**: PDF font artifacts are removed, text is lowercased, punctuation and stopwords are dropped.
5. **Vectorize and compare**: a TF-IDF matrix is built for all CVs, and a cosine similarity score is computed for every pair.
6. **Combine signals**: the text score is combined with name, email and phone matching into one final score.
7. **Flag**: pairs are labelled according to the thresholds below.
8. **Review and report**: HR confirms or dismisses flagged pairs and downloads the report as PDF or Excel.

### Scoring

```
final_score = 0.6 x text_similarity + 0.2 x name_similarity + 0.2 x contact_match
```

| Signal | How it is measured |
|---|---|
| Text similarity | Cosine similarity of TF-IDF vectors (0 to 100%) |
| Name similarity | Fuzzy match with `rapidfuzz`, so "K. Perera" matches "Kasun Perera" |
| Contact match | 100% if the email or phone number is identical (phones are compared by their last 9 digits, so `+94 77 123 4567` equals `077 123 4567`) |

An exact email match always raises the pair to at least the duplicate threshold, because the same email address almost certainly means the same person.

| Final score | Flag |
|---|---|
| 85% and above | Likely duplicate (red) |
| 60% to 84% | Similar (yellow) |
| Below 60% | Not flagged |

The weights and thresholds are constants at the top of `app/matching.py` and can be tuned.

## Tech Stack

| Part | Technology |
|---|---|
| Language | Python 3 |
| Web framework | Flask (Jinja2 templates) |
| Database | PostgreSQL, accessed through Flask-SQLAlchemy and psycopg2 |
| PDF extraction | pdfplumber |
| DOCX extraction | python-docx |
| Similarity | scikit-learn (`TfidfVectorizer`, `cosine_similarity`) |
| Fuzzy name matching | rapidfuzz |
| PDF reports | reportlab |
| Excel reports | openpyxl |
| Configuration | python-dotenv |
| Frontend | HTML, CSS, JavaScript, Bootstrap 5 |

## Project Structure

```
Automated-CV-Duplicate-Detection-System/
├── app/
│   ├── __init__.py          # Flask app factory and configuration
│   ├── models.py            # Database models (Candidate, MatchResult)
│   ├── routes.py            # Upload, results, review and report routes
│   ├── extract.py           # Text and candidate detail extraction
│   ├── similarity.py        # Preprocessing, TF-IDF and cosine similarity
│   ├── matching.py          # Combined scoring and flag labels
│   ├── reports.py           # PDF and Excel report generation
│   └── templates/
│       ├── base.html        # Shared layout
│       ├── upload.html      # Upload page
│       └── results.html     # Results, review and report download page
├── sample_cvs/              # Sample CVs for testing
├── uploads/                 # Uploaded files (not tracked by Git)
├── run_similarity_test.py   # Command-line test of the matching engine
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python 3.10 or newer
- PostgreSQL and pgAdmin
- Git

### Setup

```powershell
# 1. Clone the repository
git clone https://github.com/KaumineeGunasekara/Automated-CV-Duplicate-Detection-System.git
cd Automated-CV-Duplicate-Detection-System

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install the dependencies
pip install -r requirements.txt
```

### Database

1. Open pgAdmin, connect to your PostgreSQL server, and create a database named `cv_duplicates`.
2. Generate a secret key:

   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. Create a `.env` file in the project root:

   ```
   DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/cv_duplicates
   SECRET_KEY=paste-the-generated-key-here
   ```

The tables (`candidates` and `match_results`) are created automatically the first time the app starts. The `.env` file is listed in `.gitignore`, so your credentials are never committed.

## Running the Application

```powershell
venv\Scripts\activate
flask --app app run --debug
```

Open http://127.0.0.1:5000 in your browser.

## Usage

1. **Upload**: drag and drop CVs onto the upload area, or click to browse, then press the upload button.
2. **Check the results**: the results page shows how many CVs were uploaded and how many likely duplicate and similar pairs were found. Each row lists the text, name, email, phone and final scores.
3. **Review**: press **Duplicate** to confirm a pair or **Not duplicate** to dismiss it. **Undo** resets the decision.
4. **Show all pairs**: switch the table to include pairs that were not flagged.
5. **Download the report**: open the **Download report** menu and choose **PDF** or **Excel**. The report contains both CV names, all scores, the flag and the review status. It covers the pairs currently shown on the page.
6. **Start over**: **Clear all** on the upload page removes every CV and result.

## Reports

| Format | Contents |
|---|---|
| PDF | Title banner, summary cards (CVs uploaded, likely duplicate pairs, similar pairs), a colour-coded table of CV pairs, the extracted candidate details and page numbers |
| Excel (.xlsx) | **Summary** sheet with live counts, **CV Pairs** sheet with colour-coded rows, percentage formatting, filters and a frozen header, and a **Candidates** sheet |

## Routes

| Route | Method | Purpose |
|---|---|---|
| `/` | GET | Upload page |
| `/upload` | POST | Receive CVs, extract data, compare and save |
| `/results` | GET | Flagged pairs (`?all=1` shows every pair) |
| `/review/<id>/<status>` | POST | Save an HR decision (`confirmed`, `dismissed`, `pending`) |
| `/report` | GET | Download the report (`?format=pdf` or `?format=xlsx`, and `?all=1` to include every pair) |
| `/clear` | POST | Delete all CVs and results |

## Database Schema

**candidates**: one row per uploaded CV

| Column | Description |
|---|---|
| `id` | Primary key |
| `filename` | Original file name |
| `stored_name` | Unique name used on disk |
| `name`, `email`, `phone` | Extracted candidate details |
| `text` | Full extracted text |
| `uploaded_at` | Upload time |

**match_results**: one row per pair of CVs

| Column | Description |
|---|---|
| `id` | Primary key |
| `candidate_a_id`, `candidate_b_id` | Foreign keys to `candidates` (unique as a pair) |
| `text_score`, `name_score` | Similarity scores (0 to 100) |
| `email_match`, `phone_match` | Whether the contact details are identical |
| `final_score` | Combined score |
| `label` | Likely duplicate, Similar or Not flagged |
| `review_status` | pending, confirmed or dismissed |

## Sample Data and Testing

The `sample_cvs/` folder holds 12 sample CVs that cover the main cases:

| Case | Example |
|---|---|
| Exact copy in another format | `kasun_perera_cv.docx` and `kasun_perera_cv_copy.pdf` |
| Edited version of the same CV | `K_Perera_resume_v2.docx` (shortened name, new phone format, changed skills) |
| Rewritten and reordered CV | `nimali_fernando_cv.pdf` and `nimali_fernando_updated.docx` |
| Similar profile, different person | Kasun Perera and Ruwan Gunawardena (both Python developers) |
| Similar profile, different person | Nimali Fernando and Chamara Dissanayake (both data analysts) |

Uploading all 12 CVs produces 4 likely duplicate pairs (about 100%, 96%, 95% and 95%). Every other pair, including the look-alike candidates, scores below 35%.

To test the matching engine without the web interface:

```powershell
python run_similarity_test.py
```

### Input handling

- Files that are not PDF or DOCX are skipped with a warning.
- Corrupt files and files with almost no readable text (for example scanned PDFs) are skipped with a warning.
- PDF font artifacts such as `(cid:127)` are removed before comparison so they do not inflate similarity scores.
- Control characters in CV text are removed before it is written to a report, and CV text is stored as plain text in the Excel file, so it can never run as a spreadsheet formula.

## Limitations and Future Work

- **Scanned PDFs** contain no text layer and are skipped. OCR (for example Tesseract) could support them.
- **The candidate name** is taken from the first line of the CV, which may be wrong for unusual layouts. spaCy named entity recognition would be more robust.
- **Skills, education and experience** are compared as part of the full text but are not extracted as separate fields.
- **Semantic similarity** with sentence embeddings could catch heavily rewritten CVs that TF-IDF misses.
- **Non-Latin names** (for example Sinhala or Tamil) may not display correctly in the PDF report, because it uses a standard built-in PDF font. Embedding a Unicode font would fix this.
- **User accounts and roles** are not implemented, so anyone with access to the app can review and clear data.

## Author

Kauminee Gunasekara