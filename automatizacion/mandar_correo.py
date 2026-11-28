"""
Manda la reseña de la semana a tu Gmail (el repo es público: la reseña NO va en una issue).

    python3 mandar_correo.py resena.md semana.json

Necesita GMAIL_CORREO y GMAIL_CLAVE_APP: una «contraseña de aplicación» de Google (16 letras),
no la contraseña normal. Se manda de tu correo a tu correo. Los datos en bruto van adjuntos.
"""

import datetime as dt
import os
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path


def main():
    resena, datos = Path(sys.argv[1]), Path(sys.argv[2])
    correo, clave = os.environ.get("GMAIL_CORREO"), os.environ.get("GMAIL_CLAVE_APP")
    if not correo or not clave:
        sys.exit("ERROR: faltan los secretos GMAIL_CORREO y GMAIL_CLAVE_APP.")
    m = EmailMessage()
    m["Subject"] = f"Círculo Cerrado · reseña de la semana · {dt.date.today():%d/%m/%Y}"
    m["From"] = m["To"] = correo
    m.set_content(resena.read_text(encoding="utf-8"))
    m.add_attachment(datos.read_bytes(), maintype="application", subtype="json",
                     filename="datos-de-la-semana.json")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as srv:
        srv.login(correo, clave.replace(" ", ""))
        srv.send_message(m)
    print("==> Reseña mandada a tu Gmail.")


if __name__ == "__main__":
    main()
