
import asyncio
from fastapi import FastAPI, Request, Response
import uvicorn
from contextlib import asynccontextmanager

from a2a.types import AgentCard, TransportProtocol, AgentCapabilities, AgentSkill
from a2a.server.request_handlers.jsonrpc_handler import JSONRPCHandler, SendMessageRequest
from a2a.server.context import ServerCallContext
from a2a.server.request_handlers.default_request_handler import DefaultRequestHandler
from a2a.server.tasks.inmemory_task_store import InMemoryTaskStore
from agent_executor import GreetingAgentExecutor

# 1. Define Agent Card
AGENT_CARD = AgentCard(
    uuid="dummy-agent-uuid",
    name="Greeting Agent",
    description="A simple agent that greets the user.",
    supported_transports=[TransportProtocol.jsonrpc],
    capabilities=AgentCapabilities(streaming=False),
    defaultInputModes=["text"],
    defaultOutputModes=["text"],
    skills=[
        AgentSkill(
            id="greet",
            name="Greet",
            description="Greets the user",
            tags=["greeting"]
        )
    ],
    url="http://localhost:9999",
    version="0.0.1"
)

# 2. Setup Dependencies
agent_executor = GreetingAgentExecutor()
task_store = InMemoryTaskStore()
request_handler = DefaultRequestHandler(
    agent_executor=agent_executor,
    task_store=task_store
)
json_rpc_handler = JSONRPCHandler(
    agent_card=AGENT_CARD,
    request_handler=request_handler
)

# 3. FastAPI App
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/.well-known/agent-card.json")
async def get_agent_card():
    return AGENT_CARD

@app.get("/")
async def root():
    return {"message": "A2A Agent Server Running. Use POST / for JSON-RPC."}

@app.post("/")
async def handle_jsonrpc(request: Request):
    try:
        req_json = await request.json()
        method = req_json.get("method")
        
        context = ServerCallContext()
        
        if method == "message/send":
            rpc_request = SendMessageRequest(**req_json)
            # SendMessageRequest expects strict structure. 
            # If client sends extra fields, this might fail unless extra='ignore' in model.
            
            response = await json_rpc_handler.on_message_send(rpc_request, context)
            return response.model_dump(mode='json', by_alias=True)
        
        print(f"Unsupported method: {method}")
        return Response(status_code=400, content=f"Unsupported method: {method}")
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(status_code=500, content=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=9999)
