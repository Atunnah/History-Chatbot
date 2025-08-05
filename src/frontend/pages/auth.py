import streamlit as st
import requests
import extra_streamlit_components as stx

def get_cookie_manager():
    """Singleton pattern để tránh tạo nhiều CookieManager"""
    if 'cookie_manager' not in st.session_state:
        st.session_state.cookie_manager = stx.CookieManager(key="auth_cookies")
    return st.session_state.cookie_manager

def save_login_cookies(token_info, email):
    """Lưu cookies đăng nhập"""
    try:
        cookie_manager = get_cookie_manager()
        import datetime
        expiry = datetime.datetime.now() + datetime.timedelta(days=7)
        
        # Set từng cookie một cách tuần tự
        cookie_manager.set("auth_token", token_info.get("access_token"), expires_at=expiry)
        cookie_manager.set("user_email", email, expires_at=expiry)  
        cookie_manager.set("username", token_info.get("username", ""), expires_at=expiry)
        cookie_manager.set("user_id", str(token_info.get("user_id")), expires_at=expiry)
        cookie_manager.set("authenticated", "true", expires_at=expiry)
        
        return True
    except Exception as e:
        st.warning(f"Không thể lưu cookies: {e}")
        return False

# ----------------- Chuyển trang -----------------
def go_to(page_name):
    """Chuyển sang trang khác"""
    st.session_state.page = page_name

# ----------------- Giao diện Đăng nhập -----------------
def login_page():
    """Trang đăng nhập"""
    st.title("🔐 Đăng nhập")
    
    cookie_manager = get_cookie_manager() 
    
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="example@domain.com")
        password = st.text_input("Mật khẩu", type="password")
        submitted = st.form_submit_button("Đăng nhập")
        
        if submitted:
            if not email or not password:
                st.error("❌ Vui lòng nhập đầy đủ thông tin")
                return
                
            try:
                data = {
                    "email": email,
                    "password": password
                }
                
                response = requests.post(
                    f"http://localhost:8003/v1/login/v1/log_in",
                    data=data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if 'info' in result:
                        token_info = result['info']
                        # Lưu thông tin vào session state trước
                        st.session_state.authenticated = True
                        st.session_state.token = token_info.get("access_token")
                        st.session_state.user_email = email
                        st.session_state.user_id = token_info.get("user_id")
                        st.session_state.username = token_info.get("username", "")
                        
                        # Lưu cookies
                        save_login_cookies(token_info, email)
                        
                        st.success("✅ Đăng nhập thành công!")
                        st.session_state.page = "chat"
                        st.rerun()
                    else:
                        st.error("❌ Lỗi phản hồi từ server")
                else:
                    error_msg = "❌ Đăng nhập thất bại"
                    try:
                        error_data = response.json()
                        if 'message' in error_data:
                            error_msg = f"❌ {error_data['message']}"
                    except:
                        pass
                    st.error(error_msg)
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Không thể kết nối tới server. Vui lòng kiểm tra server đã chạy chưa.")
            except Exception as e:
                st.error(f"❌ Lỗi: {str(e)}")
    
    st.divider()
    if st.button("👉 Chưa có tài khoản? Đăng ký"):
        go_to("register")
        st.rerun()

# ----------------- Giao diện Đăng ký -----------------
def register_page():
    """Trang đăng ký"""
    st.title("📝 Đăng ký tài khoản mới")
    
    with st.form("register_form"):
        name = st.text_input("Họ tên", placeholder="Nguyễn Văn A")
        username = st.text_input("Tên đăng nhập", placeholder="username")
        email = st.text_input("Email", placeholder="example@domain.com")
        password = st.text_input("Mật khẩu", type="password")
        role = st.selectbox("Vai trò", ["user", "admin"], index=0)
        
        submitted = st.form_submit_button("Đăng ký")
        
        if submitted:
            if not all([name, username, email, password]):
                st.error("❌ Vui lòng điền đầy đủ thông tin")
                return
                
            try:
                # Gửi dữ liệu dưới dạng form data
                data = {
                    "name": name,
                    "user_name": username,  # Backend expect user_name
                    "email": email,
                    "password": password,
                    "role": role
                }
                
                response = requests.post(
                    f"http://localhost:8003/v1/signup/v1/sign_up",
                    data=data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.success("✅ Đăng ký thành công! Vui lòng đăng nhập.")
                    st.balloons()
                else:
                    error_msg = "❌ Đăng ký thất bại"
                    try:
                        error_data = response.json()
                        if 'message' in error_data:
                            error_msg = f"❌ {error_data['message']}"
                    except:
                        pass
                    st.error(error_msg)
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Không thể kết nối tới server. Vui lòng kiểm tra server đã chạy chưa.")
            except Exception as e:
                st.error(f"❌ Lỗi: {str(e)}")
    
    st.divider()
    if st.button("⬅️ Quay lại đăng nhập"):
        go_to("login")
        st.rerun()