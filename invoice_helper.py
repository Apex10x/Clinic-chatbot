import smtplib
from email.mime.text import MIMEText

def send_shop_bill(sender, pwd, to_email, shop_id, shop_name, orig_amt, disc_amt, status, portal_url):
    host = "smtp" + ".gmail.com"
    final_amt = max(0, int(orig_amt) - int(disc_amt))
    bg = "#dcfce7" if status == "Paid" else "#fef3c7"
    col = "#166534" if status == "Paid" else "#92400e"
    inv_no = f"INV-2026-{shop_id.upper()}"
    lt, gt = chr(60), chr(62)
    disc_row = f"{lt}tr style='border-bottom:1px solid #e2e8f0;color:#16a34a;'{gt}{lt}td style='padding:8px 0;'{gt}Special Partner Discount{lt}/td{gt}{lt}td style='padding:8px 0;text-align:right;font-weight:bold;'{gt}-${int(disc_amt)}.00{lt}/td{gt}{lt}/tr{gt}" if int(disc_amt) > 0 else ""
    html = f"{lt}div style='max-width:540px;margin:auto;font-family:Arial,sans-serif;border:1px solid #cbd5e1;border-radius:10px;overflow:hidden;'{gt}{lt}div style='background:#0f172a;color:#fff;padding:20px 24px;'{gt}{lt}div style='font-size:12px;letter-spacing:1.2px;color:#38bdf8;font-weight:bold;'{gt}OFFICIAL SERVICE INVOICE{lt}/div{gt}{lt}div style='font-size:24px;font-weight:bold;margin-top:4px;'{gt}INVOICE #{inv_no}{lt}/div{gt}{lt}/div{gt}{lt}div style='padding:24px;background:#fff;'{gt}{lt}p style='margin:0 0 14px;font-size:15px;font-weight:bold;color:#0f172a;'{gt}Billed To: {shop_name} ({to_email}){lt}/p{gt}{lt}div style='background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:16px;margin-bottom:18px;'{gt}{lt}div style='font-size:12px;color:#64748b;'{gt}FINAL AMOUNT DUE (USD){lt}/div{gt}{lt}div style='font-size:32px;font-weight:bold;color:#0f172a;'{gt}${final_amt}.00 USD{lt}/div{gt}{lt}span style='display:inline-block;margin-top:6px;padding:4px 10px;border-radius:12px;font-size:12px;font-weight:bold;background:{bg};color:{col};'{gt}{status.upper()}{lt}/span{gt}{lt}/div{gt}{lt}table style='width:100%;border-collapse:collapse;font-size:13px;margin-bottom:16px;'{gt}{lt}tr style='border-bottom:1px solid #e2e8f0;color:#64748b;'{gt}{lt}th style='text-align:left;padding:8px 0;'{gt}DESCRIPTION{lt}/th{gt}{lt}th style='text-align:right;padding:8px 0;'{gt}AMOUNT{lt}/th{gt}{lt}/tr{gt}{lt}tr style='border-bottom:1px solid #e2e8f0;'{gt}{lt}td style='padding:8px 0;color:#0f172a;'{gt}AI Receptionist Automated Portal (Regular Monthly Plan){lt}/td{gt}{lt}td style='padding:8px 0;text-align:right;'{gt}${int(orig_amt)}.00{lt}/td{gt}{lt}/tr{gt}{disc_row}{lt}tr{gt}{lt}td style='padding:10px 0;font-weight:bold;color:#0f172a;'{gt}Total Payable{lt}/td{gt}{lt}td style='padding:10px 0;text-align:right;font-weight:bold;color:#0f172a;'{gt}${final_amt}.00 USD{lt}/td{gt}{lt}/tr{gt}{lt}/table{gt}{lt}p style='font-size:12px;color:#64748b;margin:0;'{gt}Active Portal: {portal_url}{lt}/p{gt}{lt}/div{gt}{lt}/div{gt}"
    msg = MIMEText(html, "html")
    msg["Subject"] = f"INVOICE #{inv_no} - {shop_name} (${final_amt}.00 USD)"
    msg["From"] = sender
    msg["To"] = to_email
    import os, json, urllib.request
    gurl = os.environ.get("GMAIL_WEBHOOK") or os.environ.get("gmail_webhook")
    if gurl:
        payload = json.dumps({"to": to_email, "subject": msg["Subject"], "html": html}).encode("utf-8")
        req = urllib.request.Request(gurl, data=payload, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req)
    else:
        srv = smtplib.SMTP_SSL(host, 465)
        srv.login(sender, pwd)
        srv.sendmail(sender, to_email, msg.as_string())
        srv.quit()
