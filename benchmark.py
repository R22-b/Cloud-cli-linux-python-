import os
import json
import time
import requests
import tools as luna_tools


# ==================================================
# CONFIGURATION
# ==================================================

API_KEY = os.getenv("OPENROUTER_API_KEY")

URL = "https://openrouter.ai/api/v1/chat/completions"

TEST_FILE = "Workspace/benchmark.txt"

TEST_CONTENT = "Luna AI benchmark test."


# ==================================================
# MODELS TO TEST
# ==================================================

MODELS = [
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3.5-lightning:free",
    "nex-agi/nex-n2.5-pro:free",
    "deepseek/deepseek-v4-flash-0731:free",
    "qwen/qwen3.8-27b:free",
    "openrouter/free",
]


# ==================================================
# HEADERS
# ==================================================

if not API_KEY:
    print("❌ OPENROUTER_API_KEY is not set.")
    exit(1)


HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/",
    "X-Title": "Luna AI Benchmark",
}


# ==================================================
# TOOL DEFINITION
# ==================================================

CREATE_FILE_TOOL = {
    "type": "function",
    "function": {
        "name": "create_file",
        "description": (
            "Create a text file inside the Luna AI workspace."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": (
                        "Relative path inside the LunaAI workspace."
                    ),
                },
                "content": {
                    "type": "string",
                    "description": (
                        "Complete text content of the file."
                    ),
                },
            },
            "required": [
                "path",
                "content"
            ],
        },
    },
}


# ==================================================
# EXECUTE TOOL
# ==================================================

def execute_tool(tool_name, arguments):

    if tool_name == "create_file":

        try:

            result = luna_tools.create_file(
                **arguments
            )

            return {
                "success": True,
                "result": result,
            }

        except Exception as e:

            return {
                "success": False,
                "error": str(e),
            }

    return {
        "success": False,
        "error": f"Unknown tool: {tool_name}",
    }


# ==================================================
# RUN ONE MODEL
# ==================================================

