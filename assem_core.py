from flask import Flask, request, redirect, url_for, session, jsonify
import sqlite3
import json
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "assemcore_local_secret_key_change_me"
app.permanent_session_lifetime = timedelta(hours=12)

DB_NAME = "assem_core.db"
VAULT_PIN = "1234"  # يمكنك تغيير رمز الخزنة هنا أو من جدول settings

QUESTIONS = [
    {
        "id": 1,
        "category": "بايثون",
        "q": "في لغة Python، ما هي الدالة التي تُستخدم لطباعة نص على الشاشة؟",
        "options": ["print()", "echo()", "show()"],
        "answer": "print()",
        "explain": "الدالة print() هي الدالة القياسية في بايثون لإخراج النصوص والقيم."
    },
    {
        "id": 2,
        "category": "النظام والشبكات",
        "q": "ما هي قاعدة البيانات المدمجة في Python والتي تعمل محلياً بملف واحد؟",
        "options": ["MongoDB", "SQLite", "Redis"],
        "answer": "SQLite",
        "explain": "SQLite قاعدة بيانات محلية خفيفة تُخزّن البيانات في ملف واحد دون الحاجة لخادم مستقل."
    },
    {
        "id": 3,
        "category": "النظام والشبكات",
        "q": "ما هو المنفذ (Port) الافتراضي الشائع لتطبيقات Flask في التطوير؟",
        "options": ["5000", "21", "25"],
        "answer": "5000",
        "explain": "منفذ 5000 هو المنفذ الافتراضي الشائع لتشغيل خادم Flask محلياً."
    },
    {
        "id": 4,
        "category": "بايثون",
        "q": "أي عبارة تُستخدم للتعامل مع الأخطاء ومنع توقف البرنامج فجأة في Python؟",
        "options": ["try / except", "check / fix", "guard / catch"],
        "answer": "try / except",
        "explain": "كتلة try / except تلتقط الاستثناءات والأخطاء وتتيح معالجتها بسلاسة."
    }
]

