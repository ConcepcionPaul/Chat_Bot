# Papa Bear Chat Bot (Tkinter + JSON “brain”)

A simple desktop chat bot made with **Python** and a **Tkinter** UI. The bot answers using a JSON knowledge base (`papabrain.json`), supports basic language detection (English/Tagalog), and can enter a passive “learning mode” when it can’t find a response.

## Files
- `Papa_Bear.py` - Core bot logic (`PapaBearChat`) that reads/writes `papabrain.json` and generates replies.
- `Papa_Bear-Face.py` - Tkinter chat UI (`ChatUI`) that displays the conversation.
- `papabrain.json` - The bot’s stored knowledge/responses and conversation history.

## Requirements
- Python 3.x
- Tkinter (usually included with standard Python installs on Windows)

## How to Run
1. Open a terminal in this folder:
   ```bash
   cd "c:/Users/joydi/Desktop/PortableGit/Chat_Bot"
   ```
2. Run the UI script:
   ```bash
   python "Papa_Bear-Face.py"
   ```

## How to Use the Chat
- Type a message in the input box and press **Enter** or click **Send**.
- Try these commands:
  - `quit`, `exit`, `bye`, `goodbye`, `paalam` to close the app.

## How it Works (High Level)
- `PapaBearChat.process_message(msg)`:
  - Detects if the user message contains a name (e.g., “My name is …”).
  - Detects language (English vs Tagalog) using word indicators.
  - Looks for matching answers in:
    - `knowledge` (regex matches stored in JSON)
    - `history` (previous conversations)
    - `responses` (predefined slang/topic responses)
  - If no match is found, it prompts the user for how it should respond (passive learning), then stores it in `papabrain.json`.

## Notes
- The bot writes updates directly to `papabrain.json` when it learns from you.
- If you want to reset the bot, restore `papabrain.json` to its original state.

