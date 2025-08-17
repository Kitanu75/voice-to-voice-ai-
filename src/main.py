import os
import json
from dotenv import load_dotenv
from groq import Groq
from elevenlabs.client import ElevenLabs
from .rag_manager import RAGManager
from .database_manager import DatabaseManager

# Load environment variables from .env file
load_dotenv()

# --- Configuration ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# --- Initialize Clients and Managers ---
try:
    groq_client = Groq(api_key=GROQ_API_KEY)
    elevenlabs_client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    rag_manager = RAGManager()
    db_manager = DatabaseManager()
    print("API clients and managers initialized successfully.")
except Exception as e:
    print(f"Error during initialization: {e}")
    exit()

# --- Tool Definitions ---
tools = [
    {
        "type": "function",
        "function": {
            "name": "save_customer_details",
            "description": "Saves a customer's contact details to the database. Use this when a user provides their name, email, and/or phone number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "The customer's full name."},
                    "email": {"type": "string", "description": "The customer's email address."},
                    "phone": {"type": "string", "description": "The customer's phone number."},
                    "property_of_interest": {"type": "string", "description": "The property the customer is interested in, if mentioned."},
                },
                "required": ["name", "email", "phone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "schedule_call",
            "description": "Schedules a call for a customer for a specific date and time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string", "description": "The name of the customer to call."},
                    "customer_phone": {"type": "string", "description": "The phone number to call."},
                    "call_time": {"type": "string", "description": "The requested time for the call, e.g., 'Tomorrow at 3 PM'."},
                    "topic": {"type": "string", "description": "The topic or reason for the call."},
                },
                "required": ["customer_name", "customer_phone", "call_time"],
            },
        },
    },
]

available_tools = {
    "save_customer_details": db_manager.save_customer_details,
    "schedule_call": db_manager.schedule_call,
}

def transcribe_audio_mock():
    """(Placeholder) Simulates STT by yielding a sentence to trigger a tool call."""
    query = "Hi, I'd like to lease the Sunnyvale apartment. Please contact me. My name is Jane Doe, my email is jane.d@email.com, and my phone is 555-555-5555."
    print(f"User (mock): {query}")
    yield query

def get_llm_response_stream(text_stream):
    """Handles RAG, tool-use, and streaming response from the LLM."""
    print("Processing user input with RAG and Tools...")
    full_text = "".join(text_stream)

    # 1. RAG: Get context from the knowledge base
    context = rag_manager.query_knowledge_base(full_text)
    system_prompt = (
        "You are a helpful AI assistant for a property leasing company..."
        "\n\n--- CONTEXT FROM KNOWLEDGE BASE ---\n"
        f"{context}\n--- END OF CONTEXT ---\n\n"
        "Based on the context, answer the user. If the user asks you to do something "
        "that requires a tool, use the available tools."
    )

    # 2. First LLM Call (check for tool use)
    messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": full_text}]
    try:
        response = groq_client.chat.completions.create(
            model="llama3-8b-8192",
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        response_message = response.choices[0].message
    except Exception as e:
        print(f"Error during initial LLM call: {e}")
        yield "I'm having a bit of trouble right now. Please try again."
        return

    # 3. Check if the LLM wants to call a tool
    if response_message.tool_calls:
        print("LLM requested a tool call...")
        messages.append(response_message) # Append assistant's reply to messages

        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_to_call = available_tools.get(function_name)

            if function_to_call:
                function_args = json.loads(tool_call.function.arguments)
                print(f"Calling function: {function_name} with args: {function_args}")
                function_response = function_to_call(**function_args)
                print(f"Function response: {function_response}")

                # Append the function response to the conversation
                messages.append(
                    {
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": function_response,
                    }
                )
            else:
                print(f"Unknown function requested: {function_name}")

        # 4. Second LLM Call (with tool results)
        print("Sending tool results back to LLM for final response...")
        try:
            stream = groq_client.chat.completions.create(
                model="llama3-8b-8192",
                messages=messages,
                stream=True,
            )
            print("LLM Response (streaming):")
            for chunk in stream:
                content = chunk.choices[0].delta.content
                if content:
                    print(content, end="", flush=True)
                    yield content
            print()
        except Exception as e:
            print(f"Error during streaming LLM call: {e}")
            yield "There was an error processing the tool response."
    else:
        # No tool call, just stream the response directly
        print("No tool call requested. Streaming response directly.")
        yield response_message.content

def play_tts_audio_stream(text_stream):
    """Converts a stream of text to speech and plays it back."""
    print("Generating and playing audio (streaming)...")
    try:
        audio_stream = elevenlabs_client.generate(text=text_stream, voice="Rachel", model="eleven_multilingual_v2", stream=True)
        elevenlabs_client.playback.play(audio_stream)
        print("Audio playback finished.")
    except Exception as e:
        print(f"Error with TTS streaming: {e}")

def main():
    """Main function to run the full conversational loop."""
    print("\n--- Real-Time Voice AI Agent (Streaming + RAG + Tools) starting ---")
    user_input_stream = transcribe_audio_mock()
    llm_response_stream = get_llm_response_stream(user_input_stream)
    play_tts_audio_stream(llm_response_stream)
    print("\n--- Conversation turn finished ---\n")

if __name__ == "__main__":
    main()
    # Clean up
    db_manager.close()
