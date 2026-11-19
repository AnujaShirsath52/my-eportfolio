import os, hmac, hashlib, json, logging
from datetime import datetime, timezone
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import mysql.connector
from mysql.connector import Error
from openai import OpenAI
import razorpay
import requests
from pathlib import Path


ENV_FILE = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=True)
logging.basicConfig(level=logging.INFO)
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-me-before-deployment")
limiter = Limiter(get_remote_address, app=app, default_limits=["200 per day", "50 per hour"])

def db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "webdev_portfolio")
    )

def ai_client():
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Add OPENAI_API_KEY to your .env file.")
    return OpenAI(api_key=key)


PROJECT_PAGES = {
    "ai-builder": "project_ai_builder.html",
    "database": "project_database.html",
    "payment": "project_payment.html",
    "whatsapp": "project_whatsapp.html",
    "chatbot": "project_chatbot.html",
}

@app.get("/projects/<slug>")
def project_page(slug):
    template = PROJECT_PAGES.get(slug)
    if not template:
        return "Project not found", 404
    return render_template(template)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify({"success": True, "message": "Portfolio backend is running."})

@app.post("/api/ai-builder")
@limiter.limit("10 per minute")
def ai_builder():
    data = request.get_json(silent=True) or {}
    topic = str(data.get("topic", "")).strip()[:600]
    if len(topic) < 3:
        return jsonify(success=False, message="Enter a website idea with at least 3 characters."), 400
    try:
        response = ai_client().chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            messages=[
                {"role":"system","content":"You are a creative but practical web design assistant. Create a concise website blueprint with a catchy title, purpose, target audience, 5 sections, 4 interactive features, visual theme, and beginner-friendly tech stack. Format with clear headings and bullets. Do not claim to deploy or create files."},
                {"role":"user","content":topic}
            ],
            temperature=0.7, max_tokens=900
        )
        return jsonify(success=True, result=response.choices[0].message.content)
    except Exception as e:
        app.logger.exception("AI builder error")
        return jsonify(success=False, message=f"AI integration error: {str(e)}"), 503

@app.post("/api/chat")
@limiter.limit("20 per minute")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()[:1200]
    history = data.get("history", [])
    if not message:
        return jsonify(success=False, message="Type a message."), 400
    msgs = []
    for item in history[-8:]:
        if isinstance(item, dict) and item.get("role") in ("user","assistant"):
            msgs.append({"role":item["role"],"content":str(item.get("content",""))[:1200]})
    msgs.append({"role":"user","content":message})
    try:
        response = ai_client().chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            messages=[{"role":"system","content":"You are the friendly assistant for a student's interactive Web Development e-Portfolio. Explain its five modules accurately: AI Builder, MySQL Database Integration, Razorpay payment gateway, WhatsApp Cloud API, and AI chatbot. Be concise and student-friendly. Never claim credentials are configured unless confirmed."}] + msgs,
            temperature=0.5, max_tokens=500
        )
        return jsonify(success=True, reply=response.choices[0].message.content)
    except Exception as e:
        app.logger.exception("Chat error")
        return jsonify(success=False, message=f"Chatbot error: {str(e)}"), 503

@app.post("/api/contact")
@limiter.limit("10 per minute")
def contact():
    d = request.get_json(silent=True) or {}
    name,email,message = [str(d.get(k,"")).strip() for k in ("name","email","message")]
    if not name or not email or "@" not in email or not message:
        return jsonify(success=False,message="Please enter a valid name, email and message."),400
    conn=cur=None
    try:
        conn=db(); cur=conn.cursor()
        cur.execute("INSERT INTO contacts(name,email,message) VALUES(%s,%s,%s)",(name[:100],email[:150],message[:4000]))
        conn.commit()
        return jsonify(success=True,message="Message saved successfully in MySQL!")
    except Error:
        if conn: conn.rollback()
        app.logger.exception("MySQL contact error")
        return jsonify(success=False,message="MySQL connection failed. Check database.sql and .env."),503
    finally:
        if cur: cur.close()
        if conn and conn.is_connected(): conn.close()

@app.get("/api/admin/contacts")
def get_contacts():
    token=os.getenv("ADMIN_TOKEN","")
    supplied=request.headers.get("X-Admin-Token","")
    if not token or not hmac.compare_digest(token,supplied):
        return jsonify(success=False,message="Unauthorized. Configure ADMIN_TOKEN in .env."),401
    conn=cur=None
    try:
        conn=db(); cur=conn.cursor(dictionary=True)
        cur.execute("SELECT id,name,email,message,created_at FROM contacts ORDER BY id DESC LIMIT 100")
        rows=cur.fetchall()
        for row in rows:
            row["created_at"]=row["created_at"].isoformat() if row["created_at"] else ""
        return jsonify(success=True,contacts=rows)
    except Error:
        app.logger.exception("MySQL read error")
        return jsonify(success=False,message="Could not read database records."),503
    finally:
        if cur: cur.close()
        if conn and conn.is_connected(): conn.close()

def razorpay():
    key=os.getenv("RAZORPAY_KEY_ID"); secret=os.getenv("RAZORPAY_KEY_SECRET")
    if not key or not secret: raise RuntimeError("Add Razorpay TEST keys to .env.")
    return razorpay_module.Client(auth=(key,secret))

# Import alias avoids collision with helper function name.
import razorpay as razorpay_module

