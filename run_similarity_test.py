from pathlib import Path
from app.extract import extract_text, extract_info
from app.matching import compare_all

records = []
for f in sorted(Path("sample_cvs").iterdir()):
    if f.suffix.lower() not in (".pdf", ".docx"):
        continue
    text = extract_text(f)
    if len(text.strip()) < 50:
        print(f"SKIPPED {f.name}: too little text")
        continue
    records.append({"file": f.name, "text": text, **extract_info(text)})

print(f"{'Final':>6} {'Text':>6} {'Name':>6}  Email Phone  Label             Files")
for r in compare_all(records):
    if r["final"] >= 40:
        print(f"{r['final']:5.1f}% {r['text']:5.1f}% {r['name']:5.1f}%  "
              f"{'yes' if r['email'] else 'no ':<5} {'yes' if r['phone'] else 'no ':<5}  "
              f"{r['label']:<16}  {r['a']} <-> {r['b']}")