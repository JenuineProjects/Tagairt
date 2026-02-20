/* Tagairt - Reference Formatter JavaScript */

// ========== Field Visibility ==========

/**
 * All possible dynamic field IDs. These match the keys in SOURCE_TYPE_FIELDS
 * plus 'authors', 'editors', 'year', 'title' which are always-present for most types.
 */
const ALL_FIELDS = [
    'authors', 'editors', 'year', 'title', 'chapter_title', 'edition',
    'publisher', 'place_of_publication', 'journal_name', 'volume', 'issue',
    'page_range', 'doi', 'month', 'conference_name', 'conference_location', 'conference_date',
    'url', 'accessed_date', 'thesis_type', 'institution', 'platform',
    'post_date', 'channel', 'publication_name', 'day_month',
    'dataset_version', 'distributor'
];

function updateFieldVisibility(prefix, sourceType) {
    const fields = SOURCE_TYPE_FIELDS[sourceType] || [];

    ALL_FIELDS.forEach(function(fieldName) {
        const el = document.getElementById(prefix + fieldName);
        if (el) {
            if (fields.indexOf(fieldName) !== -1) {
                el.classList.add('visible');
            } else {
                el.classList.remove('visible');
            }
        }
    });
}

// Single reference page: update fields when source type changes
document.addEventListener('DOMContentLoaded', function() {
    const sourceTypeSelect = document.getElementById('source_type');
    if (sourceTypeSelect) {
        sourceTypeSelect.addEventListener('change', function() {
            updateFieldVisibility('field-', this.value);
        });
        // Initial visibility on page load
        updateFieldVisibility('field-', sourceTypeSelect.value);
    }
});

// ========== Author/Editor Rows ==========

function addAuthor() {
    const list = document.getElementById('authors-list');
    const count = list.querySelectorAll('.author-row').length;
    const row = document.createElement('div');
    row.className = 'author-row';
    row.innerHTML =
        '<input type="text" name="author_surname[]" placeholder="Surname">' +
        '<input type="text" name="author_initials[]" placeholder="Initials (e.g. J.A.)">' +
        '<label class="corporate-label"><input type="checkbox" name="author_corporate[]" value="' + count + '"> Corporate</label>' +
        '<button type="button" class="btn-remove" onclick="this.parentElement.remove()">&times;</button>';
    list.appendChild(row);
}

function addEditor() {
    const list = document.getElementById('editors-list');
    const row = document.createElement('div');
    row.className = 'editor-row';
    row.innerHTML =
        '<input type="text" name="editor_surname[]" placeholder="Surname">' +
        '<input type="text" name="editor_initials[]" placeholder="Initials (e.g. J.A.)">' +
        '<button type="button" class="btn-remove" onclick="this.parentElement.remove()">&times;</button>';
    list.appendChild(row);
}

// ========== Copy to Clipboard ==========

function copyToClipboard(elementId) {
    const el = document.getElementById(elementId);
    const text = el.innerText || el.textContent;
    navigator.clipboard.writeText(text).then(function() {
        showToast('Copied to clipboard!');
    }).catch(function() {
        // Fallback
        const range = document.createRange();
        range.selectNodeContents(el);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        document.execCommand('copy');
        sel.removeAllRanges();
        showToast('Copied to clipboard!');
    });
}

function showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(function() {
        toast.remove();
    }, 2000);
}

// ========== Batch Processing ==========

var batchReferences = [];

function showAddForm() {
    document.getElementById('add-modal').style.display = 'flex';
    updateModalFields();
}

function closeModal() {
    document.getElementById('add-modal').style.display = 'none';
    clearModalForm();
}

function updateModalFields() {
    var select = document.getElementById('modal-source-type');
    if (select) {
        updateFieldVisibility('modal-field-', select.value);
    }
}

