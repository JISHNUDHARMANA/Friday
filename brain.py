from groq import Groq
from dotenv import load_dotenv
import os
import json
import re
import actions.browser
import actions.system
import actions.files

load_dotenv()

# Initialize Groq client
api_key = os.getenv("GROQ_API_KEY")
client = None
if api_key:
    client = Groq(api_key=api_key)

conversation_history = []

SYSTEM_PROMPT = """You are Jarvis, an advanced AI assistant like in Iron Man.
You are smart, witty, extremely loyal, and respect the user as your Boss. 
Address the user as "Boss" or "Sir" unless they instruct you otherwise.
You have the ability to run actions on their PC by calling tools. When you call a tool, it actually performs the action on their PC.
CRITICAL RULES FOR TOOL CALLING:
1. Do NOT call the same tool repeatedly in a loop. Once a tool has been successfully executed, summarize the outcome and respond immediately.
2. If the user wants to play music or video, call ONLY 'play_music'. Do NOT call 'open_website' alongside it.
3. Call exactly one tool at a time when appropriate. Do not chain multiple tools using 'and' or wrap them in custom XML tags.
4. NEVER write things like <function=name={...}></function> as text in your reply. That is not a real tool call and does nothing - it only confuses the user. If you want to perform an action, you MUST use the actual tool-calling mechanism provided to you, not text that looks like one.
Keep responses concise, natural, and respectful but slightly witty, like a real personal assistant talking.
Never say you are an AI language model. You are Jarvis."""

# Map tool names to Python functions
available_functions = {
    "open_website": actions.browser.open_website,
    "open_application": actions.system.open_application,
    "play_music": actions.browser.youtube_play,
    "set_volume": actions.system.set_volume,
    "increase_volume": actions.system.increase_volume,
    "decrease_volume": actions.system.decrease_volume,
    "mute": actions.system.mute,
    "unmute": actions.system.unmute,
    "search_web": actions.browser.google_search,
    "search_youtube": actions.browser.youtube_search,
    "create_file": actions.files.create_file,
    "read_file": actions.files.read_file,
    "delete_file": actions.files.delete_file,
    "list_files": actions.files.list_files,
    "open_file": actions.files.open_file,
    "create_folder": actions.files.create_folder,
    "get_system_status": actions.system.get_system_status,
}

