import streamlit as st
import requests
from sseclient import SSEClient
import json
import uuid
import extra_streamlit_components as stx

API_BASE_URL = 'http://localhost:8001/v1/chat/invoke-stream'

def get_cookie_manager(key):
    return stx.CookieManager(key=key)

def chat_page():
    st.title(f"💬 Chatbot - Xin chào {st.session_state.username or st.session_state.user_email}")

    st.markdown("""
    <style>
        .chat-container {
            padding: 10px;
            max-height: 600px;
            overflow-y: auto;
        }
        .chat-message {
            margin: 10px 0;
            padding: 10px 15px;
            border-radius: 12px;
            max-width: 80%;
            word-wrap: break-word;
            line-height: 1.4;
            color: #f1f1f1;
        }
        .user-message {
            background-color: #2e7d32; /* xanh lá đậm */
            margin-left: auto;
            text-align: right;
        }
        .bot-message {
            background-color: #424242; /* xám đậm */
            margin-right: auto;
            text-align: left;
        }
        .message-label {
            font-size: 0.85em;
            font-weight: bold;
            margin-bottom: 4px;
            color: #cccccc;
        }
    </style>
""", unsafe_allow_html=True)

    # Sidebar: Danh sách hội thoại
    with st.sidebar:
        st.header("📂 Hội thoại")
        cookie_manager = get_cookie_manager("auth_cookies")

        if st.button("🔒 Đăng xuất"):
            # Xóa cookies
            cookie_manager.delete("auth_token")
            cookie_manager.delete("user_email")
            cookie_manager.delete("username")
            cookie_manager.delete("user_id")
            cookie_manager.delete("authenticated")
            
            # Reset session state
            st.session_state.page = "login"
            st.session_state.authenticated = False
            st.session_state.token = None
            st.session_state.username = ""
            st.session_state.user_email = ""
            st.session_state.user_id = ""
            st.session_state.chat_data = []
            st.session_state.current_conversation = ""
            st.rerun()

        # Danh sách hội thoại mẫu
        if "conversations" not in st.session_state:
            st.session_state.conversations = [
                {"id": str(uuid.uuid4()), "title": "🧠 Học máy"},
                {"id": str(uuid.uuid4()), "title": "🤖 ChatGPT"},
                {"id": str(uuid.uuid4()), "title": "📚 Ôn thi"}
            ]
        conversations = st.session_state.conversations

        if "current_conversation" not in st.session_state:
            st.session_state.current_conversation = conversations[0]["id"]

        ids = [c["id"] for c in conversations]
        titles = [c["title"] for c in conversations]

        current_index = ids.index(st.session_state.current_conversation) if st.session_state.current_conversation in ids else 0
        selected_title = st.radio("Chọn hội thoại:", titles, index=current_index)
        selected_id = ids[titles.index(selected_title)]

        if selected_id != st.session_state.current_conversation:
            st.session_state.current_conversation = selected_id
            st.session_state.chat_data = []
            st.rerun()

        if st.button("➕ Tạo hội thoại mới"):
            new_id = str(uuid.uuid4())
            new_title = f"💬 Hội thoại {len(conversations)+1}"
            new_conversation = {"id": new_id, "title": new_title}
            st.session_state.conversations.append(new_conversation)
            st.session_state.current_conversation = new_id
            st.session_state.chat_data = []
            st.rerun()

    # Hiển thị nội dung cuộc hội thoại
    st.subheader("💬 Trò chuyện")

    # Tạo container cho chat
    chat_container = st.container()
    
    # Gửi tin nhắn - đặt TRƯỚC việc hiển thị chat
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Nhập nội dung...")
        submitted = st.form_submit_button("Gửi")

    # Xử lý khi user gửi tin nhắn
    if submitted and user_input.strip():
        # Thêm tin nhắn user vào chat_data ngay lập tức
        st.session_state.chat_data.append({"role": "user", "message": user_input})
        
        try:
            headers = {
                "Authorization": f"Bearer {st.session_state.token}",
                "Content-Type": "application/json"
            }
            payload = {
                "user_id": st.session_state.user_id,
                "conversation_id": st.session_state.current_conversation,
                "query": user_input
            }

            response = requests.post(API_BASE_URL, json=payload, headers=headers, stream=True)
            response.raise_for_status()

            client = SSEClient(response)
            bot_response = ""
            
            # Tạo placeholder để hiển thị streaming response
            response_placeholder = st.empty()

            for event in client.events():
                data = event.data
                if data.strip().lower() in ["[done]", "done"]:
                    break
                try:
                    chunk = json.loads(data)
                    if "content" in chunk:
                        bot_response += chunk["content"]
                        # Hiển thị real-time response trong placeholder
                        response_placeholder.markdown(
                            f'<div class="chat-message bot-message"><div class="message-label">Bot</div>{bot_response}</div>',
                            unsafe_allow_html=True
                        )
                except json.JSONDecodeError:
                    st.error(f"Lỗi JSON từ server: {data}")
                    break

            # Sau khi hoàn thành streaming, thêm vào chat_data và clear placeholder
            st.session_state.chat_data.append({"role": "bot", "message": bot_response})
            response_placeholder.empty()
            st.rerun()

        except requests.exceptions.RequestException as e:
            err_msg = f"❌ Lỗi kết nối: {e}"
            st.session_state.chat_data.append({"role": "bot", "message": err_msg})
            st.error(err_msg)
            st.rerun()

    # Hiển thị chat history trong container
    with chat_container:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for msg in st.session_state.chat_data:
            role_class = "user-message" if msg["role"] == "user" else "bot-message"
            role_label = "Bạn" if msg["role"] == "user" else "Bot"
            st.markdown(
                f'''
                <div class="chat-message {role_class}">
                    <div class="message-label">{role_label}</div>
                    {msg["message"]}
                </div>
                ''',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)