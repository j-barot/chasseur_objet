from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from decimal import Decimal
db = SQLAlchemy()

class Hunter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    commission_rate = db.Column(db.Numeric(5,4), default=Decimal("0.10"))  # e.g., 0.10 = 10%

class Visit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hunter_id = db.Column(db.Integer, db.ForeignKey("hunter.id"))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    visitor_ip = db.Column(db.String(50))
    target_url = db.Column(db.String(200))

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hunter_id = db.Column(db.Integer, db.ForeignKey("hunter.id"))
    order_id = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    amount = db.Column(db.Numeric(12,2))
    currency = db.Column(db.String(8), default="EUR")
    commission = db.Column(db.Numeric(12,2))

def init_db():
    db.create_all()
