"""Build docs/Market_Pulse_Dashboard.pdf from the screenshots and source files."""

import os
from datetime import date

import sys

import numpy as np
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(HERE, "screenshots")
CROPS = os.path.join(HERE, "_crops")
OUT = os.path.join(HERE, "Market_Pulse_Dashboard.pdf")
os.makedirs(CROPS, exist_ok=True)
sys.path.insert(0, ROOT)
from branding import BRAND, LOGO_DARK, LOGO_LIGHT  # noqa: E402

# Arial if available (Classroom Tech handouts use it), else built-in Helvetica
FONT, FONT_B = "Helvetica", "Helvetica-Bold"
_F = "/System/Library/Fonts/Supplemental/"
if os.path.exists(_F + "Arial.ttf"):
    pdfmetrics.registerFont(TTFont("Arial", _F + "Arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", _F + "Arial Bold.ttf"))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold",
                                  italic="Arial", boldItalic="Arial-Bold")
    FONT, FONT_B = "Arial", "Arial-Bold"
LOGO_AR = Image.open(LOGO_DARK).size[1] / Image.open(LOGO_DARK).size[0]

BLUE = colors.HexColor("#0673F9")
ORANGE = colors.HexColor("#D17300")
DARK = colors.HexColor("#16191D")
DARKER = colors.HexColor("#0B0C0E")
CARD = colors.HexColor("#F6F7F9")
INK = colors.HexColor("#16191D")
MUTED = colors.HexColor("#6b7280")
LINE = colors.HexColor("#e5e7eb")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName=FONT_B, textColor=INK, fontSize=18, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName=FONT_B, textColor=BLUE, fontSize=13,
                    spaceBefore=10, spaceAfter=6)
BODY = ParagraphStyle("B", parent=ss["BodyText"], fontName=FONT, fontSize=10, leading=14.5, textColor=INK)
SMALL = ParagraphStyle("S", parent=BODY, fontSize=8.5, leading=11, textColor=MUTED)
CELL = ParagraphStyle("C", parent=BODY, fontSize=9, leading=12)
CODE = ParagraphStyle("Code", fontName="Courier", fontSize=6.9, leading=8.4, textColor=INK)
TITLE = ParagraphStyle("T", parent=H1, fontSize=30, leading=36, alignment=TA_CENTER)
SUB = ParagraphStyle("Sub", parent=BODY, fontSize=12, alignment=TA_CENTER, textColor=MUTED)

PAGE_W = A4[0] - 36 * mm


def crop(name, box_frac=None, out=None):
    """Crop a screenshot (fractions of width/height) and trim the white bottom."""
    im = Image.open(os.path.join(SHOTS, name)).convert("RGB")
    w, h = im.size
    if box_frac:
        l, t, r, b = box_frac
        im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    arr = np.asarray(im.convert("L"))
    rows = np.where(arr.min(axis=1) < 245)[0]
    if len(rows):
        im = im.crop((0, 0, im.width, min(im.height, rows[-1] + 30)))
    path = os.path.join(CROPS, out or name)
    im.save(path)
    return path


def img(path, width=PAGE_W, max_h=230 * mm):
    w, h = Image.open(path).size
    width = min(width, max_h * w / h)
    return RLImage(path, width=width, height=width * h / w)


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF2FF")),
                  ("FONTNAME", (0, 0), (-1, 0), FONT_B)]
    t.setStyle(TableStyle(style))
    return t


