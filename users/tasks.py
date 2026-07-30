import base64
import io
import requests
from celery import shared_task
from environs import Env

env = Env()
env.read_env()

token = env.str('BOT_TOKEN')

@shared_task
def send_pdf_to_telegram(chat_id, pdf_b64, caption="Sizning hisobotingiz"):
    pdf_bytes = base64.b64decode(pdf_b64)
    pdf_file = io.BytesIO(pdf_bytes)
    pdf_file.name = 'report.pdf'

    url = f"https://api.telegram.org/bot{token}/sendDocument"
    files = {'document': pdf_file}
    data = {'chat_id': chat_id, 'caption': caption}
    requests.post(url, data=data, files=files)