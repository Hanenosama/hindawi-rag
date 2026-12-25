import requests
import streamlit as st

st.set_page_config(page_title="Tips Hindawi University Assistant", page_icon="🎓")

SAMPLES = [
    "Where is Tips Hindawi University located?",
    "Does the university offer online programs?",
    "Is there financial aid for international students?",
    "What languages are used for instruction?",
]


def call_api(method, base_url, path, api_key, **kwargs):
    """Call the Kaggle server. Returns (data, error_message)."""
    url = base_url.strip().rstrip("/") + path
    headers = {
        "Authorization": f"Bearer {api_key}",
        "ngrok-skip-browser-warning": "true",
    }
    try:
        res = requests.request(method, url, headers=headers, **kwargs)
        if res.status_code == 401:
            return None, "Wrong API key. Use the same API_KEY as the Kaggle notebook."
        res.raise_for_status()
        return res.json(), None
    except requests.Timeout:
        return None, "The server took too long to answer. Try again."
    except (requests.RequestException, ValueError):
        return None, "Cannot reach the server. Check that the notebook is running and the ngrok URL is current."


def show_sources(sources):
    if sources:
        with st.expander("Sources from the university guide"):
            for i, chunk in enumerate(sources, 1):
                st.markdown(f"**Passage {i}**")
                st.text_area(f"Passage {i}", chunk, disabled=True, label_visibility="collapsed")


st.session_state.setdefault("messages", [])

with st.sidebar:
    st.header("Connection")
    base_url = st.text_input("ngrok URL", placeholder="https://xxxx.ngrok-free.app")
    api_key = st.text_input("API key", type="password")
    if st.button("Test connection", use_container_width=True):
        if not base_url:
            st.warning("Paste the ngrok URL first.")
        else:
            _, error = call_api("GET", base_url, "/health", api_key, timeout=15)
            if error:
                st.error(error)
            else:
                st.success("Connected")

    st.header("Answer settings")
    k = st.slider("Passages to read", 1, 5, 3)
    max_tokens = st.slider("Maximum answer length (tokens)", 50, 600, 300, 50)

    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.title("🎓 Tips Hindawi University Assistant")
st.write("Ask about admissions, programs, fees or campus life. Answers come from the university guide.")

clicked = None
if not st.session_state.messages:
    for column, sample in zip(st.columns(2) * 2, SAMPLES):
        if column.button(sample, use_container_width=True):
            clicked = sample

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        show_sources(message.get("sources"))

question = st.chat_input("Type your question") or clicked

if question:
    if not base_url or not api_key:
        st.warning("Add the ngrok URL and API key in the sidebar, then ask again.")
        st.stop()

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Reading the guide..."):
            data, error = call_api(
                "POST", base_url, "/ask", api_key,
                json={"question": question, "k": k, "max_tokens": max_tokens},
                timeout=180,
            )
    if error:
        st.error(error)
    else:
        st.session_state.messages += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": data["answer"], "sources": data["sources"]},
        ]
        st.rerun()
