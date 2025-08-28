/**
 * PDF Data Extractor - Main Application JavaScript
 * Handles file upload, extraction requests, and result display.
 */

// API base URL
const API_BASE = '/api/pdf';

// Application state
const state = {
    uploadedFile: null,
    filepath: null,
    selectedOptions: new Set(['all']),
    extractionResults: null
};

// DOM Elements
const elements = {
    uploadArea: document.getElementById('uploadArea'),
    fileInput: document.getElementById('fileInput'),
    browseBtn: document.getElementById('browseBtn'),
    fileInfo: document.getElementById('fileInfo'),
    fileName: document.getElementById('fileName'),
    fileSize: document.getElementById('fileSize'),
    removeFile: document.getElementById('removeFile'),
    optionsSection: document.getElementById('optionsSection'),
    extractBtn: document.getElementById('extractBtn'),
    resultsSection: document.getElementById('resultsSection'),
    loadingOverlay: document.getElementById('loadingOverlay'),
    textContent: document.getElementById('textContent'),
    tablesContent: document.getElementById('tablesContent'),
    metadataContent: document.getElementById('metadataContent')
};

/**
 * Initialize the application.
 */
function init() {
    setupEventListeners();
}

/**
 * Set up event listeners for UI interactions.
 */
function setupEventListeners() {
    // Browse button click
    elements.browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        elements.fileInput.click();
    });
    
    // Upload area click
    elements.uploadArea.addEventListener('click', () => {
        elements.fileInput.click();
    });
    
    // File input change
    elements.fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    elements.uploadArea.addEventListener('dragover', handleDragOver);
    elements.uploadArea.addEventListener('dragleave', handleDragLeave);
    elements.uploadArea.addEventListener('drop', handleDrop);
    
    // Remove file button
    elements.removeFile.addEventListener('click', handleRemoveFile);
    
    // Option cards
    document.querySelectorAll('.option-card').forEach(card => {
        card.addEventListener('click', () => handleOptionSelect(card));
    });
    
    // Extract button
    elements.extractBtn.addEventListener('click', handleExtract);
    
    // Tab navigation
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', () => handleTabClick(tab));
    });
    
    // Export buttons
    document.getElementById('exportJsonBtn').addEventListener('click', exportAsJson);
    document.getElementById('exportCsvBtn').addEventListener('click', exportAsCsv);
    document.getElementById('newExtractBtn').addEventListener('click', resetApp);
    
    // Search functionality
    document.getElementById('searchBtn').addEventListener('click', handleSearch);
    document.getElementById('searchInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSearch();
    });
}

/**
 * Handle file selection from input.
 */
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        processSelectedFile(file);
    }
}

/**
 * Handle dragover event.
 */
function handleDragOver(e) {
    e.preventDefault();
    elements.uploadArea.classList.add('dragover');
}

/**
 * Handle dragleave event.
 */
function handleDragLeave(e) {
    e.preventDefault();
    elements.uploadArea.classList.remove('dragover');
}

/**
 * Handle file drop.
 */
function handleDrop(e) {
    e.preventDefault();
    elements.uploadArea.classList.remove('dragover');
    
    const file = e.dataTransfer.files[0];
    if (file && file.type === 'application/pdf') {
        processSelectedFile(file);
    } else {
        showError('Please select a PDF file.');
    }
}

/**
 * Process the selected file.
 */
async function processSelectedFile(file) {
    if (file.type !== 'application/pdf') {
        showError('Please select a PDF file.');
        return;
    }
    
    state.uploadedFile = file;
    
    // Update UI
    elements.fileName.textContent = file.name;
    elements.fileSize.textContent = formatFileSize(file.size);
    elements.uploadArea.style.display = 'none';
    elements.fileInfo.style.display = 'flex';
    
    // Upload file to server
    await uploadFile(file);
}

/**
 * Upload file to server.
 */
async function uploadFile(file) {
    showLoading(true);
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            state.filepath = result.data.filepath;
            elements.optionsSection.style.display = 'block';
        } else {
            showError(result.error || 'Upload failed');
            handleRemoveFile();
        }
    } catch (error) {
        showError('Failed to upload file. Please try again.');
        handleRemoveFile();
    } finally {
        showLoading(false);
    }
}

/**
 * Handle file removal.
 */
function handleRemoveFile() {
    state.uploadedFile = null;
    state.filepath = null;
    elements.fileInput.value = '';
    elements.uploadArea.style.display = 'block';
    elements.fileInfo.style.display = 'none';
    elements.optionsSection.style.display = 'none';
    elements.resultsSection.style.display = 'none';
}

/**
 * Handle option card selection.
 */
