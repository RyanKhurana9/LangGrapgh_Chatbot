import streamlit as st
from langchain_core.messages import HumanMessage
from langGraph_backend import chatbot
config={
    'configurable':
    {'thread_id':'thread_1'}
}#it is used a checkpointer to identify the conversation state belongs to which thread  

#message_history=[] this will not work as if we run ebter it run the scriopt from the start making the chat history empty
# will use st.session_state ->dict #will not get erased when enter is pressed
if 'message_history' not in st.session_state:#if there is no messafge history then create one
    st.session_state['message_history']=[]

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])




user_input=st.chat_input("Type here")
if user_input:
    #first add user input to the message history
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)
    resposne=chatbot.invoke({'messages':[HumanMessage(content=user_input)]},config=config)
    ai_message=resposne['messages'][-1]#the latest one will be appended in the back so -1
    st.session_state['message_history'].append({'role':'assistant','content':ai_message.content})
    with st.chat_message('assistant'):
        st.text(ai_message.content)



   
