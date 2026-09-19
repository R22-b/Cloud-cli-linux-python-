import os
import json
import requests
import tools as luna_tools


API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

URL = "https://openrouter.ai/api/v1/chat/completions"


if not API_KEY:
    print("❌ OPENROUTER_API_KEY is not set.")
    print()
    print('Run:')
    print('export OPENROUTER_API_KEY="YOUR_API_KEY"')
    exit(1)


headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/",
    "X-Title": "Luna AI",
}


# --------------------------------------------------
# TOOL DEFINITIONS
# --------------------------------------------------

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": (
                "List files and folders inside the Luna AI workspace."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": (
                            "Relative path inside the LunaAI workspace. "
                            "Use '.' for the workspace root."
                        ),
                    }
                },
                "required": []
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Read the contents of a text file inside the Luna AI workspace."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": (
                            "Relative path to the file inside the "
                            "LunaAI workspace."
                        ),
                    }
                },
                "required": ["path"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": (
                "Create a new text file inside the Luna AI workspace. "
                "Parent folders are created automatically."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": (
                            "Relative path for the new file."
                        ),
                    },
                    "content": {
                        "type": "string",
                        "description": (
                            "Complete text content of the file."
                        ),
                    }
                },
                "required": ["path", "content"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": (
                "Replace the complete contents of an existing text file "
                "inside the Luna AI workspace."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": (
                            "Relative path to the existing file."
                        ),
                    },
                    "content": {
                        "type": "string",
                        "description": (
                            "Complete new contents of the file."
                        ),
                    }
                },
                "required": ["path", "content"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": (
                "Create a folder inside the Luna AI workspace."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": (
                            "Relative path of the folder to create."
                        ),
                    }
                },
                "required": ["path"]
            }
        }
    }
]


# --------------------------------------------------
# TOOL EXECUTION
# --------------------------------------------------

AVAILABLE_TOOLS = {
    "list_files": luna_tools.list_files,
    "read_file": luna_tools.read_file,
    "create_file": luna_tools.create_file,
    "edit_file": luna_tools.edit_file,
    "create_folder": luna_tools.create_folder,
}


def execute_tool(tool_name, arguments):

    if tool_name not in AVAILABLE_TOOLS:
        return {
            "error": f"Unknown tool: {tool_name}"
        }

    try:
        function = AVAILABLE_TOOLS[tool_name]

        result = function(**arguments)

        return {
            "success": True,
            "result": result
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# --------------------------------------------------
# SYSTEM PROMPT
# --------------------------------------------------

SYSTEM_PROMPT = """
You are Luna AI, a personal AI agent.

You have controlled access to the LunaAI workspace through tools.

You can:
- list files
- read files
- create files
- edit files
- create folders

IMPORTANT RULES:

1. Use tools when the user asks you to perform a filesystem action.
2. Do not pretend that a file was created if the tool was not actually executed.
3. Do not claim to have read a file unless the read_file tool returned it.
4. Only use the tools provided to you.
5. Never invent tool results.
6. Paths must remain inside the LunaAI workspace.
7. When a task requires multiple steps, perform them using the available tools.
8. After completing the requested action, clearly explain what was done.
"""


messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


# --------------------------------------------------
# API REQUEST
# --------------------------------------------------

def ask_model():

    data = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOL_DEFINITIONS,
        "tool_choice": "auto",
        "temperature": 0.7,
        "max_tokens": 4096,
    }

    response = requests.post(
        URL,
        headers=headers,
        json=data,
        timeout=120,
    )

    return response


# --------------------------------------------------
# AGENT LOOP
# --------------------------------------------------

def run_agent():

    max_iterations = 8

    for iteration in range(max_iterations):

        response = ask_model()

        if response.status_code != 200:

            print(f"❌ API Error: HTTP {response.status_code}")

            try:
                error_data = response.json()
                print("Message:", error_data.get("error", error_data))
            except Exception:
                print(response.text)

            return False

        result = response.json()

        if not result.get("choices"):
            print("❌ API returned no choices.")
            return False

        message = result["choices"][0]["message"]

        tool_calls = message.get("tool_calls")

        # ------------------------------------------
        # NORMAL AI RESPONSE
        # ------------------------------------------

        if not tool_calls:

            answer = message.get("content") or ""

            actual_model = result.get("model", "unknown")

            print("--------------------------------")
            print(f"Requested: {MODEL}")
            print(f"Actual:    {actual_model}")
            print("--------------------------------")
            print()

            print(f"AI > {answer}")
            print()

            messages.append({
                "role": "assistant",
                "content": answer
            })

            return True

        # ------------------------------------------
        # MODEL REQUESTED TOOLS
        # ------------------------------------------

        print(f"🔧 Luna requested {len(tool_calls)} tool call(s)...")
        print()

        # IMPORTANT:
        # Keep the assistant tool-call message in history.

        messages.append(message)

        for tool_call in tool_calls:

            tool_name = tool_call["function"]["name"]

            raw_arguments = tool_call["function"].get(
                "arguments",
                "{}"
            )

            try:
                arguments = json.loads(raw_arguments)

            except json.JSONDecodeError as e:

                tool_result = {
                    "success": False,
                    "error": (
                        f"Invalid tool arguments: {str(e)}"
                    )
                }

            else:

                print(f"   Tool: {tool_name}")
                print(f"   Args: {arguments}")

                tool_result = execute_tool(
                    tool_name,
                    arguments
                )

            print(f"   Result: {tool_result}")
            print()

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": json.dumps(tool_result)
            })

    print("❌ Agent stopped: maximum tool iterations reached.")

    return False


# --------------------------------------------------
# CLI
# --------------------------------------------------

print()
print("🌙 Luna AI")
print("--------------------------------")
print(f"Model: {MODEL}")
print("Filesystem tools: ENABLED")
print("Type 'exit' to quit.")
print("Type 'clear' to reset conversation.")
print("--------------------------------")
print()


while True:

    try:
        prompt = input("You > ")

    except KeyboardInterrupt:
        print("\n\n👋 Exiting...")
        break

    except EOFError:
        print("\n\n👋 Exiting...")
        break

    if not prompt.strip():
        continue

    command = prompt.lower().strip()

    if command == "exit":

        print("👋 Bye!")
        break

    if command == "clear":

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        print("🧹 Conversation cleared.\n")
        continue

    messages.append({
        "role": "user",
        "content": prompt
    })

    print("\n⏳ Luna is thinking...\n")

    try:

        success = run_agent()

        if not success:

            # Remove the latest user message if the
            # request completely failed.
            if messages and messages[-1].get("role") == "user":
                messages.pop()

    except requests.exceptions.Timeout:

        print("❌ Request timed out.")

        if messages and messages[-1].get("role") == "user":
            messages.pop()

    except requests.exceptions.ConnectionError:

        print("❌ Could not connect to OpenRouter.")

        if messages and messages[-1].get("role") == "user":
            messages.pop()

    except Exception as e:

        print(f"❌ Unexpected error: {e}")

        if messages and messages[-1].get("role") == "user":
            messages.pop()

    print()
