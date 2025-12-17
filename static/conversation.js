// Conversation Detail Page JavaScript

const likeBtn = document.getElementById('likeBtn');
const shareBtn = document.getElementById('shareBtn');

// Generate a unique session ID for the browser
const userId = localStorage.getItem('userId') || (() => {
    const id = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('userId', id);
    return id;
})();

// Like conversation
async function likeConversation() {
    const conversationId = likeBtn.dataset.conversationId;

    try {
        const response = await fetch(`/api/conversations/${conversationId}/like`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ user_id: userId })
        });

        if (!response.ok) {
            throw new Error('Failed to like conversation');
        }

        const data = await response.json();

        if (data.liked) {
            likeBtn.textContent = '❤️ Liked!';
            likeBtn.style.color = '#ff0000';
        } else {
            likeBtn.textContent = '❤️ Like';
            likeBtn.style.color = '';
        }

        // Reload page to update like count
        setTimeout(() => window.location.reload(), 500);

    } catch (error) {
        alert('Error: ' + error.message);
    }
}

// Share conversation
function shareConversation() {
    const url = window.location.href;

    if (navigator.share) {
        navigator.share({
            title: document.title,
            text: 'Check out this divine conversation with Lord Fishnu!',
            url: url
        }).catch(() => {
            // Fallback to clipboard
            copyToClipboard(url);
        });
    } else {
        copyToClipboard(url);
    }
}

// Copy to clipboard
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            alert('🔗 Link copied to clipboard!');
        }).catch(() => {
            fallbackCopy(text);
        });
    } else {
        fallbackCopy(text);
    }
}

// Fallback copy method
function fallbackCopy(text) {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    textarea.style.position = 'fixed';
    textarea.style.opacity = '0';
    document.body.appendChild(textarea);
    textarea.select();
    try {
        document.execCommand('copy');
        alert('🔗 Link copied to clipboard!');
    } catch (err) {
        prompt('Copy this link:', text);
    }
    document.body.removeChild(textarea);
}

// Event listeners
if (likeBtn) {
    likeBtn.addEventListener('click', likeConversation);
}

if (shareBtn) {
    shareBtn.addEventListener('click', shareConversation);
}

// Increment view count
const conversationId = likeBtn?.dataset.conversationId;
if (conversationId) {
    fetch(`/api/conversations/${conversationId}/view`, {
        method: 'POST'
    }).catch(() => {});
}
