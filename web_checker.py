from flask import Flask

from src.web import db, secret, views
import plag_report
import re

db.init_db()
app = Flask(__name__)

app.secret_key = secret.SECRET_KEY
app.template_folder = "./src/web/templates"
app.static_folder = "./src/web/static"

views.register_views(app)
views.register_url_templates(app)


@app.template_filter()
def format_report(report) -> str:
    if report is None or report == "":
        return ""
    _, _, html, _ = plag_report.format_report_content(report)
    mbs = []
    for markbook_id in set(re.findall(r"\d\d[ФИУ]+\d+[ ]?", html)):
        st = db.ret_student_by_id(markbook_id)
        html = html.replace(
            markbook_id,
            f'<span title="{st.name} {st.surname}">{markbook_id}</span>',
        )
    return html
