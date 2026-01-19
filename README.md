# Telegram CLI

A terminal-based Telegram client built with Python that allows you to:
- Chat with contacts via terminal
- Check unread messages
- View notifications
- Interactive command-line interface

## Features

- 📱 **Chat Management**: List all your chats, open conversations, and send messages
- 🔔 **Unread Messages**: Check and display all unread messages
- 📢 **Notifications**: View recent notifications and updates
- 💬 **Interactive Mode**: Command-line interface for easy navigation
- 🎨 **Rich Terminal UI**: Beautiful formatting with colors and tables

## Prerequisites

- Python 3.8 or higher
- Telegram account
- Telegram API credentials (API ID and API Hash)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Get your Telegram API credentials:
   - Go to **https://my.telegram.org/apps**
   - Log in with your phone number (you'll receive a code in Telegram)
   - Create a new application (fill in any name/description)
   - Copy your `api_id` (a number) and `api_hash` (a long string)
   - **See `GET_API_CREDENTIALS.md` for detailed step-by-step instructions**

4. Create a `.env` file:
```bash
cp .env.example .env
```

5. Edit `.env` and add your credentials:
```
TELEGRAM_API_ID=your_api_id_here
TELEGRAM_API_HASH=your_api_hash_here
```

## Usage

### Interactive Mode (Default)

Start the interactive mode:
```bash
python telegram_cli.py
```

Or explicitly:
```bash
python telegram_cli.py --interactive
```

### Available Commands

Once in interactive mode, you can use these commands:

- `chats` - List all chats with unread counts
- `unread` - Show all unread messages
- `unread --only` - List only chats with unread messages
- `notifications` (or `notifs`) - Show recent notifications
- `open [chat_id]` - Open a chat and view recent messages
- `send [chat_id] [message]` - Send a message to a chat
- `clear` - Clear the screen
- `help` - Show help message
- `exit` (or `quit`) - Exit the application

### Quick Commands

You can also run commands directly without entering interactive mode:

```bash
# Show unread messages
python telegram_cli.py --unread

# Show notifications
python telegram_cli.py --notifications

# List all chats
python telegram_cli.py --chats

# Login with QR code
python telegram_cli.py --qr

# Login with phone number
python telegram_cli.py --phone
```

## Examples

### Check unread messages
```bash
python telegram_cli.py --unread
```

### List chats with unread messages only
In interactive mode:
```
telegram> unread --only
```

### Send a message
In interactive mode:
```
telegram> send 123456789 Hello, this is a test message!
```

Or open a chat first, then send:
```
telegram> open 123456789
telegram> send Hello, this is a test message!
```

## First Run

On first run, you'll be prompted to choose a login method:

### QR Code Login (Recommended - Faster & Easier)

Simply run:
```bash
python telegram_cli.py --qr
```

Or when prompted, choose QR code login. Then:
1. A QR code will be displayed and opened in your browser
2. Open Telegram on your phone
3. Go to **Settings → Devices → Link Desktop Device**
4. Scan the QR code

This method is faster and doesn't require entering your phone number!

### Phone Number Login

If you prefer phone number login:
```bash
python telegram_cli.py --phone
```

Or choose phone login when prompted. Then:
1. Enter your phone number (with country code, e.g., +1234567890)
2. Enter the verification code sent to your Telegram app
3. If you have 2FA enabled, enter your password

**Note:** The session will be saved, so you won't need to authenticate again after the first login.

## Security Notes

- Never share your `.env` file or API credentials
- The session file (`telegram_cli_session.session`) contains your authentication - keep it secure
- Add `.env` and `*.session` to `.gitignore` if using version control

## Troubleshooting

### "TELEGRAM_API_ID and TELEGRAM_API_HASH must be set"
- Make sure you've created a `.env` file with your credentials
- Check that the variable names are exactly `TELEGRAM_API_ID` and `TELEGRAM_API_HASH`

### Authentication issues
- Make sure you're using the correct phone number format (with country code)
- Check your internet connection
- If 2FA is enabled, you'll need to enter your password

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`

## License

MIT License - feel free to use and modify as needed.
