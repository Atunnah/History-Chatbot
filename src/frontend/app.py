import streamlit as st
from pages.auth import login_page, register_page
from pages.chat import chat_page
import uuid
import extra_streamlit_components as stx

def get_cookie_manager():
    """Singleton pattern để tránh tạo nhiều CookieManager"""
    if 'cookie_manager' not in st.session_state:
        st.session_state.cookie_manager = stx.CookieManager(key="auth_cookies")
    return st.session_state.cookie_manager

def init_session_state():
    cookie_manager = get_cookie_manager()
    
    # Kiểm tra cookies để khôi phục session
    saved_token = cookie_manager.get(cookie="auth_token")
    saved_email = cookie_manager.get(cookie="user_email")
    saved_username = cookie_manager.get(cookie="username")
    saved_user_id = cookie_manager.get(cookie="user_id")
    saved_authenticated = cookie_manager.get(cookie="authenticated")
    
    # Debug: In ra giá trị cookies để kiểm tra
    # st.sidebar.write(f"Debug - Token: {saved_token}")
    # st.sidebar.write(f"Debug - Email: {saved_email}")
    # st.sidebar.write(f"Debug - Authenticated: {saved_authenticated}")
    
    if "page" not in st.session_state:
        # Nếu có token và authenticated trong cookies, chuyển thẳng đến trang chat
        if saved_token and saved_authenticated == "true":
            st.session_state.page = "chat"
        else:
            st.session_state.page = "login"
            
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = bool(saved_token and saved_authenticated == "true")
        
    if "token" not in st.session_state:
        st.session_state.token = saved_token
        
    if "user_id" not in st.session_state:
        st.session_state.user_id = saved_user_id or str(uuid.uuid4())
        
    if "user_email" not in st.session_state:
        st.session_state.user_email = saved_email or ""
        
    if "username" not in st.session_state:
        st.session_state.username = saved_username or ""
        
    if "chat_data" not in st.session_state:
        st.session_state.chat_data = []
        
    if "current_conversation" not in st.session_state:
        st.session_state.current_conversation = ""

def main():
    st.set_page_config(
        page_title="Chatbot App",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    init_session_state()

    if st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "register":
        register_page()
    elif st.session_state.page == "chat":
        if st.session_state.authenticated:
            chat_page()
        else:
            st.warning("🔐 Bạn cần đăng nhập để truy cập.")
            st.session_state.page = "login"
            st.rerun()

if __name__ == "__main__":
    main()