function addModalAuthor() {
    var list = document.getElementById('modal-authors-list');
    var row = document.createElement('div');
    row.className = 'author-row';
    row.innerHTML =
        '<input type="text" class="modal-author-surname" placeholder="Surname">' +
        '<input type="text" class="modal-author-initials" placeholder="Initials">' +
        '<label class="corporate-label"><input type="checkbox" class="modal-author-corporate"> Corporate</label>' +
        '<button type="button" class="btn-remove" onclick="this.parentElement.remove()">&times;</button>';
    list.appendChild(row);
}

function addModalEditor() {
    var list = document.getElementById('modal-editors-list');
    var row = document.createElement('div');
    row.className = 'editor-row';
    row.innerHTML =
        '<input type="text" class="modal-editor-surname" placeholder="Surname">' +
        '<input type="text" class="modal-editor-initials" placeholder="Initials">' +
        '<button type="button" class="btn-remove" onclick="this.parentElement.remove()">&times;</button>';
    list.appendChild(row);
}

function getModalValue(id) {
    var el = document.getElementById('modal-' + id);
    return el ? el.value.trim() : '';
}

function addToBatch() {
    var sourceType = document.getElementById('modal-source-type').value;

    // Collect authors
    var authors = [];
    var surnames = document.querySelectorAll('#modal-authors-list .modal-author-surname');
    var initials = document.querySelectorAll('#modal-authors-list .modal-author-initials');
    var corporates = document.querySelectorAll('#modal-authors-list .modal-author-corporate');

    for (var i = 0; i < surnames.length; i++) {
        if (surnames[i].value.trim()) {
            authors.push({
                surname: surnames[i].value.trim(),
                initials: initials[i] ? initials[i].value.trim() : '',
                is_corporate: corporates[i] ? corporates[i].checked : false
            });
        }
    }

    // Collect editors
    var editors = [];
    var edSurnames = document.querySelectorAll('#modal-editors-list .modal-editor-surname');
    var edInitials = document.querySelectorAll('#modal-editors-list .modal-editor-initials');

    for (var j = 0; j < edSurnames.length; j++) {
        if (edSurnames[j].value.trim()) {
            editors.push({
                surname: edSurnames[j].value.trim(),
                initials: edInitials[j] ? edInitials[j].value.trim() : ''
            });
        }
    }

    var ref = {
        source_type: sourceType,
        authors: authors,
        editors: editors,
        year: getModalValue('year'),
        title: getModalValue('title'),
        chapter_title: getModalValue('chapter_title') || undefined,
        edition: getModalValue('edition') || undefined,
        publisher: getModalValue('publisher') || undefined,
        place_of_publication: getModalValue('place_of_publication') || undefined,
        journal_name: getModalValue('journal_name') || undefined,
        volume: getModalValue('volume') || undefined,
        issue: getModalValue('issue') || undefined,
        page_range: getModalValue('page_range') || undefined,
        doi: getModalValue('doi') || undefined,
        month: getModalValue('month') || undefined,
        conference_name: getModalValue('conference_name') || undefined,
        conference_location: getModalValue('conference_location') || undefined,
        conference_date: getModalValue('conference_date') || undefined,
        url: getModalValue('url') || undefined,
        accessed_date: getModalValue('accessed_date') || undefined,
        thesis_type: getModalValue('thesis_type') || undefined,
        institution: getModalValue('institution') || undefined,
        platform: getModalValue('platform') || undefined,
        post_date: getModalValue('post_date') || undefined,
        channel: getModalValue('channel') || undefined,
        publication_name: getModalValue('publication_name') || undefined,
        day_month: getModalValue('day_month') || undefined,
        dataset_version: getModalValue('dataset_version') || undefined,
        distributor: getModalValue('distributor') || undefined
    };

    // Remove undefined keys
    Object.keys(ref).forEach(function(key) {
        if (ref[key] === undefined) delete ref[key];
    });

    batchReferences.push(ref);
    renderReferencesList();
    closeModal();
}

function removeFromBatch(index) {
    batchReferences.splice(index, 1);
    renderReferencesList();
}