@app.post("/api/payment/order")
@limiter.limit("5 per minute")
def payment_order():
    conn=cur=None
    try:
        client=razorpay_module.Client(auth=(os.getenv("RAZORPAY_KEY_ID"),os.getenv("RAZORPAY_KEY_SECRET")))
        if not os.getenv("RAZORPAY_KEY_ID") or not os.getenv("RAZORPAY_KEY_SECRET"):
            raise RuntimeError("Add Razorpay TEST keys to .env.")
        amount=10000
        order=client.order.create({"amount":amount,"currency":"INR","receipt":f"portfolio_{int(datetime.now(timezone.utc).timestamp())}"})
        conn=db(); cur=conn.cursor()
        cur.execute("INSERT INTO payments(razorpay_order_id,amount_paise,currency,status) VALUES(%s,%s,'INR','created')",(order["id"],amount))
        conn.commit()
        return jsonify(success=True,order_id=order["id"],amount=amount,currency="INR",key_id=os.getenv("RAZORPAY_KEY_ID"))
    except Exception as e:
        if conn: conn.rollback()
        app.logger.exception("Payment order error")
        return jsonify(success=False,message=str(e)),503
    finally:
        if cur: cur.close()
        if conn and conn.is_connected(): conn.close()

@app.post("/api/payment/verify")
def payment_verify():
    d=request.get_json(silent=True) or {}
    order_id=d.get("razorpay_order_id",""); payment_id=d.get("razorpay_payment_id",""); signature=d.get("razorpay_signature","")
    secret=os.getenv("RAZORPAY_KEY_SECRET","")
    if not all([order_id,payment_id,signature,secret]):
        return jsonify(success=False,message="Missing payment verification details."),400
    expected=hmac.new(secret.encode(),f"{order_id}|{payment_id}".encode(),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,signature):
        return jsonify(success=False,message="Payment signature is invalid."),400
    conn=cur=None
    try:
        conn=db(); cur=conn.cursor()
        cur.execute("UPDATE payments SET razorpay_payment_id=%s,status='verified' WHERE razorpay_order_id=%s",(payment_id,order_id))
        conn.commit()
        if cur.rowcount==0: return jsonify(success=False,message="Order not found in database."),404
        return jsonify(success=True,message="Payment signature verified successfully.")
    except Error:
        if conn: conn.rollback()
        app.logger.exception("Payment DB update error")
        return jsonify(success=False,message="Could not update payment record."),503
    finally:
        if cur: cur.close()
        if conn and conn.is_connected(): conn.close()

@app.post("/api/whatsapp/send")
@limiter.limit("5 per minute")
def whatsapp_send():
    d=request.get_json(silent=True) or {}
    to="".join(ch for ch in str(d.get("to","")) if ch.isdigit())
    message=str(d.get("message","")).strip()[:1000]
    token=os.getenv("WHATSAPP_ACCESS_TOKEN","")
    phone_id=os.getenv("WHATSAPP_PHONE_NUMBER_ID","")
    if not token or not phone_id:
        return jsonify(success=False,message="Add Meta WhatsApp access token and phone number ID to .env."),400
    if len(to)<8 or not message:
        return jsonify(success=False,message="Enter recipient number with country code and a message."),400
    version=os.getenv("META_GRAPH_VERSION","v23.0")
    try:
        r=requests.post(f"https://graph.facebook.com/{version}/{phone_id}/messages",
            headers={"Authorization":f"Bearer {token}","Content-Type":"application/json"},
            json={"messaging_product":"whatsapp","to":to,"type":"text","text":{"body":message}},timeout=20)
        result=r.json()
        if not r.ok:
            return jsonify(success=False,message=result.get("error",{}).get("message","Meta API rejected request.")),r.status_code
        return jsonify(success=True,message="Message accepted by WhatsApp Cloud API.",data=result)
    except requests.RequestException as e:
        return jsonify(success=False,message=f"Network error: {e}"),503

@app.get("/webhooks/whatsapp")
def verify_whatsapp_webhook():
    mode=request.args.get("hub.mode","")
    token=request.args.get("hub.verify_token","")
    challenge=request.args.get("hub.challenge","")
    expected=os.getenv("WHATSAPP_VERIFY_TOKEN","")
    if mode=="subscribe" and expected and hmac.compare_digest(token,expected):
        return challenge,200
    return "Webhook verification failed",403

@app.post("/webhooks/whatsapp")
def receive_whatsapp_webhook():
    raw=request.get_data()
    app_secret=os.getenv("META_APP_SECRET","")
    signature=request.headers.get("X-Hub-Signature-256","")
    if app_secret:
        expected="sha256="+hmac.new(app_secret.encode(),raw,hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected,signature): return "Invalid signature",403
    payload=request.get_json(silent=True) or {}
    conn=cur=None
    try:
        conn=db(); cur=conn.cursor()
        cur.execute("INSERT INTO webhook_events(provider,payload_json) VALUES('whatsapp',%s)",(json.dumps(payload),))
        conn.commit()
        return "EVENT_RECEIVED",200
    except Error:
        if conn: conn.rollback()
        app.logger.exception("Webhook save error")
        return "Database error",500
    finally:
        if cur: cur.close()
        if conn and conn.is_connected(): conn.close()

if __name__=="__main__":
    app.run(debug=os.getenv("FLASK_DEBUG","0")=="1",port=int(os.getenv("PORT","5000")))
