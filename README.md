# BriefReady

Turn a vague client project request into a clear brief in seconds.

BriefReady reads what the client sent and separates:
- ✅ **Confirmed** — stated clearly in their own words
- ⚠️ **Unclear** — mentioned but too vague to act on
- ❌ **Missing** — details never mentioned

No external AI API. Fully rule-based NLP engine built from scratch.

## Live Demo
https://briefready.onrender.com

## Try these examples

**Vague request (bad):**
> I need a website for my business. Should look professional and modern.
> Need all the important pages and features. Want it done quickly.

**Result:** 0 confirmed, 4 unclear, 8 missing — app shows exactly what to ask.

---

**Clearer request:**
> Build an e-commerce site for a bakery. Need home, shop, contact pages.
> Budget Rs 20000, deadline by 20 December. Payment via Razorpay.

**Result:** 5+ confirmed — brief auto-generates with client's own words.

---

**App request:**
> Create a fitness app ASAP with login, booking and admin panel.
> Should be modern and user-friendly.

**Result:** login, booking, admin panel confirmed. "ASAP" and "modern" flagged as unclear.

---

**Another vague one:**
> Build something like Amazon but for local shops.
> Should be fast, good-looking and easy to use. ASAP.

**Result:** Every detail unclear or missing — app generates full question list.

## Run locally
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Run tests
```bash
python -m pytest
```

## How it works
1. Paste the client's message into the text box
2. BriefReady scans for 11 project details (type, pages, features, budget, deadline and more)
3. Each detail is marked confirmed, unclear or missing
4. A draft brief is generated using only the client's own words — no assumptions
5. A prioritised question list is generated for the missing and unclear details

## Tech stack
- Python, Flask
- Rule-based NLP (analyser.py) — no external AI API
- HTML, CSS, JavaScript (no framework)
- Deployed on Render

## Team
- Divya K — Backend, analyser engine, API, tests, deploy
- Vijay S — Frontend, UI design