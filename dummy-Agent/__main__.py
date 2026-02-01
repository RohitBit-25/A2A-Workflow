
from a2a.types import AgentCard, AgentSkill, AgentCapabilities
import uvicorn

def main():

    greeting_skill = AgentSkill(
        id="hello_world",
        name="Greet",
        description="Return a greeting",
        tags=["greeting", "hello", "world"],
        examples=["Hey", "Hi", "Hello"]
    )

    agent_card = AgentCard(
        name="Greeting Agent",
        description="A simple agent that returns a greeting",
        url="http://localhost:9999/",
        defaultInputModes=["text"],
        defaultOutputModes=["text"],
        skills=[greeting_skill],
        version="1.0.0",
        capabilities=AgentCapabilities(
            streaming=False,
            pushNotifications=False,
            stateTransitionHistory=False
        )
    )

    # request handler 
    from a2a.server.request_handlers import DefaultRequestHandler
    from agent_executor import GreetingAgentExecutor
    from a2a.server.tasks import InMemoryTaskStore

    request_handler=DefaultRequestHandler(
        agent_executor=GreetingAgentExecutor(),
        task_store=InMemoryTaskStore()
    )


    # server
    from a2a.server.apps import A2AStarletteApplication
    
    server = A2AStarletteApplication(
        http_handler=request_handler,
        agent_card=agent_card,
    )

    app = server.build()

    # Add a root GET handler to avoid 405 Method Not Allowed in browser
    from starlette.responses import JSONResponse
    from starlette.routing import Route

    async def root(request):
        return JSONResponse({"message": "A2A Agent Server Running. Use POST / for JSON-RPC."})
    
    # We need to insert it or append it. Since A2A app might have a catch-all, 
    # checking the routes or just appending might work. 
    # Starlette routes are matched in order.
    # The SDK likely adds routes for / and /.well-known.
    # If it adds a route for methods=["POST"] at "/", adding one for GET should be fine.
    
    app.routes.append(Route("/", root, methods=["GET"]))

    uvicorn.run(app, host="0.0.0.0", port=9999)


if __name__ == "__main__":
    main()