#!/usr/bin/env python3
"""
Telegram CLI - Terminal-based Telegram client
Features:
- Chat with contacts
- Check unread messages
- View notifications
- Interactive terminal interface
"""

import asyncio
import os
import sys
from datetime import datetime
from typing import Optional, List, Dict
from dotenv import load_dotenv

from telethon import TelegramClient, events
from telethon.tl.types import User, Chat, Channel, Message
from rich.console import Console
from rich.prompt import Prompt, Confirm
import click

# Load environment variables
load_dotenv()

console = Console()

# Configuration
API_ID = os.getenv('TELEGRAM_API_ID')
API_HASH = os.getenv('TELEGRAM_API_HASH')
SESSION_NAME = 'telegram_cli_session'

if not API_ID or not API_HASH:
    print("Error: TELEGRAM_API_ID and TELEGRAM_API_HASH must be set in .env file")
    print("Get them from https://my.telegram.org/apps")
    sys.exit(1)


class TelegramCLI:
    def __init__(self):
        self.client = TelegramClient(SESSION_NAME, int(API_ID), API_HASH)
        self.running = False
        self.current_chat = None
        
    async def start(self, use_qr: bool = None):
        """Start the Telegram client"""
        try:
            await self.client.start()
        except Exception as e:
            error_msg = str(e)
            if "RSA" in error_msg or "public key" in error_msg.lower():
                print("Connection error detected")
                print("This might be related to Telegram's encryption keys")
                print(f"Error details: {error_msg[:200]}...\n")
                print("Trying to reconnect...\n")
                # Try once more
                try:
                    await self.client.start()
                except Exception as e2:
                    print(f"Failed to connect: {e2}")
                    print("Please check your internet connection and API credentials")
                    raise
            else:
                raise
        
        if not await self.client.is_user_authorized():
            # Ask user for login method if not specified
            if use_qr is None:
                print("\nLogin Method:")
                use_qr = Confirm.ask("Use QR code login? (faster, no phone number needed)", default=True)
            
            if use_qr:
                await self.login_with_qr()
            else:
                await self.login_with_phone()
        
        me = await self.client.get_me()
        print(f"Logged in as {me.first_name} {me.last_name or ''} (@{me.username or 'no username'})")
    
    async def login_with_qr(self):
        """Login using QR code scan"""
        print("\nQR Code Login")
        print("This will link this device to your Telegram account\n")
        
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                qr_login = await self.client.qr_login()
                print("QR Code generated!")
                print(f"Scan this QR code with your Telegram app:")
                print(f"{qr_login.url}\n")
                
                # Try to open in browser
                import webbrowser
                try:
                    webbrowser.open(qr_login.url)
                    print("Opened QR code in your default browser\n")
                except:
                    pass
                
                print("Waiting for QR code scan...")
                print("Instructions:")
                print("  1. Open Telegram on your phone")
                print("  2. Go to Settings -> Devices -> Link Desktop Device")
                print("  3. Scan the QR code shown above\n")
                
                # Wait for QR code to be scanned (with timeout handling)
                try:
                    await asyncio.wait_for(qr_login.wait(), timeout=60)
                    print("QR code scanned successfully!")
                    return  # Success, exit the function
                except asyncio.TimeoutError:
                    print("QR code expired or not scanned in time")
                    if attempt < max_attempts - 1:
                        retry = Confirm.ask("Generate a new QR code?", default=True)
                        if not retry:
                            break
                        print()
                    else:
                        print("Maximum attempts reached")
                        raise
                
            except Exception as e:
                error_msg = str(e)
                error_type = type(e).__name__
                
                if "already authorized" in error_msg.lower():
                    print("Already logged in!")
                    return
                
                # Handle specific error cases
                if "RSA" in error_msg or "public key" in error_msg.lower():
                    print("Authentication error detected")
                    print("This might be a Telegram API issue. Trying phone login instead...\n")
                    await self.login_with_phone()
                    return
                
                # Print detailed error for debugging
                print(f"QR login error ({error_type}):")
                print(f"{error_msg}")
                
                if attempt < max_attempts - 1:
                    retry = Confirm.ask("Try again?", default=True)
                    if not retry:
                        break
                else:
                    print("Falling back to phone number login...\n")
                    await self.login_with_phone()
                    return
    
    async def login_with_phone(self):
        """Login using phone number and verification code"""
        phone = Prompt.ask("Enter your phone number (with country code, e.g., +1234567890)")
        await self.client.send_code_request(phone)
        code = Prompt.ask("Enter the code you received")
        try:
            await self.client.sign_in(phone, code)
        except Exception as e:
            password = Prompt.ask("Enter your 2FA password", password=True)
            await self.client.sign_in(password=password)
        
    async def get_dialogs(self, limit: int = 20) -> List:
        """Get list of dialogs (chats)"""
        dialogs = []
        async for dialog in self.client.iter_dialogs(limit=limit):
            dialogs.append(dialog)
        return dialogs
    
    def format_chat_name(self, dialog) -> str:
        """Format chat name for display"""
        entity = dialog.entity
        if isinstance(entity, User):
            name = f"{entity.first_name or ''} {entity.last_name or ''}".strip()
            if entity.username:
                name += f" (@{entity.username})"
            return name or "Unknown"
        elif isinstance(entity, (Chat, Channel)):
            return entity.title or "Unknown"
        return "Unknown"
    
    def format_message_preview(self, message: Message, max_length: int = 50) -> str:
        """Format message preview"""
        if message.text:
            text = message.text.replace('\n', ' ')
            return text[:max_length] + ('...' if len(text) > max_length else '')
        elif message.media:
            return "[Media]"
        return "[Empty]"
    
    async def list_chats(self, show_unread_only: bool = False):
        """List all chats with unread count - simple format"""
        dialogs = await self.get_dialogs()
        
        print("\nYour Chats:\n")
        for idx, dialog in enumerate(dialogs, 1):
            if show_unread_only and dialog.unread_count == 0:
                continue
                
            chat_name = self.format_chat_name(dialog)
            unread = str(dialog.unread_count) if dialog.unread_count > 0 else "0"
            last_message = self.format_message_preview(dialog.message) if dialog.message else "No messages"
            
            date_str = ""
            if dialog.date:
                date_str = dialog.date.strftime("%Y-%m-%d %H:%M")
            
            print(f"{idx}. {chat_name} ({unread} unread)")
            print(f"   {last_message} - {date_str}\n")
    
    async def show_unread_messages(self, limit: int = 3):
        """Show first N unread messages as simple list"""
        dialogs = await self.get_dialogs()
        unread_dialogs = [d for d in dialogs if d.unread_count > 0]
        
        if not unread_dialogs:
            print("\nNo unread messages!")
            return []
        
        # Show first N unread chats
        print(f"\nUnread Messages (showing first {min(limit, len(unread_dialogs))}):\n")
        unread_list = []
        
        for idx, dialog in enumerate(unread_dialogs[:limit], 1):
            chat_name = self.format_chat_name(dialog)
            last_msg = self.format_message_preview(dialog.message) if dialog.message else "No message"
            
            print(f"{idx}. {chat_name} ({dialog.unread_count} unread)")
            print(f"   {last_msg}\n")
            
            unread_list.append(dialog)
        
        return unread_list
    
    async def show_notifications(self):
        """Show recent notifications/updates"""
        # Get recent updates
        dialogs = await self.get_dialogs(limit=10)
        
        print("\nRecent Notifications:\n")
        
        for dialog in dialogs[:10]:
            chat_name = self.format_chat_name(dialog)
            unread = dialog.unread_count
            
            status = f"{unread} unread" if unread > 0 else "All read"
            
            last_msg = self.format_message_preview(dialog.message) if dialog.message else "No messages"
            date_str = dialog.date.strftime("%Y-%m-%d %H:%M") if dialog.date else ""
            
            print(f"• {chat_name} - {status}")
            print(f"  {last_msg}")
            print(f"  {date_str}\n")
    
    async def open_chat(self, dialog):
        """Open a chat and show recent messages with real-time updates"""
        self.current_chat = dialog.entity
        chat_name = self.format_chat_name(dialog)
        chat_entity = dialog.entity
        
        # Mark as read
        await self.client.send_read_acknowledge(dialog.entity)
        
        print(f"\n--- Chat: {chat_name} ---\n")
        
        # Show recent messages
        messages = []
        async for message in self.client.iter_messages(dialog.entity, limit=10):
            messages.append(message)
        
        # Display messages (oldest first)
        for msg in reversed(messages):
            sender = await msg.get_sender()
            sender_name = sender.first_name if sender else "Unknown"
            time_str = msg.date.strftime("%H:%M") if msg.date else ""
            msg_text = msg.text or "[Media]"
            print(f"[{time_str}] {sender_name}: {msg_text}")
        
        print("\n--- Listening for new messages (type 'exit' to go back) ---\n")
        
        # Flag to control the loop
        chat_active = True
        
        # Get our own user info to filter out our messages
        me = await self.client.get_me()
        
        # Set up real-time message handler for this chat
        @self.client.on(events.NewMessage(chats=chat_entity, incoming=True))
        async def handler(event):
            if chat_active:
                # Only show incoming messages (not our own outgoing messages)
                sender = await event.get_sender()
                sender_name = sender.first_name if sender else "Unknown"
                time_str = event.date.strftime("%H:%M") if event.date else ""
                msg_text = event.text or "[Media]"
                print(f"\n[{time_str}] {sender_name}: {msg_text}")
                print("You: ", end="", flush=True)
                # Mark as read immediately
                await self.client.send_read_acknowledge(event.chat_id)
        
        # Keep listening until user exits
        try:
            while chat_active:
                # Use asyncio to handle input without blocking
                loop = asyncio.get_event_loop()
                user_input = await loop.run_in_executor(None, input, "You: ")
                user_input = user_input.strip()
                
                if user_input.lower() == 'exit':
                    chat_active = False
                    self.client.remove_event_handler(handler)
                    break
                elif user_input:
                    await self.client.send_message(chat_entity, user_input)
                    # Don't print here - Telegram will show it in the chat
        except KeyboardInterrupt:
            chat_active = False
            self.client.remove_event_handler(handler)
            print("\n")
    
    
    async def show_recent_chats(self, limit: int = 2):
        """Show top N recent chats"""
        dialogs = await self.get_dialogs(limit=limit)
        
        if not dialogs:
            print("\nNo chats found!")
            return []
        
        print(f"\nRecent Chats (showing top {len(dialogs)}):\n")
        chat_list = []
        
        for idx, dialog in enumerate(dialogs, 1):
            chat_name = self.format_chat_name(dialog)
            last_msg = self.format_message_preview(dialog.message) if dialog.message else "No message"
            
            print(f"{idx}. {chat_name}")
            print(f"   {last_msg}\n")
            
            chat_list.append(dialog)
        
        return chat_list
    
    async def interactive_mode(self):
        """Start interactive mode - simple interface"""
        self.running = True
        
        print("\nTelegram CLI")
        print("Type 'exit' to quit\n")
        
        while self.running:
            try:
                # Show first 3 unread messages
                unread_list = await self.show_unread_messages(limit=3)
                
                if not unread_list:
                    # No unread messages - show top 2 recent chats instead
                    chat_list = await self.show_recent_chats(limit=2)
                    
                    if not chat_list:
                        print("\nNo chats found. Waiting... (Ctrl+C to exit)")
                        await asyncio.sleep(5)
                        continue
                    
                    # Let user select from recent chats
                    try:
                        choice = input("\nSelect chat number (or 'exit' to quit, 'refresh' to check again): ").strip()
                        
                        if choice.lower() == 'exit':
                            self.running = False
                            print("Goodbye!")
                            break
                        elif choice.lower() == 'refresh':
                            continue
                        
                        chat_num = int(choice)
                        if 1 <= chat_num <= len(chat_list):
                            selected_dialog = chat_list[chat_num - 1]
                            await self.open_chat(selected_dialog)
                        else:
                            print("Invalid selection")
                    
                    except ValueError:
                        print("Please enter a number")
                    except KeyboardInterrupt:
                        print("\nGoodbye!")
                        self.running = False
                        break
                else:
                    # Have unread messages - let user select
                    try:
                        choice = input("\nSelect chat number (or 'exit' to quit): ").strip()
                        
                        if choice.lower() == 'exit':
                            self.running = False
                            print("Goodbye!")
                            break
                        
                        chat_num = int(choice)
                        if 1 <= chat_num <= len(unread_list):
                            selected_dialog = unread_list[chat_num - 1]
                            await self.open_chat(selected_dialog)
                        else:
                            print("Invalid selection")
                    
                    except ValueError:
                        print("Please enter a number")
                    except KeyboardInterrupt:
                        print("\nGoodbye!")
                        self.running = False
                        break
            
            except KeyboardInterrupt:
                print("\nGoodbye!")
                self.running = False
                break
            except Exception as e:
                print(f"Error: {e}")
                await asyncio.sleep(2)
    


@click.command()
@click.option('--unread', is_flag=True, help='Show unread messages and exit')
@click.option('--notifications', is_flag=True, help='Show notifications and exit')
@click.option('--chats', is_flag=True, help='List all chats and exit')
@click.option('--interactive', '-i', is_flag=True, default=True, help='Start interactive mode (default)')
@click.option('--qr', is_flag=True, help='Use QR code login (linked device)')
@click.option('--phone', is_flag=True, help='Use phone number login')
def main(unread, notifications, chats, interactive, qr, phone):
    """Telegram CLI - Terminal-based Telegram client"""
    cli = TelegramCLI()
    
    # Determine login method
    use_qr = None
    if qr:
        use_qr = True
    elif phone:
        use_qr = False
    
    async def run():
        await cli.start(use_qr=use_qr)
        
        if unread:
            await cli.show_unread_messages()
        elif notifications:
            await cli.show_notifications()
        elif chats:
            await cli.list_chats()
        else:
            await cli.interactive_mode()
        
        await cli.client.disconnect()
    
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()
