from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify
import os
import json
from datetime import datetime
import google.generativeai as genai 

app = Flask(__name__)
app.secret_key = 'your-secret-flask-key'

genai.configure(api_key="AIzaSyD_FSZ2uUD0oXg_o0ignG7es2GhKEcINRA")
gemini_model = genai.GenerativeModel("gemini-1.5-flash")  


def load_products():
    try:
        with open('products.json', 'r') as f:
            products = json.load(f)
            for product in products:
                product['title'] = product['name']
                product['image'] = product['image_url']
            return products
    except FileNotFoundError:
        return []

PRODUCTS = load_products()

@app.route('/')
def home():
    featured_products = [p for p in PRODUCTS if p.get('featured', False)]
    return render_template('home.html', products=featured_products)

@app.route('/products')
def products():
    return render_template('products.html', products=PRODUCTS)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('products'))
    return render_template('product_detail.html', product=product)

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('products'))
    
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'title': product['name'],
            'price': product['price'],
            'quantity': 1,
            'image': product['image_url']
        }
    
    session['cart'] = cart
    flash(f'{product["name"]} added to cart!', 'success')
    return redirect(url_for('products'))

@app.route('/cart')
def cart():
    cart = session.get('cart', {})
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render_template('cart.html', cart=cart, total=total)

@app.route('/update_cart/<product_id>/<action>')
def update_cart(product_id, action):
    if 'cart' not in session:
        return redirect(url_for('cart'))
    
    cart = session['cart']
    if product_id in cart:
        if action == 'increase':
            cart[product_id]['quantity'] += 1
        elif action == 'decrease':
            if cart[product_id]['quantity'] > 1:
                cart[product_id]['quantity'] -= 1
            else:
                del cart[product_id]
        elif action == 'remove':
            del cart[product_id]
    
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/checkout')
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty', 'error')
        return redirect(url_for('cart'))
    
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render_template('checkout.html', cart=cart, total=total)

@app.route('/place_order', methods=['POST'])
def place_order():
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty', 'error')
        return redirect(url_for('cart'))
    
    # Get form data
    order_data = {
        'id': generate_order_id(),
        'customer_info': {
            'first_name': request.form.get('firstName'),
            'last_name': request.form.get('lastName'),
            'email': request.form.get('email'),
            'address': request.form.get('address'),
            'city': request.form.get('city'),
            'state': request.form.get('state'),
            'zip': request.form.get('zip')
        },
        'items': cart,
        'total': sum(item['price'] * item['quantity'] for item in cart.values()),
        'date': datetime.now().isoformat(),
        'status': 'confirmed'
    }
    
    save_order(order_data)
    session['last_order'] = order_data
    session['cart'] = {}
    
    return redirect(url_for('order_summary'))

@app.route('/order_summary')
def order_summary():
    order = session.get('last_order')
    if not order:
        flash('No recent order found', 'error')
        return redirect(url_for('home'))
    
    return render_template('order_summary.html', order=order)

def generate_order_id():
    import time
    return f"ORD{int(time.time())}"

def save_order(order_data):
    try:
        with open('orders.json', 'r') as f:
            orders = json.load(f)
    except FileNotFoundError:
        orders = []
    
    orders.append(order_data)
    
    with open('orders.json', 'w') as f:
        json.dump(orders, f, indent=2)

@app.route('/orders')
def view_orders():
    try:
        with open('orders.json', 'r') as f:
            orders = json.load(f)
        return render_template('orders_list.html', orders=orders)
    except FileNotFoundError:
        return render_template('orders_list.html', orders=[])


@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get('message', '').strip()
        if not user_message:
            return jsonify({"response": "Please ask me something about our products!"})

        
        products_context = "Here are the available products in our store:\n"
        for product in PRODUCTS:
            products_context += f"- {product['name']} (${product['price']:.2f}): {product['description']}\n"

        
        prompt = f"""
        You are a helpful AI shopping assistant for an online store.

        INVENTORY:
        {products_context}

        TASK:
        - Answer customer questions
        - Recommend products within their budget
        - Mention product names and prices
        - If asked about unavailable items, politely suggest similar ones

        USER QUESTION: {user_message}
        """

        
        gemini_response = gemini_model.generate_content(prompt)
        bot_reply = gemini_response.text.strip()

        return jsonify({"response": bot_reply})

    except Exception as e:
        print("Gemini Chat Error:", e)
        return jsonify({"error": "Sorry, I’m having trouble responding right now. Please try again later."}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
