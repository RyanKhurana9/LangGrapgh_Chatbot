import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from langGraph_backend_database import chatbot,retrive_all_threads
import uuid


def generate_thread_id():#generate new thread it
    return uuid.uuid4()


def reset_chat():#basically set the start a new message history and store the current thread id 
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)
    st.session_state['message_history'] = []


def add_thread(thread_id):#basically append the thread_id to the list of thread id in the session state ig it is not already present there
    if thread_id not in st.session_state['chat_thread']:
        st.session_state['chat_thread'].append(thread_id)


def load_previous_chat(thread_id):#this function gets a thread _id and then uses the concept of perssitance and retirve the messages of that thread from the chatbot 
    config = {"configurable": {"thread_id": str(thread_id)}}#create a config dict with the thread_id
    state = chatbot.get_state(config=config)
    # .values may not have 'messages' if the thread is brand new
    return state.values.get('messages', [])


# ── Session state init ──────────────────────────────────────────────────────
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_thread' not in st.session_state:
    st.session_state['chat_thread'] = []#instead of setting it to a empty list we will ask our backend to tell if there are any exisiting threads in the past thus allowing us 

add_thread(st.session_state['thread_id'])

# ── Sidebar ─────────────────────────────────────────────────────────────────
st.sidebar.title("CHATBOT")

if st.sidebar.button("NEW CHAT"):
    reset_chat()
    st.rerun()  # force immediate UI refresh

st.sidebar.header("My Conversations")

for thread_id in st.session_state['chat_thread']:
    label = f"Chat ...{str(thread_id)[-8:]}"  # show last 8 chars only
    if st.sidebar.button(label, key=str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_previous_chat(thread_id)
        temp_messages = []
        for message in messages:
            if isinstance(message, HumanMessage):
                temp_messages.append({'role': 'user', 'content': message.content})
            elif isinstance(message, AIMessage):
                temp_messages.append({'role': 'assistant', 'content': message.content})
        st.session_state['message_history'] = temp_messages
        st.rerun()

# ── Chat history display ─────────────────────────────────────────────────────
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])  # markdown, not text

# ── Input & response ─────────────────────────────────────────────────────────
user_input = st.chat_input("Type here")

if user_input:
    # CONFIG must be built here — not at module level — so it's always current
    config = {'configurable': {'thread_id': str(st.session_state['thread_id'])}}

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})

    with st.chat_message('user'):
        st.markdown(user_input)

    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            chunk
            for chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
                stream_mode="messages"
            )
            if chunk.content  # filter empty chunks
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})