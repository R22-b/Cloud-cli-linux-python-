import os
import requests


API_KEY = os.getenv("OPENROUTER_API_KEY")

URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS_URL = "https://openrouter.ai/api/v1/models"


# ==================================================
# LUNA MODEL CONFIGURATION
# ==================================================

PRIMARY_MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

FALLBACK_MODELS = []


# ==================================================
# HEADERS
# ==================================================

if not API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY is not set."
    )


HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/",
    "X-Title": "Luna AI",
}


# ==================================================
# MODEL CHAIN
# ==================================================

def get_model_chain():

    return [
        PRIMARY_MODEL,
        *FALLBACK_MODELS
    ]


# ==================================================
# OPENROUTER REQUEST
# ==================================================

def request_model(
    messages,
    tools=None,
    temperature=0.7,
    max_tokens=4096
):

    models = get_model_chain()

    data = {
        "model": models[0],
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    if tools:

        data["tools"] = tools
        data["tool_choice"] = "auto"

    # OpenRouter server-side fallback
    if len(models) > 1:
        data["models"] = models

    response = requests.post(
        URL,
        headers=HEADERS,
        json=data,
        timeout=120,
    )

    return response


# ==================================================
# GET ALL MODELS
# ==================================================

def get_models():

    response = requests.get(
        MODELS_URL,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()["data"]


# ==================================================
# FIND FREE TOOL-CAPABLE MODELS
# ==================================================

def get_free_tool_models():

    models = get_models()

    candidates = []

    for model in models:

        supported = model.get(
            "supported_parameters",
            []
        )

        pricing = model.get(
            "pricing",
            {}
        )

        prompt_price = pricing.get(
            "prompt",
            "1"
        )

        completion_price = pricing.get(
            "completion",
            "1"
        )

        try:

            is_free = (
                float(prompt_price) == 0
                and float(completion_price) == 0
            )

        except (ValueError, TypeError):

            is_free = False

        if is_free and "tools" in supported:

            candidates.append({
                "id": model.get("id"),
                "name": model.get("name"),
                "context_length": model.get(
                    "context_length"
                ),
            })

    return candidates


# ==================================================
# ROUTER STATUS
# ==================================================

def router_status():

    return {
        "primary": PRIMARY_MODEL,
        "fallbacks": FALLBACK_MODELS,
        "model_chain": get_model_chain(),
    }


# ==================================================
# MAIN TEST
# ==================================================

if __name__ == "__main__":

    print()
    print("🌙 Luna Model Router")
    print("--------------------------------")

    status = router_status()

    print("Primary:")
    print(
        f"  {status['primary']}"
    )

    print()
    print("Fallbacks:")

    if status["fallbacks"]:

        for model in status["fallbacks"]:

            print(
                f"  → {model}"
            )

    else:

        print(
            "  None configured yet."
        )

    print()
    print("Model chain:")

    for number, model in enumerate(
        status["model_chain"],
        start=1
    ):

        print(
            f"  {number}. {model}"
        )

    print()
    print("Checking OpenRouter...")
    print("--------------------------------")

    try:

        models = get_models()

        print(
            f"✅ OpenRouter reachable."
        )

        print(
            f"📚 Total models: {len(models)}"
        )

        print()
        print(
            "🔧 Searching for FREE "
            "tool-capable models..."
        )

        candidates = get_free_tool_models()

        print()
        print(
            f"Found {len(candidates)} "
            f"free tool-capable models."
        )

        print()
        print("Candidates")
        print("--------------------------------")

        if not candidates:

            print(
                "No free tool-capable models found."
            )

        else:

            for number, model in enumerate(
                candidates,
                start=1
            ):

                print(
                    f"{number}. {model['id']}"
                )

                print(
                    f"   Context: "
                    f"{model['context_length']}"
                )

                print()

        print("--------------------------------")
        print("✅ Router test complete.")

    except Exception as e:

        print()
        print(
            f"❌ Router connection failed:"
        )

        print(e)

    print()

