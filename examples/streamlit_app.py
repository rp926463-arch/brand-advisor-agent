"""Streamlit chat UI for the Brand Advisor Agent."""

import json

import httpx
import streamlit as st  # type: ignore[import-not-found]

AGENT_URL = "http://localhost:8081/v1/stream"

st.set_page_config(page_title="Brand Advisor", page_icon="🎯", layout="wide")
st.title("🎯 Brand Advisor Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask your brand advisor..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        payload = {
            "message": prompt,
            "user_id": "roshan",
        }
        if st.session_state.thread_id:
            payload["thread_id"] = st.session_state.thread_id

        with httpx.Client(timeout=120.0) as client:
            with client.stream("POST", AGENT_URL, json=payload) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    if not line.startswith("data: "):
                        continue
                    raw = line[6:]
                    if raw == "[DONE]":
                        break
                    data = json.loads(raw)

                    if data["type"] == "token":
                        full_response += data["content"]
                        placeholder.markdown(full_response + "▌")
                        st.session_state.thread_id = data.get(
                            "thread_id", st.session_state.thread_id
                        )
                    elif data["type"] == "message":
                        content = data.get("content", {})
                        if content.get("type") == "tool_call":
                            placeholder.markdown(
                                full_response + f"\n\n*Calling {content['name']}...*"
                            )

        placeholder.markdown(full_response)
        st.session_state.messages.append({"role": "assistant", "content": full_response})

with st.sidebar:
    st.header("Quick Actions")
    if st.button("📊 Performance Review"):
        st.session_state.messages.append({
            "role": "user",
            "content": "Give me a full performance review of my brand across LinkedIn and Medium.",
        })
        st.rerun()
    if st.button("💡 Content Ideas"):
        st.session_state.messages.append({
            "role": "user",
            "content": "Suggest 5 content ideas for this week based on my content pillars.",
        })
        st.rerun()
    if st.button("📝 Draft LinkedIn Post"):
        st.session_state.messages.append({
            "role": "user",
            "content": "Draft a LinkedIn post about a recent data engineering insight.",
        })
        st.rerun()
    if st.button("🔄 Clear Chat"):
        st.session_state.messages = []
        st.session_state.thread_id = None
        st.rerun()
