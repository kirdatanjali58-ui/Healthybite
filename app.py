import streamlit as st

st.set_page_config(
    page_title="HealthyBites",
    page_icon="🥗",
    layout="wide"
)

st.title("🥗 Welcome to HealthyBites")

st.subheader("Healthy Food Ordering System")

st.write("Eat Healthy, Stay Healthy!")

name = st.text_input("Enter Your Name")

if st.button("Submit"):
    if name:
        st.success(f"Welcome {name}!")
    else:
        st.warning("Please enter your name.")

st.markdown("---")
st.write("HealthyBites - Final Year Diploma Project")
