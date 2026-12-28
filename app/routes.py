import uuid
from pathlib import Path
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename
from .extract import extract_text, extract_info
from .matching import compare_all
from .models import db, Candidate, MatchResult

bp = Blueprint("main", __name__)
ALLOWED = {".pdf", ".docx"}


def run_comparison():
    """Compare every stored CV with every other one and save the scores.
    Existing pairs keep their review status; new pairs start as 'pending'."""
    candidates = Candidate.query.order_by(Candidate.id).all()
    if len(candidates) < 2:
        return
    records = [{"id": c.id, "file": c.filename, "name": c.name, "email": c.email,
                "phone": c.phone, "text": c.text} for c in candidates]
    existing = {(m.candidate_a_id, m.candidate_b_id): m for m in MatchResult.query.all()}
    for r in compare_all(records):
        m = existing.get((r["a_id"], r["b_id"]))
        if m is None:
            m = MatchResult(candidate_a_id=r["a_id"], candidate_b_id=r["b_id"])
            db.session.add(m)
        m.text_score, m.name_score = r["text"], r["name"]
        m.email_match, m.phone_match = r["email"], r["phone"]
        m.final_score, m.label = r["final"], r["label"]
    db.session.commit()


@bp.route("/")
def index():
    return render_template("upload.html", count=Candidate.query.count())


@bp.route("/upload", methods=["POST"])
def upload():
    files = [f for f in request.files.getlist("cvs") if f and f.filename]
    if not files:
        flash("Please choose at least one CV file.", "warning")
        return redirect(url_for("main.index"))

    folder = Path(current_app.config["UPLOAD_FOLDER"])
    folder.mkdir(exist_ok=True)
    added, skipped = 0, []

    for f in files:
        original = secure_filename(f.filename) or "cv"
        ext = Path(original).suffix.lower()
        if ext not in ALLOWED:
            skipped.append(f"{f.filename} (only PDF and DOCX are supported)")
            continue
        stored = f"{uuid.uuid4().hex}{ext}"
        path = folder / stored
        f.save(path)
        try:
            text = extract_text(path)
        except Exception:
            path.unlink(missing_ok=True)
            skipped.append(f"{f.filename} (the file could not be read)")
            continue
        if len(text.strip()) < 50:
            path.unlink(missing_ok=True)
            skipped.append(f"{f.filename} (no readable text, possibly a scanned PDF)")
            continue
        db.session.add(Candidate(filename=original, stored_name=stored, text=text, **extract_info(text)))
        added += 1

    db.session.commit()
    run_comparison()

    if added:
        flash(f"{added} CV(s) uploaded and compared.", "success")
    if skipped:
        flash("Skipped: " + "; ".join(skipped), "warning")
    return redirect(url_for("main.results"))


@bp.route("/results")
def results():
    show_all = request.args.get("all") == "1"
    query = MatchResult.query
    if not show_all:
        query = query.filter(MatchResult.label != "Not flagged")
    matches = query.order_by(MatchResult.final_score.desc()).all()
    return render_template(
        "results.html",
        matches=matches,
        show_all=show_all,
        candidates=Candidate.query.order_by(Candidate.id).all(),
        n_duplicates=MatchResult.query.filter_by(label="Likely duplicate").count(),
        n_similar=MatchResult.query.filter_by(label="Similar").count(),
    )


@bp.route("/clear", methods=["POST"])
def clear():
    folder = Path(current_app.config["UPLOAD_FOLDER"])
    for c in Candidate.query.all():
        (folder / c.stored_name).unlink(missing_ok=True)
    MatchResult.query.delete()
    Candidate.query.delete()
    db.session.commit()
    flash("All CVs and results were removed.", "info")
    return redirect(url_for("main.index"))