def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def ensure_column(conn, table, column, definition):
    cols = [r["name"] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS vault (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            tag TEXT NOT NULL,
            pinned INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS room_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS quiz_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", ("vault_pin", VAULT_PIN))

    ensure_column(conn, "vault", "pinned", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "vault", "updated_at", "TEXT NOT NULL DEFAULT ''")
    conn.execute("UPDATE vault SET updated_at = created_at WHERE updated_at = ''")
    conn.commit()
    conn.close()

def get_vault_pin():
    conn = get_conn()
    row = conn.execute("SELECT value FROM settings WHERE key = 'vault_pin'").fetchone()
    conn.close()
    return row["value"] if row else VAULT_PIN

def set_vault_pin(new_pin):
    conn = get_conn()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('vault_pin', ?)", (new_pin,))
    conn.commit()
    conn.close()

def auto_tag(text):
    t = text.lower()
    if any(k in t for k in ["كود", "بايثون", "python", "برمجة", "خطأ", "error", "termux", "sql", "flask"]):
        return "تقنية"
    if any(k in t for k in ["مهمة", "موعد", "دفع", "واجب", "اليوم", "غداً", "أولوية"]):
        return "مهام"
    return "عام"

def esc_html(text):
    return (
        str(text or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )

@app.route("/", methods=["GET"])
def home():
    tab = request.args.get("tab", "vault")
    if tab not in ("vault", "room", "quiz"):
        tab = "vault"

    search_q = request.args.get("q", "").strip()
    tag_filter = request.args.get("tag", "الكل").strip()
    quiz_cat = request.args.get("cat", "الكل").strip()
    vault_msg = request.args.get("vmsg", "").strip()
    quiz_feedback = request.args.get("feedback", "").strip()

    vault_unlocked = bool(session.get("vault_unlocked"))

    conn = get_conn()
    vault_items = []
    if tab == "vault" and vault_unlocked:
        query = "SELECT id, title, content, tag, pinned, created_at, updated_at FROM vault WHERE 1=1"
        params = []
        if tag_filter and tag_filter != "الكل":
            query += " AND tag = ?"
            params.append(tag_filter)
        if search_q:
            query += " AND (title LIKE ? OR content LIKE ? OR tag LIKE ?)"
            like_q = f"%{search_q}%"
            params.extend([like_q, like_q, like_q])
        query += " ORDER BY pinned DESC, id DESC"
        vault_items = conn.execute(query, params).fetchall()

    room_items = conn.execute("SELECT id, sender, message, created_at FROM room_posts ORDER BY id DESC LIMIT 50").fetchall()
    scores = conn.execute("SELECT score, total, created_at FROM quiz_scores ORDER BY id DESC LIMIT 8").fetchall()
    best_row = conn.execute("SELECT MAX(score) AS best_score, MAX(total) AS best_total FROM quiz_scores").fetchone()
    conn.close()

    # -------------------- قسم الخزنة الذكية --------------------
    if not vault_unlocked:
        vault_html = f"""
        <div class="card" style="text-align:center;">
            <h3 style="margin-top:0; color:#38bdf8;">الخزنة الذكية مقفلة</h3>
            <p style="color:#94a3b8; font-size:14px;">أدخل رمز الدخول للوصول إلى عناصر الخزنة المحلية المحفوظة على جهازك.</p>
            {"<div class='alert-err'>" + esc_html(vault_msg) + "</div>" if vault_msg else ""}
            <form method="post" action="/unlock_vault" style="max-width:320px; margin:12px auto 0;">
                <input type="password" name="pin" placeholder="رمز الدخول (PIN)" required autofocus>
                <button type="submit" class="btn btn-green" style="width:100%; margin-top:8px;">فتح الخزنة</button>
            </form>
        </div>
        """
    else:
        tags = ["الكل", "تقنية", "مهام", "عام"]
        tag_links = "".join(
            f'<a href="/?tab=vault&tag={esc_html(tg)}&q={esc_html(search_q)}" class="chip {"active" if tag_filter==tg else ""}">{esc_html(tg)}</a>'
            for tg in tags
        )

        vault_html = f"""
        <div class="toolbar">
            <div class="chips">{tag_links}</div>
            <div class="actions-row">
                <a href="/export_vault" class="btn-outline">تصدير JSON</a>
                <a href="/lock_vault" class="btn-outline warn">قفل الخزنة</a>
            </div>
        </div>

        {"<div class='alert-ok'>" + esc_html(vault_msg) + "</div>" if vault_msg else ""}

        <form method="get" style="display:flex; gap:8px; margin-bottom:12px;">
            <input type="hidden" name="tab" value="vault">
            <input type="hidden" name="tag" value="{esc_html(tag_filter)}">
            <input name="q" value="{esc_html(search_q)}" placeholder="ابحث في العناوين أو المحتوى أو الوسوم...">
            <button type="submit" class="btn btn-blue">بحث</button>
        </form>

        <form method="post" action="/add_vault" class="card">
            <h3 style="margin-top:0; color:#38bdf8;">إضافة عنصر جديد</h3>
            <input name="title" placeholder="العنوان" required>
            <textarea name="content" placeholder="اكتب ملاحظتك أو فكرتك أو مهمتك..." required rows="3"></textarea>
            <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
                <select name="tag_mode" style="padding:9px; border-radius:8px; border:1px solid #334155; background:#0f172a; color:#fff;">
                    <option value="auto">تصنيف تلقائي ذكي</option>
                    <option value="تقنية">وسم: تقنية</option>
                    <option value="مهام">وسم: مهام</option>
                    <option value="عام">وسم: عام</option>
                </select>
                <label style="font-size:13px; color:#cbd5e1; display:flex; align-items:center; gap:5px;">
                    <input type="checkbox" name="pinned" value="1"> تثبيت في الأعلى
                </label>
                <button type="submit" class="btn btn-green" style="margin-right:auto;">حفظ في الخزنة</button>
            </div>
        </form>

        <details class="card" style="padding:10px 14px;">
            <summary style="cursor:pointer; color:#94a3b8; font-size:13px;">تغيير رمز قفل الخزنة (PIN)</summary>
            <form method="post" action="/change_pin" style="display:flex; gap:8px; margin-top:10px; flex-wrap:wrap;">
                <input type="password" name="old_pin" placeholder="الرمز الحالي" required style="flex:1; min-width:120px;">
                <input type="password" name="new_pin" placeholder="الرمز الجديد (4 أرقام فأكثر)" minlength="4" required style="flex:1; min-width:120px;">
                <button type="submit" class="btn btn-blue">تحديث الرمز</button>
            </form>
        </details>
        """

        if not vault_items:
            vault_html += '<div class="card" style="color:#94a3b8; text-align:center;">لا توجد عناصر مطابقة في الخزنة حالياً.</div>'

        for item in vault_items:
            pin_badge = '<span class="pin-badge">مثبّت</span>' if item["pinned"] else ""
            pin_label = "إلغاء التثبيت" if item["pinned"] else "تثبيت"
            dt_show = (item["updated_at"] or item["created_at"])[:16]
            vault_html += f"""
            <div class="card item-card {"pinned-card" if item["pinned"] else ""}">
                <div class="item-top">
                    <div>{pin_badge} <strong>{esc_html(item["title"])}</strong></div>
                    <span class="tag-badge">{esc_html(item["tag"])}</span>
                </div>
                <p class="item-body">{esc_html(item["content"])}</p>
                <div class="item-footer">
                    <span>{esc_html(dt_show)}</span>
                    <div class="item-links">
                        <a href="/toggle_pin/{item["id"]}">{pin_label}</a>
                        <a href="/edit_vault/{item["id"]}">تعديل</a>
                        <a href="/delete_vault/{item["id"]}" class="del" onclick="return confirm('حذف هذا العنصر نهائياً؟')">حذف</a>
                    </div>
                </div>
            </div>
            """

    # -------------------- قسم الغرفة المحلية --------------------
    room_html = f"""
    <form method="post" action="/add_room" class="card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <h3 style="margin:0; color:#38bdf8;">نشر سريع في الغرفة المحلية</h3>
            <span style="font-size:12px; color:#94a3b8;">المنشورات: {len(room_items)}</span>
        </div>
        <input name="sender" placeholder="اسمك (اختياري)">
        <textarea name="message" placeholder="نص سريع أو أمر أو ملاحظة للمشاركة الفورية..." required rows="2"></textarea>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
            <button type="submit" class="btn btn-blue">إرسال للغرفة</button>
            <a href="/clear_room" class="btn-outline warn" onclick="return confirm('مسح جميع رسائل الغرفة المحلية؟')">مسح الغرفة</a>
        </div>
    </form>
    """

    if not room_items:
        room_html += '<div class="card" style="color:#94a3b8; text-align:center;">الغرفة فارغة حالياً. أرسل أول رسالة سريعة.</div>'

    for idx, post in enumerate(room_items):
        btn_id = f"room_msg_{idx}"
        room_html += f"""
        <div class="card item-card">
            <div class="item-top">
                <strong style="color:#38bdf8;">{esc_html(post["sender"])}</strong>
                <span class="meta-time">{esc_html(post["created_at"][:16])}</span>
            </div>
            <p class="item-body" id="{btn_id}">{esc_html(post["message"])}</p>
            <div class="item-footer">
                <span></span>
                <button type="button" class="copy-btn" onclick="copyText('{btn_id}', this)">نسخ النص</button>
            </div>
        </div>
        """

    # -------------------- قسم المدرب التفاعلي --------------------
    categories = ["الكل", "بايثون", "النظام والشبكات"]
    cat_chips = "".join(
        f'<a href="/?tab=quiz&cat={esc_html(ct)}" class="chip {"active" if quiz_cat==ct else ""}">{esc_html(ct)}</a>'
        for ct in categories
    )

    filtered_qs = QUESTIONS if quiz_cat == "الكل" else [q for q in QUESTIONS if q["category"] == quiz_cat]
    best_text = f"{best_row['best_score']}/{best_row['best_total']}" if best_row and best_row["best_score"] is not None else "لا يوجد بعد"

    quiz_html = f"""
    <div class="card" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
        <div class="chips">{cat_chips}</div>
        <div style="font-size:13px; color:#cbd5e1;">أعلى نتيجة مسجلة: <strong style="color:#34d399;">{esc_html(best_text)}</strong></div>
    </div>
    """

    if "quiz_review" in session and tab == "quiz":
        rev_list = session.pop("quiz_review")
        quiz_html += '<div class="card"><h3 style="margin-top:0; color:#38bdf8;">مراجعة الإجابات</h3>'
        for r in rev_list:
            ok = r["is_correct"]
            badge_color = "#10b981" if ok else "#ef4444"
            status_txt = "إجابة صحيحة" if ok else f"إجابتك: {r['chosen']} — الصحيح: {r['correct']}"
            quiz_html += f"""
            <div style="border-right:3px solid {badge_color}; padding-right:10px; margin-bottom:10px;">
                <div style="font-weight:bold;">{esc_html(r["q"])}</div>
                <div style="font-size:13px; color:{badge_color}; margin-top:3px;">{esc_html(status_txt)}</div>
                <div style="font-size:12px; color:#94a3b8; margin-top:2px;">{esc_html(r["explain"])}</div>
            </div>
            """
        quiz_html += "</div>"

    quiz_html += f"""
    <form method="post" action="/submit_quiz" class="card">
        <input type="hidden" name="cat" value="{esc_html(quiz_cat)}">
        <h3 style="margin-top:0; color:#38bdf8;">اختبار سريع ({esc_html(quiz_cat)})</h3>
    """
    if quiz_feedback:
        quiz_html += f'<div class="alert-ok">{esc_html(quiz_feedback)}</div>'

    for idx_q, q_item in enumerate(filtered_qs, 1):
        quiz_html += f"""
        <div style="margin-bottom:14px; padding-bottom:10px; border-bottom:1px solid #1e293b;">
            <div style="font-weight:bold; margin-bottom:6px;">
                {idx_q}. {esc_html(q_item["q"])}
                <span class="tag-badge" style="margin-right:6px;">{esc_html(q_item["category"])}</span>
            </div>
        """
        for opt in q_item["options"]:
            quiz_html += f"""
            <label style="display:block; margin-bottom:5px; cursor:pointer; font-size:14px;">
                <input type="radio" name="q_{q_item['id']}" value="{esc_html(opt)}" required> {esc_html(opt)}
            </label>
            """
        quiz_html += "</div>"

    quiz_html += '<button type="submit" class="btn btn-green">إرسال الإجابات وحفظ النتيجة</button></form>'

    if scores:
        quiz_html += '<div class="card"><h4 style="margin-top:0; color:#38bdf8;">سجل المحاولات الأخيرة</h4>'
        for sc, tot, dt in scores:
            quiz_html += f'<div style="font-size:13px; color:#cbd5e1; margin-bottom:5px;">النتيجة: <strong>{sc}/{tot}</strong> — <span style="color:#94a3b8;">{esc_html(dt[:16])}</span></div>'
        quiz_html += "</div>"

    active_section = vault_html if tab == "vault" else (room_html if tab == "room" else quiz_html)

    return f"""
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AssemCore v2.0</title>
        <style>
            * {{ box-sizing: border-box; }}
            body {{ font-family: sans-serif; background:#0b1120; color:#f8fafc; margin:0; padding:14px; max-width:780px; margin-inline:auto; line-height:1.5; }}
            .header {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }}
            .brand {{ margin:0; color:#38bdf8; font-size:20px; }}
            .badge-local {{ font-size:11px; background:#13233a; color:#7dd3fc; padding:4px 8px; border-radius:999px; border:1px solid #1e3a5f; }}
            .nav {{ display:flex; gap:8px; margin-bottom:14px; }}
            .nav a {{ flex:1; text-align:center; padding:10px; border-radius:10px; text-decoration:none; background:#162032; color:#cbd5e1; font-weight:bold; font-size:14px; border:1px solid #24324a; }}
            .nav a.active {{ background:#0284c7; color:#fff; border-color:#38bdf8; }}
            .card {{ background:#131c2e; border:1px solid #22304a; padding:14px; border-radius:12px; margin-bottom:12px; }}
            .pinned-card {{ border-color:#f59e0b; }}
            input, textarea {{ width:100%; padding:10px; margin-bottom:8px; border-radius:8px; border:1px solid #2a3b57; background:#0b1120; color:#f8fafc; font-family:inherit; }}
            .btn {{ padding:10px 16px; border-radius:8px; border:none; color:#fff; font-weight:bold; cursor:pointer; font-size:14px; }}
            .btn-blue {{ background:#0284c7; }}
            .btn-green {{ background:#059669; }}
            .btn-outline {{ display:inline-block; padding:6px 10px; border-radius:8px; text-decoration:none; font-size:12px; color:#bae6fd; border:1px solid #2b4568; background:#0e1726; }}
            .btn-outline.warn {{ color:#fca5a5; border-color:#6b2b2b; }}
            .toolbar {{ display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:10px; }}
            .chips {{ display:flex; gap:6px; flex-wrap:wrap; }}
            .chip {{ padding:5px 10px; border-radius:999px; text-decoration:none; font-size:12px; background:#162032; color:#cbd5e1; border:1px solid #26354f; }}
            .chip.active {{ background:#0284c7; color:#fff; border-color:#38bdf8; }}
            .item-top {{ display:flex; justify-content:space-between; align-items:center; gap:8px; }}
            .item-body {{ margin:8px 0; color:#e2e8f0; white-space:pre-wrap; }}
            .item-footer {{ display:flex; justify-content:space-between; align-items:center; font-size:12px; color:#94a3b8; }}
            .item-links a {{ color:#7dd3fc; text-decoration:none; margin-right:10px; }}
            .item-links a.del {{ color:#f87171; }}
            .tag-badge {{ background:#0b1120; color:#38bdf8; padding:3px 8px; border-radius:6px; font-size:11px; border:1px solid #1e3a5f; }}
            .pin-badge {{ background:#451a03; color:#fcd34d; padding:2px 7px; border-radius:6px; font-size:11px; }}
            .copy-btn {{ background:#1e293b; color:#e2e8f0; border:1px solid #334155; padding:4px 10px; border-radius:6px; cursor:pointer; font-size:12px; }}
            .alert-ok {{ background:#064e3b; color:#a7f3d0; padding:10px; border-radius:8px; margin-bottom:10px; font-size:13px; }}
            .alert-err {{ background:#450a0a; color:#fecaca; padding:10px; border-radius:8px; margin-bottom:10px; font-size:13px; }}
            .meta-time {{ font-size:11px; color:#94a3b8; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2 class="brand">AssemCore v2.0</h2>
            <span class="badge-local">محلي بالكامل • بدون إنترنت</span>
        </div>
        <div class="nav">
            <a href="/?tab=vault" class="{'active' if tab=='vault' else ''}">الخزنة الذكية</a>
            <a href="/?tab=room" class="{'active' if tab=='room' else ''}">الغرفة المحلية</a>
            <a href="/?tab=quiz" class="{'active' if tab=='quiz' else ''}">المدرب السريع</a>
        </div>
        {active_section}

        <script>
            function copyText(elemId, btn) {{
                const el = document.getElementById(elemId);
                if (!el) return;
                const txt = el.innerText;
                if (navigator.clipboard && navigator.clipboard.writeText) {{
                    navigator.clipboard.writeText(txt).then(() => {{
                        const old = btn.innerText;
                        btn.innerText = "تم النسخ";
                        setTimeout(() => btn.innerText = old, 1200);
                    }}).catch(() => fallbackCopy(txt, btn));
                }} else {{
                    fallbackCopy(txt, btn);
                }}
            }}
            function fallbackCopy(txt, btn) {{
                const ta = document.createElement("textarea");
                ta.value = txt;
                document.body.appendChild(ta);
                ta.select();
                document.execCommand("copy");
                document.body.removeChild(ta);
                const old = btn.innerText;
                btn.innerText = "تم النسخ";
                setTimeout(() => btn.innerText = old, 1200);
            }}
        </script>
    </body>
    </html>
    """

@app.route("/unlock_vault", methods=["POST"])
def unlock_vault():
    pin = request.form.get("pin", "").strip()
    if pin == get_vault_pin():
        session.permanent = True
        session["vault_unlocked"] = True
        return redirect(url_for("home", tab="vault", vmsg="تم فتح الخزنة بنجاح."))
    return redirect(url_for("home", tab="vault", vmsg="رمز الدخول غير صحيح."))

@app.route("/lock_vault")
def lock_vault():
    session.pop("vault_unlocked", None)
    return redirect(url_for("home", tab="vault"))

@app.route("/change_pin", methods=["POST"])
def change_pin():
    if not session.get("vault_unlocked"):
        return redirect(url_for("home", tab="vault"))
    old_pin = request.form.get("old_pin", "").strip()
    new_pin = request.form.get("new_pin", "").strip()
    if old_pin != get_vault_pin():
        return redirect(url_for("home", tab="vault", vmsg="الرمز الحالي غير صحيح."))
    if len(new_pin) < 4:
        return redirect(url_for("home", tab="vault", vmsg="الرمز الجديد يجب أن يكون 4 خانات على الأقل."))
    set_vault_pin(new_pin)
    return redirect(url_for("home", tab="vault", vmsg="تم تحديث رمز قفل الخزنة بنجاح."))

@app.route("/add_vault", methods=["POST"])
def add_vault():
    if not session.get("vault_unlocked"):
        return redirect(url_for("home", tab="vault"))
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    tag_mode = request.form.get("tag_mode", "auto")
    pinned = 1 if request.form.get("pinned") == "1" else 0
    if title and content:
        tag = auto_tag(f"{title} {content}") if tag_mode == "auto" else tag_mode
        now_str = str(datetime.now())
        conn = get_conn()
        conn.execute(
            "INSERT INTO vault (title, content, tag, pinned, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (title, content, tag, pinned, now_str, now_str)
        )
        conn.commit()
        conn.close()
    return redirect(url_for("home", tab="vault", vmsg="تم حفظ العنصر في الخزنة."))

@app.route("/edit_vault/<int:item_id>", methods=["GET", "POST"])
def edit_vault(item_id):
    if not session.get("vault_unlocked"):
        return redirect(url_for("home", tab="vault"))
    conn = get_conn()
    item = conn.execute("SELECT * FROM vault WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        return redirect(url_for("home", tab="vault"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        tag = request.form.get("tag", "عام").strip()
        pinned = 1 if request.form.get("pinned") == "1" else 0
        if title and content:
            conn.execute(
                "UPDATE vault SET title = ?, content = ?, tag = ?, pinned = ?, updated_at = ? WHERE id = ?",
                (title, content, tag, pinned, str(datetime.now()), item_id)
            )
            conn.commit()
        conn.close()
        return redirect(url_for("home", tab="vault", vmsg="تم تحديث العنصر."))

    conn.close()
    checked_pin = "checked" if item["pinned"] else ""
    opts = "".join(
        f'<option value="{t}" {"selected" if item["tag"]==t else ""}>{t}</option>'
        for t in ["تقنية", "مهام", "عام"]
    )
    return f"""
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>تعديل عنصر - AssemCore</title>
        <style>
            * {{ box-sizing: border-box; }}
            body {{ font-family: sans-serif; background:#0b1120; color:#f8fafc; margin:0; padding:16px; max-width:650px; margin-inline:auto; }}
            .card {{ background:#131c2e; border:1px solid #22304a; padding:16px; border-radius:12px; }}
            input, textarea, select {{ width:100%; padding:10px; margin-bottom:10px; border-radius:8px; border:1px solid #2a3b57; background:#0b1120; color:#f8fafc; font-family:inherit; }}
            .btn {{ padding:10px 16px; border-radius:8px; border:none; color:#fff; font-weight:bold; cursor:pointer; text-decoration:none; }}
            .btn-green {{ background:#059669; }}
            .btn-gray {{ background:#334155; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h3 style="margin-top:0; color:#38bdf8;">تعديل عنصر الخزنة</h3>
            <form method="post">
                <input name="title" value="{esc_html(item["title"])}" required>
                <textarea name="content" rows="5" required>{esc_html(item["content"])}</textarea>
                <select name="tag">{opts}</select>
                <label style="display:block; margin-bottom:12px;">
                    <input type="checkbox" name="pinned" value="1" {checked_pin}> تثبيت في الأعلى
                </label>
                <button type="submit" class="btn btn-green">حفظ التعديلات</button>
                <a href="/?tab=vault" class="btn btn-gray">رجوع</a>
            </form>
        </div>
    </body>
    </html>
    """

@app.route("/toggle_pin/<int:item_id>")
def toggle_pin(item_id):
    if not session.get("vault_unlocked"):
        return redirect(url_for("home", tab="vault"))
    conn = get_conn()
    item = conn.execute("SELECT pinned FROM vault WHERE id = ?", (item_id,)).fetchone()
    if item:
        new_pin = 0 if item["pinned"] else 1
        conn.execute("UPDATE vault SET pinned = ? WHERE id = ?", (new_pin, item_id))
        conn.commit()
    conn.close()
    return redirect(url_for("home", tab="vault"))

@app.route("/delete_vault/<int:item_id>")
def delete_vault(item_id):
    if not session.get("vault_unlocked"):
        return redirect(url_for("home", tab="vault"))
    conn = get_conn()
    conn.execute("DELETE FROM vault WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home", tab="vault", vmsg="تم حذف العنصر."))

@app.route("/export_vault")
def export_vault():
    if not session.get("vault_unlocked"):
        return redirect(url_for("home", tab="vault"))
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM vault ORDER BY id DESC").fetchall()]
    conn.close()
    payload = json.dumps({"exported_at": str(datetime.now()), "items": rows}, ensure_ascii=False, indent=2)
    return app.response_class(
        response=payload,
        status=200,
        mimetype="application/json; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=assem_vault_backup.json"}
    )

@app.route("/add_room", methods=["POST"])
def add_room():
    sender = request.form.get("sender", "").strip() or "مستخدم محلي"
    message = request.form.get("message", "").strip()
    if message:
        conn = get_conn()
        conn.execute(
            "INSERT INTO room_posts (sender, message, created_at) VALUES (?, ?, ?)",
            (sender, message, str(datetime.now()))
        )
        conn.commit()
        conn.close()
    return redirect(url_for("home", tab="room"))

@app.route("/clear_room")
def clear_room():
    conn = get_conn()
    conn.execute("DELETE FROM room_posts")
    conn.commit()
    conn.close()
    return redirect(url_for("home", tab="room"))

@app.route("/submit_quiz", methods=["POST"])
def submit_quiz():
    cat = request.form.get("cat", "الكل")
    target_qs = QUESTIONS if cat == "الكل" else [q for q in QUESTIONS if q["category"] == cat]
    score = 0
    review = []
    for q_item in target_qs:
        chosen = request.form.get(f"q_{q_item['id']}", "")
        is_ok = (chosen == q_item["answer"])
        if is_ok:
            score += 1
        review.append({
            "q": q_item["q"],
            "chosen": chosen,
            "correct": q_item["answer"],
            "is_correct": is_ok,
            "explain": q_item["explain"]
        })

    total = len(target_qs)
    conn = get_conn()
    conn.execute(
        "INSERT INTO quiz_scores (score, total, created_at) VALUES (?, ?, ?)",
        (score, total, str(datetime.now()))
    )
    conn.commit()
    conn.close()

    session["quiz_review"] = review
    feedback = f"أنهيت الاختبار بنتيجة {score} من {total}."
    return redirect(url_for("home", tab="quiz", cat=cat, feedback=feedback))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)

