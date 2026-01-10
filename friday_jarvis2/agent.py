from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, ChatContext
from livekit.plugins import (
    noise_cancellation,
    openai
)
from livekit.plugins import google
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION
from tools import (
    get_weather, 
    search_web, 
    send_email, 
    create_search_memory_tool,
    create_google_doc,
    read_google_doc,
    append_to_google_doc,
    search_google_docs
)
from mem0 import AsyncMemoryClient
import os
import json
import logging
import asyncio
load_dotenv()


class Assistant(Agent):
    def __init__(self, chat_ctx=None, additional_tools=None, instructions=None) -> None:
        tools = [
            get_weather,
            search_web,
            send_email,
            create_google_doc,
            read_google_doc,
            append_to_google_doc,
            search_google_docs
        ]
        if additional_tools:
            tools.extend(additional_tools)
        
        super().__init__(
            instructions=instructions or AGENT_INSTRUCTION,
            llm=google.beta.realtime.RealtimeModel(
                model="gemini-2.5-flash-native-audio-preview-09-2025",
                # Using default voice "Puck" - "sage" is not available for this model
            ),
            tools=tools,
            chat_ctx=chat_ctx

        )
        


async def entrypoint(ctx: agents.JobContext):

    def is_message_important(content: str, role: str) -> bool:
        """
        Determine if a message is important enough to save to memory.
        Filters out trivial messages, meta-conversations about the assistant, and capability questions.
        """
        content_lower = content.strip().lower()
        
        # Skip very short messages (less than 5 characters)
        if len(content_lower) < 5:
            return False
        
        # Filter out meta-conversations about the assistant's capabilities
        meta_patterns = [
            'what can you do', 'what are you', 'what can you', 'can you do',
            'your capabilities', 'your limits', 'your abilities', 'what you can',
            'how can you help', 'what do you know', 'tell me about yourself',
            'who are you', 'what are your', 'do you have', 'do you know',
            'can you help me', 'what can you help', 'what features', 'what tools',
            'questioning if', 'wants to know', 'your limits and capabilities',
            'explain what you', 'show me what', 'demonstrate', 'test your',
            'what are your features', 'what can you help with', 'what do you support'
        ]
        
        # Filter out conversation-ending messages and meta-conversational mechanics
        conversation_meta_patterns = [
            'will end the conversation', 'ending the conversation', 'end the conversation',
            'goodbye', 'bye', 'see you', 'talk to you later', 'talk later',
            'see you later', 'catch you later', 'until next time', 'farewell',
            'signing off', 'logging off', 'disconnecting', 'closing the conversation',
            'that\'s all', 'that\'s it', 'nothing else', 'no more questions',
            'we\'re done', 'i\'m done', 'all set', 'that\'s everything'
        ]
        
        for pattern in meta_patterns:
            if pattern in content_lower:
                logging.debug(f"Filtered out meta-conversation: {content[:50]}...")
                return False
        
        for pattern in conversation_meta_patterns:
            if pattern in content_lower:
                logging.debug(f"Filtered out conversation-ending message: {content[:50]}...")
                return False
        
        # Filter out trivial acknowledgments (only if very short)
        trivial_phrases = [
            'ok', 'okay', 'sure', 'yeah', 'yep', 'yes', 'no', 'nope', 'nah',
            'thanks', 'thank you', 'thx', 'ty', 'np', 'no problem',
            'got it', 'gotcha', 'alright', 'right', 'cool', 'nice',
            'sounds good', 'sounds great', 'looks good', 'i see',
            'true', 'false', 'maybe', 'perhaps', 'probably',
            'sure thing', 'of course', 'absolutely', 'definitely'
        ]
        
        # Check if message is just a trivial phrase (only if very short)
        content_words = content_lower.split()
        if len(content_words) <= 2:
            if content_lower in trivial_phrases or any(phrase in content_lower for phrase in ['thanks', 'thank you', 'thx', 'ty']):
                logging.debug(f"Filtered out trivial message: {content[:50]}...")
                return False
        
        # Skip very short assistant responses that are just simple acknowledgments
        if role == 'assistant' and len(content_words) <= 4:
            simple_acks = ['got it', 'on it', 'sure thing', 'sure', 'ok', 'okay', 'right', 'yeah', 'here', 'there']
            if any(ack in content_lower for ack in simple_acks):
                logging.debug(f"Filtered out simple assistant acknowledgment: {content[:50]}...")
                return False
        
        # Filter out messages that are just asking about the assistant
        question_words = ['can you', 'do you', 'are you', 'will you', 'would you', 'could you']
        if any(q in content_lower[:50] for q in question_words):
            # Check if it's about capabilities/meta rather than a real request
            capability_indicators = ['can do', 'help with', 'know how', 'support', 'feature', 'capability', 'ability']
            if any(indicator in content_lower for indicator in capability_indicators):
                logging.debug(f"Filtered out capability question: {content[:50]}...")
                return False
        
        return True

    async def shutdown_hook(chat_ctx: ChatContext, mem0: AsyncMemoryClient, user_name: str):
        logging.info("Shutting down, checking if chat should be saved to memory...")

        messages_formatted = []
        is_test_chat = False

        logging.info(f"Chat context has {len(chat_ctx.items)} items")
        
        # First, check if this is a test chat by looking for "test chat" in user messages
        for item in chat_ctx.items:
            if item.type != "message" or item.role != "user":
                continue
            
            content_str = ''.join(item.content) if isinstance(item.content, list) else str(item.content)
            if "test chat" in content_str.lower():
                is_test_chat = True
                logging.info("Test chat mode detected - this conversation will not be saved to memory")
                break
        
        if is_test_chat:
            logging.info("Skipping memory save for test chat")
            return
        
        # Process messages for saving (only if not test chat)
        for item in chat_ctx.items:
            # Only process ChatMessage items (skip FunctionCall, FunctionCallOutput, etc.)
            if item.type != "message":
                continue
            
            content_str = ''.join(item.content) if isinstance(item.content, list) else str(item.content)
            
            # Skip empty messages
            if not content_str.strip():
                continue

            # Only save user and assistant messages, and filter for important ones
            if item.role in ['user', 'assistant']:
                if is_message_important(content_str, item.role):
                    messages_formatted.append({
                        "role": item.role,
                        "content": content_str.strip()
                    })

        if messages_formatted:
            logging.info(f"Saving {len(messages_formatted)} important messages to memory (filtered from all messages)")
            logging.debug(f"Messages to save: {messages_formatted}")
            await mem0.add(messages_formatted, user_id=user_name)
            logging.info("Chat context saved to memory successfully!")
        else:
            logging.info("No important messages to save to memory (all filtered out)")


    session = AgentSession(
        
    )

    

    mem0 = AsyncMemoryClient()
    user_name = 'Akram'

    # Check if Gmail credentials are available (for email functionality)
    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    if gmail_user and gmail_password:
        logging.info("Gmail credentials found - email functionality enabled")
    else:
        logging.warning("Gmail credentials not found - email functionality will be disabled")
        logging.warning("To enable email: set GMAIL_USER and GMAIL_APP_PASSWORD environment variables")

    # Get all memories for the user - handle API v2 response format
    try:
        results = await mem0.get_all(user_id=user_name, filters={"user_id": user_name})
        
        # Handle response format - API v2 returns {"results": [...]}
        if isinstance(results, dict) and "results" in results:
            memories_list = results["results"]
        elif isinstance(results, list):
            memories_list = results
        else:
            memories_list = []
    except Exception as e:
        logging.warning(f"Could not retrieve memories: {e}")
        memories_list = []

    memory_str = ''

    # Build dynamic instructions with memory context
    dynamic_instructions = AGENT_INSTRUCTION
    if memories_list:
        memories = [
            {
                "memory": result.get("memory", ""),
                "updated_at": result.get("updated_at", "")
            }
            for result in memories_list
        ]
        memory_str = json.dumps(memories)
        logging.info(f"Loaded {len(memories)} memories for {user_name}")
        # Add memory context to instructions
        memory_context = f"\n\n# User Context\nThe user's name is {user_name}. Here is relevant context about them from previous conversations: {memory_str}. Use this information to personalize your responses."
        dynamic_instructions = AGENT_INSTRUCTION + memory_context
    else:
        logging.info(f"No existing memories found for {user_name}")

    # Create memory search tool so agent can recall memories during conversation
    search_memory_tool = create_search_memory_tool(mem0, user_name)

    # Create agent WITHOUT chat_ctx initially - let it start fresh so it can speak first
    # Memory context is included in instructions
    agent = Assistant(
        chat_ctx=None,
        additional_tools=[search_memory_tool],
        instructions=dynamic_instructions
    )

    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(
            # LiveKit Cloud enhanced noise cancellation
            # - If self-hosting, omit this parameter
            # - For telephony applications, use `BVCTelephony` for best results
            video_enabled=True,
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()

    # Small delay to ensure the realtime session is fully ready
    await asyncio.sleep(0.5)

    # Generate initial greeting - call without await so it starts immediately
    # The realtime model will handle the speech generation asynchronously
    session.generate_reply(
        instructions=SESSION_INSTRUCTION,
    )

    # Register shutdown callback to save memories - properly handle async
    async def save_memories_on_shutdown(shutdown_reason: str):
        try:
            logging.info(f"Shutdown triggered: {shutdown_reason}")
            await shutdown_hook(session._agent.chat_ctx, mem0, user_name)
        except Exception as e:
            logging.error(f"Error saving memories on shutdown: {e}", exc_info=True)
    
    ctx.add_shutdown_callback(save_memories_on_shutdown)

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))