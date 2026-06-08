import sqlite3
from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage,HumanMessage,AIMessage
from langchain_ollama import ChatOllama
from langgraph.checkpoint.sqlite import SqliteSaver
llm=ChatOllama(model="llama3.1:8b",streaming =True)

config={'configurable':{'thread_id':'2'}}
#checkpointer

#sqlite works on single thread
conn=sqlite3.connect(database="database.db",check_same_thread=False)#it returns a  connection object which is used to interact with the databse
# if this is set to true then it could be only used by the thread that created it that is connect to the database and it will not work in other thread when set to true
# it is set to false allow multiple thread to access the database but it is the responsibility of the developer to manage the concurrency and ensure that the database is not accessed by multiple thread at the same time which could lead to data corruption or other issues
checkpointer=SqliteSaver(conn=conn)




class Chatstate(TypedDict):
    messages:Annotated[list[AnyMessage],add_messages]
def chat_node(state:Chatstate)->Chatstate:
    message=state['messages']
    resposne=llm.invoke(message)
    return {'messages':[resposne]}#return the response in the form of a list of messages because the chatstate is defined as a list of messages
graph=StateGraph(Chatstate)
graph.add_node('chat_node',chat_node)# first come the function name then the actual function
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)
chatbot=graph.compile(checkpointer=checkpointer)
#checkpointer.list(None)#list all the checkpoint in the database# this return genrator object which is basically an iterator that yields the checkpoint one by one when we iterate over it or we can convert it into a list to get all the checkpoint at once
"""for checkpoint in checkpointer.list(None):
    print(checkpoint.config['configurable']['thread_id'])
#here mention none becase we do not want to get any specific checkpoint we just want to list all the checkpoint in the database
#test"""
all_thread_id=set()
def retrive_all_threads():
    for checkpoint in checkpointer.list(None):
        thread_id=checkpoint.config['configurable']['thread_id']
        if thread_id:
            all_thread_id.add(thread_id)
    return list(all_thread_id)




       




'''response=chatbot.invoke({'messages':[HumanMessage(content="what is my name")]},config=config)
print(response['messages'][-1])
'''

 