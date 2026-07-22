# Danh sách công việc (TODO List)

## 1. Chức năng Xác thực (Authentication)
- [x] **Đăng ký (`/register`)**:
  - [x] Validate form (username, email, password, confirm).
  - [x] Kiểm tra email tồn tại.
  - [x] Hash mật khẩu.
  - [x] Lưu user vào database.
- [x] **Đăng nhập (`/login`)**:
  - [x] Xác thực email/password.
  - [x] Lưu session (`ma_user`, `role`, `username`, `email`).
  - [x] Cập nhật trạng thái `online`.
  - [x] Phân quyền chuyển hướng (Admin/Student).
- [x] **Quên mật khẩu**:
  - [x] Gửi email chứa token reset.
  - [x] Xác thực token và đổi mật khẩu.
- [x] **Đăng xuất**: Xóa session, cập nhật `offline`.

## 2. Chức năng Admin (Quản trị viên)
- [x] **Dashboard**: Thống kê tổng quan.
- [x] **Quản lý Người dùng**:
  - [x] Hiển thị danh sách user.
  - [x] Tìm kiếm user (`search_user`).
  - [x] Xóa user (`delete_user`).
  - [ ] *TODO: Chỉnh sửa thông tin user.*
- [x] **Quản lý Chủ đề & Từ vựng**:
  - [x] Hiển thị danh sách chủ đề hệ thống.
  - [x] Tạo chủ đề mới (`admin_create_topic`).
  - [x] Thêm từ vựng cho chủ đề (`add_vocab_to_topic`).
  - [x] Tìm kiếm chủ đề.
  - [x] Xóa chủ đề.
  - [ ] *TODO: Chỉnh sửa chủ đề/từ vựng.*
- [x] **Quản lý Bài kiểm tra**:
  - [x] Hiển thị danh sách bài kiểm tra.
  - [x] Tìm kiếm bài kiểm tra.
  - [x] Xóa bài kiểm tra.
  - [ ] *TODO: Tạo bài kiểm tra mới (Admin).*

## 3. Chức năng User (Học viên)
- [x] **Trang cá nhân (`/student`)**:
  - [x] Hiển thị chủ đề gợi ý.
  - [x] Hiển thị chủ đề của tôi.
  - [x] Lịch sử điểm số.
- [x] **Quản lý Chủ đề cá nhân**:
  - [x] Tạo chủ đề riêng (`student_create_topic`).
  - [x] Thêm từ vựng vào chủ đề (`student_save_vocab_to_topic`).
  - [x] Xem chi tiết chủ đề.
- [x] **Học tập & Ôn luyện**:
  - [x] Học Flashcard.
  - [x] Làm Quiz (Trắc nghiệm ôn tập).
  - [x] Lưu kết quả luyện tập.
- [x] **Thi/Kiểm tra**:
  - [x] Làm bài kiểm tra (`take_test`).
  - [x] Nộp bài và xem điểm (`submit_test_result`).

## 4. Cải thiện hệ thống (System Improvements)
- [ ] **Bảo mật**: Thêm Decorator kiểm tra quyền (ví dụ `@login_required`) cho các route quan trọng thay vì kiểm tra thủ công trong hàm.
- [ ] **Phân trang (Pagination)**: Thêm phân trang cho danh sách User, Chủ đề, Từ vựng.
- [ ] **Validation**: Kiểm tra dữ liệu đầu vào chặt chẽ hơn (ví dụ: độ dài mật khẩu, định dạng email).
