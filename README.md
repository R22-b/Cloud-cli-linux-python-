

# 🤖 Cloud AI CLI

A lightweight command-line AI assistant built with Python that connects to cloud-hosted AI models through the OpenRouter API.

## ✨ Features

- 🤖 Chat with cloud AI models directly from the terminal
- ☁️ OpenRouter API integration
- 🧠 Multi-turn conversation memory
- 🔄 `clear` command to reset the conversation
- 🚪 `exit` command to safely quit
- 🔐 API key loaded through an environment variable
- ⏳ Request timeout handling
- ❌ API error handling
- 🔎 Displays requested and actual model information
- 🐍 Built with Python
- 💻 Designed for Linux and terminal environments
- 📦 Lightweight with minimal dependencies

## 🧠 How It Works

```text
User
  │
  ▼
Terminal
  │
  ▼
Cloud AI CLI
  │
  ├── Conversation History
  ├── API Authentication
  │
  ▼
OpenRouter API
  │
  ▼
Selected AI Model
  │
  ▼
AI Response
  │
  ▼
Terminal

The CLI sends the conversation history to the configured AI model through OpenRouter and displays the generated response directly in the terminal.

🛠️ Tech Stack

Technology	Purpose

Python 3.12+	Application runtime
Requests	HTTP/API communication
OpenRouter	Cloud AI model gateway
Linux	Runtime environment
Git & GitHub	Version control


📁 Project Structure

Cloud-cli-linux-python-/
│
├── ai.py
├── README.md
├── .gitignore
└── .venv/        # Local virtual environment

🚀 Installation

1. Clone the repository

git clone https://github.com/R22-b/Cloud-cli-linux-python-.git
cd Cloud-cli-linux-python-

2. Create a virtual environment

python3 -m venv .venv

Activate it:

source .venv/bin/activate

3. Install dependencies

pip install requests

🔑 API Key Setup

This project uses an OpenRouter API key.

Set your API key as an environment variable:

export OPENROUTER_API_KEY="YOUR_API_KEY"

> ⚠️ Never put your real API key directly inside ai.py or commit it to GitHub.



▶️ Run the CLI

Start the assistant:

python3 ai.py

You should see something similar to:

🤖 Cloud AI CLI
--------------------------------
Requested model: <model>
Type 'exit' to quit.
Type 'clear' to reset conversation.
--------------------------------

You >

Then enter your message:

You > Explain artificial intelligence in simple terms

The request is sent to the configured cloud AI model and the response is displayed directly in the terminal.

💬 Conversation Memory

The CLI maintains conversation context during the current session.

Example:

You > My name is Ravi.

AI > Nice to meet you, Ravi!

You > What is my name?

AI > Your name is Ravi.

Reset the conversation with:

You > clear

🚪 Exit

To close the application:

You > exit

You can also stop the application with:

Ctrl + C

⚙️ Model Configuration

The AI model is configured inside ai.py.

Example:

MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

You can change the model to another compatible OpenRouter model.

The CLI displays both the requested and actual model:

--------------------------------
Requested: <model>
Actual: <model>
--------------------------------

This helps verify which model processed the request.

🛡️ Error Handling

The CLI handles common problems including:

Missing API key

HTTP/API errors

Request timeouts

Connection failures

Unexpected API responses

Keyboard interruption


Example:

❌ API Error: HTTP 401

🔐 Security

The API key is loaded from:

OPENROUTER_API_KEY

It is not hard-coded into the application.

Never commit:

.env
API keys
Access tokens
Private credentials

If an API key is accidentally pushed to GitHub, revoke it immediately and generate a new one.

🧪 Example Session

🤖 Cloud AI CLI
--------------------------------
Requested model: <model>
Type 'exit' to quit.
Type 'clear' to reset conversation.
--------------------------------

You > What is machine learning?

⏳ Thinking...

--------------------------------
Requested: <model>
Actual: <model>
--------------------------------

AI > Machine learning is a branch of artificial intelligence
that allows computers to learn patterns from data and make
predictions or decisions.

You > clear

🧹 Conversation cleared.

You > exit

👋 Bye!

🎯 Project Goals

This project was created to explore:

Cloud-based AI APIs

LLM integration

Python HTTP clients

Terminal-based AI interfaces

API authentication

Conversation state management

Error handling

Environment-variable security

Working with cloud AI models


🔮 Future Improvements

[ ] Interactive model selection

[ ] Streaming responses

[ ] Chat history export

[ ] Configuration file support

[ ] Custom system prompts

[ ] Token usage tracking

[ ] Multiple AI providers

[ ] Local model support

[ ] Rich terminal UI

[ ] Command auto-completion

[ ] Conversation save/load

[ ] Tool/function calling

[ ] Vision model support

[ ] Web search integration


🤝 Contributing

Contributions, ideas, bug reports, and improvements are welcome.

Clone the repository:

git clone https://github.com/R22-b/Cloud-cli-linux-python-.git
cd Cloud-cli-linux-python-

Create a branch:

git checkout -b feature/my-feature

Make your changes, commit them, and open a pull request.

📜 License

This project currently does not specify an open-source license.

If you plan to allow unrestricted reuse or external contributions, consider adding an appropriate license.

👨‍💻 Author

Ravi Kiran A

GitHub:

https://github.com/R22-b

⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub.

Built as a practical exploration of cloud AI APIs, Python, Linux, and command-line AI development.
