from flask import Flask, request, redirect, render_template, url_for, jsonify
from models import db, Hunter, Visit, Sale, init_db
from decimal import Decimal
import os

app = Flask(__name__)
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///chasseur.db")
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    init_db()

@app.route("/")
def index():
    hunters = Hunter.query.all()
    return render_template("index.html", hunters=hunters)

@app.route("/hunter/<int:hunter_id>")
def hunter_dashboard(hunter_id):
    hunter = Hunter.query.get_or_404(hunter_id)
    visits = Visit.query.filter_by(hunter_id=hunter_id).order_by(Visit.timestamp.desc()).limit(50).all()
    sales = Sale.query.filter_by(hunter_id=hunter_id).order_by(Sale.timestamp.desc()).limit(50).all()
    return render_template("hunter.html", hunter=hunter, visits=visits, sales=sales)

@app.route("/create_hunter", methods=["POST"])
def create_hunter():
    name = request.form.get("name") or "Unnamed"
    hunter = Hunter(name=name, commission_rate=Decimal("0.10"))  # default 10%
    db.session.add(hunter)
    db.session.commit()
    return redirect(url_for("index"))

@app.route("/out/<int:hunter_id>")
def outbound(hunter_id):
    # Example usage: /out/1?target=https://example.com/product/123&utm_source=...
    target = request.args.get("target")
    if not target:
        return "Missing target parameter", 400
    # record visit
    visit = Visit(hunter_id=hunter_id, visitor_ip=request.remote_addr, target_url=target)
    db.session.add(visit)
    db.session.commit()
    # redirect to the vendor site with hunter tag appended
    # Add hunter_id as query param to help vendor link sale back.
    sep = "&" if "?" in target else "?"
    redirect_url = f"{target}{sep}hunter_id={hunter_id}"
    return redirect(redirect_url, code=302)

@app.route("/sale_callback", methods=["POST"])
def sale_callback():
    """
    Vendors call this webhook when a sale occurs.
    Required params: hunter_id, order_id, amount (decimal string), currency (optional)
    """
    data = request.get_json() or request.form
    hunter_id = data.get("hunter_id")
    order_id = data.get("order_id")
    amount = data.get("amount")
    currency = data.get("currency", "EUR")
    if not hunter_id or not order_id or not amount:
        return jsonify({"error": "missing parameters"}), 400
    try:
        hunter = Hunter.query.get(int(hunter_id))
        if not hunter:
            return jsonify({"error":"unknown hunter_id"}), 404
        amt = Decimal(amount)
        commission = (amt * hunter.commission_rate).quantize(Decimal("0.01"))
        sale = Sale(hunter_id=hunter.id, order_id=str(order_id), amount=amt, currency=currency, commission=commission)
        db.session.add(sale)
        db.session.commit()
        return jsonify({"status":"ok","commission":str(commission)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/admin/stats")
def admin_stats():
    hunters = Hunter.query.all()
    stats = []
    for h in hunters:
        visits = Visit.query.filter_by(hunter_id=h.id).count()
        sales = Sale.query.filter_by(hunter_id=h.id).count()
        total_sales = sum([s.amount for s in Sale.query.filter_by(hunter_id=h.id).all()]) or 0
        total_comm = sum([s.commission for s in Sale.query.filter_by(hunter_id=h.id).all()]) or 0
        stats.append({
            "hunter_id": h.id,
            "name": h.name,
            "visits": visits,
            "sales": sales,
            "total_sales": str(total_sales),
            "total_commission": str(total_comm)
        })
    return render_template("admin.html", stats=stats)

if __name__ == "__main__":
    # En développement local, utilise le port 5001 pour éviter les conflits
    # En production (Docker), gunicorn gère le port via la configuration
    port = int(os.environ.get("PORT", 5001))
    debug = os.environ.get("FLASK_ENV") != "production"
    app.run(host="0.0.0.0", port=port, debug=debug)
