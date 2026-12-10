import re
import streamlit as st

st.set_page_config(page_title="Shopping Assistant", page_icon="🛍️", layout="centered")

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


def is_kannada(text: str) -> bool:
    return any("\u0c80" <= ch <= "\u0cff" for ch in text)


def format_products(items: list[dict]) -> str:
    return "\n".join(
        f'• **{p["name"]}** — ₹{p["price"]:,}\n  {p["description"]}'
        for p in items
    )


def reply_to(message: str) -> str:
    q = message.lower().strip()
    kannada = is_kannada(message)

    if not q:
        return "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ನಮೂದಿಸಿ." if kannada else "Please type a question."

    # Category + budget search, e.g. "laptop under 50000".
    budget_match = re.search(r"(?:under|below|less than|ಅಡಿಯಲ್ಲಿ|ಕಡಿಮೆ)\s*₹?\s*([\d,]+)", q)
    asks_laptop = any(word in q for word in ["laptop", "ಲ್ಯಾಪ್‌ಟಾಪ್", "ಲ್ಯಾಪ್ಟಾಪ್"])

    if asks_laptop:
        laptops = [p for p in PRODUCTS if p["category"] == "laptop"]
        if budget_match:
            budget = int(budget_match.group(1).replace(",", ""))
            found = [p for p in laptops if p["price"] <= budget]
            if found:
                title = f"₹{budget:,} ಒಳಗಿನ ಲ್ಯಾಪ್‌ಟಾಪ್‌ಗಳು:\n\n" if kannada else f"Laptops under ₹{budget:,}:\n\n"
                return title + format_products(found)
            return f"₹{budget:,} ಒಳಗೆ ಲ್ಯಾಪ್‌ಟಾಪ್ ಸಿಗಲಿಲ್ಲ." if kannada else f"No demo laptops found under ₹{budget:,}."
        return ("ನಮ್ಮ ಲ್ಯಾಪ್‌ಟಾಪ್‌ಗಳು:\n\n" if kannada else "Our laptops:\n\n") + format_products(laptops)

    # Search by product name.
    words = re.findall(r"[a-zA-Z0-9]+", q)
    matches = [p for p in PRODUCTS if any(w in p["name"].lower() for w in words if len(w) > 2)]
    if matches:
        p = matches[0]
        return f'{p["name"]} costs ₹{p["price"]:,}. {p["description"]}'

    if any(k in q for k in ["product", "products", "catalog", "items", "ಉತ್ಪನ್ನ", "ಏನು ಇದೆ"]):
        return ("ನಮ್ಮ ಉತ್ಪನ್ನಗಳು:\n\n" if kannada else "Here are our products:\n\n") + format_products(PRODUCTS)

    if any(k in q for k in ["price", "cost", "how much", "ಬೆಲೆ", "ಎಷ್ಟು"]):
        return "ಯಾವ ಉತ್ಪನ್ನದ ಬೆಲೆ ಬೇಕು? ಹೆಸರನ್ನು ಬರೆಯಿರಿ." if kannada else "Which product's price would you like? Please type its name."

    if any(k in q for k in ["shipping", "delivery", "deliver", "ಡೆಲಿವರಿ", "ವಿತರಣೆ", "ಶಿಪ್ಪಿಂಗ್"]):
        return (
            "ಕರ್ನಾಟಕದ ಹೆಚ್ಚಿನ ಸ್ಥಳಗಳಿಗೆ ಸಾಮಾನ್ಯವಾಗಿ 3–7 ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ ಡೆಲಿವರಿ. ನಿಖರ ಶುಲ್ಕ ಮತ್ತು ಸಮಯ ಪಿನ್‌ಕೋಡ್ ಮೇಲೆ ಅವಲಂಬಿತವಾಗಿರುತ್ತದೆ."
            if kannada
            else "Delivery usually takes 3–7 business days in most serviceable locations in India. Exact charges and timing depend on your PIN code."
        )

    if any(k in q for k in ["return", "refund", "exchange", "ರಿಟರ್ನ್", "ಹಣ ವಾಪಸ್", "ಬದಲಾಯಿಸ"]):
        return (
            "ಅರ್ಹ ಉತ್ಪನ್ನಗಳನ್ನು ವಿತರಣೆಯ 7 ದಿನಗಳೊಳಗೆ, ಬಳಸದ ಸ್ಥಿತಿಯಲ್ಲಿ ಮತ್ತು ಮೂಲ ಪ್ಯಾಕಿಂಗ್‌ನಲ್ಲಿ ಹಿಂತಿರುಗಿಸಬಹುದು. ಇದು ಮಾದರಿ ನೀತಿ."
            if kannada
            else "Eligible products can be returned within 7 days of delivery if unused and in original packaging. This is a sample policy; replace it with your store's actual policy."
        )

    if any(k in q for k in ["hello", "hi", "hey", "ನಮಸ್ಕಾರ", "ಹಾಯ್"]):
        return (
            "ನಮಸ್ಕಾರ! ಉತ್ಪನ್ನ, ಬೆಲೆ, ಡೆಲಿವರಿ ಅಥವಾ ರಿಟರ್ನ್ ಬಗ್ಗೆ ಕೇಳಿ."
            if kannada
            else "Hi! I'm your shopping assistant. Ask me about products, prices, delivery or returns."
        )

    return (
        "ನಾನು ಉತ್ಪನ್ನಗಳು, ಬೆಲೆ, ಡೆಲಿವರಿ ಮತ್ತು ರಿಟರ್ನ್ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡಬಹುದು."
        if kannada
        else "I can help with products, prices, delivery and returns. Try 'laptop under 50000'."
    )


st.title("🛍️ Shopping Assistant")
st.caption("● Online now — Shopping help in English and ಕನ್ನಡ")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! Welcome. Ask me about products, prices, delivery or returns. ನಮಸ್ಕಾರ! ಕನ್ನಡದಲ್ಲಿಯೂ ಕೇಳಬಹುದು.",
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask about products, orders..."):
    prompt = prompt[:500]
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    response = reply_to(prompt)
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)