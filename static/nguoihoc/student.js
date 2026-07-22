// Mở popup tạo lớp
document.getElementById("createTopicBtn").onclick = () => {
    document.getElementById("popup").style.display = "flex";
};

// Đóng popup
document.getElementById("closePopup").onclick = () => {
    document.getElementById("popup").style.display = "none";
};

// Thêm chủ đề mới
document.getElementById("addTopicBtn").onclick = async () => {
    let name = document.getElementById("topicname").value;

    if (name.trim() === "") {
        alert("Vui lòng nhập tên chủ đề!");
        return;
    }

    try {
        // Gửi POST request tới backend
        const response = await fetch('/student/add_topic', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                ten_chude: name,
                cap_do: 'Sơ cấp'
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Thêm card mới vào danh sách
            let classList = document.querySelector(".topic-list");
            let newCard = document.createElement("div");
            newCard.classList.add("topic-card");
            newCard.innerHTML = `
                <h3>${data.ten_chude}</h3>
                <p>${data.so_tu} từ vựng</p>
                <a href="/student/chude/${data.chude_id}"><button class="btn-view">Quản lý chủ đề</button></a>
                <button class="btn-delete" onclick="deleteTopicConfirm(${data.chude_id})">Xóa chủ đề</button>
            `;
            classList.appendChild(newCard);

            document.getElementById("popup").style.display = "none";
            document.getElementById("topicname").value = "";
            alert(data.message);
        } else {
            alert(`Lỗi: ${data.error}`);
        }
    } catch (error) {
        console.error('Error:', error);
        alert("Lỗi khi tạo chủ đề: " + error.message);
    }
};

// Xóa chủ đề (placeholder - có thể implement sau)
function deleteTopicConfirm(chudeId) {
    if (confirm("Bạn có chắc chắn muốn xóa chủ đề này?")) {
        // TODO: Implement delete API call
        alert("Xóa chủ đề (chưa implement)");
    }
}
// Hiệu ứng scroll mượt
window.scrollTo({
    top: 0,
    behavior: "smooth"
});

// Hiệu ứng click thẻ flashcard
document.querySelectorAll(".flashcard").forEach(card => {
    card.addEventListener("click", () => {
        alert("Chức năng xem bộ thẻ sẽ được phát triển!");
    });
});