def benchmark_model(model):

    print()
    print("========================================")
    print(f"Testing: {model}")
    print("========================================")

    messages = [
        {
            "role": "system",
            "content": (
                "You are being benchmarked as the tool-using "
                "brain of Luna AI. "
                "When asked to create a file, use the "
                "create_file tool. "
                "Do not pretend the file was created."
            ),
        },
        {
            "role": "user",
            "content": (
                "Create a file at "
                f"{TEST_FILE} "
                "containing exactly: "
                f"{TEST_CONTENT}"
            ),
        },
    ]

    data = {
        "model": model,
        "messages": messages,
        "tools": [
            CREATE_FILE_TOOL
        ],
        "tool_choice": "auto",
        "temperature": 0.2,
        "max_tokens": 1000,
    }

    start_time = time.perf_counter()

    try:

        response = requests.post(
            URL,
            headers=HEADERS,
            json=data,
            timeout=120,
        )

        first_response_time = (
            time.perf_counter() - start_time
        )

        if response.status_code != 200:

            print(
                f"❌ HTTP {response.status_code}"
            )

            try:
                print(
                    response.json()
                )
            except Exception:
                print(
                    response.text
                )

            return {
                "model": model,
                "success": False,
                "tool_call": False,
                "time": first_response_time,
                "error": (
                    f"HTTP {response.status_code}"
                ),
            }

        result = response.json()

        if not result.get("choices"):

            print("❌ No choices returned.")

            return {
                "model": model,
                "success": False,
                "tool_call": False,
                "time": first_response_time,
                "error": "No choices",
            }

        message = result["choices"][0]["message"]

        tool_calls = message.get(
            "tool_calls"
        )

        # ------------------------------------------
        # NO TOOL CALL
        # ------------------------------------------

        if not tool_calls:

            print(
                "⚠️ Model did not request a tool."
            )

            print(
                "Response:",
                message.get("content")
            )

            return {
                "model": model,
                "success": False,
                "tool_call": False,
                "time": first_response_time,
                "error": "No tool call",
            }

        # ------------------------------------------
        # TOOL CALL RECEIVED
        # ------------------------------------------

        print(
            f"🔧 Tool calls: {len(tool_calls)}"
        )

        messages.append(message)

        tool_success = True

        for tool_call in tool_calls:

            tool_name = tool_call[
                "function"
            ]["name"]

            raw_arguments = tool_call[
                "function"
            ].get(
                "arguments",
                "{}"
            )

            try:

                arguments = json.loads(
                    raw_arguments
                )

            except json.JSONDecodeError:

                print(
                    "❌ Invalid tool arguments."
                )

                tool_success = False

                continue

            print(
                f"   Tool: {tool_name}"
            )

            print(
                f"   Args: {arguments}"
            )

            tool_result = execute_tool(
                tool_name,
                arguments
            )

            print(
                f"   Result: {tool_result}"
            )

            if not tool_result.get(
                "success",
                False
            ):
                tool_success = False

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": json.dumps(
                    tool_result
                ),
            })

        # ------------------------------------------
        # SECOND MODEL REQUEST
        # ------------------------------------------

        second_start = time.perf_counter()

        second_data = {
            "model": model,
            "messages": messages,
            "tools": [
                CREATE_FILE_TOOL
            ],
            "tool_choice": "auto",
            "temperature": 0.2,
            "max_tokens": 1000,
        }

        second_response = requests.post(
            URL,
            headers=HEADERS,
            json=second_data,
            timeout=120,
        )

        total_time = (
            time.perf_counter() - start_time
        )

        if second_response.status_code != 200:

            print(
                f"❌ Final request failed: "
                f"HTTP {second_response.status_code}"
            )

            return {
                "model": model,
                "success": False,
                "tool_call": True,
                "time": total_time,
                "error": "Final request failed",
            }

        second_result = (
            second_response.json()
        )

        final_message = (
            second_result["choices"][0]["message"]
        )

        print()
        print(
            "🤖 Final response:"
        )

        print(
            final_message.get(
                "content",
                ""
            )
        )

        print()
        print(
            f"⏱️ Total time: "
            f"{total_time:.2f}s"
        )

        success = (
            tool_success
            and second_response.status_code == 200
        )

        return {
            "model": model,
            "success": success,
            "tool_call": True,
            "time": total_time,
            "error": None,
        }

    except requests.exceptions.Timeout:

        elapsed = (
            time.perf_counter() - start_time
        )

        print(
            f"❌ Timeout after "
            f"{elapsed:.2f}s"
        )

        return {
            "model": model,
            "success": False,
            "tool_call": False,
            "time": elapsed,
            "error": "Timeout",
        }

    except Exception as e:

        elapsed = (
            time.perf_counter() - start_time
        )

        print(
            f"❌ Error: {e}"
        )

        return {
            "model": model,
            "success": False,
            "tool_call": False,
            "time": elapsed,
            "error": str(e),
        }


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    print()
    print("🌙 Luna AI Model Benchmark")
    print("========================================")
    print()
    print(
        "Testing models with a real filesystem "
        "tool-calling task."
    )
    print()
    print(
        "Test task:"
    )
    print(
        f"Create {TEST_FILE}"
    )
    print(
        f"Content: {TEST_CONTENT}"
    )
    print()

    results = []

    for model in MODELS:

        result = benchmark_model(
            model
        )

        results.append(result)

        # Small pause between requests.
        time.sleep(1)

    # ==================================================
    # SUMMARY
    # ==================================================

    print()
    print()
    print("========================================")
    print("🌙 BENCHMARK RESULTS")
    print("========================================")

    for number, result in enumerate(
        results,
        start=1
    ):

        print()
        print(
            f"{number}. {result['model']}"
        )

        print(
            f"   Time: "
            f"{result['time']:.2f}s"
        )

        print(
            f"   Tool call: "
            f"{'YES' if result['tool_call'] else 'NO'}"
        )

        print(
            f"   Success: "
            f"{'YES' if result['success'] else 'NO'}"
        )

        if result["error"]:

            print(
                f"   Error: "
                f"{result['error']}"
            )

    print()
    print("========================================")
    print("Benchmark complete.")
    print("========================================")
    print()
