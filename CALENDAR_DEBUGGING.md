# 🔧 Google Calendar Connection - Debugging Guide

**Problem:** Still getting "Connection failed" error even after setup

---

## Step 1: Verify credentials.json File

### Check File Location
```
C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project\credentials.json
```

**Not here?**
- ❌ `src/credentials.json` — WRONG
- ❌ `app_pages/credentials.json` — WRONG  
- ❌ `C:\Users\sabin\Downloads\credentials.json` — WRONG
- ✅ `C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project\credentials.json` — CORRECT

**Move it to the root folder if it's in the wrong place.**

---

## Step 2: Verify credentials.json is Valid

### Open the file in Notepad
1. Right-click `credentials.json`
2. Select: "Open with" → "Notepad"

### Check the contents
The file should start with:
```json
{
  "installed": {
    "client_id": "...",
    "client_secret": "...",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    ...
```

**If file is empty or shows an error:**
- Download credentials.json again from Google Cloud Console
- Make sure you selected "Desktop application" type

---

## Step 3: Clear Old Token Files

If you've tried connecting before, there might be an old token file causing issues.

### Delete these files (if they exist)
```
C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project\token.pickle
C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project\.tokens/
```

**How to delete:**
1. Open File Explorer
2. Go to the FocusPath root folder
3. Look for `token.pickle` file
4. Delete it (right-click → Delete)
5. Also check for `.tokens` folder and delete if present

---

## Step 4: Restart Everything

### Complete restart sequence:
1. **Close browser tabs** showing FocusPath
2. **Stop Streamlit:** Press `Ctrl+C` in terminal
3. **Wait:** 2-3 seconds
4. **Start Streamlit:** Type `streamlit run app.py` and press Enter
5. **Wait:** Until you see "You can now view your Streamlit app in your browser"
6. **Open browser:** `http://localhost:8501`
7. **Go to:** Calendar page

---

## Step 5: Test the Connection

### On Calendar page, you should see:
```
🔗 Google Calendar Connection
⚠️ Not connected to Google Calendar
[Connect] button
```

### Click "Connect"
- **Option 1:** A browser window opens → Sign in → Grant permission
- **Option 2:** You see an error message (capture it for debugging)

### If you see an error, note:
- Exact error message
- Error code (if shown)

---

## Step 6: Advanced Debugging

If still not working, check these:

### A. Verify Google Cloud Project Settings

Go to [Google Cloud Console](https://console.cloud.google.com):

1. **Select your project:** "FocusPath"
2. **Check APIs & Services:**
   - **Enabled APIs:** Should show "Google Calendar API" ✅
   - **Credentials:** Should show your OAuth 2.0 Client (Desktop application)
3. **Check OAuth Consent Screen:**
   - Status should be "In development"
   - Your email should be listed as Test User

### B. Check Calendar API Quota

1. Go to APIs & Services → "Google Calendar API"
2. Check if there are any quota errors
3. Look for error messages in "Quotas" section

### C. Verify Google Account Permissions

1. Go to [Google Account Permissions](https://myaccount.google.com/permissions)
2. Look for "FocusPath" in the list
3. Click it and verify permissions
4. If needed, click "Remove" and reconnect fresh

---

## Step 7: Nuclear Option - Fresh Start

If nothing works, do a complete fresh setup:

### 1. Delete everything
```
Delete:
- credentials.json
- token.pickle (if exists)
- .tokens/ folder (if exists)
```

### 2. Delete old OAuth client from Google Cloud
1. Go to Google Cloud Console
2. Credentials page
3. Find your "FocusPath" Desktop application
4. Click the trash/delete icon
5. Confirm deletion

### 3. Create new OAuth client
1. Credentials page → + Create Credentials
2. OAuth 2.0 Client ID
3. Select "Desktop application" (NOT Web application)
4. Click CREATE
5. Download the file
6. Rename to: `credentials.json`
7. Place in FocusPath root folder

### 4. Restart and test
```bash
Ctrl+C  # Stop app
streamlit run app.py  # Start app
# Go to Calendar page
# Click Connect
```

---

## Common Error Messages & Fixes

### Error: "The file does not appear to be a valid secret file"
**Cause:** credentials.json is corrupted or wrong file format

**Fix:**
- Download fresh credentials.json from Google Cloud
- Make sure it's the OAuth 2.0 Desktop application credentials
- Not a service account key

### Error: "redirect_uri_mismatch"
**Cause:** OAuth client settings mismatch

**Fix:**
- Delete `token.pickle` file
- Restart Streamlit
- Try connecting again
- This usually fixes itself on retry

### Error: "invalid_grant"
**Cause:** Token expired or revoked

**Fix:**
- Delete `token.pickle` file
- Go to [Google Permissions](https://myaccount.google.com/permissions)
- Find FocusPath and click "Remove access"
- Delete credentials.json
- Download fresh credentials.json
- Place in root folder
- Restart Streamlit

### Error: "Insufficient permissions" or "dailyLimitExceeded"
**Cause:** API quota exceeded or permissions not granted

**Fix:**
- Wait 24 hours (quotas reset daily)
- Or request quota increase in Google Cloud Console

---

## Verification Checklist

Before asking for help, verify:

- [ ] `credentials.json` exists in FocusPath root folder (not in subdirectory)
- [ ] File opens in Notepad and contains JSON
- [ ] JSON starts with `"installed": {` or similar
- [ ] No `token.pickle` file in root folder
- [ ] Google Cloud Console shows:
  - [ ] Project "FocusPath" exists
  - [ ] "Google Calendar API" is enabled
  - [ ] OAuth 2.0 Client ID of type "Desktop application" exists
  - [ ] OAuth Consent Screen is configured
  - [ ] Your email is added as Test User
- [ ] Streamlit restarted after placing credentials.json
- [ ] Tried clicking "Connect" button

---

## Still Not Working?

If you've done all these steps and it still fails:

1. **Capture the exact error message** shown on Calendar page
2. **Check browser console** (Press F12 → Console tab)
3. **Check Streamlit terminal** for error logs
4. **Try a different browser** (Chrome, Firefox, Edge)

Then we can debug further with this information!

---

## Quick Reset Command

**To reset everything and start fresh:**

```bash
# Stop Streamlit
Ctrl+C

# Delete old files
# (Open File Explorer and delete credentials.json, token.pickle)

# Start fresh
streamlit run app.py

# Go to Calendar page
# Click Connect
# Sign in fresh
```

---

**Remember:** Most connection issues are fixed by:
1. ✅ File in correct location
2. ✅ Correct OAuth client type (Desktop, not Web)
3. ✅ Delete old token files
4. ✅ Restart Streamlit

Try these first! 🚀
