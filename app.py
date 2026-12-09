import streamlit as st
import sqlite3
import hashlib
import secrets
import os
from datetime import datetime

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="HealthyBites",
    page_icon="🥗",
    layout="wide"
)

DB_NAME = "healthybites.db"

# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password_hash TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS foods(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            price REAL,
            calories INTEGER,
            description TEXT,
            available INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            total REAL,
            status TEXT,
            order_date TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            food_name TEXT,
            quantity INTEGER,
            price REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            rating INTEGER,
            message TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            created_at TEXT
        )
    """)

    conn.commit()

    # Initial food data
    cursor.execute("SELECT COUNT(*) FROM foods")

    if cursor.fetchone()[0] == 0:

        initial_foods = [
            ("Vegetable Salad", "Diet Food", 80, 120,
             "Fresh vegetable salad"),

            ("Fruit Bowl", "Healthy Snacks", 100, 150,
             "Fresh seasonal fruits"),

            ("Oats Breakfast", "Breakfast", 70, 180,
             "Healthy oats breakfast"),

            ("Paneer Sandwich", "Fitness Food", 90, 220,
             "Fresh paneer sandwich"),

            ("Brown Rice", "Lunch", 110, 200,
             "Healthy brown rice"),

            ("Homemade Thali", "Homemade Food", 130, 350,
             "Homemade healthy thali"),

            ("Sprouts Salad", "Diet Food", 60, 100,
             "Fresh sprouts salad"),

            ("Fresh Juice", "Healthy Snacks", 50, 90,
             "Fresh fruit juice")
        ]

        cursor.executemany("""
            INSERT INTO foods(
                name, category, price,
                calories, description
            )
            VALUES(?,?,?,?,?)
        """, initial_foods)

        conn.commit()

    conn.close()


create_tables()

# =====================================
# SESSION STATE
# =====================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# =====================================
# PASSWORD SECURITY
# =====================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    )

    return salt + "$" + password_hash.hex()


def verify_password(password, stored):

    try:
        salt, original_hash = stored.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            200000
        )

        return secrets.compare_digest(
            new_hash.hex(),
            original_hash
        )

    except ValueError:
        return False


# =====================================
# USER REGISTRATION
# =====================================

def register_user(username, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO users(
                username,
                email,
                password_hash,
                created_at
            )
            VALUES(?,?,?,?)
        """, (
            username,
            email,
            hash_password(password),
            datetime.now().isoformat()
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# =====================================
# USER LOGIN
# =====================================

def login_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT password_hash
        FROM users
        WHERE username=?
    """, (username,))

    result = cursor.fetchone()

    conn.close()

    if result:
        return verify_password(password, result[0])

    return False


# =====================================
# FOOD FUNCTIONS
# =====================================

def get_foods():

    conn = get_connection()

    data = conn.execute("""
        SELECT id, name, category,
        price, calories, description
        FROM foods
        WHERE available=1
        ORDER BY name
    """).fetchall()

    conn.close()

    return data


def add_food(name, category, price,
             calories, description):

    conn = get_connection()

    conn.execute("""
        INSERT INTO foods(
            name, category, price,
            calories, description
        )
        VALUES(?,?,?,?,?)
    """, (
        name,
        category,
        price,
        calories,
        description
    ))

    conn.commit()
    conn.close()


def update_food(food_id, name, category,
                price, calories, description):

    conn = get_connection()

    conn.execute("""
        UPDATE foods
        SET name=?,
            category=?,
            price=?,
            calories=?,
            description=?
        WHERE id=?
    """, (
        name,
        category,
        price,
        calories,
        description,
        food_id
    ))

    conn.commit()
    conn.close()


def delete_food(food_id):

    conn = get_connection()

    conn.execute("""
        UPDATE foods
        SET available=0
        WHERE id=?
    """, (food_id,))

    conn.commit()
    conn.close()


# =====================================
# ORDER FUNCTIONS
# =====================================

def place_order(username, cart):

    if not cart:
        return False

    conn = get_connection()
    cursor = conn.cursor()

    total = sum(
        item["price"] * item["quantity"]
        for item in cart.values()
    )

    cursor.execute("""
        INSERT INTO orders(
            username, total, status, order_date
        )
        VALUES(?,?,?,?)
    """, (
        username,
        total,
        "Order Placed",
        datetime.now().isoformat()
    ))

    order_id = cursor.lastrowid

    for item in cart.values():

        cursor.execute("""
            INSERT INTO order_items(
                order_id,
                food_name,
                quantity,
                price
            )
            VALUES(?,?,?,?)
        """, (
            order_id,
            item["name"],
            item["quantity"],
            item["price"]
        ))

    conn.commit()
    conn.close()

    return True


# =====================================
# CUSTOM CSS
# =====================================
st.markdown("""
<style>

.stApp {
    background: #f4fff5;
}

.block-container {
    padding: 1.5rem 2rem;
    max-width: 1200px;
}

h1 {
    color: #16803c;
    font-size: 35px;
}

h2, h3 {
    color: #16803c;
}

.stButton button {
    background: #16803c;
    color: white;
    border-radius: 10px;
    width: 100%;
    border: none;
    padding: 10px;
}

.stButton button:hover {
    background: #0c5728;
    color: white;
}

[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #d8ead8;
}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    h1 {
        font-size: 26px;
    }

    h2 {
        font-size: 22px;
    }

    .stButton button {
        width: 100%;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# HEADER
# =====================================

st.title("🥗 HealthyBites")

st.subheader("Eat Healthy, Stay Healthy!")

st.write(
    "Online Healthy Food Ordering System"
)

st.markdown("---")


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("🥗 HealthyBites")

pages = [
    "Home",
    "Register",
    "Login",
    "Food Menu",
    "Shopping Cart",
    "My Orders",
    "Feedback",
    "Admin Dashboard",
    "About Us",
    "Contact Us"
]

page = st.sidebar.radio(
    "Navigation",
    pages
)

if st.session_state.logged_in:

    st.sidebar.success(
        "User: " + st.session_state.username
    )

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.cart = {}

        st.rerun()


# =====================================
# HOME PAGE
# =====================================

if page == "Home":

    st.header("Welcome to HealthyBites!")

    st.write("""
    Discover delicious and nutritious food
    for a healthier lifestyle.
    """)

    foods = get_foods()

    conn = get_connection()

    users_count = conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    orders_count = conn.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    conn.close()

    col1, col2, col3 = st.columns(3)

    col1.metric("Food Items", len(foods))

    col2.metric("Registered Users", users_count)

    col3.metric("Total Orders", orders_count)

    st.markdown("---")

    st.subheader("Our Categories")

    categories = [
        "Diet Food",
        "Healthy Snacks",
        "Fitness Food",
        "Homemade Food",
        "Breakfast",
        "Lunch"
    ]

    cols = st.columns(3)

    for i, category in enumerate(categories):

        with cols[i % 3]:
            st.success(category)


# =====================================
# REGISTER PAGE
# =====================================

elif page == "Register":

    st.header("📝 Create Account")

    username = st.text_input("Username")

    email = st.text_input("Email")

    password = st.text_input(
        "Password",
        type="password"
    )

    confirm = st.text_input(
        "Confirm Password",
        type="password"
    )

    if st.button("Register"):

        if not username or not email or not password:

            st.warning("Please fill all fields.")

        elif len(password) < 8:

            st.warning(
                "Password must contain at least 8 characters."
            )

        elif password != confirm:

            st.error("Passwords do not match.")

        elif register_user(username, email, password):

            st.success(
                "Registration Successful! Please Login."
            )

        else:

            st.error(
                "Username or Email already exists."
            )


# =====================================
# LOGIN PAGE
# =====================================

elif page == "Login":

    st.header("🔐 User Login")

    username = st.text_input("Username")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        if login_user(username, password):

            st.session_state.logged_in = True

            st.session_state.username = username

            st.success("Login Successful!")

            st.rerun()

        else:

            st.error(
                "Invalid Username or Password."
            )

    if st.session_state.logged_in:

        st.success(
            "Welcome " + st.session_state.username
        )


# =====================================
# FOOD MENU
# =====================================
# =====================================
# FOOD MENU WITH IMAGES
# =====================================

elif page == "Food Menu":

    st.header("🍽️ Healthy Food Menu")

    st.write("Choose Your Favourite Healthy Food!")

    food_images = {
        "Vegetable Salad":
        "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600",

        "Fruit Bowl":
        "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?w=600",

        "Oats Breakfast":
        "https://images.unsplash.com/photo-1517673132405-a56a62b18caf?w=600",

        "Paneer Sandwich":
        "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600",

        "Brown Rice":
        "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=600",

        "Homemade Thali":
        "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=600",

        "Sprouts Salad":
        "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600",

        "Fresh Juice":
        "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600"
    }

    foods = get_foods()

    search = st.text_input("🔍 Search Food")

    category = st.selectbox(
        "Select Food Category",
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

    filtered_foods = []

    for food in foods:

        if search.lower() not in food[1].lower():
            continue

        if category != "All" and food[2] != category:
            continue

        filtered_foods.append(food)

    if not filtered_foods:

        st.info("No Food Found!")

    for food in filtered_foods:

        food_id = food[0]
        name = food[1]
        category_name = food[2]
        price = food[3]
        calories = food[4]
        description = food[5]

        with st.container(border=True):

            st.subheader("🥗 " + name)

            image_url = food_images.get(name)

            if image_url:
                st.image(
                    image_url,
                    use_container_width=True
                )

            st.write(description)

            col1, col2 = st.columns(2)

            col1.write(f"💰 Price: ₹{price}")

            col2.write(f"🔥 Calories: {calories}")

            st.write("Category:", category_name)

            quantity = st.number_input(
                "Select Quantity",
                min_value=1,
                max_value=20,
                value=1,
                key=f"quantity_{food_id}"
            )

            if st.button(
                "🛒 Add to Cart",
                key=f"add_{food_id}"
            ):

                if food_id in st.session_state.cart:

                    st.session_state.cart[
                        food_id
                    ]["quantity"] += quantity

                else:

                    st.session_state.cart[food_id] = {
                        "name": name,
                        "price": price,
                        "quantity": quantity
                    }

                st.success(
                    name + " Added to Cart!"
                )



# =====================================
# SHOPPING CART
# =====================================

elif page == "Shopping Cart":

    st.header("🛒 Shopping Cart")

    cart = st.session_state.cart

    if not cart:

        st.info("Your cart is empty.")

    else:

        total = 0

        for food_id, item in list(cart.items()):

            col1, col2, col3 = st.columns(3)

            col1.write(item["name"])

            col2.write(
                f"₹{item['price']} × {item['quantity']}"
            )

            subtotal = (
                item["price"] * item["quantity"]
            )

            col3.write(f"₹{subtotal}")

            total += subtotal

            if st.button(
                "Remove",
                key=f"remove_{food_id}"
            ):

                del st.session_state.cart[food_id]

                st.rerun()

        st.markdown("---")

        st.subheader(f"Total Amount: ₹{total}")

        if st.button("Place Order"):

            if not st.session_state.logged_in:

                st.warning(
                    "Please Login before ordering."
                )

            else:

                if place_order(
                    st.session_state.username,
                    st.session_state.cart
                ):

                    st.session_state.cart = {}

                    st.success(
                        "Order Placed Successfully!"
                    )

                    st.rerun()


# =====================================
# MY ORDERS
# =====================================

elif page == "My Orders":

    st.header("📦 My Orders")

    if not st.session_state.logged_in:

        st.warning("Please Login First.")

    else:

        conn = get_connection()

        orders = conn.execute("""
            SELECT id, total, status, order_date
            FROM orders
            WHERE username=?
            ORDER BY id DESC
        """, (
            st.session_state.username,
        )).fetchall()

        for order in orders:

            st.subheader(
                f"Order #{order[0]}"
            )

            st.write(f"Total: ₹{order[1]}")

            st.write(f"Status: {order[2]}")

            st.write(f"Date: {order[3]}")

            items = conn.execute("""
                SELECT food_name, quantity, price
                FROM order_items
                WHERE order_id=?
            """, (order[0],)).fetchall()

            for item in items:

                st.write(
                    f"{item[0]} × {item[1]} - ₹{item[2]}"
                )

            st.markdown("---")

        conn.close()

        if not orders:
            st.info("No orders found.")


# =====================================
# FEEDBACK
# =====================================

elif page == "Feedback":

    st.header("⭐ Customer Feedback")

    if not st.session_state.logged_in:

        st.warning("Please Login First.")

    else:

        rating = st.slider(
            "Rate Our Service",
            1,
            5,
            5
        )

        message = st.text_area(
            "Write Your Feedback"
        )

        if st.button("Submit Feedback"):

            if message.strip():

                conn = get_connection()

                conn.execute("""
                    INSERT INTO feedback(
                        username,
                        rating,
                        message,
                        created_at
                    )
                    VALUES(?,?,?,?)
                """, (
                    st.session_state.username,
                    rating,
                    message,
                    datetime.now().isoformat()
                ))

                conn.commit()
                conn.close()

                st.success("Feedback Submitted!")

            else:

                st.warning("Please enter feedback.")


# =====================================
# ADMIN DASHBOARD
# =====================================

elif page == "Admin Dashboard":

    st.header("👨‍💻 Admin Dashboard")

    try:
        admin_password = st.secrets["ADMIN_PASSWORD"]
    except Exception:
        admin_password = os.environ.get("ADMIN_PASSWORD", "")

    if not st.session_state.admin_logged_in:

        if not admin_password:

            st.warning(
                "Admin password is not configured. "
                "Set ADMIN_PASSWORD in Streamlit Secrets."
            )

        else:

            entered = st.text_input(
                "Admin Password",
                type="password"
            )

            if st.button("Admin Login"):

                if secrets.compare_digest(
                    entered,
                    admin_password
                ):

                    st.session_state.admin_logged_in = True

                    st.success("Admin Login Successful!")

                    st.rerun()

                else:

                    st.error("Incorrect Admin Password.")

    else:

        if st.button("Admin Logout"):

            st.session_state.admin_logged_in = False

            st.rerun()

        conn = get_connection()

        users_count = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        orders_count = conn.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]

        revenue = conn.execute(
            "SELECT COALESCE(SUM(total),0) FROM orders"
        ).fetchone()[0]

        conn.close()

        c1, c2, c3 = st.columns(3)

        c1.metric("Users", users_count)

        c2.metric("Orders", orders_count)

        c3.metric("Revenue", f"₹{revenue}")

        st.markdown("---")

        st.subheader("Add New Food")

        name = st.text_input("Food Name")

        category = st.selectbox(
            "Food Category",
            [
                "Diet Food",
                "Healthy Snacks",
                "Fitness Food",
                "Homemade Food",
                "Breakfast",
                "Lunch"
            ],
            key="admin_category"
        )

        price = st.number_input(
            "Food Price",
            min_value=1.0
        )

        calories = st.number_input(
            "Calories",
            min_value=0,
            step=1
        )

        description = st.text_area(
            "Food Description"
        )

        if st.button("Add Food"):

            if name.strip():

                add_food(
                    name,
                    category,
                    price,
                    calories,
                    description
                )

                st.success("Food Added Successfully!")

                st.rerun()

            else:

                st.warning("Enter Food Name.")

        st.markdown("---")

        st.subheader("Manage Food")

        foods = get_foods()

        if foods:

            selected = st.selectbox(
                "Select Food",
                foods,
                format_func=lambda x: x[1]
            )

            food_id, fname, fcat, fprice, fcal, fdesc = selected

            new_name = st.text_input(
                "Update Name",
                value=fname
            )

            new_price = st.number_input(
                "Update Price",
                min_value=1.0,
                value=float(fprice)
            )

            if st.button("Update Food"):

                update_food(
                    food_id,
                    new_name,
                    fcat,
                    new_price,
                    fcal,
                    fdesc
                )

                st.success("Food Updated!")

                st.rerun()

            if st.button("Delete Food"):

                delete_food(food_id)

                st.success("Food Removed!")

                st.rerun()

        st.markdown("---")

        st.subheader("Manage Orders")

        conn = get_connection()

        orders = conn.execute("""
            SELECT id, username, total, status
            FROM orders
            ORDER BY id DESC
        """).fetchall()

        conn.close()

        for order in orders:

            st.write(
                f"Order #{order[0]} | "
                f"{order[1]} | ₹{order[2]} | "
                f"{order[3]}"
            )

            new_status = st.selectbox(
                "Update Status",
                [
                    "Order Placed",
                    "Preparing",
                    "Out for Delivery",
                    "Delivered",
                    "Cancelled"
                ],
                key=f"status_{order[0]}"
            )

            if st.button(
                "Save Status",
                key=f"save_{order[0]}"
            ):

                conn = get_connection()

                conn.execute("""
                    UPDATE orders
                    SET status=?
                    WHERE id=?
                """, (
                    new_status,
                    order[0]
                ))

                conn.commit()
                conn.close()

                st.success("Order Status Updated!")

                st.rerun()

        st.markdown("---")

        st.subheader("Customer Feedback")

        conn = get_connection()

        feedbacks = conn.execute("""
            SELECT username, rating, message
            FROM feedback
            ORDER BY id DESC
        """).fetchall()

        conn.close()

        for feedback in feedbacks:

            st.write(
                f"{feedback[0]} | "
                f"Rating: {feedback[1]}/5"
            )

            st.write(feedback[2])

            st.markdown("---")


# =====================================
# ABOUT US
# =====================================

elif page == "About Us":

    st.header("About HealthyBites")

    st.write("""
    HealthyBites is an Online Healthy Food
    Ordering System.

    Our mission is to make healthy food
    accessible and convenient.

    We provide homemade food, diet food,
    fitness food and healthy snacks.

    Users can register, login, browse food,
    add products to cart and place orders.
    """)


# =====================================
# CONTACT US
# =====================================

elif page == "Contact Us":

    st.header("📞 Contact Us")

    name = st.text_input("Your Name")

    email = st.text_input("Your Email")

    message = st.text_area("Your Message")

    if st.button("Send Message"):

        if name and email and message:

            conn = get_connection()

            conn.execute("""
                INSERT INTO contacts(
                    name, email, message, created_at
                )
                VALUES(?,?,?,?)
            """, (
                name,
                email,
                message,
                datetime.now().isoformat()
            ))

            conn.commit()
            conn.close()

            st.success("Message Submitted!")

        else:

            st.warning("Please fill all fields.")


# =====================================
# FOOTER
# =====================================

st.markdown("---")

st.markdown(
    """
    <center>
    🥗 HealthyBites |
    Final Year Diploma Project |
    Eat Healthy, Stay Healthy!
    </center>
    """,
    unsafe_allow_html=True
)