function handleOptionSelect(card) {
    const type = card.dataset.type;
    
    // If 'all' is selected, deselect others
    if (type === 'all') {
        state.selectedOptions.clear();
        state.selectedOptions.add('all');
        document.querySelectorAll('.option-card').forEach(c => {
            c.classList.remove('selected');
        });
        card.classList.add('selected');
    } else {
        // If a specific type is selected, remove 'all'
        state.selectedOptions.delete('all');
        document.querySelector('.option-card[data-type="all"]').classList.remove('selected');
        
        if (card.classList.contains('selected')) {
            card.classList.remove('selected');
            state.selectedOptions.delete(type);
        } else {
            card.classList.add('selected');
            state.selectedOptions.add(type);
        }
        
        // If nothing selected, select 'all'
        if (state.selectedOptions.size === 0) {
            state.selectedOptions.add('all');
            document.querySelector('.option-card[data-type="all"]').classList.add('selected');
        }
    }
}

/**
 * Handle extraction button click.
 */
async function handleExtract() {
    if (!state.filepath) {
        showError('Please upload a file first.');
        return;
    }
    
    showLoading(true);
    
    const options = state.selectedOptions.has('all') 
        ? ['text', 'tables', 'metadata'] 
        : Array.from(state.selectedOptions);
    
    try {
        const results = await Promise.all(options.map(option => extractData(option)));
        
        state.extractionResults = {};
        options.forEach((option, index) => {
            state.extractionResults[option] = results[index];
        });
        
        displayResults();
    } catch (error) {
        showError('Extraction failed. Please try again.');
    } finally {
        showLoading(false);
    }
}

/**
 * Extract data based on type.
 */
async function extractData(type) {
    let endpoint;
    switch (type) {
        case 'text':
            endpoint = '/extract/text';
            break;
        case 'tables':
            endpoint = '/extract/tables';
            break;
        case 'metadata':
            endpoint = '/extract/metadata';
            break;
        default:
            return null;
    }
    
    const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ filepath: state.filepath })
    });
    
    return await response.json();
}

/**
 * Display extraction results.
 */
function displayResults() {
    elements.optionsSection.style.display = 'none';
    elements.resultsSection.style.display = 'block';
    
    // Display text results
    if (state.extractionResults.text) {
        displayTextResults(state.extractionResults.text);
    }
    
    // Display table results
    if (state.extractionResults.tables) {
        displayTableResults(state.extractionResults.tables);
    }
    
    // Display metadata results
    if (state.extractionResults.metadata) {
        displayMetadataResults(state.extractionResults.metadata);
    }
}

/**
 * Display text extraction results.
 */
function displayTextResults(data) {
    if (!data.success) {
        elements.textContent.innerHTML = `<p class="error">Error: ${data.error}</p>`;
        return;
    }
    
    const text = data.full_text || 'No text found in PDF.';
    elements.textContent.textContent = text;
}

/**
 * Display table extraction results.
 */
function displayTableResults(data) {
    if (!data.success) {
        elements.tablesContent.innerHTML = `<p class="error">Error: ${data.error}</p>`;
        return;
    }
    
    if (!data.tables || data.tables.length === 0) {
        elements.tablesContent.innerHTML = '<p>No tables found in PDF.</p>';
        return;
    }
    
    let html = `<p class="summary">Found ${data.total_tables} table(s)</p>`;
    
    data.tables.forEach((table, index) => {
        html += `<div class="table-wrapper">
            <h4>Table ${index + 1} (Page ${table.page_number})</h4>
            <table class="data-table">`;
        
        // Headers
        if (table.headers) {
            html += '<thead><tr>';
            table.headers.forEach(header => {
                html += `<th>${escapeHtml(header)}</th>`;
            });
            html += '</tr></thead>';
        }
        
        // Data rows
        html += '<tbody>';
        (table.data || table.raw_data).forEach(row => {
            html += '<tr>';
            row.forEach(cell => {
                html += `<td>${escapeHtml(cell)}</td>`;
            });
            html += '</tr>';
        });
        html += '</tbody></table></div>';
    });
    
    elements.tablesContent.innerHTML = html;
}

/**
 * Display metadata extraction results.
 */
function displayMetadataResults(data) {
    if (!data.success) {
        elements.metadataContent.innerHTML = `<p class="error">Error: ${data.error}</p>`;
        return;
    }
    
    let html = '<div class="metadata-grid">';
    
    // File info
    html += '<div class="metadata-section"><h4>File Information</h4><dl>';
    for (const [key, value] of Object.entries(data.file_info || {})) {
        html += `<dt>${formatKey(key)}</dt><dd>${escapeHtml(String(value))}</dd>`;
    }
    html += '</dl></div>';
    
    // Document info
    if (data.document_info && Object.keys(data.document_info).length > 0) {
        html += '<div class="metadata-section"><h4>Document Information</h4><dl>';
        for (const [key, value] of Object.entries(data.document_info)) {
            html += `<dt>${formatKey(key)}</dt><dd>${escapeHtml(String(value))}</dd>`;
        }
        html += '</dl></div>';
    }
    
    // Page info
    if (data.page_info) {
        html += `<div class="metadata-section"><h4>Page Information</h4>
            <p>Total Pages: ${data.page_info.total_pages}</p></div>`;
    }
    
    html += '</div>';
    elements.metadataContent.innerHTML = html;
}

