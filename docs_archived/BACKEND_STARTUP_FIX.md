# 🚀 CORRECT BACKEND STARTUP INSTRUCTIONS

## ✅ The Right Way (FIXED)

### Windows - Using Virtual Environment

```bash
# From project ROOT (not from backend folder!)
cd c:\Projects\Healthcare-GenAI-RAG-Assistant

# Run this command:
myenv\Scripts\python.exe -m uvicorn backend.api:app --reload
```

### Windows - Simple (if PATH is set)

```bash
# From project root
uvicorn backend.api:app --reload
```

### Mac/Linux

```bash
# From project root
source myenv/bin/activate
python -m uvicorn backend.api:app --reload
```

---

## ❌ What Was Failing

```bash
# DON'T do this!
cd backend
uvicorn api:app --reload
# ❌ This fails: ModuleNotFoundError: No module named 'backend'
```

**Why it fails:** When you're in the `backend` folder, Python can't find the `backend` module.

---

## ✅ Why This Works

When you run from the **project root** with `backend.api:app`, Python can:
1. See the `backend` folder as a module
2. Import `from backend.routes import router` successfully
3. Start the server correctly

---

## 📋 Quick Reference

| Task | Command | Location |
|------|---------|----------|
| Start Backend | `myenv\Scripts\python.exe -m uvicorn backend.api:app --reload` | Project Root |
| Start Frontend | `python -m http.server 5500` | frontend-static/ |
| Verify Setup | `VERIFY_SETUP.bat` | Project Root |
| Use Script | `START_BACKEND.bat` | Project Root |

---

## 🎯 Expected Output

When the backend starts correctly, you should see:

```
INFO:     Will watch for changes in these directories: ['C:\\Projects\\Healthcare-GenAI-RAG-Assistant']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
```

---

## 📍 Current Status

✅ **Backend is NOW running successfully on port 8000**

Next step: Start the frontend in a NEW terminal:

```bash
cd frontend-static
python -m http.server 5500
```

Then open: `http://localhost:5500`

---

**Remember: Always run backend commands from the PROJECT ROOT, not from the backend folder!**
