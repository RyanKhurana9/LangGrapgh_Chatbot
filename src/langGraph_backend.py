from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from langchain_ollama import ChatOllama
from langchain_core.messages import AnyMessage,HumanMessage
llm=ChatOllama(model="llama3.1:8b",streaming =True)
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages#allow to add messges to the pragh without having to overwrite the while grapgh(basically adding message instead of execting form the start )
config={'configurable':{'thread_id':'1'}}
class ChatState(TypedDict):
    messages:Annotated[list[AnyMessage],add_messages]
def chat_node(state:ChatState)->ChatState:
    messages=state['messages']
    response=llm.invoke(messages)
    return {'messages':[response]}
#memory
checkpoint=InMemorySaver()
graph=StateGraph(ChatState)
graph.add_node("chat_node",chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)
chatbot=graph.compile(checkpointer=checkpoint)
 #streamlit run streamlit_frontend.py
"""for chunk,metadata in chatbot.stream(
    {'messages':[HumanMessage(content="write a 200 word essay on pizza making and its history")]},
    config=config,stream_mode='messages'
):
    print(chunk.content)
"""

