#!/usr/bin/env python3
"""Envoi SMTP fiable pour CamDistrib-Bot.

Usage: python3 send_mail.py <fichier_json>
Le JSON contient: to, subject, body_file, attachments (liste), password, user.
Le fichier JSON est supprime apres envoi (secret).
"""
import json
import os
import smtplib
import sys
from email.message import EmailMessage
from email.utils import formatdate

req_path = sys.argv[1]
with open(req_path, encoding="utf-8") as fh:
    req = json.load(fh)
os.remove(req_path)

user = req["user"]
password = req["password"]
msg = EmailMessage()
msg["From"] = user
msg["To"] = req["to"]
msg["Subject"] = req["subject"]
msg["Date"] = formatdate(localtime=True)

with open(req["body_file"], encoding="utf-8") as fh:
    body = fh.read()
msg.set_content("Voir la version HTML ci-jointe.")
if "<html" in body.lower():
    msg.add_alternative(body, subtype="html")
else:
    msg.set_content(body)

for path in req.get("attachments", []):
    if os.path.exists(path):
        with open(path, "rb") as fh:
            msg.add_attachment(
                fh.read(),
                maintype="application",
                subtype="octet-stream",
                filename=os.path.basename(path),
            )

with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
    smtp.starttls()
    smtp.login(user, password)
    smtp.send_message(msg)

print("OK")
