// Chuyển nội dung khi click menu
const menuItems = document.querySelectorAll('.sidebar li');
const sections = document.querySelectorAll('.content-section');

menuItems.forEach(item => {
    item.addEventListener('click', () => {
        // Remove active classes
        menuItems.forEach(i => i.classList.remove('active'));
        sections.forEach(s => s.classList.remove('active'));

        // Add active
        item.classList.add('active');
        const sectionId = item.getAttribute('data-section');
        document.getElementById(sectionId).classList.add('active');
    });
});

// Toggle sidebar
function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('collapsed');
}

function confirmLogout() {
    if (confirm("Bạn có chắc chắn muốn đăng xuất?")) {
        window.location = "{{ url_for('logout') }}";
    }
    return false;
}

// Thêm thẻ từ vựng mới
let cardCount = 0;

function addNewCard() {
    cardCount++;
    const container = document.getElementById('vocabContainer');
    const card = document.createElement('div');
    card.classList.add('flashcard-group');
    card.innerHTML = `
        <div class="card-header">
            <span class="card-number">${cardCount}</span>
            <div class="card-actions">
                <span class="action-icon" onclick="deleteCard(this)">✕</span>
            </div>
        </div>
        <div class="card-content">
            <div class="input-field term-field">
                <input type="text" name="term_${cardCount}" placeholder="THUẬT NGỮ" required>
            </div>
            <div class="input-field definition-field">
                <input type="text" name="definition_${cardCount}" placeholder="ĐỊNH NGHĨA" required>
            </div>
            <div class="input-field example-field">
                <input type="text" name="example_${cardCount}" placeholder="VÍ DỤ (tùy chọn)">
            </div>
            <div class="image-upload">
                <div class="image-icon"></div>
                <span class="image-text">Hình ảnh (tùy chọn)</span>
            </div>
            
        </div>
    `;
    container.appendChild(card);
}

function deleteCard(element) {
    element.closest('.flashcard-group').remove();
}

// Thêm 2 thẻ mặc định khi trang tải
window.addEventListener('load', function() {
    addNewCard();
    addNewCard();
});