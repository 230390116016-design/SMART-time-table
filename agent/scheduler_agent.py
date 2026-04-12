from langchain.chat_models import ChatOpenAI
from langchain.agents import initialize_agent
from langchain.tools import Tool

def find_free_time():

    return "Tomorrow 3pm is free"

def schedule_event():

    return "Event scheduled"

tools = [
    Tool(
        name="Find Free Time",
        func=find_free_time,
        description="Find available slots"
    ),
    Tool(
        name="Schedule Event",
        func=schedule_event,
        description="Create calendar event"
    )
]

llm = ChatOpenAI(temperature=0)

agent = initialize_agent(
    tools,
    llm,
    agent="zero-shot-react-description"
)