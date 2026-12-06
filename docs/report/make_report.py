"""Build docs/Market_Pulse_Business_Report.pdf (same theme as the dashboard guide).

Run collect.py and charts.py first; they write the data and charts this script reads.
"""
import html
import os
import sys
from datetime import date

import pandas as pd
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image as RLImage, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
ROOT = os.path.dirname(DOCS)
CH = os.path.join(HERE, "charts")
OUT = os.path.join(DOCS, "Market_Pulse_Business_Report.pdf")
sys.path.insert(0, ROOT)
from branding import BRAND, LOGO_DARK, LOGO_LIGHT  # noqa: E402

# ---------------------------------------------------------------- theme (same as make_pdf.py)
FONT, FONT_B = "Helvetica", "Helvetica-Bold"
_F = "/System/Library/Fonts/Supplemental/"
if os.path.exists(_F + "Arial.ttf"):
    pdfmetrics.registerFont(TTFont("Arial", _F + "Arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", _F + "Arial Bold.ttf"))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial", boldItalic="Arial-Bold")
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
GREEN, RED = colors.HexColor("#15803d"), colors.HexColor("#b91c1c")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName=FONT_B, textColor=INK, fontSize=18, spaceAfter=6)
KICK = ParagraphStyle("K", fontName=FONT_B, fontSize=8.5, textColor=ORANGE, spaceAfter=2, leading=11)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName=FONT_B, textColor=BLUE, fontSize=12.5,
                    spaceBefore=8, spaceAfter=4)
BODY = ParagraphStyle("B", parent=ss["BodyText"], fontName=FONT, fontSize=10, leading=14.6, textColor=INK,
                      spaceAfter=5)
BUL = ParagraphStyle("BL", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3)
CAP = ParagraphStyle("CAP", parent=BODY, fontSize=8.3, leading=11, textColor=MUTED, spaceAfter=8)
CELL = ParagraphStyle("C", parent=BODY, fontSize=8.4, leading=10.6, spaceAfter=0)
CELLR = ParagraphStyle("CR", parent=CELL, alignment=2)
PAGE_W = A4[0] - 36 * mm


def P(t, st=BODY):
    return Paragraph(t, st)


def bullets(items):
    return [Paragraph(t, BUL, bulletText="•") for t in items]


def chart(name, width=PAGE_W, caption=None, max_h=120 * mm):
    path = os.path.join(CH, name)
    w, h = Image.open(path).size
    width = min(width, max_h * w / h)
    out = [RLImage(path, width=width, height=width * h / w)]
    if caption:
        out.append(P(caption, CAP))
    return KeepTogether(out)


def table(rows, widths, num_cols=(), header=True, zebra=True, color_cols=()):
    data = []
    for r_i, r in enumerate(rows):
        line = []
        for c_i, v in enumerate(r):
            st = CELLR if (c_i in num_cols and r_i > 0) else CELL
            txt = str(v) if "<" in str(v) else html.escape(str(v), quote=False)
            if r_i > 0 and c_i in color_cols and txt not in ("", "n/a"):
                col = "#15803d" if not txt.startswith("-") else "#b91c1c"
                txt = f"<font color='{col}'>{txt}</font>"
            line.append(Paragraph(txt, st))
        data.append(line)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF2FF")),
                  ("FONTNAME", (0, 0), (-1, 0), FONT_B)]
    if zebra:
        for i in range(2, len(rows), 2):
            style.append(("BACKGROUND", (0, i), (-1, i), CARD))
    t.setStyle(TableStyle(style))
    return t


