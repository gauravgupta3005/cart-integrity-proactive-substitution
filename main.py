from fastapi import FastAPI
from pydantic import BaseModel

app=FastAPI()

@app.get("/")
def read_root():
    return {"Header":"Hello World"}

cart = {}
class CartItem(BaseModel):
    product_id: int
    quantity: int

products = {
    1: {
        "id": 1,
        "name": "Amul Milk 500ml",
        "price": 35,
        "stock": 10,
        "substitute": [2, 3]
    },
    2: {
        "id": 2,
        "name": "Mother Dairy Milk 500ml",
        "price": 34,
        "stock": 8,
        "substitute": [1, 3]
    },
    3: {
        "id": 3,
        "name": "Almond Milk 1L",
        "price": 120,
        "stock": 5,
        "substitute": [1]
    },
    4: {
        "id": 4,
        "name": "Britannia Bread",
        "price": 45,
        "stock": 15,
        "substitute": []
    }
}

@app.get("/products")
def read_products():
    return products

@app.get("/products/{product_id}")
def get_product(product_id: int):  #fx that recives the product parameter
    if product_id in products:
        return products[product_id]
    else:
        return {"error":"Cant find this product"}

@app.post("/cart/add")
def add_to_cart(item: CartItem):
    
    if item.product_id not in products:
        return {"Error":"Product doesnt exists"}
    
    elif item.quantity>products[item.product_id]["stock"]:
        return {"Error":"Low stock"}
    
    cart[item.product_id] = cart.get(item.product_id, 0) + item.quantity

    return {"Cart":cart}

@app.get("/cart")
def view_cart():
    result=[]

    for product_id,qty in cart.items():
        product=products[product_id]
        result.append({
            "Name":product["name"],
            "Price":product["price"],
            "Quantity":qty
        })

    return result

orders = {}
order_counter = 1   #generate order id

@app.post("/order/place")
def place_order():
    global order_counter

    # check cart not empty
    if cart == {}:
        return {"Check cart": "Cart is empty rn"}

    # create snapshot with product details
    snapshot = {}
    for product_id, qty in cart.items():
        product = products[product_id]
        snapshot[product_id] = {
            "name": product["name"],
            "price": product["price"],
            "quantity": qty
        }

    # store order
    order_id = order_counter
    orders[order_id] = {
        "items": snapshot,
        "status": "created"
    }

    # increment counter
    order_counter += 1

    return {"order_id": order_id}


@app.get("/orders")
def view_orders():
    return orders

class InventoryItem(BaseModel):
    product_id: int
    new_stock: int

class ResolveItem(BaseModel):
    product_id: int          # original product
    action: str              
    substitute_id: int | None = None

@app.post("/inventory/update")
def update_inventory(item: InventoryItem):
    if item.product_id not in products:
        return {"Error":"product doesnt exists"}

    products[ item.product_id ][ "stock" ] = item.new_stock
    return {"status": "updated"}


@app.get("/order/{order_id}/check")
def check_order(order_id: int):
    if order_id not in orders:
        return {"Error": "Order not found"}

    order = orders[order_id]["items"]
    issues = []

    for product_id, item in order.items():
        ordered_qty = item["quantity"]
        current_stock = products[product_id]["stock"]

        # detect shortage (full or partial)
        if current_stock < ordered_qty:
            if current_stock == 0:
                issue_type = "out_of_stock"
            else:
                issue_type = "partial"

            available_subs = []
            sub_ids = products[product_id]["substitute"]

            for sub_id in sub_ids:
                if products[sub_id]["stock"] > 0:
                    available_subs.append(sub_id)

            issues.append({
                "product_id": product_id,
                "ordered": ordered_qty,
                "available": current_stock,
                "issue_type":issue_type,
                "substitutes": available_subs
            })

    if len(issues) == 0:
        return {"Status": "No issues", "issues": issues}
    else:
        orders[order_id]["status"] = "action_required"
        return {"Status": "issues_found", "issues": issues}


@app.post("/order/{order_id}/resolve")
def resolve_order(order_id:int, decision:ResolveItem):
    if order_id not in orders:
        return {"Error":"Cant find the order"}
    order_items=orders[order_id]["items"]

    if decision.product_id not in order_items:
        return {"Error": "Item not in order"}

    if decision.action == "skip":
        # read original values
        original_qty = order_items[decision.product_id]["quantity"]
        original_price = order_items[decision.product_id]["price"]

        # compute price drop
        price_delta = -(original_price * original_qty)

        # remove item
        del order_items[decision.product_id]
        orders[order_id]["status"] = "resolved"

        return {
            "status": "item skipped",
            "price_effect": "price_decreased",
            "price_difference": abs(price_delta),
            "price_delta": price_delta,
            "updated_order": order_items
        }

    if decision.action == "substitute":
        if decision.substitute_id is None:
            return {"Error": "substitute_id required"}
        if decision.substitute_id not in products:
            return {"Error": "Invalid substitute"}
        
        sub_product = products[decision.substitute_id]

        if sub_product["stock"] <= 0:
            return {"Error": "Substitute out of stock"}
        
        # get original ordered quantity
        original_qty = order_items[decision.product_id]["quantity"]
        original_price = order_items[decision.product_id]["price"]
        substitute_price = sub_product["price"]
        price_delta = (substitute_price - original_price) * original_qty

        if price_delta > 0:
            price_message = "price_increased"
        elif price_delta < 0:
            price_message = "price_decreased"
        else:
            price_message = "price_same"

        # remove original item
        del order_items[decision.product_id]

        # add substitute item with same quantity
        order_items[decision.substitute_id] = {
            "name": sub_product["name"],
            "price": sub_product["price"],
            "quantity": original_qty
        }

        orders[order_id]["status"] = "resolved"

        return {
            "status": "item substituted",
            "price_delta": price_delta,
            "price_difference": abs(price_delta),
            "price_effect": price_message,
            "updated_order": order_items
        }

    return {"Error": "Invalid action"}


@app.get("/order/{order_id}/reminder")
def order_reminder(order_id: int):
    if order_id not in orders:
        return {"Error": "Order not found"}

    if orders[order_id]["status"] == "action_required":
        return {
            "status": "pending_user_action",
            "message": "Some items need your attention before dispatch."
        }

    return {
        "status": "clear",
        "message": "Order is good to go."
    }
