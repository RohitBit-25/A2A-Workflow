import streamlit as st
import asyncio
import httpx
import uuid
from a2a.client import A2ACardResolver, ClientFactory, ClientConfig
from a2a.types import TransportProtocol, Message, Role, Part, TextPart

# Constants
AGENT_URL = "http://localhost:9999"

st.set_page_config(
    page_title="A2A Agent Chat", 
    page_icon="🤖",
    layout="wide"
)

# Custom CSS for polish
st.markdown("""
<style>
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
    }
    .stButton button {
        width: 100%;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 A2A Agent Chat")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Sidebar Logic ---
with st.sidebar:
    st.title("⚙️ Control Panel")
    
    # Status Check
    status_placeholder = st.empty()
    status_placeholder.info("⚪ Checking connection...")
    
    async def check_status():
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(AGENT_URL, timeout=1.0)
                if resp.status_code == 200:
                    status_placeholder.success("🟢 **Agent Online**")
                    return True
                else:
                    status_placeholder.error(f"🔴 **Error {resp.status_code}**")
            except Exception:
                status_placeholder.error("🔴 **Agent Offline**")
            return False

    # Run check safely
    try:
        is_online = asyncio.run(check_status())
    except RuntimeError:
        # Fallback for when loop is already running (rare in top-level script but safe to handle)
        is_online = False 

    st.divider()
    
    if st.button("🗑️ Clear Chat History", type="secondary"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    
    # Agent Card Info (Only fetch if online)
    if is_online:
        async def fetch_card():
            async with httpx.AsyncClient() as client:
                 resolver = A2ACardResolver(client, AGENT_URL)
                 return await resolver.get_agent_card()
        
        try:
            card = asyncio.run(fetch_card())
            st.subheader(f"🏷️ {card.name}")
            st.caption(card.description)
            st.markdown(f"**Version:** `{card.version}`")
            
            with st.expander("✨ Capabilities", expanded=False):
                 caps = card.capabilities.model_dump(exclude_none=True)
                 for k, v in caps.items():
                     st.markdown(f"- **{k}**: `{v}`")
                     
            with st.expander("🛠️ Skills", expanded=False):
                for skill in card.skills:
                    st.markdown(f"**{skill.name}**")
                    st.caption(skill.description)
                    if skill.tags:
                        st.caption(f"Tags: {', '.join(skill.tags)}")
        except Exception as e:
            st.warning(f"Could not load agent details: {e}")

# --- Chat Interface ---

# Display history
for message in st.session_state.messages:
    avatar = "🧑‍💻" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

async def get_agent_response(user_input):
    async with httpx.AsyncClient() as httpx_client:
        resolver = A2ACardResolver(httpx_client, AGENT_URL)
        try:
            agent_card = await resolver.get_agent_card()
            
            factory = ClientFactory(
                ClientConfig(
                    httpx_client=httpx_client, 
                    supported_transports=[TransportProtocol.jsonrpc]
                )
            )
            client = factory.create(agent_card)
            
            full_response = ""
            message = Message(
                role=Role.user,
                message_id=str(uuid.uuid4()),
                parts=[Part(root=TextPart(text=user_input))],
            )
            
            async for event in client.send_message(message):
                 if event.kind == "message":
                     for part in event.parts:
                         # Unwrapping RootModel
                         if part.root.kind == "text":
                             full_response += part.root.text
            return full_response

        except Exception as e:
            return f"❌ Error: {e}"

# Chat Input
if prompt := st.chat_input("Type a message to the agent..."):
    # Add User Message
    st.chat_message("user", avatar="🧑‍💻").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Add Assistant Message placeholder
    with st.chat_message("assistant", avatar="🤖"):
        message_placeholder = st.empty()
        message_placeholder.markdown("⏳ *Thinking...*")
        
        try:
            full_response = asyncio.run(get_agent_response(prompt))
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
        except Exception as e:
             message_placeholder.error(f"Failed to communicate: {e}")
