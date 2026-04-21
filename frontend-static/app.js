// ===== API CONFIGURATION =====
// Backend API URL - Make sure backend is running on this address
const API_BASE_URL = 'http://127.0.0.1:8000';

// ===== STATE MANAGEMENT =====
const state = {
    activeWorkspaceId: null,
    workspaces: [],
    messages: [],
    documents: [],
    isLoading: false,
    currentWorkspaceName: '',
    chatTitle: '' // First message becomes the title
};

// ===== DOM ELEMENTS =====
const elements = {
    // Sidebar
    workspacesList: document.getElementById('workspacesList'),
    createWorkspaceBtn: document.getElementById('createWorkspaceBtn'),

    // Chat area
    messagesArea: document.getElementById('messagesArea'),
    messageInput: document.getElementById('messageInput'),
    sendBtn: document.getElementById('sendBtn'),
    workspaceTitle: document.getElementById('workspaceTitle'),
    workspaceInfo: document.getElementById('workspaceInfo'),

    // Right panel
    uploadArea: document.getElementById('uploadArea'),
    fileInput: document.getElementById('fileInput'),
    documentsList: document.getElementById('documentsList'),
    loadHistoryBtn: document.getElementById('loadHistoryBtn'),
    historyList: document.getElementById('historyList'),

    // Loading & errors
    loadingIndicator: document.getElementById('loadingIndicator'),
    errorMessage: document.getElementById('errorMessage'),

    // Modal
    workspaceModal: document.getElementById('workspaceModal'),
    workspaceName: document.getElementById('workspaceName'),
    submitWorkspaceBtn: document.getElementById('submitWorkspaceBtn'),
    closeModalBtn: document.getElementById('closeModalBtn'),
    cancelModalBtn: document.getElementById('cancelModalBtn')
};

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
    console.log('✓ App initialized');
    loadWorkspaces();
    attachEventListeners();
});

// ===== EVENT LISTENERS =====
function attachEventListeners() {
    elements.createWorkspaceBtn.addEventListener('click', openWorkspaceModal);
    elements.submitWorkspaceBtn.addEventListener('click', createWorkspace);
    elements.closeModalBtn.addEventListener('click', closeWorkspaceModal);
    elements.cancelModalBtn.addEventListener('click', closeWorkspaceModal);
    elements.sendBtn.addEventListener('click', sendMessage);
    elements.messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    elements.fileInput.addEventListener('change', uploadDocument);
    elements.loadHistoryBtn.addEventListener('click', loadChatHistory);
    elements.workspaceName.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            createWorkspace();
        }
    });
}

// ===== WORKSPACE MANAGEMENT =====
async function loadWorkspaces() {
    try {
        const response = await fetch(`${API_BASE_URL}/workspaces`);

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        state.workspaces = data.workspaces || [];

        renderWorkspacesList();

    } catch (error) {
        console.error('Error loading workspaces:', error);

        // 🔴 HANDLE BACKEND NOT RUNNING
        if (error.message.includes("Failed to fetch")) {
            showError("⚠️ Backend not running. Start FastAPI server.");
        } else {
            showError("Failed to load workspaces.");
        }

        // Prevent UI crash
        elements.workspacesList.innerHTML =
            '<p class="empty-state">⚠️ Unable to load workspaces</p>';
    }
}

function renderWorkspacesList() {
    if (state.workspaces.length === 0) {
        elements.workspacesList.innerHTML = '<p class="empty-state">No workspaces yet</p>';
        renderEmptyState('No workspaces', 'Create a workspace to begin');
        return;
    }

    elements.workspacesList.innerHTML = state.workspaces
        .map(ws => `
            <div class="workspace-item-container">
                <div class="workspace-item ${ws.id === state.activeWorkspaceId ? 'active' : ''}" 
                     onclick="selectWorkspace('${ws.id}', '${escapeHtml(ws.name)}')">
                    ${escapeHtml(ws.name)}
                </div>
                <button class="btn-doc-action" title="Rename" onclick="event.stopPropagation(); renameWorkspacePrompt('${ws.id}', '${escapeHtml(ws.name)}')">✏️</button>
                <button class="btn-delete-workspace" title="Delete" onclick="event.stopPropagation(); deleteWorkspace('${ws.id}', '${escapeHtml(ws.name)}')">×</button>
            </div>
        `)
        .join('');
}

