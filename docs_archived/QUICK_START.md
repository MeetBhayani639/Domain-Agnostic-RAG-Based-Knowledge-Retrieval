# 🏥 Healthcare RAG System - Quick Start Guide

Get the Healthcare RAG system up and running in minutes!

## Prerequisites

Before starting, ensure you have:

1. **Python 3.9+** - [Download](https://www.python.org/downloads/)
2. **Node.js 16+** - [Download](https://nodejs.org/)
3. **GROQ API Key** - [Get your free API key](https://console.groq.com)

## Automatic Setup (Recommended)

### On Windows:
```bash
double-click quick_start.bat
```

### On macOS/Linux:
```bash
bash quick_start.sh
```

This will:
- ✅ Check all prerequisites
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Configure environment variables
- ✅ Start both backend and frontend servers

## Manual Setup

### Step 1: Set Up Backend

```bash
# Navigate to project directory
cd Healthcare-GenAI-RAG-Assistant

# Create virtual environment
python -m venv myenv

# Activate virtual environment
# On Windows:
myenv\Scripts\activate
# On macOS/Linux:
source myenv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Set your GROQ API key (Windows)
set GROQ_API_KEY=your_api_key_here
# Or on macOS/Linux:
export GROQ_API_KEY=your_api_key_here
```

### Step 2: Set Up Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Create environment configuration
# Copy and edit .env.example
cp .env.example .env
# Edit .env and verify VITE_API_URL=http://127.0.0.1:8000
```

### Step 3: Start Backend

In Terminal 1:
```bash
# From project root with virtual environment activated
python start_backend.py
```

You should see:
```
🏥 Starting Healthcare RAG Backend...
📍 Server will be available at http://127.0.0.1:8000
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Step 4: Start Frontend

In Terminal 2:
```bash
cd frontend
npm run dev
```

You should see:
```
  VITE v5.4.0  ready in XXX ms
  ➜  Local:   http://127.0.0.1:5173/
```

### Step 5: Open Application

Open your browser and go to:
```
http://127.0.0.1:5173/
```

## First Steps in the Application

### 1. Create a Workspace
- In the left sidebar under "New Workspace"
- Enter workspace name: `My Medical Docs`
- Enter description: `Testing the RAG system`
- Click "Create"

### 2. Upload a Document
- In the right panel, click "📤 Choose File"
- Select a text file (`.txt`, `.pdf`, `.md`, or `.csv`)
- Wait for "Upload successful!" message

### 3. Ask a Question
- In the chat input area, type: `What does the document contain?`
- Press Enter or click the send button
- Watch the streaming response appear with source citations

## Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
# Kill process using port 8000:
# Windows:
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# macOS/Linux:
lsof -i :8000
kill -9 <process_id>
```

### Frontend won't start
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf frontend/node_modules
cd frontend && npm install
```

### API connection error
- Verify backend is running: `curl http://127.0.0.1:8000/workspaces`
- Check `frontend/.env` has correct `VITE_API_URL`
- Check firewall isn't blocking port 8000

### GROQ_API_KEY error
- Verify you set the environment variable correctly
- Restart terminal after setting environment variable
- Check at [console.groq.com](https://console.groq.com) for valid key

## What's Running

| Service | URL | Purpose |
|---------|-----|---------|
| **Frontend** | http://127.0.0.1:5173 | Web application (chat interface) |
| **Backend API** | http://127.0.0.1:8000 | REST API server |
| **API Docs** | http://127.0.0.1:8000/docs | Interactive API documentation |

## Key Features to Try

✅ **Create Multiple Workspaces**
- Organize different sets of documents
- Switch between workspaces instantly

✅ **Upload Documents**
- Supports: PDF, TXT, MD, CSV
- Automatic indexing and processing

✅ **Chat with Documents**
- Ask natural language questions
- Get responses with source citations
- Real-time streaming responses

✅ **View Chat History**
- Previous messages are preserved
- Organized by workspace

## Next Steps

1. **Test the System** - Follow the [TESTING_GUIDE.md](./TESTING_GUIDE.md)
2. **Read Documentation** - See [FRONTEND_REFACTORING_SUMMARY.md](./FRONTEND_REFACTORING_SUMMARY.md)
3. **Understand Architecture** - Check [PROJECT_STATUS_REPORT.md](./PROJECT_STATUS_REPORT.md)
4. **Deploy to Production** - See [README.md](./README.md)

## Getting Help

### Check Logs
- **Backend**: Terminal 1 shows backend logs
- **Frontend**: Terminal 2 shows build logs
- **Browser Console**: Right-click → Inspect → Console tab

### API Debugging
```bash
# Test backend is working
curl http://127.0.0.1:8000/workspaces

# View API documentation
Open: http://127.0.0.1:8000/docs
```

### Common Issues

| Issue | Solution |
|-------|----------|
| Port already in use | Kill existing process on that port |
| Module not found | Run `npm install` or `pip install -r requirements.txt` |
| GROQ_API_KEY error | Set environment variable: `set GROQ_API_KEY=your_key` |
| Blank page | Check browser console for errors |
| Can't connect to backend | Verify backend is running on port 8000 |

## Environment Variables

### Backend (root directory .env)
```bash
GROQ_API_KEY=your_groq_api_key_here
```

### Frontend (frontend/.env)
```bash
VITE_API_URL=http://127.0.0.1:8000
```

## Stop the Servers

- **Press Ctrl+C** in each terminal window
- Close the command windows (if using quick_start scripts)

## Performance Tips

- Use modern browser (Chrome, Firefox, Safari, Edge)
- Keep documents under 50MB
- Limit to 100+ documents per workspace
- Clear browser cache if issues occur

## Security Notes

⚠️ **For Development Only:**
- CORS is open to all origins
- No authentication is enabled
- All data is stored locally

🔒 **For Production:**
- Enable proper authentication
- Restrict CORS origins
- Use HTTPS
- Add rate limiting
- Implement data encryption
- Set up backups

## What's Next?

After confirming everything works:

1. **Explore the codebase** in `frontend/src/`
2. **Read the architecture** in `FRONTEND_REFACTORING_SUMMARY.md`
3. **Run comprehensive tests** in `TESTING_GUIDE.md`
4. **Plan deployments** (Vercel for frontend, Heroku for backend)
5. **Add new features** to customize for your needs

## Support

For detailed information:
- 📖 Full docs: [README.md](./README.md)
- 🧪 Testing: [TESTING_GUIDE.md](./TESTING_GUIDE.md)
- 🏗️ Architecture: [FRONTEND_REFACTORING_SUMMARY.md](./FRONTEND_REFACTORING_SUMMARY.md)
- 📊 Status: [PROJECT_STATUS_REPORT.md](./PROJECT_STATUS_REPORT.md)

---

**You're all set!** 🎉

Enjoy exploring your Healthcare RAG system.

**Questions?** Check the troubleshooting section or review the comprehensive documentation files.
