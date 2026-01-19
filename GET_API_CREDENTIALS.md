# How to Get Telegram API Credentials

Follow these steps to get your Telegram API ID and API Hash:

## Step-by-Step Guide

### 1. Go to Telegram's API Development Platform
Visit: **https://my.telegram.org/apps**

### 2. Log In
- Enter your **phone number** (with country code, e.g., +1234567890)
- You'll receive a verification code in your Telegram app
- Enter the code to log in

### 3. Create a New Application
- Once logged in, you'll see a form to create a new application
- Fill in the required fields:
  - **App title**: Give it any name (e.g., "Telegram CLI", "My CLI App")
  - **Short name**: A short identifier (e.g., "telecli", "myapp")
  - **URL**: You can leave this empty or put any URL
  - **Platform**: Select "Other" or "Desktop"
  - **Description**: Optional description

### 4. Get Your Credentials
After creating the application, you'll see:
- **api_id**: A number (e.g., 12345678)
- **api_hash**: A long string of letters and numbers (e.g., abc123def456...)

### 5. Save Your Credentials
Copy both values and add them to your `.env` file:

```env
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
```

**Important Notes:**
- Keep these credentials **SECRET** - don't share them publicly
- Don't commit your `.env` file to version control
- The `.gitignore` file already excludes `.env` files

## Troubleshooting

### "Phone number is already registered"
- If you've created an app before, you'll see your existing app details
- You can use the same `api_id` and `api_hash` from your existing app
- Or create a new app if you prefer

### "Invalid phone number"
- Make sure to include the country code (e.g., +1 for US, +44 for UK)
- Format: `+[country code][phone number]` (e.g., +1234567890)

### "Code expired"
- The verification code expires quickly
- Request a new code if needed

### Can't access the website
- Make sure you're using the correct URL: https://my.telegram.org/apps
- Try a different browser if you have issues
- Check your internet connection

## Quick Checklist

- [ ] Visited https://my.telegram.org/apps
- [ ] Logged in with phone number and verification code
- [ ] Created a new application
- [ ] Copied `api_id` (number)
- [ ] Copied `api_hash` (long string)
- [ ] Created `.env` file in project directory
- [ ] Added both credentials to `.env` file

Once you have your credentials in the `.env` file, you can run the Telegram CLI!
