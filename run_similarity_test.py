from pathlib import Path
from app.extract import extract_text, extract_info
from app.similarity import similarity_matrix

files = [f for f in Path("sample_cvs").iterdir() if f.suffix.lower() in (".pdf", ".docx")]
texts = [extract_text(f) for f in files]
matrix = similarity_matrix(texts)

for i in range(len(files)):
    for j in range(i + 1, len(files)):
        score = matrix[i][j] * 100
        if score >= 60:
            print(f"{files[i].name}  <->  {files[j].name}: {score:.1f}%")