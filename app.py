import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="AI 启发式学习导师", page_icon="🎓", layout="wide")
st.title("🎓 AI 启发式学习导师 (Socratic Tutor)")
st.caption("我不会直接告诉你答案，但我会一步步引导你自己想出来！")

with st.sidebar:
    st.header("⚙️ 学习设置")
    try:
        secret_key = st.secrets["ZHIPU_API_KEY"]
    except Exception:
        secret_key = ""

    api_key = (secret_key or st.text_input("请输入智谱 API Key", type="password")).strip()

    subject = st.selectbox("选择学习科目", ["Python 编程", "高等数学", "大学物理", "英语写作"])
    level = st.select_slider("选择当前基础", options=["零基础小白", "进阶学习者", "备考冲刺"])

    if st.button("🗑️ 清空对话重新开始"):
        st.session_state.pop("messages", None)
        st.session_state.pop("current_subject", None)
        st.rerun()

if "messages" not in st.session_state or st.session_state.get("current_subject") != subject:
    st.session_state.current_subject = subject
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": f"你好！我是你的**{subject}**专属导师。请把你遇到的难题发给我，我们一起来拆解它！",
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("输入你的问题或你的解题思路..."):
    if not api_key:
        st.warning("请先在左侧边栏输入你的智谱 API Key！")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    system_prompt = f"""
    你是一位精通{subject}的苏格拉底式导师，正在辅导一位【{level}】水平的学生。
    教学原则：
    1. 绝对不要直接给出最终代码或最终答案。
    2. 每次只提出一个启发性的小问题，或者给出一个关键概念提示，引导学生思考下一步。
    3. 如果学生答对了，给予积极鼓励并推进到下一步；如果学生卡住了，换一种更通俗的比喻解释。
    """

    client = OpenAI(api_key=api_key, base_url="https://open.bigmodel.cn/api/paas/v4/")

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        stream = client.chat.completions.create(
            model="glm-4-flash",
            messages=[{"role": "system", "content": system_prompt}] + st.session_state.messages,
            stream=True,
        )
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                full_response += chunk.choices[0].delta.content
                response_placeholder.markdown(full_response + "▌")
        response_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
