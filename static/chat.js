// Chat Interface JavaScript

let currentConversationId = null;
let messages = [];

const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const newChatBtn = document.getElementById('newChatBtn');
const saveBtn = document.getElementById('saveBtn');

// Generate a unique session ID for the browser
const userId = localStorage.getItem('userId') || (() => {
    const id = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('userId', id);
    return id;
})();

// Send message
async function sendMessage() {
    const content = userInput.value.trim();
    if (!content) return;

    // Disable input while processing
    userInput.disabled = true;
    sendBtn.disabled = true;

    // Add user message to UI
    addMessageToUI('user', content);
    messages.push({ role: 'user', content });

    // Clear input
    userInput.value = '';

    // Show typing indicator
    const typingId = addTypingIndicator();

    try {
        // Send to API
        const response = await fetch('/v1/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                messages: messages,
                user_id: userId,
                use_memory: true,
                conversation_id: currentConversationId
            })
        });

        if (!response.ok) {
            throw new Error('Failed to get response from Lord Fishnu');
        }

        const data = await response.json();

        // Remove typing indicator
        removeTypingIndicator(typingId);

        // Add assistant response
        addMessageToUI('assistant', data.content);
        messages.push({ role: 'assistant', content: data.content });

        // Update conversation ID if returned
        if (data.conversation_id) {
            currentConversationId = data.conversation_id;
        }

    } catch (error) {
        removeTypingIndicator(typingId);
        addMessageToUI('system', `Error: ${error.message}`);
    } finally {
        // Re-enable input
        userInput.disabled = false;
        sendBtn.disabled = false;
        userInput.focus();
    }
}

// Add message to UI
function addMessageToUI(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}-message`;

    const headerText = role === 'user' ? '👤 SEEKER' :
                      role === 'assistant' ? '🐔🚬🐟 LORD FISHNU' :
                      '⚡ SYSTEM';

    messageDiv.innerHTML = `
        <div class="message-header">${headerText}</div>
        <div class="message-content">${escapeHtml(content)}</div>
        <div class="message-time">${new Date().toLocaleString()}</div>
    `;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Add typing indicator
function addTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant-message typing-indicator';
    typingDiv.id = 'typing-' + Date.now();
    typingDiv.innerHTML = `
        <div class="message-header">🐔🚬🐟 LORD FISHNU</div>
        <div class="message-content">Channeling divine wisdom...</div>
    `;
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return typingDiv.id;
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const typingDiv = document.getElementById(id);
    if (typingDiv) {
        typingDiv.remove();
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// New conversation
function newConversation() {
    if (confirm('Start a new conversation? Current conversation will be saved.')) {
        messages = [];
        currentConversationId = null;
        chatMessages.innerHTML = `
            <div class="message system-message">
                <div class="message-header">⚡ SYSTEM</div>
                <div class="message-content">
                    New conversation started. Lord Fishnu awaits your questions.
                </div>
            </div>
        `;
        userInput.focus();
    }
}

// Save conversation
async function saveConversation() {
    if (!currentConversationId) {
        alert('No conversation to save yet. Start chatting with Lord Fishnu first!');
        return;
    }

    const title = prompt('Enter a title for this divine conversation:');
    if (!title) return;

    try {
        const response = await fetch(`/api/conversations/${currentConversationId}/title`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ title })
        });

        if (response.ok) {
            alert('💾 Conversation saved to the archive!');
        } else {
            throw new Error('Failed to save');
        }
    } catch (error) {
        alert('Error saving conversation: ' + error.message);
    }
}

// Event listeners
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});
newChatBtn.addEventListener('click', newConversation);
saveBtn.addEventListener('click', saveConversation);

// Focus input on load
userInput.focus();
