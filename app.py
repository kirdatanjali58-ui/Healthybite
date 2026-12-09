import streamlit as st

# PAGE CONFIGURATION
st.set_page_config(
    page_title="HealthyBites",
    page_icon="🥗",
    layout="wide"
)

# SESSION STATE
if "users" not in st.session_state:
    st.session_state.users = {}

if "cart" not in st.session_state:
    st.session_state.cart = []

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "orders" not in st.session_state:
    st.session_state.orders = []

# FOOD DATABASE
foods = [
    {"name": "Vegetable Salad", "price": 80,
     "category": "Diet Food", "calories": 120},
    {"name": "Fruit Bowl", "price": 100,
     "category": "Healthy Snacks", "calories": 150},
    {"name": "Oats Breakfast", "price": 70,
     "category": "Breakfast", "calories": 180},
    {"name": "Paneer Sandwich", "price": 90,
     "category": "Fitness Food", "calories": 220},
    {"name": "Brown Rice", "price": 110,
     "category": "Lunch", "calories": 200},
    {"name": "Homemade Thali", "price": 130,
     "category": "Homemade Food", "calories": 350},
    {"name": "Sprouts Salad", "price": 60,
     "category": "Diet Food", "calories": 100},
    {"name": "Fresh Juice", "price": 50,
     "category": "Healthy Snacks", "calories": 90}
]

