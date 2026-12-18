import bcrypt 
import streamlit as st
if "users" not in st.session_state:
    st.session_state.users = {}
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if st.session_state.logged_in:
    st.success("Welcome! This message in only for logged-in users")
    if st.button("Log out"):
        st.session_state.logged_in = False
        st.rerun()
    st.stop()
st.title("Register and log in")
with st.form("register_form"):
    new_name = st.text_input("Username")
    new_pass = st.text_input("Password", type="password")
    registered =st.form_submit_button("Register")
if registered:
    hashed = bcrypt.hashpw(new_pass.encode(), bcrypt.gensalt())
    st.session_state.users[new_name] = hashed
    st.success("Registered. Now log in")
with st.form("login_form"):
    username = st.text_input("Login username")
    password = st.text_input("Login password", type="password")
    login_submitted = st.form_submit_button("Log in")
if login_submitted:
    hashed = st.session_state.users.get(username)
    if hashed is not None and bcrypt.checkpw(password.encode(), hashed):
        st.session_state.logged_in = True
        st.rerun()
    else:
        st.error("Wrong username or password")