/**
 * Handle search within PDF.
 */
async function handleSearch() {
    const query = document.getElementById('searchInput').value.trim();
    
    if (!query) {
        showError('Please enter a search term.');
        return;
    }
    
    if (!state.filepath) {
        showError('Please upload a file first.');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE}/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filepath: state.filepath,
                query: query,
                case_sensitive: false
            })
        });
        
        const result = await response.json();
        displaySearchResults(result, query);
        
        // Switch to search tab
        const searchTab = document.querySelector('.tab[data-tab="search"]');
        handleTabClick(searchTab);
        
    } catch (error) {
        showError('Search failed. Please try again.');
    } finally {
        showLoading(false);
    }
}

/**
 * Display search results.
 */
function displaySearchResults(data, query) {
    const searchResults = document.getElementById('searchResults');
    
    if (!data.success) {
        searchResults.innerHTML = `<p class="error">Error: ${data.error}</p>`;
        return;
    }
    
    if (data.total_matches === 0) {
        searchResults.innerHTML = `<p>No matches found for "${escapeHtml(query)}".</p>`;
        return;
    }
    
    let html = `<div class="search-summary">Found ${data.total_matches} match(es) for "${escapeHtml(query)}"</div>`;
    
    data.matches.forEach(match => {
        html += `<div class="search-result-item">
            <div class="page-number">Page ${match.page_number} (${match.count} match${match.count > 1 ? 'es' : ''})</div>`;
        
        match.contexts.forEach(context => {
            // Highlight the search term
            const highlightedContext = highlightSearchTerm(context, query);
            html += `<div class="context">${highlightedContext}</div>`;
        });
        
        html += '</div>';
    });
    
    searchResults.innerHTML = html;
}

/**
 * Highlight search term in context.
 */
function highlightSearchTerm(text, term) {
    const escapedText = escapeHtml(text);
    const escapedTerm = escapeHtml(term);
    const regex = new RegExp(`(${escapedTerm})`, 'gi');
    return escapedText.replace(regex, '<mark>$1</mark>');
}

/**
 * Handle tab click.
 */
function handleTabClick(tab) {
    const tabId = tab.dataset.tab;
    
    // Update tab states
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    
    // Update tab panes
    document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
    document.getElementById(`${tabId}Tab`).classList.add('active');
}

/**
 * Export results as JSON.
 */
function exportAsJson() {
    if (!state.extractionResults) return;
    
    const blob = new Blob([JSON.stringify(state.extractionResults, null, 2)], {
        type: 'application/json'
    });
    downloadBlob(blob, 'extraction-results.json');
}

/**
 * Export results as CSV.
 */
function exportAsCsv() {
    if (!state.extractionResults) return;
    
    let csv = '';
    
    // Export text
    if (state.extractionResults.text && state.extractionResults.text.full_text) {
        csv += 'TEXT CONTENT\n';
        csv += '"' + state.extractionResults.text.full_text.replace(/"/g, '""') + '"\n\n';
    }
    
    // Export tables
    if (state.extractionResults.tables && state.extractionResults.tables.tables) {
        state.extractionResults.tables.tables.forEach((table, index) => {
            csv += `TABLE ${index + 1}\n`;
            table.raw_data.forEach(row => {
                csv += row.map(cell => '"' + String(cell).replace(/"/g, '""') + '"').join(',') + '\n';
            });
            csv += '\n';
        });
    }
    
    const blob = new Blob([csv], { type: 'text/csv' });
    downloadBlob(blob, 'extraction-results.csv');
}

/**
 * Download blob as file.
 */
function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

/**
 * Reset the application.
 */
function resetApp() {
    handleRemoveFile();
    state.extractionResults = null;
    state.selectedOptions = new Set(['all']);
    
    // Reset option cards
    document.querySelectorAll('.option-card').forEach(card => {
        card.classList.remove('selected');
    });
    document.querySelector('.option-card[data-type="all"]').classList.add('selected');
}

/**
 * Show/hide loading overlay.
 */
function showLoading(show) {
    elements.loadingOverlay.style.display = show ? 'flex' : 'none';
}

/**
 * Show error message.
 */
function showError(message) {
    alert(message); // Could be replaced with a nicer notification system
}

/**
 * Format file size.
 */
function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
}

/**
 * Format key for display.
 */
function formatKey(key) {
    return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

/**
 * Escape HTML to prevent XSS.
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', init);
