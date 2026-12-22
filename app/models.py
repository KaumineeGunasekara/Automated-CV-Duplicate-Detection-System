from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Candidate(db.Model):
    __tablename__ = "candidates"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)      # original file name
    stored_name = db.Column(db.String(255), nullable=False)   # unique name on disk
    name = db.Column(db.String(255), default="")
    email = db.Column(db.String(255), default="")
    phone = db.Column(db.String(50), default="")
    text = db.Column(db.Text, nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class MatchResult(db.Model):
    __tablename__ = "match_results"
    __table_args__ = (db.UniqueConstraint("candidate_a_id", "candidate_b_id"),)

    id = db.Column(db.Integer, primary_key=True)
    candidate_a_id = db.Column(db.Integer, db.ForeignKey("candidates.id"), nullable=False)
    candidate_b_id = db.Column(db.Integer, db.ForeignKey("candidates.id"), nullable=False)
    text_score = db.Column(db.Float, default=0.0)
    name_score = db.Column(db.Float, default=0.0)
    email_match = db.Column(db.Boolean, default=False)
    phone_match = db.Column(db.Boolean, default=False)
    final_score = db.Column(db.Float, default=0.0)
    label = db.Column(db.String(30), default="Not flagged")
    review_status = db.Column(db.String(20), default="pending")  # pending / confirmed / dismissed

    candidate_a = db.relationship("Candidate", foreign_keys=[candidate_a_id])
    candidate_b = db.relationship("Candidate", foreign_keys=[candidate_b_id])