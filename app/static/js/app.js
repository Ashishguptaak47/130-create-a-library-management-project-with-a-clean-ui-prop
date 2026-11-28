function toggleModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.toggle('hidden');
    }
}

function openBorrowModal(bookId, bookTitle) {
    const idField = document.getElementById('borrowModalBookId');
    const titleField = document.getElementById('borrowModalBookTitle');
    if (idField && titleField) {
        idField.value = bookId;
        titleField.innerText = `Borrowing: "${bookTitle}"`;
        toggleModal('borrowModal');
    }
}

// Close modal when clicking outside contents
window.addEventListener('click', function(event) {
    ['addBookModal', 'borrowModal', 'addMemberModal'].forEach(id => {
        const modal = document.getElementById(id);
        if (modal && event.target === modal) {
            modal.classList.add('hidden');
        }
    });
});
