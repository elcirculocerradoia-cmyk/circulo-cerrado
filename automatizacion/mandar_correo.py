"""
Manda la reseña de la semana a tu Gmail (el repo es público: la reseña NO va en una issue).

    python3 mandar_correo.py resena.md semana.json

Necesita GMAIL_CORREO y GMAIL_CLAVE_APP: una «contraseña de aplicación» de Google (16 letras),
no la contraseña normal. Se manda de tu correo a tu correo. Los datos en bruto van adjuntos.
"""

import datetime as dt
import os
import re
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
    # Al copiar de Google se cuelan espacios raros (de no separación) y saltos de línea: fuera.
    correo = re.sub(r"\s", "", correo)
    clave = re.sub(r"\s", "", clave)
    # Pistas para el registro público SIN enseñar nada secreto.
    print(f"  correo: {'@' in correo and correo.endswith(('gmail.com', 'googlemail.com'))} (¿es un Gmail?), "
          f"clave: {len(clave)} letras (tienen que ser 16), solo letras: {clave.isalpha() and clave.isascii()}",
          flush=True)
    m.replace_header("From", correo)
    m.replace_header("To", correo)
    ultimo = None
    for puerto in (465, 587):          # si una puerta de Gmail corta, se prueba la otra
        try:
            if puerto == 465:
                srv = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60)
            else:
                srv = smtplib.SMTP("smtp.gmail.com", 587, timeout=60)
                srv.starttls()
            with srv:
                srv.login(correo, clave)
                srv.send_message(m)
            print("==> Reseña mandada a tu Gmail.")
            return
        except smtplib.SMTPAuthenticationError as e:
            sys.exit(f"ERROR: Gmail no acepta el correo y la clave ({e.smtp_code}). Revisa los secretos.")
        except (smtplib.SMTPException, OSError) as e:
            ultimo = e
            print(f"  Gmail (puerto {puerto}) ha fallado: {type(e).__name__}", flush=True)
    sys.exit(f"ERROR: no he podido mandar el correo: {type(ultimo).__name__}")


if __name__ == "__main__":
    main()
