# create a dummy agent that can execute tasks

class GreetingAgent:
    """Greetting agent that greets the user"""
    async def invoke(self) -> str:
        return "Hello, how can I help you?"

# Create Agent  Executor 
from a2a.server.agent_execution import AgentExecutor
from a2a.server.agent_execution.context import RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.utils import new_agent_text_message

class GreetingAgentExecutor(AgentExecutor):
    def __init__(self):
        self.agent = GreetingAgent()

    async def execute (self, context: RequestContext, event_queue: EventQueue):
        result = await self.agent.invoke()
        # Ensure non-null fields for user satisfaction
        await event_queue.enqueue_event(new_agent_text_message(
            text=result,
            context_id=context.context_id or "default-context",
            task_id=context.task_id or "default-task"
        ))
    
    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        raise Exception("Cancelled not supported")
            
           

"""async def main():
    agent = GreetingAgent()
    result = await agent.invoke()
    print(result)
"""
if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
