# Automated CV Duplicate Detection System

A web-based recruitment tool that automatically identifies duplicate CVs and similar candidate profiles. It helps HR and recruitment teams avoid processing the same candidate more than once by comparing uploaded CVs with NLP and text similarity techniques.

## Features

- Upload multiple CVs at once (PDF and DOCX)
- Extract text and candidate details (name, email, phone) from each CV
- Compare CVs using **TF-IDF** and **Cosine Similarity**
- Boost accuracy with exact email/phone matching and fuzzy name matching
- Display similarity percentages between every pair of CVs
- Flag potential duplicates for HR review (confirm or dismiss)
- Download a report of duplicate and similar candidate profiles (CSV)

## How It Works

1. **Upload**: the user uploads one or more PDF/DOCX files.
2. **Extract**: raw text is pulled from each file (`pdfplumber`, `python-docx`).
3. **Candidate info**: regex finds email and phone; the name is taken from the top of the CV.
4. **Preprocess**: lowercase, remove punctuation and stopwords.
5. **Vectorize**: build a TF-IDF matrix of all CVs.
6. **Compare**: compute the cosine similarity matrix.
7. **Score**: combine text similarity with email/phone and name matching:

   ```
   final_score = 0.6 * text_similarity + 0.2 * name_match + 0.2 * email_phone_match
   ```

8. **Flag**: pairs above the thresholds are flagged for review.

| Final score | Label |
|---|---|
| 85% and above | Likely duplicate |
| 60% to 84% | Similar profile |
| Below 60% | Not flagged |

## Tech Stack

| Part | Technology |
|---|---|
| Language | Python 3 |
| Web framework | Flask |
| Database | PostgreSQL (managed with pgAdmin) |
| ORM | Flask-SQLAlchemy |
| PDF extraction | pdfplumber |
| DOCX extraction | python-docx |
| NLP / similarity | scikit-learn, NLTK |
| Fuzzy matching | rapidfuzz |
| Reports | pandas (CSV) |
| Frontend | HTML, CSS, Bootstrap |

## Project Structure

```
Automated-CV-Duplicate-Detection-System/
├── app/
│   ├── __init__.py        # Flask app setup
│   ├── extract.py         # Text and candidate info extraction
│   ├── similarity.py      # Preprocessing, TF-IDF, cosine similarity
│   ├── models.py          # Database models
│   └── templates/         # HTML pages
├── sample_cvs/            # Sample CVs for testing
├── uploads/               # Uploaded CVs (not tracked by Git)
├── run_similarity_test.py # Standalone similarity test script
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python 3.9 or newer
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

# 3. Install dependencies
pip install -r requirements.txt
```

### Database

1. Open pgAdmin and create a database named `cv_duplicates`.
2. Create a `.env` file in the project root:

   ```
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/cv_duplicates
   SECRET_KEY=change-this-to-a-random-string
   ```

## Usage

### Test the similarity engine

Put some CVs in `sample_cvs/` (include a few deliberate duplicates), then run:

```powershell
python run_similarity_test.py
```

It prints every pair of CVs scoring 60% or higher.

### Run the web app

```powershell
flask --app app run --debug
```

Then open http://127.0.0.1:5000 in your browser.

## Testing

Test with a set of CVs that includes:

- The same CV saved in different formats (PDF and DOCX)
- A CV with small edits
- The same person with a different layout
- Completely different candidates

Measure precision and recall at different thresholds to choose the best cut-off.

## Edge Cases Handled

- Unsupported file types
- Empty files
- Scanned (image-only) PDFs with no extractable text

## Project Status

- [x] Project setup and repository structure
- [x] Text extraction (PDF, DOCX)
- [x] TF-IDF and cosine similarity engine
- [ ] Combined scoring (email, phone, name)
- [ ] Flask upload interface
- [ ] PostgreSQL storage
- [ ] Review actions (confirm / dismiss)
- [ ] CSV report download
- [ ] Testing and threshold tuning

## Author

Kauminee Gunasekara

## License

This project was developed as an individual academic project.