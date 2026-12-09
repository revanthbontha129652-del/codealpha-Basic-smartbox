# SmartBot – Customer Support Assistant

A professional, SaaS-inspired **Rule-Based Customer Support Chatbot** built with **Python, Flask, HTML5, CSS3, JavaScript, and SQLite** for the **CodeAlpha Python Programming Internship**.

---

## Features

- **Modern SaaS Interface**: Clean white and light grey workspace paired with a dark navy sidebar, smooth animations, rounded message bubbles, and zero external AI APIs.
- **Professional Landing & About Pages**: Includes a hero section, product preview, feature highlights, technical overview, and a supported commands reference table.
- **Interactive Chat Workspace**:
  - Welcome message with one-click quick-prompt chips
  - Real-time typing indicator
  - Message timestamps
  - Empty message validation (client-side and server-side)
  - Persistent conversation history sidebar with click-to-highlight navigation
  - One-click **Clear Conversation** action
- **Rule-Based Python Engine (`chatbot.py`)**: Case-insensitive `if-elif` conditional matching with graceful fallback responses.
- **SQLite Persistence (`database.py`)**: Parameterized SQL queries storing every conversation in the `chat_history` table (`id`, `user_message`, `bot_response`, `timestamp`).
- **Responsive Design**: Works across desktop, tablet, and mobile viewports with a collapsible sidebar drawer.

---

## Supported Chatbot Responses

| User Input (case-insensitive) | SmartBot Response |
| --- | --- |
| `hello` | Hi! Welcome to SmartBot. How can I help you? |
| `how are you` | I'm doing great! Thanks for asking. |
| `what is your name` | I'm SmartBot, your virtual assistant. |
| `help` | Sure! Tell me what you need help with. |
| `what services do you provide` | I can answer basic questions and assist you with general information. |
| `thank you` | You're welcome! Have a great day. |
| `bye` | Goodbye! Have a wonderful day. |
| *Any unknown message* | Sorry, I didn't understand that. Could you please ask something else? |

---

## Project Structure

```text
smart-chatbot/
│
├── app.py
├── database.py
├── chatbot.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── index.html
│   ├── chat.html
│   └── about.html
│
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    │   └── script.js
    └── images/
        ├── smartbot-logo.svg
        └── bot-avatar.svg
```

---

## Installation Instructions

1. **Navigate to the project directory**:
   ```bash
   cd smart-chatbot
   ```

2. **Create a virtual environment**:
   - **Windows (PowerShell / CMD)**:
     ```bash
     python -m venv .venv
     .venv\Scripts\activate
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Flask application**:
   ```bash
   python app.py
   ```

5. **Open in your browser**:
   Visit [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## VS Code Execution Instructions

1. Open **Visual Studio Code**.
2. Go to **File → Open Folder...** and select the `smart-chatbot` folder.
3. Open the integrated terminal (`Ctrl + `` ` or **Terminal → New Terminal**).
4. Select your Python interpreter (`Ctrl + Shift + P` → **Python: Select Interpreter** → choose `.venv`).
5. Create and activate the virtual environment if you haven't already:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
6. Run the app:
   ```powershell
   python app.py
   ```
   Or press **F5** / click **Run Python File** with `app.py` open in the editor.
7. Ctrl+Click `http://127.0.0.1:5000` in the VS Code terminal to open SmartBot in your browser.

---

## GitHub Upload Instructions

1. Initialize Git inside `smart-chatbot`:
   ```bash
   git init
   ```
2. Stage and commit all project files:
   ```bash
   git add .
   git commit -m "Build SmartBot Customer Support Assistant for CodeAlpha internship"
   ```
3. Create a new repository on GitHub (for example, `smartbot-customer-support`), then connect and push:
   ```bash
   git branch -M main
   git remote add origin https://github.com/<your-username>/smartbot-customer-support.git
   git push -u origin main
   ```

---

## API Routes

| Route | Method | Description |
| --- | --- | --- |
| `/` | `GET` | Renders the Home landing page (`index.html`) |
| `/chat` | `GET` | Renders the Chat workspace (`chat.html`) with saved history |
| `/chat` | `POST` | Validates message, computes bot reply, saves to SQLite, returns JSON |
| `/history` | `GET` | Returns all saved `chat_history` records as JSON |
| `/clear-history` | `POST` | Deletes all records from `chat_history` and returns JSON status |
| `/about` | `GET` | Renders the About page (`about.html`) |
