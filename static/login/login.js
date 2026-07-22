// Lấy các phần tử DOM cần thiết
const signUpButton = document.getElementById('signUp'); // Nút chuyển sang form đăng ký
const signInButton = document.getElementById('signIn'); // Nút chuyển sang form đăng nhập
const container = document.getElementById('container'); // Container chứa cả hai form

// Thêm sự kiện click cho nút đăng ký để chuyển sang panel đăng ký
if (signUpButton) {
  signUpButton.addEventListener('click', () => {
    container.classList.add("right-panel-active"); // Thêm class để kích hoạt hiệu ứng trượt
  });
}

// Thêm sự kiện click cho nút đăng nhập để chuyển sang panel đăng nhập
if (signInButton) {
  signInButton.addEventListener('click', () => {
    container.classList.remove("right-panel-active"); // Bỏ class để quay lại panel đăng nhập
  });
}

// ===== Kiểm tra form đăng ký =====
const registerForm = document.getElementById("registerForm"); // Form đăng ký
const errorMessage = document.getElementById("errorMessage"); // Phần tử hiển thị lỗi

// Thêm sự kiện submit cho form đăng ký
registerForm.addEventListener("submit", function(event) {
    // Lấy giá trị từ các trường input và loại bỏ khoảng trắng
    const name = document.getElementById("name-checkup").value.trim();
    const email = document.getElementById("email-checkup").value.trim();
    const pass = document.getElementById("password").value.trim();
    const confirmPass = document.getElementById("confirmPassword").value.trim();
    const role = document.getElementById("role-signup").value.trim();

    // Kiểm tra các trường có bị rỗng không
    if (!name || !email || !pass || !confirmPass || !role) {
        event.preventDefault(); // Ngăn form submit
        errorMessage.style.display = "block"; // Hiển thị thông báo lỗi
        errorMessage.innerText = "Vui lòng nhập đủ thông tin !!!";
        return; // Dừng thực thi
    }

    // Kiểm tra mật khẩu có trùng khớp không
    if (pass !== confirmPass) {
        event.preventDefault(); // Ngăn form submit
        errorMessage.style.display = "block"; // Hiển thị thông báo lỗi
        errorMessage.innerText = "Mật khẩu không trùng khớp!!!";
    } else {
        errorMessage.style.display = "none"; // Ẩn thông báo lỗi nếu hợp lệ
    }
});

// Thêm kiểm tra cho form đăng nhập
const signInForm = document.querySelector('.sign-in-container form'); // Form đăng nhập
const errorMessageSignIn = document.getElementById("errorMessageSignIn"); // Phần tử hiển thị lỗi cho đăng nhập

signInForm.addEventListener("submit", function(event) {
    // Lấy giá trị từ các trường input
    const email = document.getElementById("email-login").value.trim();
    const pass = document.getElementById("password-login").value.trim();

    // Kiểm tra các trường có bị rỗng không
    if (!email || !pass) {
        event.preventDefault(); // Ngăn form submit
        errorMessageSignIn.style.display = "block"; // Hiển thị thông báo lỗi
        errorMessageSignIn.innerText = "Vui lòng nhập đủ thông tin !!!";
    } else {
        errorMessageSignIn.style.display = "none"; // Ẩn thông báo lỗi nếu hợp lệ
    }
});