# CUSTOM CSS
st.markdown("""
<style>
.main {
    background-color: #f5fff5;
}
h1 {
    color: #16803c;
}
h2 {
    color: #16803c;
}
.stButton button {
    background-color: #16803c;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# HEADER
st.title("🥗 HealthyBites")
st.subheader("Eat Healthy, Stay Healthy!")
st.write("Your Online Healthy Food Ordering System")

st.markdown("---")

# SIDEBAR
st.sidebar.title("🥗 HealthyBites")

pages = [
    "Home",
    "Register",
    "Login",
    "Food Menu",
    "Shopping Cart",
    "My Orders",
    "Admin Dashboard",
    "About Us",
    "Contact Us"
]

page = st.sidebar.radio("Navigation", pages)

# HOME PAGE
if page == "Home":

    st.header("Welcome to HealthyBites!")

    st.write(
        "Discover delicious and nutritious food "
        "for a healthier lifestyle."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Food Items", len(foods))

    with col2:
        st.metric("Categories", 6)

    with col3:
        st.metric("Healthy Choices", "100%")

    st.markdown("---")

    st.subheader("Our Special Categories")

    categories = [
        "🥗 Diet Food",
        "🍎 Healthy Snacks",
        "💪 Fitness Food",
        "🍱 Homemade Food",
        "🥣 Breakfast",
        "🍛 Lunch"
    ]

    cols = st.columns(3)

    for i, category in enumerate(categories):
        with cols[i % 3]:
            st.info(category)

# REGISTRATION
elif page == "Register":

    st.header("📝 Create Account")

    username = st.text_input("Enter Username")
    email = st.text_input("Enter Email")
    password = st.text_input(
        "Enter Password", type="password"
    )
    confirm = st.text_input(
        "Confirm Password", type="password"
    )

    if st.button("Register"):

        if not username or not email or not password:
            st.warning("Please fill all fields.")

        elif password != confirm:
            st.error("Passwords do not match.")

        elif username in st.session_state.users:
            st.error("Username already exists.")

        else:
            st.session_state.users[username] = {
                "email": email,
                "password": password
            }

            st.success("Registration Successful!")

# LOGIN
elif page == "Login":

    st.header("🔐 User Login")

    username = st.text_input("Username")
    password = st.text_input(
        "Password", type="password"
    )

    if st.button("Login"):

        user = st.session_state.users.get(username)

        if user and user["password"] == password:

            st.session_state.logged_in = True
            st.session_state.username = username

            st.success("Login Successful!")

        else:
            st.error("Invalid Username or Password.")

    if st.session_state.logged_in:
        st.success(
            f"Welcome {st.session_state.username}!"
        )

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""

# FOOD MENU
elif page == "Food Menu":

    st.header("🍽️ Healthy Food Menu")

    search = st.text_input("Search Food")

    category = st.selectbox(
        "Select Category",
        [
            "All",
            "Diet Food",
            "Healthy Snacks",
            "Fitness Food",
            "Breakfast",
            "Lunch",
            "Homemade Food"
        ]
    )

    for index, food in enumerate(foods):

        if search.lower() not in food["name"].lower():
            continue

        if category != "All" and food["category"] != category:
            continue

        with st.container(border=True):

            st.subheader(food["name"])

            col1, col2, col3 = st.columns(3)

            col1.write(f"Price: ₹{food['price']}")
            col2.write(f"Calories: {food['calories']}")
            col3.write(food["category"])

            if st.button(
                "Add to Cart",
                key=f"food_{index}"
            ):
                st.session_state.cart.append(food)
                st.success("Added to Cart!")

# SHOPPING CART
elif page == "Shopping Cart":

    st.header("🛒 My Shopping Cart")

    if not st.session_state.cart:

        st.info("Your cart is empty.")

    else:

        total = 0

        for i, item in enumerate(st.session_state.cart):

            st.write(
                f"{i+1}. {item['name']} - ₹{item['price']}"
            )

            total += item["price"]

            if st.button("Remove", key=f"remove_{i}"):
                st.session_state.cart.pop(i)
                st.rerun()

        st.markdown("---")

        st.subheader(f"Total Amount: ₹{total}")

        if st.button("Place Order"):

            if not st.session_state.logged_in:
                st.warning("Please login before ordering.")

            else:

                st.session_state.orders.append({
                    "customer": st.session_state.username,
                    "items": list(st.session_state.cart),
                    "total": total,
                    "status": "Order Placed"
                })

                st.session_state.cart = []

                st.success("Order Placed Successfully!")

# MY ORDERS
elif page == "My Orders":

    st.header("📦 My Orders")

    if not st.session_state.logged_in:

        st.warning("Please login first.")

    else:

        my_orders = [
            order for order in st.session_state.orders
            if order["customer"] == st.session_state.username
        ]

        if not my_orders:
            st.info("No orders found.")

        for order in my_orders:

            st.write("Order Status:", order["status"])
            st.write("Total:", f"₹{order['total']}")

            for item in order["items"]:
                st.write("-", item["name"])

            st.markdown("---")

# ADMIN DASHBOARD
elif page == "Admin Dashboard":

    st.header("👨‍💻 Admin Dashboard")

    st.info(
        "Demo Dashboard. Secure administrator "
        "authentication will be added in the next version."
    )

    col1, col2 = st.columns(2)

    col1.metric("Total Food Items", len(foods))
    col2.metric(
        "Total Orders",
        len(st.session_state.orders)
    )

    st.subheader("Order Management")

    for order in st.session_state.orders:

        st.write(
            order["customer"],
            "-",
            f"₹{order['total']}",
            "-",
            order["status"]
        )

# ABOUT US
elif page == "About Us":

    st.header("About HealthyBites")

    st.write("""
    HealthyBites is an online healthy food
    ordering system.

    Our mission is to make healthy food
    accessible and convenient.

    We provide homemade food, diet food,
    fitness food and healthy snacks.
    """)

# CONTACT US
elif page == "Contact Us":

    st.header("📞 Contact Us")

    name = st.text_input("Your Name")
    email = st.text_input("Your Email")
    message = st.text_area("Your Message")

    if st.button("Send Message"):

        if name and email and message:
            st.success("Thank you for your feedback!")
        else:
            st.warning("Please complete all fields.")

# FOOTER
st.markdown("---")

st.markdown(
    "<center>🥗 HealthyBites | Final Year Diploma Project</center>",
    unsafe_allow_html=True
)
