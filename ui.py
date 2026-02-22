import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Cart Integrity Demo", layout="wide")

st.title("🛒 Cart Integraity & Proactive Substitution")
st.markdown(
    "Simulating how quick-commerce platforms detect stock issues **before delivery** "
    "and let users fix their order in time."
)

st.divider()


# Session state

if "order_id" not in st.session_state:
    st.session_state.order_id = None


# Products

st.header("📦 Browse Products")
st.caption("Load products and add items to your cart.")

if st.button("🔄 Load Products"):
    res = requests.get(f"{BASE_URL}/products")
    st.session_state.products = res.json()
    st.success("Products loaded")

if "products" in st.session_state:
    for pid, p in st.session_state.products.items():
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([4, 1, 1, 1])

            col1.write(f"**{p['name']}**")
            col2.write(f"₹{p['price']}")
            col3.write(f"Stock: {p['stock']}")

            qty = col4.number_input(
                "Qty",
                min_value=1,
                max_value=10,
                value=1,
                key=f"qty_{pid}",
            )

            if st.button(f"Add to Cart", key=f"add_{pid}"):
                payload = {"product_id": int(pid), "quantity": qty}
                r = requests.post(f"{BASE_URL}/cart/add", json=payload)
                st.toast("Added to cart 🧺")
                st.json(r.json())


# Cart

st.header("🧺 Your Cart")
st.caption("Quick look at what the user intends to buy.")

if st.button("👀 View Cart"):
    r = requests.get(f"{BASE_URL}/cart")
    st.json(r.json())


# Place Order

st.header("🚀 Place Order")
st.caption("Freeze the cart as an order snapshot.")

if st.button("✅ Place Order"):
    r = requests.post(f"{BASE_URL}/order/place")
    data = r.json()
    st.session_state.order_id = data.get("order_id")

    if st.session_state.order_id:
        st.success(f"Order created successfully (ID: {st.session_state.order_id})")
    else:
        st.error("Order creation failed")

    st.json(data)

st.divider()

# Inventory Simulation

st.header("⚠️ Simulate Inventory Change")
st.caption("Force an item to go out of stock after order placement.")

colA, colB = st.columns(2)
fail_pid = colA.number_input("Product ID to update", min_value=1, step=1)
fail_stock = colB.number_input("New stock level", min_value=0, step=1)

if st.button("💥 Apply Inventory Update"):
    payload = {"product_id": int(fail_pid), "new_stock": int(fail_stock)}
    r = requests.post(f"{BASE_URL}/inventory/update", json=payload)
    st.warning("Inventory updated — potential mismatch created")
    st.json(r.json())


# Integrity Check

st.header("🔍 Run Integrity Check")
st.caption("System compares order snapshot vs current inventory.")

if st.button("🧠 Check Order"):
    if st.session_state.order_id is None:
        st.error("Place an order first")
    else:
        r = requests.get(
            f"{BASE_URL}/order/{st.session_state.order_id}/check"
        )
        st.json(r.json())


# Resolve

st.header("🛠️ Resolve Issue")
st.caption("User decides whether to skip or accept a substitute.")

col1, col2, col3 = st.columns(3)

res_pid = col1.number_input("Original product ID", min_value=1, step=1)
action = col2.selectbox("User decision", ["skip", "substitute"])
sub_id = col3.number_input("Substitute product ID", min_value=0, step=1)

if st.button("✨ Apply Resolution"):
    if st.session_state.order_id is None:
        st.error("Place order first")
    else:
        payload = {
            "product_id": int(res_pid),
            "action": action,
            "substitute_id": int(sub_id) if action == "substitute" else None,
        }
        r = requests.post(
            f"{BASE_URL}/order/{st.session_state.order_id}/resolve",
            json=payload,
        )
        st.success("User decision applied")
        st.json(r.json())

# Reminder

st.header("🔔 Reminder Status")
st.caption("What happens if the user ignores the alert.")

if st.button("📣 Check Reminder"):
    if st.session_state.order_id is None:
        st.error("Place order first")
    else:
        r = requests.get(
            f"{BASE_URL}/order/{st.session_state.order_id}/reminder"
        )
        st.json(r.json())
