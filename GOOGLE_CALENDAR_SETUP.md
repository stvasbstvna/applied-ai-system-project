# 📅 Google Calendar Integration Setup Guide

**Complete step-by-step instructions to connect FocusPath with Google Calendar**

---

## ✅ Prerequisites

- Google account (personal or workspace)
- FocusPath app running locally
- ~5 minutes to complete setup

---

## Step 1: Create a Google Cloud Project

### 1.1 Go to Google Cloud Console
1. Open [Google Cloud Console](https://console.cloud.google.com) in your browser
2. If prompted to sign in, use your Google account

### 1.2 Create a New Project
1. Click the **Project** dropdown at the top (or **Create Project** button)
2. Click **+ New Project**
3. Enter project name: `FocusPath` (or any name you prefer)
4. Click **Create**
5. Wait for the project to be created (usually 30 seconds)

**Screenshot reference:**
```
┌─────────────────────────────────────┐
│ Select a project                    │
│ ▼ FocusPath (or current project)    │
│                                     │
│ + NEW PROJECT                       │
└─────────────────────────────────────┘
```

---

## Step 2: Enable the Google Calendar API

### 2.1 Search for Calendar API
1. At the top of the page, find the **Search** box (magnifying glass 🔍)
2. Type: `Calendar API`
3. Press Enter or click **Google Calendar API** from results

### 2.2 Enable the API
1. Click the **ENABLE** button (blue button, top-right area)
2. Wait for it to say "API is enabled" ✅
3. You may see "Create credentials" — we'll do that next

**You should see:**
```
Google Calendar API
✅ Enabled
```

---

## Step 3: Create OAuth 2.0 Credentials

### 3.1 Go to Credentials Page
1. Click the **Credentials** link in the left sidebar
   - If not visible, click **☰ Menu** (hamburger icon) → **APIs & Services** → **Credentials**

### 3.2 Create New Credentials
1. Click **+ Create Credentials** (blue button, top-left)
2. Select **OAuth 2.0 Client ID**

### 3.3 Set Up OAuth Consent Screen
You may see: "You must configure the OAuth consent screen before you can create credentials"

**If you see this:**
1. Click **CONFIGURE CONSENT SCREEN** (or **OAuth consent screen** in left sidebar)
2. Choose: **External** (for personal use)
3. Click **CREATE**

**Fill out the form:**
1. **App name:** `FocusPath`
2. **User support email:** Your email address
3. **Developer contact info:** Your email address
4. Click **SAVE AND CONTINUE**

**On "Scopes" page:**
1. Click **ADD OR REMOVE SCOPES**
2. Search: `calendar`
3. Check the box for **Google Calendar API** (`.../calendar`)
4. Click **UPDATE**
5. Click **SAVE AND CONTINUE**

**On "Test users" page:**
1. Click **ADD USERS**
2. Enter your email address
3. Click **ADD**
4. Click **SAVE AND CONTINUE**

**Review and confirm:**
1. Click **BACK TO DASHBOARD**

### 3.4 Create the Credentials
1. Go back to **Credentials** page (left sidebar)
2. Click **+ Create Credentials** again
3. Select **OAuth 2.0 Client ID**
4. Choose **Application type: Desktop application**
5. Click **CREATE**

---

## Step 4: Download credentials.json

### 4.1 Download the File
1. After creation, you'll see a dialog: **"OAuth 2.0 Client Created"**
2. Click **DOWNLOAD** button (or download icon)
3. Save the file as `credentials.json`

### 4.2 Alternative: Download Later
If you closed the dialog:
1. Go to **Credentials** page
2. Under "OAuth 2.0 Client IDs", find your "Desktop" application
3. Click the **⬇️ Download** icon (right side)
4. Save as `credentials.json`

---

## Step 5: Place credentials.json in FocusPath

### 5.1 Find Your FocusPath Project Folder
1. Open File Explorer / Finder
2. Navigate to: `C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project`
   - (Or wherever you have FocusPath installed)

### 5.2 Copy credentials.json
1. Locate the `credentials.json` file you downloaded
2. Copy it to the FocusPath project root folder:
   ```
   applied-ai-system-project/
   ├── credentials.json  ← Place it here
   ├── app.py
   ├── app_pages/
   ├── src/
   └── ...
   ```

**Verify the structure:**
```
📁 applied-ai-system-project
  📄 credentials.json         ✅ Should be here
  📄 app.py
  📁 app_pages
  📁 src
  📁 .streamlit
  📁 data
  ...
```

---

## Step 6: Test the Connection

### 6.1 Restart FocusPath
1. Stop the Streamlit app (Ctrl+C if running in terminal)
2. Run again: `streamlit run app.py`

### 6.2 Go to Calendar Page
1. Open the app: `http://localhost:8501`
2. Click **Calendar** in the sidebar

### 6.3 Connect to Google Calendar
1. You should see: **"⚠️ Not connected to Google Calendar"**
2. Click the **Connect** button
3. A browser window will open asking for permission
4. Sign in with your Google account (if not already signed in)
5. Grant FocusPath permission to access your calendar:
   - Click **Allow**
   - You should see checkmarks for:
     - View and edit your calendars
     - Create new events

### 6.4 Confirmation
After granting permission:
- The page should show: **✅ Connected to Google Calendar**
- You'll see your calendars listed
- You can now sync tasks to Google Calendar!

---

## 🎉 You're Done!

Your FocusPath is now connected to Google Calendar. You can:
- ✅ View your Google Calendar events
- ✅ Create calendar events from FocusPath tasks
- ✅ Sync your focus schedule to Google Calendar
- ✅ See conflicts with existing calendar events

---

## ❓ Troubleshooting

### Problem: "Connection failed. Check credentials.json exists"

**Solution 1: Check file location**
- Make sure `credentials.json` is in the project root folder
- NOT in `src/`, `app_pages/`, or any subdirectory

**Solution 2: Verify file is valid**
1. Right-click `credentials.json` → Open with → Notepad
2. First line should contain: `{"type": "authorized_user"` or `{"type": "service_account"`
3. If file is empty or corrupted, re-download from Google Cloud

**Solution 3: Restart the app**
1. Stop Streamlit (Ctrl+C)
2. Run: `streamlit run app.py`
3. Try connecting again

---

### Problem: OAuth Permission Dialog Doesn't Appear

**Solution:**
1. Check your browser's popup blocker
   - Allow popups from `localhost`
2. Check if you're logged into Google
   - If not, log in to Google first
3. Try in a different browser (Chrome, Firefox, Edge)

---

### Problem: "invalid_grant" or "Redirect URI mismatch"

**This is OK** — it's a temporary authentication issue

**Solution:**
1. Delete `token.pickle` file (if it exists in the project root)
2. Restart the app
3. Try connecting again
4. The app will re-authenticate

---

## 📝 Security Notes

- ✅ `credentials.json` is OAuth 2.0 (user credentials, not service account)
- ✅ It's safe to have in your project folder
- ⚠️ Don't commit to GitHub (add to `.gitignore`)
- ✅ The app creates `token.pickle` to cache the token (also local-only)
- ✅ You can revoke access anytime in [Google Account Settings](https://myaccount.google.com/permissions)

---

## Next Steps

Once connected, you can:
1. Go to **Tasks** page
2. Create a task with a deadline
3. When viewing the task, you'll see option to **"Add to Calendar"**
4. The event appears in your Google Calendar!

---

**Need help?** Check the FocusPath documentation or Google Cloud documentation.

**Want to disconnect?** Just delete `credentials.json` and `token.pickle` from the project root.
