# 🚀 Complete Setup & Run Instructions

## Project Overview

**Healthcare GenAI RAG Assistant** - A modern, professional ChatGPT-like interface for querying healthcare documents using Retrieval Augmented Generation (RAG).

### Technology Stack
- **Backend**: FastAPI (Python) - Already built ✓
- **Frontend**: Vanilla HTML/CSS/JavaScript (No frameworks)
- **Status**: Fully integrated and ready to run

---

## 📁 Clean Project Structure

```
c:\Projects\Healthcare-GenAI-RAG-Assistant\
├── backend/                    # FastAPI backend (DO NOT MODIFY)
│   ├── api.py
│   ├── routes.py
│   └── __pycache__/
│
├── frontend-static/            # ✨ NEW - Vanilla JS Frontend
│   ├── index.html             # Main HTML structure
│   ├── style.css              # Dark theme styling
│   ├── app.js                 # All JavaScript functionality
│   └── README.md              # Frontend documentation
│
├── src/                        # Backend utilities
│   ├── __init__.py
│   ├── helper.py
│   └── ...
│
├── Data/                       # Document storage
├── workspace_data/             # Workspace database
│
├── .env                        # Environment variables (IMPORTANT)
├── requirements.txt            # Python dependencies
└── README.md                   # Main documentation

```

---

## ⚙️ STEP 1: Install Dependencies

### Python Dependencies (Backend)

```bash
# Navigate to project root
cd c:\Projects\Healthcare-GenAI-RAG-Assistant

# Create/activate virtual environment (if not already done)
python -m venv myenv
myenv\Scripts\activate

# Install all dependencies
pip install -r requirements.txt
```

**Required packages:**
- fastapi
- uvicorn
- python-dotenv
- langchain
- groq
- (and others in requirements.txt)

---

## 🔑 STEP 2: Configure Environment Variables

Create/edit `.env` file in project root:

```env
# .env
GROQ_API_KEY=your_groq_api_key_here

# Optional
DEBUG=false
LOG_LEVEL=info
```

