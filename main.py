import streamlit as st

# --- 1. DATA AND INITIALIZATION ---
# Using an updatable dictionary for the inventory
PRODUCTS_INVENTORY = {
    "t-shirt": {"price": 19.99, "quantity": 350},
    "jeans": {"price": 49.50, "quantity": 180},
    "sneakers": {"price": 85.00, "quantity": 120},
    "coffee_mug": {"price": 12.00, "quantity": 500},
    "notebook": {"price": 5.99, "quantity": 750},
}


# --- 2. SHOP FUNCTIONALITIES (Session State Management) ---

# initialize session state for the cart
if 'cart' not in st.session_state:
    st.session_state['cart'] = {}

def get_product_stock(product_name):
    """Safely retrieve the current stock from the inventory."""
    return PRODUCTS_INVENTORY.get(product_name, {}).get('quantity', 0)

def add_to_cart(product_name, quantity_to_add):
    """Adds a specific quantity of a product to the cart and updates inventory."""
    if quantity_to_add > 0:
        current_stock = get_product_stock(product_name)
        if quantity_to_add > current_stock:
            st.toast(f"Cannot add {quantity_to_add} x {product_name.title()}. Only {current_stock} remaining!")
            return

        if product_name in st.session_state['cart']:
            st.session_state.cart[product_name]['quantity'] += quantity_to_add
        else:
            st.session_state.cart[product_name] = {
                'price': PRODUCTS_INVENTORY[product_name]['price'],
                'quantity': quantity_to_add,
            }

        # Update inventory stock
        PRODUCTS_INVENTORY[product_name]['quantity'] -= quantity_to_add
        st.toast(f"Added {quantity_to_add} x {product_name.title()} to cart!")
    else:
        st.toast('Please select a quantity greater than 0.')

def remove_item_from_cart(product_name):
    """Removes an item from the cart and returns the stock to inventory."""
    if product_name in st.session_state.cart:
        removed_quantity = st.session_state.cart[product_name]['quantity']
        
        # Return stock to inventory
        if product_name in PRODUCTS_INVENTORY:
             PRODUCTS_INVENTORY[product_name]['quantity'] += removed_quantity
        
        del st.session_state.cart[product_name]
        st.toast(f"Removed {product_name.title()} from cart and restored stock!")

def update_cart_quantity(product_name):
    new_quantity = st.session_state[f"cart_qty_{product_name}"]
    old_quantity = st.session_state.cart.get(product_name, {}).get('quantity', 0)
    quantity_difference = new_quantity - old_quantity

    if new_quantity <= 0:
        remove_item_from_cart(product_name)
        return
    if quantity_difference > 0:
        current_stock = get_product_stock(product_name)
        if quantity_difference > current_stock:
            st.toast(f"Cannot increase quantity to {new_quantity}. Only {current_stock + old_quantity} available in total.")
            st.session_state[f"cart_qty_{product_name}"] = old_quantity
            return 
    if product_name in PRODUCTS_INVENTORY:
        PRODUCTS_INVENTORY[product_name]['quantity'] -= quantity_difference
    st.session_state.cart[product_name]['quantity'] = new_quantity
    st.toast(f"Updated {product_name.title()} quantity to {new_quantity}.")


def calculate_total():
    """Calculates the total cost of all items in the cart."""
    total = 0.0
    for item_details in st.session_state.cart.values():
        total += item_details['quantity'] * item_details['price']
    return total

st.title("Online Shop System")
st.markdown("Use the pages in the sidebar to browse items or view your cart.")


menu = st.sidebar.selectbox('Navigation', ('Browse Items', 'View Cart', 'Check Out'))

# --- 4. PAGE FUNCTIONS ---

def show_products():
    """Displays the list of products for sale."""
    st.header('Browse Our Items')
    st.markdown('---')

    # display product cards 
    for product_name, details in PRODUCTS_INVENTORY.items():
        if details['quantity'] > 0:
            col1, col2, col3 = st.columns([3, 1, 1.5])

            with col1:
                st.subheader(product_name.title())
                st.write(f'**Price:** ${details['price']:.2f}')
                st.caption(f'Stock remaining: **{details['quantity']}**')
            
            with col2:
                quantity_key = f"input_{product_name}"
                quantity = st.number_input(
                    "Qty",
                    min_value=1,
                    max_value=details['quantity'], 
                    value=1,
                    key=quantity_key,
                    label_visibility="collapsed"
                )
                
            with col3:
                st.button(
                    'Add to Cart',
                    on_click=add_to_cart,
                    args=(product_name, quantity),
                    key=f'button_{product_name}',
                    type='primary'
                )

            st.markdown("---")
        else:
            # Optionally show out of stock items
            st.markdown(f"**{product_name.title()}** - **OUT OF STOCK**")
            st.markdown("---")

def view_cart():
    """Displays the contents of the shopping cart."""
    st.header("Your Shopping Cart")
    
    if not st.session_state.cart:
        st.info("Your cart is currently empty. Go back to 'Browse Items' to add items!")
    else:
        total_cost = calculate_total()
        
        # Display header
        st.markdown("---")
        col1, col2, col3, col4, col5 = st.columns([3, 1.5, 2, 2, 2])
        col1.markdown("#### Item")
        col2.markdown("#### Price")
        col3.markdown("#### Quantity")
        col4.markdown("#### Subtotal")
        col5.markdown("#### Actions")
        st.markdown("---")

        for product_name, item_details in list(st.session_state.cart.items()): # Use list() to allow deletion during iteration
            
            subtotal = item_details['price'] * item_details['quantity']
            
            col1, col2, col3, col4, col5 = st.columns([3, 1.5, 2, 2, 2])
            
            with col1:
                st.write(product_name.title())
            
            with col2:
                st.write(f"${item_details['price']:.2f}")

            with col3:
                max_qty = get_product_stock(product_name) + item_details['quantity']

                st.number_input(
                    "Qty", 
                    min_value=1, 
                    max_value=max_qty,
                    value=item_details['quantity'], 
                    key=f"cart_qty_{product_name}", 
                    on_change=update_cart_quantity,
                    args=(product_name,), 
                    label_visibility="collapsed"
                )
                
            with col4:
                st.write(f"**${subtotal:.2f}**")
            
            with col5:
                st.button(
                    "Remove",
                    on_click=remove_item_from_cart,
                    args=(product_name,),
                    key=f"remove_{product_name}"
                )
        st.markdown("---")
        st.metric("Total Cart Value", value=f"${total_cost:.2f}")
        
        st.button("Proceed to Checkout", type="primary")

def check_out():
    """Handles the checkout process."""
    st.header("Checkout")

    if not st.session_state.cart:
        st.info("Your cart is empty! Nothing to check out.")
        return

    final_total = calculate_total()
    
    st.markdown("### Order Summary")
    for product_name, item_details in st.session_state.cart.items():
        st.write(f"- {item_details['quantity']} x {product_name.title()}    =    ${item_details['quantity'] * item_details['price']:.2f}")

    st.markdown("---")
    st.metric("Total Due", f"${final_total:.2f}")
    if st.button("Confirm Purchase and Pay", type="primary"):
        st.success("Purchase successful! Your order is being processed.")
        st.session_state.cart = {}

# --- 5. PAGE NAVIGATION LOGIC ---

if menu == 'Browse Items':
    show_products()

elif menu == 'View Cart':
    view_cart()

elif menu == 'Check Out':
    check_out()