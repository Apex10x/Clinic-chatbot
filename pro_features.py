import urllib.parse
from datetime import datetime, timedelta

LANG_TEXT = {
    "English": {"greet": "Welcome! How can we help you today?", "book_btn": "Confirm Priority Booking", "ins_lbl": "Upload Insurance Card Photo (Optional - Saves Front Desk Time)", "rev_btn": "Rate Us 5 Stars on Google"},
    "Espanol": {"greet": "Bienvenido! Como podemos ayudarle hoy?", "book_btn": "Confirmar Cita Prioritaria", "ins_lbl": "Subir Foto de Tarjeta de Seguro (Opcional)", "rev_btn": "Calificarnos 5 Estrellas en Google"}
}

def make_gcal_link(clinic_name, patient_name, issue, slot_str):
    amp = chr(38)
    title = urllib.parse.quote(f"Appointment: {patient_name} @ {clinic_name}")
    details = urllib.parse.quote(f"Patient: {patient_name} - Concern: {issue} - Time: {slot_str}")
    tmr = (datetime.now() + timedelta(days=1)).strftime("%Y%m%d")
    return f"https://google.com{title}{amp}details={details}{amp}dates={tmr}T100000/{tmr}T103000"

def make_widget_code(shop_url):
    lt, gt = chr(60), chr(62)
    js = "var b=document.getElementById('ai-chat-box');b.style.display=b.style.display==='none'?'block':'none';"
    return f"""{lt}div id="ai-chat-box" style="display:none;position:fixed;bottom:85px;right:20px;width:370px;height:540px;z-index:99999;border-radius:16px;overflow:hidden;box-shadow:0 12px 32px rgba(0,0,0,0.25);"{gt}{lt}iframe src="{shop_url}" width="100%" height="100%" frameborder="0"{gt}{lt}/iframe{gt}{lt}/div{gt}
{lt}button onclick="{js}" style="position:fixed;bottom:20px;right:20px;background:#0f172a;color:#fff;border:none;border-radius:50px;padding:14px 22px;font-size:15px;font-weight:bold;cursor:pointer;z-index:99999;"{gt}Book Appointment{lt}/button{gt}"""