def callout(text):
    t = Table([[P(text, BODY.clone("cb", spaceAfter=0))]], colWidths=[PAGE_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CARD), ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                           ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    return t


def section(kicker, title):
    return [P(kicker.upper(), KICK), P(title, H1)]


def page_chrome(canvas, doc):
    W, H = A4
    canvas.saveState()
    lw = 30 * mm
    canvas.drawImage(LOGO_DARK, 18 * mm, H - 12 * mm, lw, lw * LOGO_AR, mask="auto")
    canvas.setFont(FONT, 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(W - 18 * mm, H - 10.5 * mm, f"{BRAND['site']}  |  Call / WhatsApp {BRAND['phone']}")
    canvas.linkURL(BRAND["whatsapp"], (W - 80 * mm, H - 13 * mm, W - 18 * mm, H - 8 * mm), relative=0)
    canvas.setStrokeColor(LINE)
    canvas.line(18 * mm, H - 14.5 * mm, W - 18 * mm, H - 14.5 * mm)
    canvas.line(18 * mm, 14 * mm, W - 18 * mm, 14 * mm)
    canvas.drawString(18 * mm, 9.5 * mm, f"Market Pulse Business Report  |  {BRAND['org']}  |  Prepared by {BRAND['author']}")
    canvas.drawRightString(W - 18 * mm, 9.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    W, H = A4
    c = canvas
    c.saveState()
    c.setFillColor(DARKER); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(DARK); c.rect(0, 0, W, H * 0.40, stroke=0, fill=1)
    lw = 62 * mm
    c.drawImage(LOGO_LIGHT, 22 * mm, H - 38 * mm, lw, lw * LOGO_AR, mask="auto")
    c.setFillColor(ORANGE); c.setFont(FONT_B, 10)
    c.drawString(22 * mm, H - 62 * mm, "BUSINESS REPORT  |  5 DECEMBER 2025 TO 5 DECEMBER 2026")
    c.setFillColor(colors.white); c.setFont(FONT_B, 36)
    c.drawString(22 * mm, H - 79 * mm, "Global Markets Review")
    c.setFont(FONT_B, 20)
    c.drawString(22 * mm, H - 91 * mm, "A year of two halves")
    c.setFillColor(colors.HexColor("#AAB2BF")); c.setFont(FONT, 11.5)
    c.drawString(22 * mm, H - 105 * mm, "US and Indian equities, indices, ETFs, crypto, commodities and the rupee,")
    c.drawString(22 * mm, H - 111.5 * mm, "analysed with the Market Pulse dashboard on Yahoo Finance data.")
    c.setFillColor(colors.white); c.setFont(FONT, 10)
    c.drawString(22 * mm, H - 131 * mm, "Prepared by")
    c.setFont(FONT_B, 18); c.drawString(22 * mm, H - 140 * mm, BRAND["author"])
    c.setFillColor(colors.HexColor("#AAB2BF")); c.setFont(FONT, 11)
    c.drawString(22 * mm, H - 147 * mm, BRAND["role"])
    bx, by, bw, bh = 22 * mm, H - 167 * mm, 92 * mm, 12 * mm
    c.setFillColor(BLUE); c.roundRect(bx, by, bw, bh, 3 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white); c.setFont(FONT_B, 12)
    c.drawCentredString(bx + bw / 2, by + 4.2 * mm, f"Call / WhatsApp  {BRAND['phone']}")
    c.linkURL(BRAND["whatsapp"], (bx, by, bx + bw, by + bh), relative=0)
    c.setFillColor(colors.HexColor("#AAB2BF")); c.setFont(FONT, 10)
    c.drawString(bx + bw + 8 * mm, by + 6.5 * mm, BRAND["site"])
    c.drawString(bx + bw + 8 * mm, by + 1.5 * mm, f"Instagram {BRAND['instagram']}")
    shot = os.path.join(CH, "indices.png")
    sw, sh = Image.open(shot).size
    iw = W - 44 * mm; ih = iw * sh / sw
    c.setFillColor(colors.white)
    c.roundRect(22 * mm - 3 * mm, 24 * mm - 3 * mm, iw + 6 * mm, ih + 6 * mm, 2 * mm, stroke=0, fill=1)
    c.drawImage(shot, 22 * mm, 24 * mm, iw, ih)
    c.setFont(FONT, 8.5)
    c.drawCentredString(W / 2, 11 * mm, f"{BRAND['org']}  |  {date.today():%B %Y}  |  Not investment advice")
    c.restoreState()


# ---------------------------------------------------------------- data
S = pd.read_csv(os.path.join(HERE, "summary.csv"), index_col=0)
F = pd.read_csv(os.path.join(HERE, "fundamentals.csv"), index_col=0)


def pct(v, d=1):
    return "n/a" if pd.isna(v) else f"{v:+.{d}f}%"


def num(v, d=2):
    return "n/a" if pd.isna(v) else f"{v:,.{d}f}"


r = S["Period Return %"]
story = [Spacer(1, 1), PageBreak()]

# ---------------------------------------------------------------- 1 executive summary
story += section("Section 1", "Executive summary")
story += [
    P("This report reviews twelve months of market data, from 5 December 2025 to 5 December 2026, for the "
      "34 instruments tracked by the Market Pulse dashboard: 12 US large caps, 8 Indian large caps, 5 equity "
      "indices, 3 ETFs, 3 cryptocurrencies, and gold, crude oil and the dollar-rupee rate. Every number comes "
      "from adjusted daily prices published by Yahoo Finance and is calculated the same way the dashboard "
      "calculates it."),
    P("On the surface it was a quiet year. The S&amp;P 500 finished up 6.2% and the Nifty 50 down 1.9%. "
      "Underneath, it was anything but quiet. The headline indices swung by 15 to 20 percentage points "
      "between their highs and lows, leadership changed hands twice, and the riskiest assets lost more than "
      "half their value."),
    P("Seven findings stand out.", BODY.clone("b2", fontName=FONT_B)),
]
story += bullets([
    "<b>US large caps ended modestly higher, Indian benchmarks slightly lower.</b> S&amp;P 500 +6.2%, Dow Jones "
    "+5.9%, Nasdaq +2.6%; Nifty 50 -1.9%, Sensex -2.2%.",
    "<b>US gains came from old-economy and defensive names, not big tech.</b> Exxon Mobil (+43.0%), Johnson "
    "&amp; Johnson (+35.7%), Visa (+31.1%) and Apple (+24.5%) led. NVIDIA (-23.6%), Alphabet (-10.9%), "
    "Tesla (-9.8%), Meta (-6.8%) and Microsoft (-6.1%) all fell. Only 6 of the 12 US stocks beat the index.",
    "<b>Weakness in India was broad.</b> Six of the eight Indian stocks fell, with a median return of -15.3%. "
    "IT services (Infosys -24.3%, TCS -18.0%) and consumer names (Tata Motors PV -26.2%, ITC -21.8%) were "
    "hit hardest. ICICI Bank (+20.4%) was the clear exception.",
    "<b>The last quarter reversed the year.</b> From 30 September to 5 December the Nifty rose 13.6% and the "
    "Sensex 15.6%, while the S&amp;P 500 fell 4.6% and the Nasdaq 10.0%. NVIDIA lost 47.5% between its "
    "6 October high and 20 November.",
    "<b>Crypto was the worst asset class by a wide margin.</b> Bitcoin -51.9%, Ethereum -56.1%, Solana -57.6%. "
    "Bitcoin closed the period at its lowest level of the year, and it moved with US stocks rather than "
    "against them.",
    "<b>Commodities pulled in opposite directions.</b> Crude oil rose 38.4% but was the most volatile asset "
    "outside crypto. Gold fell 10.8% and finished 28.9% below its January high.",
    "<b>On a risk-adjusted basis, steady beat exciting.</b> The best Sharpe ratios belonged to Johnson &amp; "
    "Johnson (1.34), Exxon Mobil (1.31) and Visa (1.11). Energy also gave the best diversification, moving "
    "against the S&amp;P 500 on most days.",
])
kf = [["Measure", "S&P 500", "Nasdaq", "Nifty 50", "Sensex", "Bitcoin", "Gold", "Crude oil"]]
cols = ["^GSPC", "^IXIC", "^NSEI", "^BSESN", "BTC-USD", "GC=F", "CL=F"]
kf.append(["One-year return"] + [pct(S.loc[t, "Period Return %"]) for t in cols])
kf.append(["Annualised volatility"] + [f"{S.loc[t, 'Volatility %']:.1f}%" for t in cols])
kf.append(["Largest fall from peak"] + [f"{S.loc[t, 'Max Drawdown %']:.1f}%" for t in cols])
kf.append(["Sharpe ratio (4% risk-free)"] + [num(S.loc[t, "Sharpe"]) for t in cols])
story += [Spacer(1, 4), P("Key figures", H2),
          table(kf, [40 * mm] + [(PAGE_W - 40 * mm) / 7] * 7, num_cols=range(1, 8)),
          P("Returns are price returns on adjusted closes (dividends reinvested for stocks and ETFs). "
            "Volatility is the annualised standard deviation of daily returns.", CAP),
          PageBreak()]

# ---------------------------------------------------------------- 2 market overview
story += section("Section 2", "Market overview: a year of two halves")
story += [
    P("The chart below rebases the four main indices to 100 on 5 December 2025. For the first three months "
      "US and Indian markets moved together and both drifted lower. The paths split in April. US indices "
      "rallied hard through the second quarter and held near their highs until early October, while Indian "
      "indices spent most of the year 10 to 15% under water."),
    chart("indices.png", max_h=68 * mm, caption="Figure 1. Main equity indices, rebased to 100 on 5 December 2025. "
          "End values: S&amp;P 500 106, Nasdaq 103, Nifty 50 98, Sensex 98."),
    P("The final two months reversed that picture. US indices peaked on 6 October; by 20 November the "
      "S&amp;P 500 had fallen 11.6%, its deepest drawdown of the period. The Nifty made its low two days "
      "later, on 8 October, then gained 15.6% to finish within 2.4% of its January high. Over the year the two "
      "markets ended only 8 points apart, but an investor who looked at them in September would have seen "
      "a gap of more than 25 points."),
]
story += [CondPageBreak(90 * mm), P("Quarter by quarter", H2),
          chart("quarterly.png", width=128 * mm, caption="Figure 2. Quarterly returns. Q1 is measured from "
                "31 December 2025; the final column runs from 30 September to 5 December 2026."),
          P("The quarterly view shows how uneven the year was. Every asset in the table had at least one quarter "
            "that moved more than 10% against its full-year direction. Crude oil rose 76.6% in the first quarter "
            "and gave back 31.4% in the second. Bitcoin gained 42.7% in the third quarter and lost 48.5% in "
            "the fourth. For the equity indices, the second quarter delivered nearly all of the US gain "
            "(Nasdaq +21.4%), and the fourth quarter delivered all of India's recovery (Nifty +13.6%)."),
          PageBreak()]

# ---------------------------------------------------------------- 3 performance league table
story += section("Section 3", "Performance across all 34 instruments")
story += [
    P("Ranking every instrument by its one-year return makes the spread of outcomes clear. The top and bottom "
      "of the table are 100 percentage points apart. Of the 34 instruments, 16 gained and 18 lost. Energy "
      "and defensives are at the top, crypto at the bottom, and Indian stocks and US mega-cap tech fill most "
      "of the lower half."),
    chart("returns.png", max_h=175 * mm, caption="Figure 3. One-year total return, 5 December 2025 to "
          "5 December 2026. Green bars gained, red bars lost."),
    PageBreak(),
]

# ---------------------------------------------------------------- 4 US equities
us = S[S["Market"] == "US Equities"].sort_values("Period Return %", ascending=False)
story += section("Section 4", "US equities: leadership rotated away from tech")
story += [
    P("The 12 tracked US stocks returned a median of 6.9%, roughly in line with the S&amp;P 500, but the "
      "spread around that median was wide: from +43.0% for Exxon Mobil to -23.6% for NVIDIA. Seven of the "
      "twelve rose."),
    P("By sector, energy (+43.0%), healthcare (+35.7%) and financials (+17.0% on average, driven by Visa) led. "
      "Technology was flat on average (-1.7%), but only because Apple's 24.5% gain offset losses at Microsoft "
      "and NVIDIA. Communication services (Alphabet and Meta) averaged -8.9%."),
    P("NVIDIA deserves a separate mention. It was among the strongest names until early October, then fell "
      "47.5% in seven weeks, the largest drawdown of any US stock tracked. With annualised volatility of 53%, "
      "it behaved more like a cryptocurrency than a mega-cap stock over that stretch. Its correlation with "
      "the S&amp;P 500 (0.70) also means that its fall weighed on the index directly."),
    chart("sectors.png", caption="Figure 4. Average one-year return of the tracked stocks in each sector, "
          "US against India. Sector averages are built from 1 to 3 stocks each, so they describe this sample, "
          "not the whole sector."),
]
rows = [["Ticker", "Company", "Sector", "1Y return", "Volatility", "Sharpe", "Max fall"]]
for t, x in us.iterrows():
    rows.append([t, x["Name"], x["Sector"], pct(x["Period Return %"]), f"{x['Volatility %']:.1f}%",
                 num(x["Sharpe"]), f"{x['Max Drawdown %']:.1f}%"])
story += [CondPageBreak(80 * mm), P("US stocks ranked by one-year return", H2),
          table(rows, [17 * mm, 38 * mm, 30 * mm, 22 * mm, 22 * mm, 19 * mm, PAGE_W - 148 * mm],
                num_cols=(3, 4, 5, 6), color_cols=(3,)),
          PageBreak()]

# ---------------------------------------------------------------- 5 India
ind = S[S["Market"] == "India NSE"].sort_values("Period Return %", ascending=False)
story += section("Section 5", "Indian equities: broad weakness, a late recovery")
story += [
    P("India was the weaker of the two equity markets over the full year. Both benchmarks finished slightly "
      "down, but the tracked large caps did much worse than the indices: six of eight fell and the median "
      "return was -15.3%. Only ICICI Bank (+20.4%) and Sun Pharma (+4.7%) gained."),
    P("The losses were concentrated in two groups. IT services lost ground across the board, with Infosys "
      "down 24.3% and TCS down 18.0%; both had drawdowns close to 40%. Consumer names were weaker still, with "
      "Tata Motors PV down 26.2% and ITC down 21.8%. Among the heavyweights, Reliance Industries (-12.5%) and "
      "HDFC Bank (-12.7%) also fell, and HDFC Bank's 31.1% drawdown was unusually deep for a large private bank."),
    P("Currency made the result worse for anyone measuring in dollars. The rupee weakened 2.7% against the "
      "dollar over the year, so the Nifty's 1.9% loss in rupees becomes a loss of about 4.4% in dollars. "
      "The rupee did recover 3.7% from its July low, which helped the fourth-quarter rally for foreign holders."),
    callout("<b>A note on Tata Motors.</b> The original Tata Motors listing (TATAMOTORS.NS) no longer returns "
            "data from Yahoo Finance after the company split its passenger and commercial vehicle businesses. "
            "This report uses TMPV.NS, the passenger vehicle company, which carries the old price history. "
            "The dashboard has been updated to match."),
    Spacer(1, 6),
]
rows = [["Ticker", "Company", "Sector", "1Y return", "Volatility", "Sharpe", "Max fall"]]
for t, x in ind.iterrows():
    rows.append([t.replace(".NS", ""), x["Name"], x["Sector"], pct(x["Period Return %"]), f"{x['Volatility %']:.1f}%",
                 num(x["Sharpe"]), f"{x['Max Drawdown %']:.1f}%"])
story += [P("Indian stocks ranked by one-year return", H2),
          table(rows, [25 * mm, 43 * mm, 25 * mm, 21 * mm, 20 * mm, 17 * mm, PAGE_W - 151 * mm],
                num_cols=(3, 4, 5, 6), color_cols=(3,)),
          P("Prices are in rupees and include dividends. NSE symbols are shown without the .NS suffix.", CAP),
          PageBreak()]

# ---------------------------------------------------------------- 6 crypto, commodities, fx
story += section("Section 6", "Crypto, commodities and currency")
story += [
    P("Crypto", H2),
    P("All three cryptocurrencies lost more than half their value: Bitcoin -51.9%, Ethereum -56.1% and Solana "
      "-57.6%. Bitcoin peaked at about $96,900 on 14 January and finished the period at about $43,000, its "
      "lowest close of the year. The path was not a steady decline. Bitcoin rallied 42.7% in the third quarter, "
      "then fell 48.5% in the fourth, which is why its peak-to-trough fall (55.6%) is almost the same as its "
      "full-year loss."),
    P("The more important finding for portfolio purposes is how Bitcoin behaved relative to stocks. Its daily "
      "returns had a correlation of 0.44 with the S&amp;P 500, higher than gold's. In this period it acted as a "
      "leveraged version of US risk appetite, not as a hedge against it."),
    P("Commodities", H2),
    P("Crude oil was the second-best performer of the year at +38.4%, but it earned that return with "
      "annualised volatility of 57.6%, higher than Bitcoin's. Its quarters ran +76.6%, -31.4%, +30.1% and "
      "-8.0%. Oil's daily moves were negatively correlated with the S&amp;P 500 (-0.38) and strongly linked to "
      "Exxon Mobil (0.61), which explains much of Exxon's lead among US stocks."),
    P("Gold had a poor year by its own standards. It peaked on 29 January, fell 33.9% at its worst, and "
      "ended down 10.8%. The gold ETF (GLD) tracked it closely at -10.2%. Gold's correlation with the "
      "S&amp;P 500 was 0.36, so it gave less protection during the October and November sell-off than many "
      "investors would expect."),
    P("The rupee", H2),
    P("USD/INR rose 2.7% over the year, peaking at about 96.9 on 24 July before easing to the end of the "
      "period. With annualised volatility of 7.6%, the currency was by far the calmest series in the dataset, "
      "but even a small move matters when it applies to an entire cross-border portfolio."),
    chart("drawdowns.png", caption="Figure 5. Fall from running peak for selected assets. Bitcoin and NVIDIA "
          "finished near their worst points; the Nifty finished close to its high."),
    PageBreak(),
]

# ---------------------------------------------------------------- 7 risk and diversification
story += section("Section 7", "Risk and diversification")
story += [
    P("Return alone gives an incomplete picture. Figure 6 plots each instrument's return against its "
      "volatility. The best place to be is the top left: high return for low risk. Johnson &amp; Johnson, "
      "Visa, Exxon Mobil, Apple and ICICI Bank sit there. Crypto sits bottom right, with the highest risk and "
      "the worst return. The indices cluster at 14 to 22% volatility with small positive or negative returns, "
      "which is the usual benefit of holding a basket instead of single names."),
    chart("risk_return.png", max_h=92 * mm, caption="Figure 6. One-year return against annualised volatility, coloured by "
          "market. Crypto volatility is annualised over 365 trading days, everything else over 252."),
    CondPageBreak(150 * mm),
    P("Figure 7 shows how daily returns moved together. Three points matter for diversification:"),
]
corr_bullets = bullets([
    "<b>Energy was the true diversifier.</b> Crude oil (-0.38) and Exxon Mobil (-0.28) moved against the "
    "S&amp;P 500 on most days, which is why they helped most when tech sold off.",
    "<b>Bitcoin and gold did not hedge US stocks.</b> Both were positively correlated with the S&amp;P 500 "
    "(0.44 and 0.36).",
    "<b>The near-zero link between the S&amp;P 500 and the Nifty (0.00) overstates the benefit.</b> The two "
    "markets trade at different hours, so news on one day in New York shows up in Mumbai the next. Same-day "
    "correlations across time zones understate how connected the markets are. The divergence in the final "
    "quarter is still real, though, and it shows up in the price chart, not just the statistics.",
])
story += corr_bullets + [chart("correlation.png", width=108 * mm, caption="Figure 7. Correlation of daily "
                         "returns, 5 December 2025 to 5 December 2026. Each series uses its own trading days."),
                         PageBreak()]

# ---------------------------------------------------------------- 8 valuation
story += section("Section 8", "Valuation snapshot")
story += [
    P("Valuations at the end of the period tell a different story from price performance. Several of the "
      "year's losers now trade on undemanding multiples, while some winners have become expensive. The figures "
      "below are Yahoo Finance's snapshot on 5 and 6 December 2026 and are shown as reported."),
]
story += bullets([
    "<b>NVIDIA</b> trades on 14.9 times trailing and 8.4 times forward earnings after its fall, among the "
    "lowest multiples in the sample despite a 63% profit margin. The market is pricing in a sharp slowdown "
    "in earnings.",
    "<b>Walmart</b> (48.4x trailing), <b>Johnson &amp; Johnson</b> (40.7x) and <b>Apple</b> (38.5x) are the most "
    "richly valued of the profitable US names. All three were among the year's winners.",
    "<b>Tesla</b> stands apart at 451 times trailing earnings and 190 times forward, with a 3% profit margin.",
    "<b>Indian IT</b> looks cheaper than at any point in recent memory on these numbers: Infosys at 15.6x "
    "with a 4.4% dividend yield, TCS at 17.9x with 1.9%. ITC offers the highest yield in the sample at 5.3%.",
    "<b>Indian banks</b> trade at 18.8x (HDFC Bank) and 20.4x (ICICI Bank) trailing earnings and 2.2x to "
    "3.1x book value, with profit margins of 27 to 28%.",
])
story += [chart("valuation.png", caption="Figure 8. Forward P/E against one-year return. Tesla (forward "
                "P/E 190) is left off the chart so the scale stays readable.")]
rows = [["Ticker", "Company", "Mkt cap (bn)", "P/E", "Fwd P/E", "P/B", "Div yield", "Margin", "1Y return"]]
for t in list(us.index) + list(ind.index):
    f = F.loc[t]
    mc = pd.to_numeric(f["Market Cap"], errors="coerce") / 1e9
    ccy = "Rs " if t.endswith(".NS") else "$"
    rows.append([t.replace(".NS", ""), S.loc[t, "Name"], f"{ccy}{mc:,.0f}", num(f["P/E (TTM)"], 1),
                 num(f["Forward P/E"], 1), num(f["Price / Book"], 1),
                 "n/a" if pd.isna(f["Dividend Yield"]) else f"{f['Dividend Yield']:.2f}%",
                 "n/a" if pd.isna(f["Profit Margin"]) else f"{f['Profit Margin'] * 100:.0f}%",
                 pct(S.loc[t, "Period Return %"])])
story += [CondPageBreak(120 * mm), P("Valuation table", H2),
          table(rows, [25 * mm, 36 * mm, 21 * mm, 13 * mm, 14 * mm, 13 * mm, 17 * mm, 15 * mm, PAGE_W - 154 * mm],
                num_cols=range(2, 9), color_cols=(8,)),
          P("Market capitalisation is in billions of each stock's own currency (US dollars or Indian rupees). "
            "Margin is net profit margin. n/a means Yahoo Finance did not report the figure; Tata Motors PV "
            "has no trailing P/E because it reported a small loss after the demerger.", CAP),
          PageBreak()]

# ---------------------------------------------------------------- 9 implications
story += section("Section 9", "What this means for decision makers")
story += [
    P("This section draws general lessons from the data. It is not a recommendation to buy or sell any "
      "security, and anyone making investment decisions should consider their own circumstances or take "
      "professional advice."),
    P("1. Headline index returns hid most of the risk", H2),
    P("A 6% gain for the S&amp;P 500 and a 2% loss for the Nifty sound like a calm year. In practice both "
      "indices moved 15 to 20% from high to low, and single stocks routinely fell 30 to 50%. Reporting that "
      "only looks at start and end points would have missed almost everything that mattered. Drawdown and "
      "volatility belong next to return in any performance review."),
    P("2. Concentration in a few large tech names was costly", H2),
    P("Five of the six US mega-cap tech and communication names lost money, and NVIDIA lost nearly half its "
      "value in seven weeks. A portfolio built around the previous years' winners would have trailed a "
      "simple index fund. Position limits and regular rebalancing are the practical response."),
    P("3. Geographic diversification worked, but late", H2),
    P("Holding both US and Indian equities did not help for most of the year, because India lagged badly. "
      "It helped a great deal in the final quarter, when India rose 13.6% while the Nasdaq fell 10.0%. "
      "Diversification pays off unevenly and needs patience."),
    P("4. Currency risk is part of the return", H2),
    P("A 2.7% move in the rupee turned a small loss into a larger one for dollar-based investors in India. "
      "Businesses with cross-border revenue, costs or investments should measure performance in the currency "
      "they actually report in."),
    P("5. Assets sold as hedges did not hedge", H2),
    P("Bitcoin and gold were both positively correlated with US stocks and both lost money. The assets that "
      "actually moved against equities were oil and oil producers. Any hedging assumption is worth checking "
      "against recent data, which is exactly what the dashboard's correlation view is for."),
    P("Points to watch in the coming months", H2),
]
story += bullets([
    "Whether the Indian recovery that began on 8 October can carry the Nifty back above its January high, "
    "now only 2.4% away.",
    "Whether US tech finds a floor after the October to November sell-off, and whether low forward multiples "
    "for names like NVIDIA reflect value or falling earnings.",
    "Crude oil's direction, given its outsized effect on energy stocks and its role as the year's main "
    "diversifier.",
    "The rupee, after its July high near 97 per dollar.",
    "Bitcoin, which ended at its low for the year with no sign yet of a base.",
])
story += [PageBreak()]

# ---------------------------------------------------------------- 10 method
story += section("Section 10", "Method, data and limitations")
story += [
    P("<b>Data.</b> Daily adjusted prices for 34 instruments from Yahoo Finance via the yfinance Python "
      "package, 5 December 2025 to 5 December 2026. Fundamentals are a single snapshot taken from yfinance's "
      "Ticker.info on 5 and 6 December 2026."),
    P("<b>Calculations.</b> All metrics use the same code as the Market Pulse dashboard (analytics.py). Returns "
      "are measured over each instrument's own trading days. Volatility is annualised over 252 trading days "
      "(365 for crypto). The Sharpe ratio uses a 4% annual risk-free rate. Maximum drawdown is the largest "
      "fall from a running peak. Correlations use daily returns."),
    P("<b>Two corrections made while preparing this report.</b> First, when crypto (which trades every day) "
      "was mixed with stocks, the dashboard counted weekend gaps in stock prices as zero returns on some "
      "pandas versions, which understated stock volatility by roughly 17%. Returns are now computed per "
      "instrument. Second, Tata Motors was switched to its new symbol, TMPV.NS. Both fixes are in the "
      "dashboard code."),
    P("<b>Limitations.</b>"),
]
story += bullets([
    "The sample is 34 hand-picked instruments, so sector averages rest on one to three stocks each.",
    "Yahoo Finance data is unofficial and can contain gaps, late corrections or symbol changes.",
    "Index levels are price indices; stocks and ETFs are adjusted for dividends and splits.",
    "Same-day correlations between markets in different time zones understate how connected they are.",
    "Past performance does not predict future returns, and nothing in this report is investment advice.",
])

# ---------------------------------------------------------------- contact
contact = Table([
    [P("<font color='#D17300'><b>ABOUT THE AUTHOR</b></font>")],
    [P(f"<b>{BRAND['author']}</b>", BODY.clone("au", fontSize=18, leading=24))],
    [P(BRAND["role"])],
    [P("This report was produced with Market Pulse, a Streamlit dashboard built on yfinance. For training, "
       "custom analysis or questions about this report, get in touch:")],
    [P(f"<b>Call / WhatsApp:</b> <link href='{BRAND['whatsapp']}' color='#0673F9'>{BRAND['phone']}</link>")],
    [P(f"<b>Website:</b> <link href='{BRAND['site_url']}' color='#0673F9'>{BRAND['site']}</link>")],
    [P(f"<b>Instagram:</b> <link href='{BRAND['instagram_url']}' color='#0673F9'>{BRAND['instagram']}</link>")],
], colWidths=[PAGE_W])
contact.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CARD), ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE),
                             ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                             ("TOPPADDING", (0, 0), (0, 0), 14), ("BOTTOMPADDING", (0, -1), (-1, -1), 14)]))
