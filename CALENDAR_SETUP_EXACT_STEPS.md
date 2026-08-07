# 🎯 Exact Steps to Create OAuth Client

**You're seeing:** "You haven't configured any OAuth clients for this project yet."

**This is correct!** You just need to create one now.

---

## ✅ DO THIS NOW:

### Step 1: Click "+ CREATE CREDENTIALS"
- **Location:** Top-left area of the page
- **Button:** Blue button that says "+ CREATE CREDENTIALS"
- **Click it**

---

### Step 2: Select "OAuth 2.0 Client ID"
A dropdown menu will appear with options. Select:
```
OAuth 2.0 Client ID
```

---

### Step 3: You'll see a message:
```
"To create an OAuth 2.0 Client ID, you must first configure 
an OAuth consent screen"
```

**Click:** "CONFIGURE CONSENT SCREEN"

---

### Step 4: Configure OAuth Consent Screen

**Choose:** "External"

**Click:** "CREATE"

---

### Step 5: Fill the Form

Fill in these fields:

```
App name:                    FocusPath
App logo:                    (leave blank)
User support email:          your.email@gmail.com
Application homepage link:   (leave blank)
Application privacy policy:  (leave blank)
Application terms of service: (leave blank)
Developer contact info:      your.email@gmail.com
```

**Click:** "SAVE AND CONTINUE"

---

### Step 6: Add Scopes (Permissions)

**Click:** "ADD OR REMOVE SCOPES"

**Search:** Type `calendar` in the search box

**Check the box** next to: 
```
Google Calendar API
../auth/calendar
```

**Click:** "UPDATE"

**Click:** "SAVE AND CONTINUE"

---

### Step 7: Add Test User (Your Email)

**Click:** "ADD USERS"

**Enter:** your.email@gmail.com

**Click:** "ADD"

**Click:** "SAVE AND CONTINUE"

---

### Step 8: Review & Return

**Click:** "BACK TO DASHBOARD"

---

### Step 9: Create the Credentials (FINALLY!)

1. **Go back to Credentials page** (click "Credentials" in left sidebar)
2. **Click:** "+ CREATE CREDENTIALS" again
3. **Select:** "OAuth 2.0 Client ID"
4. **Application type:** Select "Desktop application"
5. **Name:** "FocusPath" (or any name)
6. **Click:** "CREATE"

---

### Step 10: Download credentials.json

A dialog will appear. You'll see:
```
"OAuth 2.0 Client Created"
```

**Click the DOWNLOAD button** (usually bottom-right of dialog)

This downloads a file like: `client_secret_12345.json`

---

### Step 11: Rename the File

1. Find the downloaded file (usually in Downloads folder)
2. Rename it to: `credentials.json`

---

### Step 12: Move to FocusPath Folder

1. Copy `credentials.json`
2. Paste it in your FocusPath root folder:
   ```
   C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project\
   ```

**Important:** It should be in the root, NOT in src/ or app_pages/

---

### Step 13: Verify File is There

Open File Explorer and navigate to:
```
C:\Users\sabin\OneDrive\Documents\GitHub\applied-ai-system-project\
```

You should see:
```
📁 applied-ai-system-project
  📄 credentials.json         ✅ Should be here!
  📄 app.py
  📄 BUG_FIXES_APPLIED.md
  📁 app_pages/
  📁 src/
  ...
```

---

### Step 14: Restart FocusPath

1. **Stop the app:** Press `Ctrl+C` in the terminal
2. **Start the app:** Type `streamlit run app.py`
3. **Open:** http://localhost:8501
4. **Click:** Calendar page (in sidebar)

---

### Step 15: Connect to Google Calendar

You should now see:
```
⚠️ Not connected to Google Calendar
[Connect] button
```

**Click:** "Connect"

A browser window will open asking for permission. Sign in and grant access.

---

## ✅ Success!

You should see:
```
✅ Connected to Google Calendar
```

And your calendars will appear below!

---

## 🆘 If You Still See "You haven't configured any OAuth clients"

This means Step 10 didn't complete. Go back and:

1. **Credentials page** → Check if you see your "Desktop application" listed
2. If not, repeat Step 9-10
3. Make sure you actually downloaded the JSON file
4. Make sure you moved it to the correct folder

---

## 📝 Quick Verification Checklist

- [ ] I navigated to Google Cloud Console
- [ ] I created a new project called "FocusPath"
- [ ] I enabled the Calendar API
- [ ] I clicked "+ CREATE CREDENTIALS"
- [ ] I selected "OAuth 2.0 Client ID"
- [ ] I configured the OAuth consent screen
- [ ] I set application type to "Desktop application"
- [ ] I downloaded the JSON file
- [ ] I renamed it to "credentials.json"
- [ ] I placed it in the FocusPath root folder
- [ ] I restarted the Streamlit app
- [ ] I clicked "Connect" on the Calendar page
- [ ] ✅ I saw "Connected to Google Calendar"!

---

**You're almost there! Just follow these exact steps and it will work.** 🎉
