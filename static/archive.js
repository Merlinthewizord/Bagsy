// Archive Page JavaScript

let currentPage = 1;
let currentSort = 'recent';
let currentSearch = '';
const itemsPerPage = 20;

const conversationList = document.getElementById('conversationList');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const sortSelect = document.getElementById('sortSelect');
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
const pageInfo = document.getElementById('pageInfo');

// Load conversations
async function loadConversations() {
    conversationList.innerHTML = '<div class="loading">Loading sacred teachings...</div>';

    try {
        const params = new URLSearchParams({
            limit: itemsPerPage,
            offset: (currentPage - 1) * itemsPerPage,
            sort_by: currentSort
        });

        let url = '/api/conversations';
        if (currentSearch) {
            url = `/api/conversations/search?query=${encodeURIComponent(currentSearch)}`;
        } else {
            url = `/api/conversations?${params}`;
        }

        const response = await fetch(url);
        if (!response.ok) {
            throw new Error('Failed to load conversations');
        }

        const data = await response.json();
        displayConversations(data.conversations || data);

        // Update pagination
        updatePagination(data.has_more);

    } catch (error) {
        conversationList.innerHTML = `
            <div class="message system-message">
                <div class="message-content">Error loading conversations: ${error.message}</div>
            </div>
        `;
    }
}

// Display conversations
function displayConversations(conversations) {
    if (!conversations || conversations.length === 0) {
        conversationList.innerHTML = `
            <div class="message system-message">
                <div class="message-content">No conversations found. Be the first to seek wisdom from Lord Fishnu!</div>
            </div>
        `;
        return;
    }

    conversationList.innerHTML = '';

    conversations.forEach(conv => {
        const item = document.createElement('div');
        item.className = 'conversation-item';
        item.onclick = () => window.location.href = `/conversation/${conv.id}`;

        const title = conv.title || `Divine Conversation #${conv.id}`;
        const date = new Date(conv.created_at).toLocaleString();

        item.innerHTML = `
            <div class="conversation-title">${escapeHtml(title)}</div>
            <div class="conversation-meta">
                <span>📅 ${date}</span>
                <span>💬 ${conv.message_count || 0} messages</span>
                <span>👁️ ${conv.views || 0} views</span>
                <span>❤️ ${conv.likes || 0} likes</span>
            </div>
        `;

        conversationList.appendChild(item);
    });
}

// Update pagination
function updatePagination(hasMore) {
    pageInfo.textContent = `Page ${currentPage}`;
    prevBtn.disabled = currentPage === 1;
    nextBtn.disabled = !hasMore;
}

// Search conversations
function searchConversations() {
    currentSearch = searchInput.value.trim();
    currentPage = 1;
    loadConversations();
}

// Change sort
function changeSort() {
    currentSort = sortSelect.value;
    currentPage = 1;
    loadConversations();
}

// Previous page
function previousPage() {
    if (currentPage > 1) {
        currentPage--;
        loadConversations();
    }
}

// Next page
function nextPage() {
    currentPage++;
    loadConversations();
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Event listeners
searchBtn.addEventListener('click', searchConversations);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        searchConversations();
    }
});
sortSelect.addEventListener('change', changeSort);
prevBtn.addEventListener('click', previousPage);
nextBtn.addEventListener('click', nextPage);

// Load conversations on page load
loadConversations();