def page_chrome(canvas, doc):
    """Brand header and footer on every inner page."""
    W, H = A4
    canvas.saveState()
    lw = 30 * mm
    canvas.drawImage(LOGO_DARK, 18 * mm, H - 12 * mm, lw, lw * LOGO_AR, mask="auto")
    canvas.setFont(FONT, 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(W - 18 * mm, H - 10.5 * mm,
                           f"{BRAND['site']}  |  Call / WhatsApp {BRAND['phone']}")
    canvas.linkURL(BRAND["whatsapp"], (W - 80 * mm, H - 13 * mm, W - 18 * mm, H - 8 * mm), relative=0)
    canvas.setStrokeColor(LINE)
    canvas.line(18 * mm, H - 14.5 * mm, W - 18 * mm, H - 14.5 * mm)
    canvas.line(18 * mm, 14 * mm, W - 18 * mm, 14 * mm)
    canvas.drawString(18 * mm, 9.5 * mm, f"Market Pulse  |  {BRAND['org']}  |  Prepared by {BRAND['author']}")
    canvas.drawRightString(W - 18 * mm, 9.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    """Dark Classroom Tech cover."""
    W, H = A4
    c = canvas
    c.saveState()
    c.setFillColor(DARKER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(DARK)
    c.rect(0, 0, W, H * 0.42, stroke=0, fill=1)
    lw = 62 * mm
    c.drawImage(LOGO_LIGHT, 22 * mm, H - 38 * mm, lw, lw * LOGO_AR, mask="auto")
    c.setFillColor(ORANGE)
    c.setFont(FONT_B, 10)
    c.drawString(22 * mm, H - 62 * mm, "PROJECT GUIDE  |  STREAMLIT + YFINANCE")
    c.setFillColor(colors.white)
    c.setFont(FONT_B, 40)
    c.drawString(22 * mm, H - 80 * mm, "Market Pulse")
    c.setFont(FONT_B, 22)
    c.drawString(22 * mm, H - 92 * mm, "Dashboard")
    c.setFillColor(colors.HexColor("#AAB2BF"))
    c.setFont(FONT, 12)
    c.drawString(22 * mm, H - 106 * mm, "A multi-filter market dashboard for stocks, indices, ETFs, crypto and FX")
    c.drawString(22 * mm, H - 113 * mm, "built on live Yahoo Finance data.")
    # author block
    c.setFillColor(colors.white)
    c.setFont(FONT, 10)
    c.drawString(22 * mm, H - 134 * mm, "Prepared by")
    c.setFont(FONT_B, 18)
    c.drawString(22 * mm, H - 143 * mm, BRAND["author"])
    c.setFillColor(colors.HexColor("#AAB2BF"))
    c.setFont(FONT, 11)
    c.drawString(22 * mm, H - 150 * mm, BRAND["role"])
    # call button
    bx, by, bw, bh = 22 * mm, H - 170 * mm, 92 * mm, 12 * mm
    c.setFillColor(BLUE)
    c.roundRect(bx, by, bw, bh, 3 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(FONT_B, 12)
    c.drawCentredString(bx + bw / 2, by + 4.2 * mm, f"Call / WhatsApp  {BRAND['phone']}")
    c.linkURL(BRAND["whatsapp"], (bx, by, bx + bw, by + bh), relative=0)
    c.setFillColor(colors.HexColor("#AAB2BF"))
    c.setFont(FONT, 10)
    c.drawString(bx + bw + 8 * mm, by + 6.5 * mm, BRAND["site"])
    c.drawString(bx + bw + 8 * mm, by + 1.5 * mm, f"Instagram {BRAND['instagram']}")
    c.linkURL(BRAND["site_url"], (bx + bw + 8 * mm, by + 5 * mm, bx + bw + 50 * mm, by + 10 * mm), relative=0)
    # screenshot preview
    shot = crop("1_overview.png", (0.215, 0.0, 1.0, 0.36), "cover.png")
    iw = W - 44 * mm
    sw, sh = Image.open(shot).size
    ih = min(iw * sh / sw, 92 * mm)
    iw = ih * sw / sh
    c.setFillColor(colors.white)
    c.roundRect((W - iw) / 2 - 2 * mm, 22 * mm - 2 * mm, iw + 4 * mm, ih + 4 * mm, 2 * mm, stroke=0, fill=1)
    c.drawImage(shot, (W - iw) / 2, 22 * mm, iw, ih)
    c.setFont(FONT, 8.5)
    c.drawCentredString(W / 2, 11 * mm, f"{BRAND['org']}  |  {date.today():%B %Y}")
    c.restoreState()


MAIN = (0.215, 0.0, 1.0, 1.0)  # main area without the sidebar
story = []

# ---------------- cover ----------------
story += [Spacer(1, 1), PageBreak()]  # the cover is painted by cover_page()

# ---------------- intro ----------------
story += [
    Paragraph("1. What the dashboard does", H1),
    Paragraph(
        "Market Pulse downloads price history, company profiles, income statements and dividend "
        "records from Yahoo Finance using the <b>yfinance</b> Python package, then presents them in a "
        "Streamlit web app. A sidebar of filters controls which instruments are loaded, the time window "
        "and bar size, how charts are drawn, and which tickers pass a simple risk/return screen. "
        "Every view updates as soon as a filter changes.", BODY),
    Spacer(1, 6),
    Paragraph(
        "It covers 34 preset instruments across six markets (US equities, Indian NSE stocks, indices, "
        "ETFs, crypto, commodities and FX), and any other Yahoo symbol can be typed into the custom "
        "ticker box, for example <font face='Courier'>NFLX</font>, "
        "<font face='Courier'>WIPRO.NS</font> or <font face='Courier'>DOGE-USD</font>.", BODY),
    Paragraph("yfinance functions used", H2),
    table([
        ["Call", "Used for"],
        ["yf.download(tickers, start, end, interval, auto_adjust=True)",
         "Adjusted OHLCV history for all selected tickers in one request"],
        ["yf.Ticker(t).info", "Name, sector, industry, market cap, P/E, P/B, dividend yield, beta, margins, 52-week range"],
        ["yf.Ticker(t).income_stmt", "Annual revenue, gross profit, operating income, net income, EBITDA, EPS"],
        ["yf.Ticker(t).dividends", "Dividend payment history"],
    ], [72 * mm, PAGE_W - 72 * mm]),
    Paragraph("Project structure", H2),
    table([
        ["File", "Role"],
        ["app.py", "Streamlit layout: sidebar filters, five tabs and all charts (Plotly)"],
        ["data.py", "Every yfinance call, wrapped in st.cache_data so repeat views are instant (prices cached 1 h, fundamentals 6 h)"],
        ["analytics.py", "SMA, EMA, Bollinger Bands, RSI, MACD; returns, drawdown, CAGR, volatility, Sharpe, Sortino"],
        ["config.py", "Ticker universe with market and sector tags, period presets, intervals, fundamentals field map"],
        ["requirements.txt", "streamlit, yfinance, pandas, numpy, plotly, matplotlib"],
        [".streamlit/config.toml", "Theme colour and headless server setting"],
        ["docs/capture_screenshots.py, docs/make_pdf.py", "Rebuild the screenshots and this PDF"],
    ], [52 * mm, PAGE_W - 52 * mm]),
    Paragraph("Running it", H2),
    Preformatted("python3 -m venv .venv\nsource .venv/bin/activate\n"
                 "pip install -r requirements.txt\nstreamlit run app.py", CODE.clone("c2", fontSize=9, leading=12)),
    Paragraph("The app opens at http://localhost:8501. Use the refresh button at the bottom of the "
              "sidebar to clear the cache and pull fresh data.", BODY),
    PageBreak(),
]

# ---------------- filters ----------------
sidebar = img(crop("1_overview.png", (0, 0.03, 0.17, 1.0), "sidebar.png"), width=50 * mm, max_h=205 * mm)
filters = table([
    ["Group", "Filter", "Effect"],
    ["1. Universe", "Market", "US Equities, India NSE, Indices, ETFs, Crypto, Commodities & FX"],
    ["", "Sector", "Options narrow to sectors present in the chosen markets"],
    ["", "Tickers", "Multi-select from the filtered universe"],
    ["", "Custom tickers", "Comma-separated Yahoo symbols added on top"],
    ["2. Time", "Range", "Preset slider (1M, 3M, 6M, YTD, 1Y, 3Y, 5Y, 10Y) or custom start/end dates"],
    ["", "Interval", "Daily, weekly or monthly bars; annualisation adjusts (252 / 52 / 12)"],
    ["3. Chart", "Price field", "Close, Open, High or Low for the comparison chart"],
    ["", "Chart type", "Candlestick, OHLC, Line or Area on the Technicals tab"],
    ["", "Rebase / Log", "Rebase all series to 100 at the start date; log y-axis"],
    ["", "Indicators", "SMA 20/50/200, EMA 20, Bollinger Bands, Volume, RSI(14), MACD"],
    ["4. Screener", "Return range", "Keep tickers whose period return lies in the range"],
    ["", "Max volatility", "Upper limit on annualised volatility"],
    ["", "Min Sharpe", "Lower limit on Sharpe ratio"],
    ["", "Apply to charts", "When on, tickers failing the screen are removed from every tab"],
    ["", "Risk-free rate", "Used in the Sharpe and Sortino ratios"],
], [22 * mm, 24 * mm, PAGE_W - 50 * mm - 52 * mm])
layout = Table([[sidebar, filters]], colWidths=[54 * mm, PAGE_W - 54 * mm])
layout.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story += [Paragraph("2. Sidebar filters", H1),
          Paragraph("Filters are grouped into four numbered sections. Changing any of them re-runs "
                    "the script; downloads are cached by (tickers, dates, interval), so only new "
                    "combinations hit Yahoo Finance.", BODY),
          Spacer(1, 6), layout, PageBreak()]

# ---------------- tabs ----------------
tabs = [
    ("1_overview.png", "3. Overview tab",
     "KPI cards show the last price and the return over the selected period. The main chart compares "
     "every selected ticker, rebased to 100 by default so different price levels sit on one scale. "
     "Below it, the screener table lists return, CAGR, volatility, Sharpe, Sortino, max drawdown and "
     "best/worst bars, with a pass mark for tickers that meet the screener limits, next to a ranked "
     "bar chart of period returns."),
    ("2_technicals.png", "4. Technicals tab",
     "Pick one ticker for a detailed chart. The price panel follows the chart-type filter and carries "
     "the chosen moving averages and Bollinger Bands. Volume (coloured by up/down bar), RSI with 30/70 "
     "guides, and MACD with its signal line and histogram appear as extra panels when selected."),
    ("3_risk.png", "5. Risk & Returns tab",
     "A risk-return scatter (bubble size tracks Sharpe), the correlation matrix of returns, drawdown "
     "from running peak, the distribution of bar returns, rolling annualised volatility with an "
     "adjustable window, and a calendar heatmap of monthly returns for a chosen ticker."),
    ("4_fundamentals.png", "6. Fundamentals tab",
     "A snapshot table built from Ticker.info, a bar chart to compare any numeric field across "
     "tickers, and a deep dive into one company's annual income statement and dividend history. "
     "Indices, crypto and FX carry few fundamentals, so those cells show a dash."),
    ("5_data.png", "7. Data tab",
     "The raw table for any OHLCV field, newest first, with download buttons for the prices and the "
     "full screener as CSV files."),
]
for fname, title, text in tabs:
    story += [Paragraph(title, H1), Paragraph(text, BODY), Spacer(1, 6),
              img(crop(fname, (0.215, 0.13, 1.0, 1.0)), max_h=205 * mm), PageBreak()]

# ---------------- metrics ----------------
story += [
    Paragraph("8. How the numbers are calculated", H1),
    table([
        ["Metric", "Formula"],
        ["Bar return", "r<sub>t</sub> = P<sub>t</sub> / P<sub>t-1</sub> - 1 on adjusted close"],
        ["Period return", "P<sub>last</sub> / P<sub>first</sub> - 1"],
        ["CAGR", "(1 + period return)<super>1/years</super> - 1, shown when the window is at least about a year"],
        ["Annualised volatility", "std(r) x sqrt(N), N = 252 daily, 52 weekly, 12 monthly"],
        ["Sharpe ratio", "(mean(r) x N - risk-free rate) / annualised volatility"],
        ["Sortino ratio", "Same numerator, divided by annualised std of negative returns only"],
        ["Drawdown", "P<sub>t</sub> / max(P<sub>0..t</sub>) - 1; max drawdown is its minimum"],
        ["SMA / EMA", "Rolling mean / exponential mean (span n) of close"],
        ["Bollinger Bands", "SMA 20 plus and minus 2 rolling standard deviations"],
        ["RSI (14)", "100 - 100 / (1 + avg gain / avg loss), Wilder smoothing"],
        ["MACD", "EMA 12 - EMA 26; signal = EMA 9 of MACD; histogram = MACD - signal"],
        ["Correlation", "Pearson correlation of bar returns over the selected window"],
    ], [42 * mm, PAGE_W - 42 * mm]),
    Spacer(1, 10),
    Paragraph("Notes and limits", H2),
    Paragraph("Prices are split and dividend adjusted (auto_adjust=True). Yahoo Finance data is "
              "unofficial and can have gaps or delays; tickers that return nothing are listed in a "
              "warning instead of breaking the page. The dashboard is a research and teaching tool, "
              "not investment advice.", BODY),
    PageBreak(),
]

# ---------------- contact ----------------
contact = Table([
    [Paragraph(f"<font color='#D17300'><b>ABOUT THE AUTHOR</b></font>", BODY)],
    [Paragraph(f"<b>{BRAND['author']}</b>", BODY.clone("au", fontSize=18, leading=24))],
    [Paragraph(f"{BRAND['role']}", BODY)],
    [Spacer(1, 4)],
    [Paragraph("This dashboard and guide were prepared by Classroom Tech for hands-on learning in "
               "Python, data analysis and visualisation. For training, batches or questions about "
               "this project, get in touch:", BODY)],
    [Spacer(1, 4)],
    [Paragraph(f"<b>Call / WhatsApp:</b> <link href='{BRAND['whatsapp']}' color='#0673F9'>{BRAND['phone']}</link>", BODY)],
    [Paragraph(f"<b>Website:</b> <link href='{BRAND['site_url']}' color='#0673F9'>{BRAND['site']}</link>", BODY)],
    [Paragraph(f"<b>Instagram:</b> <link href='{BRAND['instagram_url']}' color='#0673F9'>{BRAND['instagram']}</link>", BODY)],
], colWidths=[PAGE_W])
contact.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CARD),
                             ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                             ("TOPPADDING", (0, 0), (0, 0), 14), ("BOTTOMPADDING", (0, -1), (-1, -1), 14),
                             ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE)]))
story += [Paragraph("9. Contact", H1), Spacer(1, 4), contact, PageBreak()]

# ---------------- code appendix ----------------
story.append(Paragraph("Appendix: source code", H1))
for f in ["requirements.txt", ".streamlit/config.toml", "config.py", "data.py", "analytics.py", "app.py"]:
    src = open(os.path.join(ROOT, f), encoding="utf-8").read().replace("\t", "    ")
    story += [Paragraph(f, H2), Preformatted(src, CODE, maxLineLength=118), Spacer(1, 6)]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=20 * mm, bottomMargin=18 * mm,
                        title="Market Pulse Dashboard | Classroom Tech", author=BRAND["author"],
                        subject=f"{BRAND['org']}  |  Call / WhatsApp {BRAND['phone']}")
doc.build(story, onFirstPage=cover_page, onLaterPages=page_chrome)
print("wrote", OUT)
