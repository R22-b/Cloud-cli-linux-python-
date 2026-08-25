import os
import requests

# ==============================
# Configuration
# ==============================

API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

URL = "https://openrouter.ai/api/v1/chat/completions"

# ==============================
# Check API key
# ==============================

if not API_KEY:
    print("❌ OPENROUTER_API_KEY is not set.")
    print()
    print('Run:')
    print('export OPENROUTER_API_KEY="YOUR_API_KEY"')
    exit(1)

# ==============================
# Headers
# ==============================

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/",
    "X-Title": "Cloud AI CLI",
}

# ==============================
# Conversation
# ==============================

messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful AI assistant running through "
            "a cloud AI CLI."
        ),
    }
]

# ==============================
# Startup
# ==============================

print()
print("🤖 Cloud AI CLI")
print("--------------------------------")
print(f"Requested model: {MODEL}")
print("Type 'exit' to quit.")
print("Type 'clear' to reset conversation.")
print("--------------------------------")
print()

# ==============================
# Main loop
# ==============================

while True:

    try:
        prompt = input("You > ")

    except KeyboardInterrupt:
        print("\n\n👋 Exiting...")
        break

    except EOFError:
        print("\n\n👋 Exiting...")
        break

    # Ignore empty messages
    if not prompt.strip():
        continue

    # Exit
    if prompt.lower().strip() == "exit":
        print("👋 Bye!")
        break

    # Clear conversation
    if prompt.lower().strip() == "clear":
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful AI assistant running "
                    "through a cloud AI CLI."
                ),
            }
        ]

        print("🧹 Conversation cleared.\n")
        continue

    # Add user message
    messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    # ==============================
    # Request
    # ==============================

    data = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2048,
    }

    print("\n⏳ Thinking...\n")

    try:

        response = requests.post(
            URL,
            headers=headers,
            json=data,
            timeout=120,
        )

        # ==============================
        # Handle HTTP errors
        # ==============================

        if response.status_code != 200:

            print(
                f"❌ API Error: HTTP {response.status_code}"
            )

            try:
                error_data = response.json()

                print(
                    "Message:",
                    error_data.get("error", error_data)
                )

            except Exception:
                print(response.text)

            # Remove failed user message
            messages.pop()

            print()

            continue

        # ==============================
        # Parse response
        # ==============================

        result = response.json()

        # Actual model reported by server
        actual_model = result.get(
            "model",
            "unknown"
        )

        answer = (
            result["choices"][0]
            ["message"]
            ["content"]
        )

        # ==============================
        # Display
        # ==============================

        print("--------------------------------")
        print(f"Requested: {MODEL}")
        print(f"Actual:    {actual_model}")
        print("--------------------------------")
        print()
        print(f"AI > {answer}")
        print()

        # ==============================
        # Save assistant response
        # ==============================

        messages.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )

    # ==============================
    # Network / Python errors
    # ==============================

    except requests.exceptions.Timeout:

        print("❌ Request timed out.")
        messages.pop()
        print()

    except requests.exceptions.ConnectionError:

        print("❌ Could not connect to OpenRouter.")
        messages.pop()
        print()

    except KeyError:

        print("❌ Unexpected API response:")
        print(result)
        messages.pop()
        print()

    except Exception as e:

        print(f"❌ Unexpected error: {e}")
        messages.pop()
        print()
