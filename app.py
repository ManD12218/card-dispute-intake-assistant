"""Team Streamlit entry point for the dispute flows present in this checkout."""

from importlib import import_module
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
FLOW_LABELS = {
    "unauthorized": "Unauthorized charge",
    "duplicate": "Duplicate charge",
    "amount": "Incorrect amount",
    "fulfillment": "Missing refund or delivery",
}

st.set_page_config(page_title="Card dispute intake")
st.title("Card dispute intake")
st.caption("Synthetic transactions and mock cases")

available = [name for name in FLOW_LABELS if (ROOT / "flows" / name / "flow.py").is_file()]
if not available:
    st.info("Dispute flows will appear here once they are available.")
    st.stop()

flow = st.sidebar.selectbox("Dispute type", available, format_func=FLOW_LABELS.__getitem__)
customer_id = st.sidebar.selectbox("Demo customer", ["CUST001", "CUST002"])
handle_turn = import_module(f"flows.{flow}.flow").handle_turn

intakes = st.session_state.setdefault("intakes", {})
intake_key = (flow, customer_id)
if st.sidebar.button("Start new intake"):
    intakes.pop(intake_key, None)
intake = intakes.setdefault(intake_key, {"state": {}, "messages": []})

if not intake["messages"]:
    with st.chat_message("assistant"):
        st.text("Tell me about the charge you want to dispute.")

for role, message in intake["messages"]:
    with st.chat_message(role):
        st.text(message)

message = st.chat_input("Enter a message", max_chars=1000)
if message:
    response = handle_turn(
        message, intake["state"], customer_id=customer_id, storage_dir=ROOT / ".local-data"
    )
    intake["state"] = response["state"]
    intake["messages"].extend([("user", message), ("assistant", response["reply"])])
    with st.chat_message("user"):
        st.text(message)
    with st.chat_message("assistant"):
        st.text(response["reply"])
