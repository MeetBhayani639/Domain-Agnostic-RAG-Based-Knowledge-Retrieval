# Domain-Agnostic RAG-Based Knowledge Retrieval Platform - Frontend

A clean, modern ChatGPT-like UI built with vanilla HTML, CSS, and JavaScript for the Domain-Agnostic RAG-Based Knowledge Retrieval Platform backend.

## 🎯 Features

✅ **Workspace Management** - Create and switch between workspaces  
✅ **Document Upload** - Upload PDFs, TXT, and DOCX files  
✅ **RAG Chat** - Ask questions and get answers with sources  
✅ **Chat History** - View previous conversations  
✅ **Dark Theme UI** - Modern ChatGPT-like interface  
✅ **Zero Dependencies** - Pure HTML/CSS/JavaScript  
✅ **Error Handling** - Graceful error messages  

## 📁 Project Structure

```
frontend-static/
├── index.html      # HTML structure with dark theme
├── style.css       # Modern dark styling
├── app.js          # Vanilla JavaScript with full functionality
└── README.md       # This file
```

## 🚀 Quick Start

### Step 1: Start the Backend

```bash
cd backend
uvicorn api:app --reload
```

Backend will run at: `http://127.0.0.1:8000`

### Step 2: Start the Frontend

**Option A: Simple HTTP Server (Recommended)**

```bash
cd frontend-static
python -m http.server 5500
```

Then open in browser:
```
http://localhost:5500
```

**Option B: Direct File Access**

Simply open `frontend-static/index.html` in your browser:
```
file:///c:/Projects/Healthcare-GenAI-RAG-Assistant/frontend-static/index.html
```

## 🎨 UI Components

### Sidebar (Left)
- **Workspaces List** - View all workspaces
- **Create Workspace Button** - Create new workspace
- **Active Workspace Highlight** - Green highlight for active workspace

### Chat Area (Center)
- **Welcome Message** - Shown when no workspace is selected
- **Chat Messages** - User messages (right) and Assistant responses (left)
- **Source Attribution** - Shows relevant documents for answers
- **Message Input** - Type queries with auto-expanding textarea
- **Send Button** - Submit queries or press Shift+Enter

### Right Panel
- **Document Upload** - Drag-drop or click to upload
- **Documents List** - Uploaded documents
- **Chat History** - Load and view previous messages

## 🔌 API Integration

All API calls use `fetch()` with proper error handling:

```javascript
// Example
const response = await fetch(`${API_BASE_URL}/workspaces`, {
    method: 'GET',
    headers: { 'Content-Type': 'application/json' }
});
```

**Base URL:** `http://127.0.0.1:8000`

### Endpoints Used

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/workspaces` | List all workspaces |
| POST | `/workspaces` | Create new workspace |
| POST | `/workspaces/{id}/activate` | Activate workspace |
| GET | `/workspaces/{id}/documents` | List documents |
| POST | `/workspaces/{id}/documents` | Upload document |
| POST | `/workspaces/{id}/query` | Send query to RAG |
| GET | `/workspaces/{id}/history` | Load chat history |

## 🎮 Usage Guide

### Creating a Workspace
1. Click **"+ New Workspace"** button in sidebar
2. Enter workspace name
3. Click **"Create"**
4. New workspace becomes active automatically

### Uploading Documents
1. Select a workspace
2. In right panel, click upload area
3. Choose PDF, TXT, or DOCX file
4. Document appears in the list

### Asking Questions
1. Type your question in the input box
2. Click **"Send"** or press **Enter**
3. View AI response with sources
4. Continue conversation naturally

### Viewing History
1. Click **"Load History"** in right panel
2. Click any history item to view
3. Continue conversation from that point

## 🛠️ Code Architecture

### State Management
```javascript
const state = {
    activeWorkspaceId: null,
    workspaces: [],
    messages: [],
    documents: [],
    isLoading: false,
    currentWorkspaceName: ''
};
```

### Main Functions

| Function | Purpose |
|----------|---------|
| `loadWorkspaces()` | Fetch workspaces from API |
| `selectWorkspace()` | Activate a workspace |
| `createWorkspace()` | Create new workspace |
| `uploadDocument()` | Upload file to workspace |
| `sendMessage()` | Send query to RAG |
| `loadChatHistory()` | Load conversation history |
| `renderWorkspacesList()` | Update sidebar |
| `renderDocuments()` | Update documents list |

## 🎨 Dark Theme Colors

| Variable | Value | Purpose |
|----------|-------|---------|
| `--primary-bg` | #0d0e11 | Main background |
| `--secondary-bg` | #1a1b23 | Sidebar/panels |
| `--tertiary-bg` | #25262e | Cards/bubbles |
| `--accent-color` | #10a37f | Highlights/buttons |
| `--text-primary` | #ececf1 | Main text |
| `--text-secondary` | #a0a0a0 | Secondary text |

## 🐛 Error Handling

- **Network Errors** - User-friendly messages
- **Validation Errors** - Input validation before API calls
- **Empty Queries** - Prevents sending empty messages
- **Loading States** - Buttons disabled during requests
- **API Failures** - Try-catch with error display

## 📱 Responsive Design

- **Desktop** - Full 3-column layout
- **Tablet** - Adjusted spacing
- **Mobile** - Single column (sidebar/panel hidden)

## 🔒 Security

- **XSS Prevention** - HTML escaping for user input
- **CORS** - Works with backend CORS settings
- **Error Messages** - Safe error display
- **Input Validation** - Client-side checks

## 📝 Browser Compatibility

- Chrome/Chromium ✓
- Firefox ✓
- Safari ✓
- Edge ✓

## 🚨 Troubleshooting

### Frontend not connecting to backend
- Ensure backend is running: `http://127.0.0.1:8000`
- Check browser console (F12) for errors
- Verify CORS is enabled in backend

### Workspaces not loading
- Check network tab (F12) for API errors
- Ensure backend is responding to GET `/workspaces`
- Verify backend database has data

### Documents not uploading
- Check file size limits in backend
- Verify file format is PDF/TXT/DOCX
- Check browser console for upload errors

### Messages not appearing
- Select a workspace first
- Check API response in network tab
- Verify message input is not empty

## 📦 No External Dependencies

This frontend uses **zero external libraries**:
- ✓ No React/Vue/Angular
- ✓ No jQuery
- ✓ No Webpack/Build tools
- ✓ No Node modules
- ✓ Pure vanilla JavaScript

## 🎯 Performance

- **Load Time** - <1 second
- **Bundle Size** - ~50KB (HTML + CSS + JS)
- **No Build Step** - Open and use immediately
- **Lightweight** - Perfect for development

## 📄 License

Same as main project

## 🤝 Support

For issues or improvements, check the main project repository.

---

**Built with ❤️ using vanilla HTML, CSS, and JavaScript**
