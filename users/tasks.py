import os
import requests
from celery import shared_task
from environs import Env

env = Env()
env.read_env()

token = env.str('BOT_TOKEN')

@shared_task
def send_pdf_to_telegram(chat_id, pdf_path, caption="Sizning hisobotingiz"):
    url = f"https://api.telegram.org/bot{token}/sendDocument"

    try:
        with open(pdf_path, 'rb') as pdf_file:
            files = {'document': pdf_file}
            data = {'chat_id': chat_id, 'caption': caption}
            requests.post(url, data=data, files=files)
    finally:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)