story += [Spacer(1, 10), KeepTogether([P("Contact", H2), contact])]

# ---------------------------------------------------------------- appendix
story += [PageBreak()] + section("Appendix", "Full metrics for all 34 instruments")
rows = [["Ticker", "Name", "Market", "1Y return", "CAGR", "Volatility", "Sharpe", "Sortino", "Max fall"]]
for t, x in S.sort_values(["Market", "Period Return %"], ascending=[True, False]).iterrows():
    rows.append([t.replace(".NS", ""), x["Name"], x["Market"].replace("Commodities & FX", "Commod. / FX"),
                 pct(x["Period Return %"]), pct(x["CAGR %"]),
                 f"{x['Volatility %']:.1f}%", num(x["Sharpe"]), num(x["Sortino"]), f"{x['Max Drawdown %']:.1f}%"])
story += [table(rows, [24 * mm, 32 * mm, 27 * mm, 16 * mm, 16 * mm, 16 * mm, 15 * mm, 14 * mm, PAGE_W - 160 * mm],
                num_cols=range(3, 9), color_cols=(3,)),
          P("Sorted by market, then by return. Data: Yahoo Finance via yfinance.", CAP)]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm,
                        bottomMargin=18 * mm, title="Global Markets Review | Market Pulse Business Report",
                        author=BRAND["author"], subject=f"{BRAND['org']}  |  Call / WhatsApp {BRAND['phone']}")
doc.build(story, onFirstPage=cover_page, onLaterPages=page_chrome)
print("wrote", OUT)
