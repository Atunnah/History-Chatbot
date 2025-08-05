import streamlit as st
import requests
from sseclient import SSEClient
import uuid
import json

API_BASE_URL = 'http://localhost:8001/v1/chat/invoke-stream'

# ----------------- Khởi tạo Session State -----------------
def init_session_state():
    defaults = {
        "page": "login",
        "authenticated": False,
        "token": None,
        "username": "",
        "chat_history": [],
        "user_id": str(uuid.uuid4()),
        "current_conversation": "conv1",
        "chat_data": []
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

# ----------------- Giao diện Chat -----------------
def chat_page():
    st.set_page_config(layout="wide")
    st.title(f"💬 Chatbot - Xin chào {st.session_state.username}")

    # Sidebar
    with st.sidebar:
        st.header("📂 Danh sách hội thoại")
        if st.button("🔒 Đăng xuất"):
            for key in ["page", "authenticated", "token", "username", "current_conversation", "chat_data"]:
                st.session_state[key] = None
            st.session_state.page = "login"
            st.rerun()

        # Tạo danh sách hội thoại demo
        conversations = [
        {"id": "conv1", "title": "🧠 Học máy"},
        {"id": "conv2", "title": "🤖 ChatGPT"},
        {"id": "conv3", "title": "📚 Ôn thi"}
        ]
        fake_chat_data = {
            "conv1": [
                {"role": "user", "message": "Học máy là gì?"},
                {"role": "bot", "message": "Học máy là một nhánh của trí tuệ nhân tạo..."}
            ],
            "conv2": [
                {"role": "user", "message": "Bạn có thể giúp tôi viết email không?"},
                {"role": "bot", "message": "Tất nhiên rồi! Bạn muốn gửi email cho ai?"}
            ],
            "conv3": [
                {"role": "user", "message": "Cho tôi đề thi năm trước"},
                {"role": "bot", "message": "Đây là đề thi năm trước bạn có thể tham khảo..."}
            ]
        }
        titles = [conv["title"] for conv in conversations]
        ids = [conv["id"] for conv in conversations]
        current_index = ids.index(st.session_state.current_conversation) if st.session_state.current_conversation in ids else 0

        selected_title = st.radio("Chọn hội thoại:", titles, index=current_index)
        selected_id = ids[titles.index(selected_title)]

        if selected_id != st.session_state.current_conversation:
            st.session_state.current_conversation = selected_id
            st.session_state.chat_data = fake_chat_data[selected_id]
            st.rerun()

        if st.button("➕ Tạo hội thoại mới"):
            new_id = f"conv{len(ids)+1}"
            st.session_state.current_conversation = new_id
            st.session_state.chat_data = []
            st.rerun()

    # Giao diện chính
    st.subheader("💬 Trò chuyện")

    for msg in st.session_state.chat_data:
        role_class = "user-message" if msg["role"] == "user" else "bot-message"
        role_label = "👩‍💻 Bạn" if msg["role"] == "user" else "🤖 Bot"
        st.markdown(
            f'<div class="chat-message {role_class}"><strong>{role_label}:</strong><br>{msg["message"]}</div>',
            unsafe_allow_html=True,
        )

    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Nhập nội dung...", key="chat_input")
        submitted = st.form_submit_button("Gửi")

        if submitted and user_input.strip():
            st.session_state.chat_data.append({"role": "user", "message": user_input})
            try:
                headers = {
                    "Authorization": f"Bearer {st.session_state.token}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "user_id": str(st.session_state.user_id),
                    "conversation_id": str(uuid.uuid4()),
                    "query": user_input
                }

                response = requests.post(API_BASE_URL, json=payload, headers=headers, stream=True)
                response.raise_for_status()

                client = SSEClient(response)
                bot_response = ""
                placeholder = st.empty()

                for event in client.events():
                    data = event.data
                    if data:
                        if data.strip().lower() in ["[done]", "done"]:
                            break
                        try:
                            chunk = json.loads(data)
                            if "content" in chunk:
                                bot_response += chunk["content"]
                                placeholder.markdown(
                                    f'<div class="chat-message bot-message"><strong>🤖 Bot:</strong><br>{bot_response}</div>',
                                    unsafe_allow_html=True,
                                )
                        except json.JSONDecodeError:
                            placeholder.warning(f"Dữ liệu server không đồng bộ:{data}")
                            break
                st.session_state.chat_data.append({"role": "bot", "message": bot_response})

            except requests.exceptions.RequestException as e:
                st.session_state.chat_data.append({"role": "bot", "message": f"❌ Lỗi: {str(e)}"})
                st.error(f"❌ Lỗi kết nối: {e}")