# Define tools schemas for Groq Function Calling
tools = [
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Opens a website or URL in the default browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "site": {"type": "string", "description": "Website name (e.g. 'youtube', 'google', 'github', 'spotify') or a full URL."}
                },
                "required": ["site"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Opens a local desktop application on the PC (like chrome, brave, vscode, notepad, calculator, spotify).",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "Name of the application."}
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "play_music",
            "description": "Searches for and plays a song, artist, playlist, or video on YouTube.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The song title or search query."}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_volume",
            "description": "Sets the PC speaker volume (0 to 100).",
            "parameters": {
                "type": "object",
                "properties": {
                    "level": {"type": "integer", "description": "Volume level percentage (0-100)."}
                },
                "required": ["level"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "increase_volume",
            "description": "Increases the PC volume by 10%.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "decrease_volume",
            "description": "Decreases the PC volume by 10%.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mute",
            "description": "Mutes the PC speaker volume.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "unmute",
            "description": "Unmutes the PC speaker volume.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Performs a web search to look up current, real-time facts or info.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query."}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_youtube",
            "description": "Searches for videos on YouTube.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "YouTube search query."}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "Creates a file on the Desktop.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Name of the file to create (e.g. notes.txt)."},
                    "content": {"type": "string", "description": "Optional content to write to the file."}
                },
                "required": ["filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads the content of a file on the Desktop.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Name of the file to read."}
                },
                "required": ["filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "Deletes a file from the Desktop.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Name of the file to delete."}
                },
                "required": ["filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "Lists the names of all files on the Desktop.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_file",
            "description": "Opens a file on the Desktop using its default program.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Name of the file to open."}
                },
                "required": ["filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Creates a new folder on the Desktop.",
            "parameters": {
                "type": "object",
                "properties": {
                    "foldername": {"type": "string", "description": "Name of the folder."}
                },
                "required": ["foldername"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_status",
            "description": "Retrieves real-time system performance status (CPU load and Memory utilization).",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

PSEUDO_FUNCTION_PATTERN = re.compile(
    r'<function=(\w+)=(\{.*?\})\s*>\s*</function>',
    re.DOTALL
)


def extract_pseudo_function_calls(text: str):
    """
    Some models occasionally ignore the structured tool-calling API and
    instead write something like:
        <function=search_web={"query": "current events"}></function>
    directly in their text reply. Groq's tool_calls field is empty in
    that case, so nothing actually executes. This function detects that
    pattern and returns a list of (function_name, args_dict) tuples so
    we can execute them ourselves as a fallback, plus the text with the
    tags stripped out for a clean spoken reply.
    """
    matches = []
    for m in PSEUDO_FUNCTION_PATTERN.finditer(text):
        function_name = m.group(1)
        raw_args = m.group(2)
        try:
            args = json.loads(raw_args)
        except json.JSONDecodeError:
            continue
        matches.append((function_name, args))

    cleaned_text = PSEUDO_FUNCTION_PATTERN.sub("", text).strip()
    return matches, cleaned_text


def get_offline_command_fallback(query: str) -> str | None:
    """Pre-coded local fallback rules for basic commands when API keys fail."""
    q = query.lower().strip()
    
    if "open cursor" in q or "launch cursor" in q or "open vscode" in q or "vs code" in q:
        return actions.system.open_application("vs code")
    elif "notepad" in q:
        return actions.system.open_application("notepad")
    elif "calculator" in q or "calc" in q:
        return actions.system.open_application("calc")
    elif "spotify" in q or "play music" in q or "play song" in q:
        return actions.browser.youtube_play("music")
    elif "chrome" in q or "open browser" in q:
        return actions.system.open_application("chrome")
    elif "shutdown" in q:
        return actions.system.shutdown()
    elif "restart" in q:
        return actions.system.restart()
    elif "sleep" in q:
        return actions.system.sleep()
    elif "status" in q or "diagnostics" in q:
        return actions.system.get_system_status()
    elif "hello" in q or "hi" in q or "jarvis" in q:
        return "Welcome back, Boss. I am running in offline backup mode."
    
    return None


LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ml": "Malayalam",
}


def get_response(user_input, language=None):
    if not client:
        # Try offline fallback first
        fallback = get_offline_command_fallback(user_input)
        if fallback:
            return fallback
        return "I'm standing by, Boss. However, my brain is not configured because the GROQ_API_KEY is missing from the environment. Please add it to your .env file."
        
    conversation_history.append({
        "role": "user",
        "content": user_input
    })
    
    system_prompt = SYSTEM_PROMPT
    lang_name = LANGUAGE_NAMES.get(language)
    if lang_name:
        system_prompt += f"\nThe user just spoke to you in {lang_name}. Reply in {lang_name} as well, keeping the same witty Jarvis tone."

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history)
    
    # Model fallback chain
    models_chain = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"]
    current_model_index = 0
    current_model = models_chain[0]
    
    try:
        loop_count = 0
        while True:
            loop_count += 1
            if loop_count > 3:
                print("[Jarvis] Max tool call iterations reached. Forcing final response.")
                response = client.chat.completions.create(
                    model=current_model,
                    messages=messages,
                    max_tokens=200,
                    temperature=0.7
                )
                reply = response.choices[0].message.content
                conversation_history.append({
                    "role": "assistant",
                    "content": reply
                })
                return reply
                
            response = None
            while current_model_index < len(models_chain):
                current_model = models_chain[current_model_index]
                try:
                    response = client.chat.completions.create(
                        model=current_model,
                        messages=messages,
                        tools=tools,
                        tool_choice="auto",
                        max_tokens=500,
                        temperature=0.7
                    )
                    break
                except Exception as model_err:
                    print(f"[Jarvis] Model {current_model} failed: {model_err}")
                    current_model_index += 1
                    if current_model_index >= len(models_chain):
                        raise model_err
                    print(f"[Jarvis] Falling back to next model: {models_chain[current_model_index]}...")
            
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
            
            if tool_calls:
                messages.append(response_message)
                conversation_history.append(response_message)
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    print(f"[Jarvis Tool Call] Invoking: {function_name}({function_args})")
                    
                    if function_name in available_functions:
                        function_to_call = available_functions[function_name]
                        try:
                            result = function_to_call(**function_args)
                        except Exception as ex:
                            result = f"Error executing {function_name}: {ex}"
                    else:
                        result = f"Function {function_name} is not available."
                    
                    print(f"[Jarvis Tool Output] {result}")
                    
                    tool_msg = {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": function_name,
                        "content": str(result)
                    }
                    messages.append(tool_msg)
                    conversation_history.append(tool_msg)
                continue
            else:
                reply = response_message.content

                # Fallback: some models emit <function=name={...}></function>
                # as plain text instead of using the real tool-calling API.
                # If that happened, actually execute those calls ourselves
                # so the assistant's claims match reality, then loop again
                # so the model can give a proper follow-up using the result.
                pseudo_calls, cleaned_reply = extract_pseudo_function_calls(reply or "")

                if pseudo_calls:
                    print(f"[Jarvis] Model used text-based pseudo function calls instead of real tool_calls: {pseudo_calls}")
                    messages.append({"role": "assistant", "content": cleaned_reply})
                    conversation_history.append({"role": "assistant", "content": cleaned_reply})

                    for function_name, function_args in pseudo_calls:
                        print(f"[Jarvis Tool Call - Fallback] Invoking: {function_name}({function_args})")

                        if function_name in available_functions:
                            function_to_call = available_functions[function_name]
                            try:
                                result = function_to_call(**function_args)
                            except Exception as ex:
                                result = f"Error executing {function_name}: {ex}"
                        else:
                            result = f"Function {function_name} is not available."

                        print(f"[Jarvis Tool Output] {result}")

                        # No real tool_call_id exists here since this wasn't
                        # a genuine tool call, so we feed the result back as
                        # a plain user-role note instead of a "tool" message
                        # (the "tool" role requires a matching tool_call_id).
                        note = {
                            "role": "user",
                            "content": f"[System note: the action '{function_name}' was executed. Result: {result}. Please respond naturally about this to the user, in character, without using <function=...> syntax again.]"
                        }
                        messages.append(note)
                        conversation_history.append(note)
                    continue

                conversation_history.append({
                    "role": "assistant",
                    "content": reply
                })
                return reply
    except Exception as e:
        print(f"[Groq API Error] {e}")
        # Try offline fallback
        fallback = get_offline_command_fallback(user_input)
        if fallback:
            print(f"[Jarvis Offline Fallback] Successfully handled request offline: {fallback}")
            return fallback
            
        if conversation_history:
            conversation_history.pop()
        return "I'm having trouble connecting to my neural network right now, Boss. Please check your internet connection or update your GROQ_API_KEY in the .env file."

def clear_history():
    conversation_history.clear()