async function selectWorkspace(workspaceId, workspaceName) {
    state.activeWorkspaceId = workspaceId;
    state.currentWorkspaceName = workspaceName;
    state.messages = [];
    state.documents = [];
    state.chatTitle = '';
    state.isHistoryLoaded = false;

    renderWorkspacesList();
    updateChatHeader();

    // Load documents and history
    await loadDocuments();
    await loadHistoryAutomatically();

    // Enable inputs
    elements.messageInput.disabled = false;
    elements.sendBtn.disabled = false;
    elements.fileInput.disabled = false;
    elements.loadHistoryBtn.disabled = false;
}

function updateChatHeader() {
    elements.workspaceTitle.textContent = state.currentWorkspaceName || 'Select a Workspace';
    const docCount = state.documents.length;
    elements.workspaceInfo.textContent = `${docCount} document${docCount !== 1 ? 's' : ''} uploaded`;
}

function openWorkspaceModal() {
    elements.workspaceModal.style.display = 'flex';
    elements.workspaceName.focus();
}

function closeWorkspaceModal() {
    elements.workspaceModal.style.display = 'none';
    elements.workspaceName.value = '';
}

async function createWorkspace() {
    const name = elements.workspaceName.value.trim();

    if (!name) {
        showError('Please enter a workspace name');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/workspaces`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });

        if (!response.ok) throw new Error('Failed to create workspace');

        closeWorkspaceModal();
        showSuccess('Workspace created successfully');
        await loadWorkspaces();

        // Select the new workspace
        const createdWorkspace = state.workspaces.find(ws => ws.name === name);
        if (createdWorkspace) {
            await selectWorkspace(createdWorkspace.id, createdWorkspace.name);
        }
    } catch (error) {
        console.error('Error creating workspace:', error);
        showError('Failed to create workspace. Please try again.');
    }
}

async function deleteWorkspace(workspaceId, workspaceName) {
    if (!confirm(`Are you sure you want to delete "${workspaceName}"? This cannot be undone.`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/workspaces/${workspaceId}`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' }
        });

        if (!response.ok) throw new Error('Failed to delete workspace');

        showSuccess(`Workspace "${workspaceName}" deleted`);

        // Reset state if this was the active workspace
        if (state.activeWorkspaceId === workspaceId) {
            state.activeWorkspaceId = null;
            state.currentWorkspaceName = '';
            state.messages = [];
            state.documents = [];
            clearMessages();
            renderEmptyState('Workspace deleted', 'Create or select another workspace to continue');
        }

        await loadWorkspaces();
    } catch (error) {
        console.error('Error deleting workspace:', error);
        showError('Failed to delete workspace. Please try again.');
    }
}

function renameWorkspacePrompt(workspaceId, oldName) {
    const newName = prompt("Rename workspace:", oldName);

    if (!newName || newName === oldName) return;

    renameWorkspace(workspaceId, newName.trim());
}

async function renameWorkspace(workspaceId, newName) {
    try {
        const formData = new FormData();
        formData.append("new_name", newName);

        const response = await fetch(`${API_BASE_URL}/workspaces/${workspaceId}`, {
            method: "PATCH",
            body: formData
        });

        if (!response.ok) throw new Error("Rename failed");

        showSuccess("Workspace renamed");
        await loadWorkspaces();
    } catch (error) {
        showError("Failed to rename workspace");
    }
}

