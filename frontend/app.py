
import os
import streamlit as st
import requests

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/") + "/ask"


st.set_page_config(
    page_title="TechNova AI Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 TechNova AI Operations Assistant")
st.write("Your AI-powered IT Helpdesk Assistant")


if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# Chat input
question = st.chat_input("Ask your IT-related question...")


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:
                response = requests.post(
                    API_URL,
                    json={"question": question},
                    timeout=120
                )

                response.raise_for_status()
                result = response.json()

                answer = result.get(
                    "answer",
                    result.get("response", str(result))
                )

            except requests.exceptions.ConnectionError:
                answer = "Unable to connect to the backend. Please check the API URL."

            except requests.exceptions.Timeout:
                answer = "The backend took too long to respond. Please try again."

            except requests.exceptions.HTTPError:
                answer = f"API Error: {response.text}"

            except Exception:
                answer = "Something went wrong. Please try again."

        st.write(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
