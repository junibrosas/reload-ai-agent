import streamlit as st
import uuid
from datetime import datetime
from agent import (
    get_interval_df,
    get_bill_df,
    get_usage_and_cost_from_kwh,
    get_bill_total,
    get_billing_summary,
)

st.set_page_config(page_title="Energy Chat", page_icon="⚡")

st.write(
    "💬 Ask me anything about your energy usage or billing!"
)

# ---------- session state ----------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Let's start chatting! 👇"}]
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

# ---------- render history ----------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------- handle input ----------
if prompt := st.chat_input("Ask me anything about your energy usage?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        assistant_placeholder = st.empty()
        status_placeholder = st.empty()

        full_response = ""

        try:
            # Example: simple rule-based responses
            if "summary" in prompt.lower():
                summary = get_billing_summary()
                full_response = "\n".join(summary)

            elif "usage" in prompt.lower():
                # default example range (adjust as needed)
                start_dt = datetime(2021, 1, 1)
                end_dt = datetime(2021, 12, 31)
                usage, cost = get_usage_and_cost_from_kwh(start_dt, end_dt)
                full_response = f"Between {start_dt.date()} and {end_dt.date()}, you used {usage:.2f} kWh costing about ${cost:.2f}."

            elif "bill" in prompt.lower():
                start_dt = datetime(2021, 1, 1)
                end_dt = datetime(2021, 12, 31)
                bill = get_bill_total(start_dt, end_dt)
                full_response = f"Your total billed amount between {start_dt.date()} and {end_dt.date()} was ${bill:.2f}."

            else:
                full_response = "I can tell you about your usage, bills, or give you a summary. Try asking 'Show me my billing summary'."

            assistant_placeholder.markdown(full_response)

        finally:
            status_placeholder.empty()

    # persist final assistant text
    st.session_state.messages.append({"role": "assistant", "content": full_response})