// ===== DOCUMENT MANAGEMENT =====
async function loadDocuments() {
    if (!state.activeWorkspaceId) return;

    try {
        const response = await fetch(`${API_BASE_URL}/workspaces/${state.activeWorkspaceId}/documents`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });

        if (!response.ok) throw new Error('Failed to load documents');

        const data = await response.json();
        state.documents = data.documents || [];
        renderDocuments();
        updateChatHeader();
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

function renderDocuments() {
    if (state.documents.length === 0) {
        elements.documentsList.innerHTML = '<p class="empty-state">📄 Upload documents to start querying</p>';
        return;
    }

    elements.documentsList.innerHTML = state.documents
        .map(doc => {
            const docName = doc.file_name || doc.filename || doc.name || 'Document';
            const docType = doc.doc_type || 'document';
            const uploadDate = doc.upload_date ? new Date(doc.upload_date).toLocaleDateString() : 'Unknown';

            return `
                <div class="document-item">
                    <div class="document-info">
                        <div class="document-name" title="${escapeHtml(docName)}">
                            📄 ${escapeHtml(docName.substring(0, 20))}${docName.length > 20 ? '...' : ''}
                        </div>
                        <div class="document-meta">
                            <span class="doc-type">${docType}</span>
                            <span class="doc-date">${uploadDate}</span>
                        </div>
                    </div>
                    <div class="document-actions">
                        <button class="btn-doc-action btn-rename" title="Rename document"
                                onclick="renameDocumentPrompt('${state.activeWorkspaceId}', '${escapeHtml(docName)}')">✏️</button>
                        <button class="btn-doc-action btn-delete" title="Delete document"
                                onclick="deleteDocument('${state.activeWorkspaceId}', '${escapeHtml(docName)}')">🗑️</button>
                    </div>
                </div>
            `;
        })
        .join('');
}

async function uploadDocument(event) {
    const file = event.target.files[0];

    if (!file) return;

    if (!state.activeWorkspaceId) {
        showError('Please select a workspace first');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);
    formData.append('doc_type', 'notes');

    try {
        elements.fileInput.disabled = true;
        showLoading('Uploading document...');

        const response = await fetch(`${API_BASE_URL}/workspaces/${state.activeWorkspaceId}/documents`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Failed to upload document');

        elements.fileInput.value = '';
        await loadDocuments();
        hideLoading();
        showSuccess('Document uploaded successfully');
    } catch (error) {
        console.error('Error uploading document:', error);
        showError('Failed to upload document. Please try again.');
        hideLoading();
    } finally {
        elements.fileInput.disabled = false;
    }
}

async function deleteDocument(workspaceId, fileName) {
    if (!confirm(`Delete "${fileName}"? This cannot be undone.`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/workspaces/${workspaceId}/documents/${fileName}`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' }
        });

        if (!response.ok) throw new Error('Failed to delete document');

        showSuccess(`Document "${fileName}" deleted`);
        await loadDocuments();
    } catch (error) {
        console.error('Error deleting document:', error);
        showError('Failed to delete document. Please try again.');
    }
}

function renameDocumentPrompt(workspaceId, fileName) {
    const newName = prompt(`Rename document:\n\nCurrent name: ${fileName}`, fileName);

    if (!newName || newName === fileName) {
        return;
    }

    if (!newName.trim()) {
        showError('Document name cannot be empty');
        return;
    }

    renameDocument(workspaceId, fileName, newName.trim());
}

async function renameDocument(workspaceId, oldName, newName) {
    try {
        const formData = new FormData();
        formData.append('new_name', newName);

        const response = await fetch(`${API_BASE_URL}/workspaces/${workspaceId}/documents/${oldName}`, {
            method: 'PATCH',
            body: formData
        });

        if (!response.ok) throw new Error('Failed to rename document');

        showSuccess(`Document renamed to "${newName}"`);
        await loadDocuments();
    } catch (error) {
        console.error('Error renaming document:', error);
        showError('Failed to rename document. Please try again.');
    }
}

// ===== LOADING STATE HELPERS =====
/**
 * Set disabled state for input and send button
 * @param {boolean} disabled - True to disable, false to enable
 */
function setInputDisabled(disabled) {
    elements.messageInput.disabled = disabled;
    elements.sendBtn.disabled = disabled;
}

/**
 * Show loading message below input area during response generation
 */
function showLoadingMessage(message) {
    elements.loadingIndicator.style.display = 'flex';
    const paragraph = elements.loadingIndicator.querySelector('p');
    if (paragraph) {
        paragraph.textContent = message;
    }
}

/**
 * Hide loading message after response is received
 */
function hideLoadingMessage() {
    elements.loadingIndicator.style.display = 'none';
}

async function sendMessage() {
    const message = elements.messageInput.value.trim();

    if (!message) {
        showError('Please enter a message');
        return;
    }

    if (!state.activeWorkspaceId) {
        showError('Select a workspace first');
        return;
    }

    if (state.isLoading) return; // prevent spam

    addMessage('user', message);
    elements.messageInput.value = '';

    try {
        state.isLoading = true;

        // Disable input and show loading indicator
        setInputDisabled(true);
        showLoadingMessage('⏳ Waiting for response...');

        const response = await fetch(
            `${API_BASE_URL}/workspaces/${state.activeWorkspaceId}/query`,
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: message })
            }
        );

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();

        // Handle consistent response format: {status, answer, sources}
        const answer = data.answer || data.response || "No response received";
        const sources = data.sources || [];

        addMessage('assistant', answer);
        
        // Display sources if available
        if (sources && sources.length > 0) {
            addSources(sources);
        }

        showSuccess('Response received');

    } catch (error) {
        console.error(error);

        if (error.message.includes("Failed to fetch")) {
            showError("⚠️ Backend not running. Make sure FastAPI is started.");
        } else {
            showError(`Error: ${error.message}`);
        }

        addMessage('assistant', '❌ Error occurred. Please try again.');

    } finally {
        state.isLoading = false;
        hideLoadingMessage();
        setInputDisabled(false);
    }
}

// function addMessage(role, content) {
//     const messageDiv = document.createElement('div');
//     messageDiv.className = `message ${role}`;

//     const bubble = document.createElement('div');
//     bubble.className = 'message-bubble';
//     bubble.textContent = content;

//     messageDiv.appendChild(bubble);
//     elements.messagesArea.appendChild(messageDiv);

//     // Scroll to bottom
//     const container = elements.messagesArea;

//     const isNearBottom =
//         container.scrollHeight - container.scrollTop - container.clientHeight < 100;

//     if (isNearBottom) {
//         container.scrollTop = container.scrollHeight;
//     }
// }
function addMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.textContent = content;

    messageDiv.appendChild(bubble);
    elements.messagesArea.appendChild(messageDiv);

    // ✅ Always scroll AFTER append
    elements.messagesArea.scrollTop = elements.messagesArea.scrollHeight;
}

function addSources(sources) {
    const sourcesDiv = document.createElement('div');
    sourcesDiv.className = 'message-sources';

    sourcesDiv.innerHTML = '<h4>📚 Sources:</h4>';
    sources.forEach(source => {
        const sourceItem = document.createElement('div');
        sourceItem.className = 'source-item';
        sourceItem.textContent = `${source.source || 'Unknown'} ${source.page ? '(page ' + source.page + ')' : ''}`;
        sourcesDiv.appendChild(sourceItem);
    });

    elements.messagesArea.appendChild(sourcesDiv);
    elements.messagesArea.scrollTop = elements.messagesArea.scrollHeight;
}

function clearMessages() {
    renderEmptyState('Start a conversation', 'Ask your first question to begin');
}

// ===== CHAT HISTORY =====
async function loadHistoryAutomatically() {
    if (!state.activeWorkspaceId) return;

    try {
        const response = await fetch(`${API_BASE_URL}/workspaces/${state.activeWorkspaceId}/history`);
        
        if (!response.ok) {
            console.error('Failed to load history:', response.status);
            return;
        }

        const data = await response.json();
        const history = data.history || [];

        // Clear messages and reload them
        elements.messagesArea.innerHTML = '';

        if (history.length === 0) {
            renderEmptyState('Start a conversation', 'Ask your first question to begin');
            return;
        }

        // Render messages in exact order from backend
        history.forEach(item => {
            addMessage(item.role, item.content);
        });

    } catch (error) {
        console.error('History load error:', error);
        renderEmptyState('Start a conversation', 'Ask your first question to begin');
    }
}

async function loadChatHistory() {
    if (!state.activeWorkspaceId) return;

    try {
        const response = await fetch(`${API_BASE_URL}/workspaces/${state.activeWorkspaceId}/history`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });

        if (!response.ok) throw new Error('Failed to load history');

        const data = await response.json();
        const history = data.history || [];

        if (history.length === 0) {
            elements.historyList.innerHTML = '<p class="empty-state">No chat history</p>';
            return;
        }

        // Group by conversation (simplified)
        const grouped = [];
        let currentGroup = [];

        history.forEach((item, idx) => {
            currentGroup.push(item);
            // Start new group every 5 items (user-assistant pairs)
            if (currentGroup.length >= 2 || idx === history.length - 1) {
                grouped.push(currentGroup);
                currentGroup = [];
            }
        });

        elements.historyList.innerHTML = grouped
            .map((group, index) => {
                const firstUserMsg = group.find(m => m.role === 'user');
                const preview = firstUserMsg
                    ? firstUserMsg.content.substring(0, 40)
                    : 'Conversation ' + (index + 1);

                return `
                    <div class="history-item" onclick="loadHistoryGroup(${index})">
                        ${escapeHtml(preview)}${preview.length >= 40 ? '...' : ''}
                    </div>
                `;
            })
            .join('');
    } catch (error) {
        console.error('Error loading history:', error);
        showError('Failed to load chat history');
    }
}

function loadHistoryGroup(index) {
    // In a real implementation, you could load a specific conversation
    console.log('Loading history group:', index);
}

// ===== EMPTY STATES =====
function renderEmptyState(title, subtitle) {
    elements.messagesArea.innerHTML = `
        <div class="welcome-message">
            <h3>${title}</h3>
            <p>${subtitle}</p>
        </div>
    `;
}

// ===== UI HELPERS =====
function setInputDisabled(disabled) {
    elements.messageInput.disabled = disabled;
    elements.sendBtn.disabled = disabled;
}

function showError(message) {
    elements.errorMessage.textContent = '❌ ' + message;
    elements.errorMessage.style.color = 'var(--error-color)';
    elements.errorMessage.style.borderColor = 'var(--error-color)';
    elements.errorMessage.style.backgroundColor = 'rgba(240, 82, 82, 0.1)';
    elements.errorMessage.style.display = 'block';

    setTimeout(() => {
        elements.errorMessage.style.display = 'none';
    }, 5000);
}

function showSuccess(message) {
    elements.errorMessage.textContent = '✓ ' + message;
    elements.errorMessage.style.color = 'var(--success-color)';
    elements.errorMessage.style.borderColor = 'var(--success-color)';
    elements.errorMessage.style.backgroundColor = 'rgba(16, 163, 127, 0.1)';
    elements.errorMessage.style.display = 'block';

    setTimeout(() => {
        elements.errorMessage.style.display = 'none';
    }, 3000);
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return String(text).replace(/[&<>"']/g, m => map[m]);
}

// ===== TEXTAREA AUTO-RESIZE =====
elements.messageInput.addEventListener('input', function () {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
});

console.log('✓ All event listeners attached');