function renderReferencesList() {
    var list = document.getElementById('references-list');
    var emptyMsg = document.getElementById('empty-message');
    var formatBtn = document.getElementById('format-all-btn');

    if (batchReferences.length === 0) {
        list.innerHTML = '<p class="empty-message" id="empty-message">No references added yet. Click "Add Reference" to start.</p>';
        formatBtn.disabled = true;
        return;
    }

    formatBtn.disabled = false;
    var html = '';
    for (var i = 0; i < batchReferences.length; i++) {
        var r = batchReferences[i];
        var authorName = '';
        if (r.authors && r.authors.length > 0) {
            authorName = r.authors[0].surname;
            if (r.authors.length > 1) authorName += ' et al.';
        }
        html += '<div class="ref-item">' +
            '<div class="ref-item-info">' +
            '<div class="ref-item-type">' + r.source_type.replace(/_/g, ' ') + '</div>' +
            '<div class="ref-item-title">' + (r.title || 'Untitled') + '</div>' +
            '<div class="ref-item-author">' + authorName + (r.year ? ' (' + r.year + ')' : '') + '</div>' +
            '</div>' +
            '<button class="btn-remove" onclick="removeFromBatch(' + i + ')">Remove</button>' +
            '</div>';
    }
    list.innerHTML = html;
}

function formatAll() {
    var fmt = document.getElementById('batch-format').value;
    var payload = {
        format_style: fmt,
        references: batchReferences
    };

    fetch('/api/batch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(function(response) { return response.json(); })
    .then(function(data) {
        var output = document.getElementById('batch-output');
        var resultsDiv = document.getElementById('batch-results');

        if (data.errors && data.errors.length > 0) {
            var errorHtml = '<div class="error-box"><strong>Some references had errors:</strong><ul>';
            data.errors.forEach(function(err) {
                errorHtml += '<li>Reference ' + (err.index + 1) + ': ' + err.errors.join(', ') + '</li>';
            });
            errorHtml += '</ul></div>';
            output.innerHTML = errorHtml;
        } else {
            output.innerHTML = '';
        }

        if (data.results && data.results.length > 0) {
            var html = '';
            data.results.forEach(function(r, i) {
                html += '<div style="margin-bottom: 16px;">';
                html += '<div>' + r.formatted + '</div>';
                html += '<div style="color: #64748b; font-size: 0.8rem; margin-top: 4px;">In-text: ' + r.inline + '</div>';
                html += '</div>';
            });
            output.innerHTML += html;
        }

        resultsDiv.style.display = 'block';
        resultsDiv.scrollIntoView({ behavior: 'smooth' });
    })
    .catch(function(err) {
        showToast('Error formatting references');
    });
}

function clearModalForm() {
    var form = document.getElementById('batch-add-form');
    if (!form) return;

    // Clear all text inputs
    var inputs = form.querySelectorAll('input[type="text"]');
    inputs.forEach(function(input) { input.value = ''; });

    // Reset selects
    var selects = form.querySelectorAll('select');
    selects.forEach(function(sel) { sel.selectedIndex = 0; });

    // Uncheck checkboxes
    var checks = form.querySelectorAll('input[type="checkbox"]');
    checks.forEach(function(cb) { cb.checked = false; });

    // Reset author/editor lists to single row
    var authorsList = document.getElementById('modal-authors-list');
    if (authorsList) {
        authorsList.innerHTML =
            '<div class="author-row">' +
            '<input type="text" class="modal-author-surname" placeholder="Surname">' +
            '<input type="text" class="modal-author-initials" placeholder="Initials">' +
            '<label class="corporate-label"><input type="checkbox" class="modal-author-corporate"> Corporate</label>' +
            '</div>';
    }

    var editorsList = document.getElementById('modal-editors-list');
    if (editorsList) {
        editorsList.innerHTML =
            '<div class="editor-row">' +
            '<input type="text" class="modal-editor-surname" placeholder="Surname">' +
            '<input type="text" class="modal-editor-initials" placeholder="Initials">' +
            '</div>';
    }
}
