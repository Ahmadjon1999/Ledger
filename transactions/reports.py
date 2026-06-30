import io
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use('Agg')  # server uchun, ekransiz ishlaydi

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import matplotlib.ticker as ticker
import matplotlib.dates as mdates


def generate_plot(transactions, currency='SUM'):
    from decimal import Decimal
    from django.conf import settings

    rate = Decimal(str(settings.CURRENCY_RATES[currency]))

    dates = [t.date for t in transactions]
    incomes = [float(t.amount / rate) if t.type == 'income' else 0 for t in transactions]
    expenses = [float(t.amount / rate) if t.type == 'expense' else 0 for t in transactions]

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(dates, incomes, color='green', label='Kirim', linewidth=2)
    ax.plot(dates, expenses, color='red', label='Chiqim', linewidth=2)
    ax.set_title(f"Kirim va Chiqim dinamikasi ({currency})", fontsize=14, fontweight='bold')
    ax.legend(fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
    ax.tick_params(axis='x', labelsize=11, width=2, labelrotation=45)
    ax.tick_params(axis='y', labelsize=11, width=2)
    plt.yticks(fontweight='bold')
    plt.xticks(fontweight='bold')
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    fig.autofmt_xdate()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', dpi=150)
    plt.close()
    buf.seek(0)
    return buf


def generate_pie(transactions, type):
    from django.db.models import Sum

    cats = transactions.filter(type=type).values('category__name').annotate(total=Sum('amount')).order_by('category__name')

    if not cats:
        return None

    labels = [c['category__name'] for c in cats]
    sizes = [float(c['total']) for c in cats]
    colors = ['#ff6b6b', '#feca57', '#48dbfb', '#ff9ff3', '#54a0ff']

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
           pctdistance=0.85, labeldistance=1.1)  # label uzoqroq
    ax.set_title(f"{'Kirim' if type == 'income' else 'Chiqim'} kategoriyalar kesimida")

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    buf.seek(0)
    return buf


def generate_pdf(transactions, period, currency):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Sarlavha
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, f"Hisobot: {period} | {currency}")

    # Plot grafik
    plot_buf = generate_plot(transactions, currency)  # ← currency qo'sh
    plot_img = ImageReader(plot_buf)
    c.drawImage(plot_img, 50, height - 350, width=500, height=250)

    # Pie - chiqim
    pie_expense = generate_pie(transactions, 'expense')
    if pie_expense:
        pie_img = ImageReader(pie_expense)
        c.drawImage(pie_img, 50, height - 650, width=240, height=250)

    # Pie - kirim
    pie_income = generate_pie(transactions, 'income')
    if pie_income:
        pie_img = ImageReader(pie_income)
        c.drawImage(pie_img, 310, height - 650, width=240, height=250)

    c.save()
    buf.seek(0)
    return buf