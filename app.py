from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

# Demo products. Replace these with your real store inventory.
PRODUCTS = [
    {"name": "Cotton T-Shirt", "price": 499, "category": "clothing", "description": "Soft cotton T-shirt, sizes S to XL."},
    {"name": "Wireless Earbuds", "price": 1499, "category": "electronics", "description": "Bluetooth earbuds with charging case."},
    {"name": "Travel Backpack", "price": 999, "category": "bags", "description": "Water-resistant everyday backpack."},
    {"name": "Steel Water Bottle", "price": 299, "category": "home", "description": "750 ml reusable steel bottle."},
    {"name": "HP Laptop", "price": 45000, "category": "laptop", "description": "HP laptop for students and office work."},
    {"name": "Dell Laptop", "price": 48000, "category": "laptop", "description": "Dell laptop for everyday use."},
    {"name": "Lenovo Laptop", "price": 42000, "category": "laptop", "description": "Lenovo laptop for work and study."},
    {"name": "Acer Laptop", "price": 38999, "category": "laptop", "description": "Acer laptop for everyday computing."},
]

def is_kannada(text):
    return any("\\u0c80" <= ch <= "\\u0cff" for ch in text)

def format_products(items):
    return "\\n".join(
        f'• {p["name"]} — ₹{p["price"]:,}\\n  {p["description"]}'
        for p in items
    )

def reply_to(message):
    q = message.lower().strip()
    kannada = is_kannada(message)

    if not q:
        return "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ನಮೂದಿಸಿ." if kannada else "Please type a question."

    # Category + budget search, e.g. "laptop under 50000".
    budget_match = re.search(r"(?:under|below|less than|ಅಡಿಯಲ್ಲಿ|ಕಡಿಮೆ)\\s*₹?\\s*([\\d,]+)", q)
    asks_laptop = any(word in q for word in ["laptop", "ಲ್ಯಾಪ್‌ಟಾಪ್", "ಲ್ಯಾಪ್ಟಾಪ್"])

    if asks_laptop:
        laptops = [p for p in PRODUCTS if p["category"] == "laptop"]
        if budget_match:
            budget = int(budget_match.group(1).replace(",", ""))
            found = [p for p in laptops if p["price"] <= budget]
            if found:
                title = f"₹{budget:,} ಒಳಗಿನ ಲ್ಯಾಪ್‌ಟಾಪ್‌ಗಳು:\\n" if kannada else f"Laptops under ₹{budget:,}:\\n"
                return title + format_products(found)
            return f"₹{budget:,} ಒಳಗೆ ಲ್ಯಾಪ್‌ಟಾಪ್ ಸಿಗಲಿಲ್ಲ." if kannada else f"No demo laptops found under ₹{budget:,}."
        return ("ನಮ್ಮ ಲ್ಯಾಪ್‌ಟಾಪ್‌ಗಳು:\\n" if kannada else "Our laptops:\\n") + format_products(laptops)

    # Search by product name.
    words = re.findall(r"[a-zA-Z0-9]+", q)
    matches = [p for p in PRODUCTS if any(w in p["name"].lower() for w in words if len(w) > 2)]
    if matches:
        p = matches[0]
        return f'{p["name"]} costs ₹{p["price"]:,}. {p["description"]}'

    if any(k in q for k in ["product", "products", "catalog", "items", "ಉತ್ಪನ್ನ", "ಏನು ಇದೆ"]):
        return ("ನಮ್ಮ ಉತ್ಪನ್ನಗಳು:\\n" if kannada else "Here are our products:\\n") + format_products(PRODUCTS)

    if any(k in q for k in ["price", "cost", "how much", "ಬೆಲೆ", "ಎಷ್ಟು"]):
        return "ಯಾವ ಉತ್ಪನ್ನದ ಬೆಲೆ ಬೇಕು? ಹೆಸರನ್ನು ಬರೆಯಿರಿ." if kannada else "Which product's price would you like? Please type its name."

    if any(k in q for k in ["shipping", "delivery", "deliver", "ಡೆಲಿವರಿ", "ವಿತರಣೆ", "ಶಿಪ್ಪಿಂಗ್"]):
        return ("ಕರ್ನಾಟಕದ ಹೆಚ್ಚಿನ ಸ್ಥಳಗಳಿಗೆ ಸಾಮಾನ್ಯವಾಗಿ 3–7 ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ ಡೆಲಿವರಿ. ನಿಖರ ಶುಲ್ಕ ಮತ್ತು ಸಮಯ ಪಿನ್‌ಕೋಡ್ ಮೇಲೆ ಅವಲಂಬಿತವಾಗಿರುತ್ತದೆ."
                if kannada else "Delivery usually takes 3–7 business days in most serviceable locations in India. Exact charges and timing depend on your PIN code.")

    if any(k in q for k in ["return", "refund", "exchange", "ರಿಟರ್ನ್", "ಹಣ ವಾಪಸ್", "ಬದಲಾಯಿಸ"]):
        return ("ಅರ್ಹ ಉತ್ಪನ್ನಗಳನ್ನು ವಿತರಣೆಯ 7 ದಿನಗಳೊಳಗೆ, ಬಳಸದ ಸ್ಥಿತಿಯಲ್ಲಿ ಮತ್ತು ಮೂಲ ಪ್ಯಾಕಿಂಗ್‌ನಲ್ಲಿ ಹಿಂತಿರುಗಿಸಬಹುದು. ಇದು ಮಾದರಿ ನೀತಿ."
                if kannada else "Eligible products can be returned within 7 days of delivery if unused and in original packaging. This is a sample policy; replace it with your store's actual policy.")

    if any(k in q for k in ["hello", "hi", "hey", "ನಮಸ್ಕಾರ", "ಹಾಯ್"]):
        return ("ನಮಸ್ಕಾರ! ಉತ್ಪನ್ನ, ಬೆಲೆ, ಡೆಲಿವರಿ ಅಥವಾ ರಿಟರ್ನ್ ಬಗ್ಗೆ ಕೇಳಿ."
                if kannada else "Hi! I'm your shopping assistant. Ask me about products, prices, delivery or returns.")

    return ("ನಾನು ಉತ್ಪನ್ನಗಳು, ಬೆಲೆ, ಡೆಲಿವರಿ ಮತ್ತು ರಿಟರ್ನ್ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡಬಹುದು."
            if kannada else "I can help with products, prices, delivery and returns. Try 'laptop under 50000'.")

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", ""))[:500]
    return jsonify({"reply": reply_to(message)})

if __name__ == "__main__":
    # Development server only. Use a production WSGI server for deployment.
    app.run(host="0.0.0.0", port=5000, debug=True)
