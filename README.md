# 🛒 Cart Integrity & Proactive Substitution System (MVP)

A lightweight systems prototype inspired by quick-commerce platforms (e.g., Blinkit/Zepto) to simulate what happens **after an order is placed and inventory changes**.

---

## Problem

In quick commerce:

* Users place orders
* Items may go out of stock later
* Refunds are often issued at delivery

But refunds don’t fix broken meal plans or lost trust.

**Goal:** detect mismatches early and let users resolve their order before dispatch.

---

## What This Prototype Demonstrates

* Order snapshot preservation
* Post-order inventory drift detection
* Partial vs full stock failure handling
* Stock-aware substitute suggestions
* User decision loop (skip or substitute)
* Real-time price impact visibility
* Reminder state if user ignores alert

**Focus:** expectation management and user trust — not payments or logistics.

---

## System Flow

Cart → Order Snapshot → Inventory Change → Difference Engine → User Alert → Resolution → Updated Order

---

## Tech Stack

* Backend: FastAPI
* UI: Streamlit
* Language: Python
* Storage: In-memory (MVP)

---

## How to Run Locally

### 1️. Clone the repo

```bash
git clone <your-repo-link>
cd cart-integrity-proactive-substitution
```

---

### 22.  Install dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Start backend

```bash
uvicorn main:app --reload
```

Backend runs at:

```
http://127.0.0.1:8000
```

---

### 4. Start UI

In a new terminal:

```bash
streamlit run ui.py
```

---

## Demo Flow

1. Load products
2. Add item to cart
3. Place order
4. Simulate stock drop
5. Run integrity check
6. Apply substitute or skip
7. Observe reminder if ignored

---

## Future Improvements

* Substitute acceptance learning
* User preference memory
* Smart substitute ranking
* Inventory confidence scoring
* Event-driven alerts

---

## Why I Built This

To explore how quick-commerce systems can move from:

**reactive refunds → proactive trust management**

and to practice failure-aware backend design.

---

> Built as a learning prototype with iterative AI-assisted development.

**Open to feedback from folks working in quick commerce and product engineering.**