**Get GROQ API Key:**
1. Visit [groq.com](https://console.groq.com)
2. Sign up or login
3. Create new API key
4. Copy to `.env`

---

## 🔄 STEP 3: Start Backend Server

### Windows Command Prompt

```bash
cd backend
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

### Expected Output

```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### What This Does
- ✓ Starts FastAPI server at `http://127.0.0.1:8000`
- ✓ Enables hot-reload (auto-restart on code changes)
- ✓ Loads workspace manager and RAG service
- ✓ Enables CORS for frontend access

**Keep this terminal open during development!**

---

## 🎨 STEP 4: Start Frontend Server

### Option A: Python HTTP Server (Recommended)

Open a **NEW terminal** and run:

```bash
cd c:\Projects\Healthcare-GenAI-RAG-Assistant\frontend-static
python -m http.server 5500
```

### Expected Output

```
Serving HTTP on 127.0.0.1 port 5500 (http://127.0.0.1:5500/)
```

### Option B: Direct File Access

Simply open in browser:
```
file:///c:/Projects/Healthcare-GenAI-RAG-Assistant/frontend-static/index.html
```

⚠️ **Note:** Option B may have issues with API calls due to browser security. Use Option A.

---

## 🌐 STEP 5: Open in Browser

Navigate to:

```
http://localhost:5500
```

### Expected Interface

You should see:
- ✓ Dark modern ChatGPT-like UI
- ✓ Sidebar with "New Workspace" button
- ✓ Empty chat area with welcome message
- ✓ Right panel with upload section

---

## 🧪 STEP 6: Test the Application

### Test 1: Create Workspace
1. Click **"+ New Workspace"** button
2. Enter name: "Test Workspace"
3. Click **"Create"**
4. Workspace appears in sidebar with green highlight

### Test 2: Upload Document
1. Click upload area in right panel
2. Select a PDF, TXT, or DOCX file
3. Document appears in documents list

### Test 3: Ask a Question
1. Type in message box: "What are the key findings?"
2. Click **"Send"** or press **Enter**
3. AI responds with answer + sources

### Test 4: Load History
1. Click **"Load History"** in right panel
2. Previous conversations appear
3. Click any to view

---

## 🔌 API Integration Verification

### Check Backend Connectivity

Open browser console (F12) and run:

```javascript
fetch('http://127.0.0.1:8000/workspaces')
    .then(r => r.json())
    .then(d => console.log(d))
    .catch(e => console.error(e))
```

Expected output:
```json
{ "workspaces": [] }
```

---

## 🐛 Troubleshooting

### Issue: "Failed to load workspaces"

**Solution:**
1. Ensure backend is running
2. Check backend terminal for errors
3. Verify `http://127.0.0.1:8000/workspaces` in browser
4. Check browser console (F12) for CORS errors

### Issue: "Failed to upload document"

**Solution:**
1. Select workspace first
2. Check file format (PDF/TXT/DOCX)
3. Check file size limit in backend
4. Check backend logs for errors

### Issue: "Failed to send message"

**Solution:**
1. Ensure workspace is selected
2. Verify documents are uploaded
3. Check backend has GROQ_API_KEY set
4. View backend logs for API errors

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# Or use different port
uvicorn api:app --port 8001
```

### Issue: "Port 5500 already in use"

**Solution:**
```bash
# Use different port
python -m http.server 5501

# Then visit: http://localhost:5501
```

---

## 📊 Project File Summary

| File | Purpose | Size | Notes |
|------|---------|------|-------|
| `index.html` | HTML structure | ~8 KB | Dark theme, 3-column layout |
| `style.css` | Complete styling | ~18 KB | ChatGPT-like dark theme |
| `app.js` | All functionality | ~22 KB | Vanilla JS, no dependencies |
| **Total** | **Frontend** | **~48 KB** | **Zero external dependencies** |

---

## 🎯 Key Features Implemented

### Workspace Management
- ✓ Create workspaces
- ✓ List all workspaces
- ✓ Switch between workspaces
- ✓ Activate workspace

### Document Management
- ✓ Upload documents (PDF/TXT/DOCX)
- ✓ List uploaded documents
- ✓ Show document count

### RAG Chat
- ✓ Send queries to AI
- ✓ Display responses with sources
- ✓ Show source documents
- ✓ Auto-loading states

### Chat History
- ✓ Load conversation history
- ✓ Display past queries
- ✓ Continue from history

### User Experience
- ✓ Dark modern UI
- ✓ Real-time loading indicators
- ✓ Error messages
- ✓ Input validation
- ✓ Auto-expanding textarea
- ✓ Keyboard shortcuts (Shift+Enter)

---

## 🚀 Advanced Usage

### Using Environment Variables

```bash
# Backend with custom port
uvicorn api:app --host 0.0.0.0 --port 8080

# Frontend with live server
cd frontend-static && python -m http.server 3000
```

### Enabling Debug Mode

Edit `.env`:
```env
DEBUG=true
LOG_LEVEL=debug
```

Then restart backend.

### Using Different Frontend Port

```bash
cd frontend-static
python -m http.server 8080
# Visit: http://localhost:8080
```

---

## 📝 Common Commands Reference

| Task | Command |
|------|---------|
| Start backend | `cd backend && uvicorn api:app --reload` |
| Start frontend | `cd frontend-static && python -m http.server 5500` |
| Activate venv | `myenv\Scripts\activate` (Windows) |
| Install deps | `pip install -r requirements.txt` |
| Check requirements | `pip list` |
| Deactivate venv | `deactivate` |

---

## 🔒 Security Notes

- ✓ XSS protection (HTML escaping)
- ✓ CSRF token ready (if added to backend)
- ✓ Input validation on client
- ✓ Error messages don't leak sensitive data
- ✓ API calls use proper headers
- ✓ CORS configured on backend

---

## 📱 Browser Compatibility

Tested and working on:
- ✓ Chrome/Chromium 90+
- ✓ Firefox 88+
- ✓ Safari 14+
- ✓ Edge 90+

---

## 🎨 Customization

### Change Theme Colors

Edit `frontend-static/style.css`:

```css
:root {
    --primary-bg: #0d0e11;      /* Main background */
    --accent-color: #10a37f;    /* Buttons/highlights */
    /* ... other colors ... */
}
```

### Modify API Base URL

Edit `frontend-static/app.js`:

```javascript
const API_BASE_URL = 'http://127.0.0.1:8000';
// Change to your backend URL
```

---

## 📚 Documentation

- **Frontend README**: `frontend-static/README.md`
- **Main README**: `README.md`
- **Implementation Guide**: `IMPLEMENTATION_GUIDE.md`
- **Backend Code**: `backend/api.py`, `backend/routes.py`

---

## ✅ Final Checklist

Before going live:

- [ ] Backend running on port 8000
- [ ] Frontend server running on port 5500
- [ ] `.env` has valid GROQ_API_KEY
- [ ] No console errors (F12)
- [ ] Can create workspace
- [ ] Can upload document
- [ ] Can send message and get response
- [ ] UI renders correctly
- [ ] No network errors in Network tab (F12)

---

## 🆘 Quick Support

### Backend Issues?
→ Check `backend/api.py` and `backend/routes.py`

### Frontend Issues?
→ Check `frontend-static/app.js` and browser console (F12)

### API Issues?
→ Check Network tab (F12) → XHR/Fetch
→ Check Response and Request headers

---

## 📦 Zero Dependencies

This frontend uses **absolutely zero** external JavaScript libraries:
- ❌ No React, Vue, or Angular
- ❌ No jQuery
- ❌ No Webpack/Build tools
- ❌ No npm packages

Just pure HTML, CSS, and JavaScript!

---

## 🎉 You're All Set!

Your complete RAG assistant is ready to use:

1. ✓ Backend: FastAPI running
2. ✓ Frontend: Modern vanilla JS UI
3. ✓ Database: Workspace manager configured
4. ✓ AI: Groq integration ready

**Happy querying!** 🚀

---

**Last Updated**: April 2026  
**Status**: Production Ready ✓  
**Version**: 1.0.0
