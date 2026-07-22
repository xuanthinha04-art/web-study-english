from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer


app = Flask(__name__)
app.secret_key = "doan-thuc-tap"

# CẤU HÌNH FLASK-MAIL (Sử dụng Gmail)
app.config['MAIL_SERVER'] = 'smtp@gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'  # <-- THAY BẰNG EMAIL CỦA BẠN
app.config['MAIL_PASSWORD'] = 'your_app_password'    # <-- THAY BẰNG MẬT KHẨU ỨNG DỤNG
app.config['MAIL_DEFAULT_SENDER'] = ('StudyEnglish', app.config['MAIL_USERNAME'])
mail = Mail(app)
# KẾT NỐI DATABASE

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="hoctuvunganh",
)
cursor = db.cursor(dictionary=True)

# TRANG CHỦ

@app.route('/')
def home():
    return render_template('trangchu.html')

# TRANG LOGIN / REGISTER

@app.route('/auth')
def auth():
    return render_template('login/login.html')

# ĐĂNG KÝ

@app.route('/register', methods=['POST'])
def register():

    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    role = request.form['role']
    confirm = request.form['confirmPassword']

    # Kiểm tra nhập lại mật khẩu
    if password != confirm:
        flash("Mật khẩu nhập lại không trùng!", "register_error")
        return redirect(url_for('auth'))

    cursor.execute("SELECT * FROM user WHERE email=%s", (email,))
    existing = cursor.fetchone()

    if existing:
        flash("Email đã tồn tại!", "register_error")
        return redirect(url_for("auth"))

    hashed_pass = generate_password_hash(password)

    sql = """
        INSERT INTO user (ten_user, email, pass, ma_role, ngay_dk)
        VALUES (%s, %s, %s, %s, NOW())
    """
    cursor.execute(sql, (username, email, hashed_pass, role))
    db.commit()

    flash("Đăng ký thành công!", "success")
    return redirect(url_for("auth"))

# ĐĂNG NHẬP

@app.route('/login', methods=['POST'])
def login():

    email = request.form['email']
    password = request.form['password']

    cursor.execute(
        """
        SELECT u.*, r.ten_role 
        FROM user u
        JOIN role r ON u.ma_role = r.ma_role
        WHERE email=%s
        """,
        (email,)
    )
    user = cursor.fetchone()

    if user and check_password_hash(user['pass'], password):

        session["user"] = user["email"]
        session["role"] = user["ten_role"]
        session["username"] = user["ten_user"]
        session["ma_user"] = user["ma_user"]

        # Cập nhật trạng thái user thành 'online'
        try:
            cursor.execute(
                "UPDATE user SET trang_thai = 'online' WHERE email=%s",
                (email,)
            )
            db.commit()
            print(f"[INFO] user {email} set to 'online'")
        except Exception as e:
            db.rollback()
            print(f"[ERROR] Failed to update status for {email}: {e}")



    
    # Điều hướng
    flash("Đăng nhập thành công!", "success_user")
    if user["ten_role"] == "Admin":
        return redirect(url_for("admin_page"))

    return redirect(url_for("student_page"))

    flash("Sai thông tin đăng nhập!", "login_error")
    return redirect(url_for("auth"))

# CHỨC NĂNG QUÊN MẬT KHẨU

def generate_reset_token(email):
    """Tạo token reset mật khẩu an toàn."""
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    return serializer.dumps(email, salt='password-reset-salt')

def confirm_reset_token(token, expiration=3600):
    """Xác thực token. Mặc định hết hạn sau 1 giờ."""
    serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    try:
        email = serializer.loads(
            token,
            salt='password-reset-salt',
            max_age=expiration
        )
        return email
    except Exception:
        return None

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    """Route để người dùng yêu cầu link đặt lại mật khẩu."""
    if request.method == 'POST':
        email = request.form.get('email')
        cursor.execute("SELECT * FROM user WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user:
            token = generate_reset_token(email)
            reset_url = url_for('reset_with_token', token=token, _external=True)
            
            # Soạn và gửi email
            msg_title = "Yêu cầu đặt lại mật khẩu - StudyEnglish"
            msg_body = f"""Chào {user['ten_user']},\n\nĐể đặt lại mật khẩu của bạn, vui lòng truy cập liên kết sau:\n\n{reset_url}\n\nLiên kết này sẽ hết hạn sau 1 giờ.\n\nNếu bạn không phải là người yêu cầu, vui lòng bỏ qua email này."""
            
            msg = Message(msg_title, recipients=[email], body=msg_body)
            mail.send(msg)
            
            flash('Một email hướng dẫn đặt lại mật khẩu đã được gửi đến bạn.', 'info')
            return redirect(url_for('auth'))
        else:
            flash('Địa chỉ email không tồn tại trong hệ thống.', 'forgot_error')
            return redirect(url_for('forgot_password'))

    return render_template('login/forgot_password.html')

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_with_token(token):
    """Route để xử lý việc đặt lại mật khẩu với token."""
    email = confirm_reset_token(token)
    if email is None:
        flash('Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn.', 'error_forgot')
        return redirect(url_for('auth'))

    if request.method == 'POST':
        password = request.form.get('password')
        hashed_pass = generate_password_hash(password)
        
        cursor.execute("UPDATE user SET pass = %s WHERE email = %s", (hashed_pass, email))
        db.commit()

        flash('Mật khẩu của bạn đã được cập nhật thành công! Vui lòng đăng nhập lại.', 'success_forgot')
        return redirect(url_for('auth'))

    return render_template('login/reset_with_token.html', token=token)



# TRANG ADMIN

@app.route('/admin')
def admin_page():
    """Hiển thị trang quản trị Admin"""
    # Lấy danh sách user
    cursor.execute("""
        SELECT u.ma_user, u.ten_user, u.email, u.trang_thai, u.ngay_dk,
               r.ten_role
        FROM user u
        JOIN role r ON u.ma_role = r.ma_role
        ORDER BY u.ma_user DESC
    """)
    users = cursor.fetchall()

    # Lấy Bộ Từ Vựng
    cursor.execute("""
        SELECT 
            c.ma_chude,
            c.ten_chude,
            COUNT(t.ma_tu) AS so_tu,
            c.cap_do
        FROM chude c
        LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
        GROUP BY c.ma_chude, c.ten_chude, c.cap_do
        ORDER BY c.ma_chude DESC
    """)
    vocabularies = cursor.fetchall()

    # Lấy danh sách bài kiểm tra (Giống như trên)
    cursor.execute("""
        SELECT 
            k.ma_baikt,
            k.tieu_de,
            c.ten_chude,
            c.cap_do AS dokho
        FROM baikiemtra AS k
        JOIN chude AS c ON k.ma_chude = c.ma_chude
        ORDER BY k.ma_baikt DESC
    """)

    tests = cursor.fetchall()


    # Lấy danh sách phản hồi (Nếu cột 'user' là mã người dùng, cần JOIN)
    cursor.execute("""
        SELECT 
            p.id,
            u.ten_user AS user,
            p.noidung,
            p.loai, 
            p.trangthai 
        FROM phanhoi AS p
        JOIN user u ON p.ma_user = u.ma_user
        ORDER BY p.id DESC
    """)

    feedbacks = cursor.fetchall()


    active_section = request.args.get('section', 'dashboard')

    return render_template(
        "admin/admin.html",
        users=users,
        vocabularies=vocabularies,
        tests=tests,
        feedbacks=feedbacks,
        active_section= active_section
    )

@app.route('/admin/create_topic')
def admin_create_topic():
    """Hiển thị form tạo chủ đề"""
    
    return render_template('add_topic/admin_add_chude.html')


@app.route('/admin/add_chude', methods=['POST'])
def add_chude():
    
    ten_chude = request.form.get('ten_chude', '').strip()
    cap_do = request.form.get('cap_do', 'Sơ cấp').strip()
    ma_user = session.get("ma_user") # Lấy mã user từ session
    
    if not ten_chude:
        flash("Vui lòng nhập tên chủ đề!", "error_add_topic")
        return redirect(url_for('admin_create_topic'))
    
    if not ma_user:
        flash("Phiên đăng nhập không hợp lệ hoặc đã hết hạn. Vui lòng đăng nhập lại.", "error_add")
        return redirect(url_for('auth'))

    try:
        # Thêm ma_user vào câu lệnh INSERT
        sql = "INSERT INTO chude (ten_chude, cap_do, ma_user) VALUES (%s, %s, %s)"
        cursor.execute(sql, (ten_chude, cap_do, ma_user))
        db.commit()
        
        # Lấy ID của chủ đề vừa tạo
        cursor.execute("SELECT LAST_INSERT_ID() as id")
        result = cursor.fetchone()
        chude_id = result['id'] if result else None
        
        flash(f"Đã tạo chủ đề '{ten_chude}' thành công! Bây giờ hãy thêm từ vựng.", "success_add_topic")
        return redirect(url_for('admin_add_vocab', chude_id=chude_id))
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi tạo chủ đề: {e}", "error_create_topic")
        return redirect(url_for('admin_create_topic'))


@app.route('/admin/add_vocab/<int:chude_id>')
def admin_add_vocab(chude_id):
    """Hiển thị form thêm từ vựng cho chủ đề"""
    # Lấy thông tin chủ đề
    cursor.execute("SELECT * FROM chude WHERE ma_chude=%s", (chude_id,))
    chude = cursor.fetchone()
    
    return render_template('add_topic/add_tuvung.html', chude=chude)


@app.route('/admin/add_vocab_to_topic/<int:chude_id>', methods=['POST'])
def add_vocab_to_topic(chude_id):
    """Lưu từ vựng cho chủ đề"""
    try:
        # Lấy tất cả dữ liệu từ form
        form_data = request.form.to_dict()
        
        vocab_count = 0
        # Duyệt qua các từ vựng được gửi
        for key in sorted(form_data.keys()):
            if key.startswith('term_'):
                card_num = key.split('_')[1]
                term = form_data.get(f'term_{card_num}', '').strip()
                definition = form_data.get(f'definition_{card_num}', '').strip()
                example = form_data.get(f'example_{card_num}', '').strip()
                
                if term and definition:
                    sql = "INSERT INTO tuvung (ma_user, ma_chude, tu_vung, nghia, anh_mota, vi_du) " \
                    "VALUES (%s, %s, %s, %s, %s, %s)"
                    cursor.execute(sql, (session.get("ma_user"), chude_id, term, definition, '', example))
                    vocab_count += 1
        
        db.commit()
        flash(f"Đã thêm {vocab_count} từ vựng thành công!", "success_add_vocab")
        return redirect(url_for('admin_add_vocab', chude_id=chude_id))
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi thêm từ vựng: {e}", "error")
        return redirect(url_for('admin_add_vocab', chude_id=chude_id))


@app.route('/admin/search_user', methods=['POST'])
def search_user():

    q = request.form.get('q', '').strip()

    # Nếu q rỗng -> redirect về trang admin
    if not q:
        return redirect(url_for('admin_page'))

    # Tìm theo id nếu q là số, ngược lại tìm theo tên (LIKE)
    users = []
    try:
        if q.isdigit():
            cursor.execute(
                "SELECT u.ma_user, u.ten_user, u.email, u.trang_thai, u.ngay_dk, r.ten_role "
                "FROM user u JOIN role r ON u.ma_role = r.ma_role WHERE u.ma_user=%s",
                (int(q),)
            )
            row = cursor.fetchone()
            if row:
                users = [row]
        else:
            like_q = f"%{q}%"
            cursor.execute(
                "SELECT u.ma_user, u.ten_user, u.email, u.trang_thai, u.ngay_dk, r.ten_role " \
                "FROM user u JOIN role r ON u.ma_role = r.ma_role WHERE u.ten_user LIKE %s OR u.email LIKE %s",
                (like_q, like_q)
            )
            users = cursor.fetchall()
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi tìm kiếm: {e}", "error_search_user")
        return redirect(url_for('users_page'))

    # Tải dữ liệu cần thiết khác để render trang admin
    cursor.execute("""
        SELECT 
            c.ma_chude,
            c.ten_chude,
            COUNT(t.ma_tu) AS so_tu,
            c.cap_do
        FROM chude c
        LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
        GROUP BY c.ma_chude, c.ten_chude, c.cap_do
        ORDER BY c.ma_chude DESC
    """)
    vocabularies = cursor.fetchall()
    cursor.execute("""
        SELECT k.ma_baikt, k.tieu_de, c.ten_chude, c.cap_do AS dokho
        FROM baikiemtra AS k JOIN chude AS c ON k.ma_chude = c.ma_chude
        ORDER BY k.ma_baikt DESC
    """)
    tests = cursor.fetchall()
    cursor.execute("""
        SELECT p.id, u.ten_user AS user, p.noidung, p.loai, p.trangthai 
        FROM phanhoi AS p 
        JOIN user u ON p.ma_user = u.ma_user 
        ORDER BY p.id DESC
    """)
    feedbacks = cursor.fetchall()
    
    # Prepare highlighted ids for template
    highlighted_ids = [u['ma_user'] for u in users] if users else []

    if not users:
        flash(f'Không tìm thấy người dùng nào với từ khóa "{q}".', 'info_search_user')
        # Nếu không tìm thấy, quay lại trang admin với danh sách đầy đủ
        return redirect(url_for('admin_page', section='users'))
        
    return render_template('admin/users_page', users=users, vocabularies=vocabularies, tests=tests, feedbacks=feedbacks, active_section='users', highlighted_ids=highlighted_ids)


@app.route('/admin/chude/<int:chude_id>')
def vocab_detail(chude_id):

    # Lấy thông tin chủ đề
    cursor.execute("SELECT * FROM chude WHERE ma_chude=%s", (chude_id,))
    chude = cursor.fetchone()

    # Lấy tất cả từ vựng thuộc chủ đề
    cursor.execute("SELECT * FROM tuvung WHERE ma_chude=%s ORDER BY ma_tu ASC", (chude_id,))
    words = cursor.fetchall()

    return render_template('admin/vocab_detail.html', chude=chude, words=words)
    # 

@app.route('/admin/search_topic', methods=['POST'])
def search_topic():
    topic = request.form.get('topic', '').strip()

    # Nếu topic rỗng -> redirect về trang admin (mở section vocabulary)
    if not topic:
        return redirect(url_for('admin_page', section='vocabulary'))

    # Load users so the admin page can still render the users table
    cursor.execute("""
        SELECT u.ma_user, u.ten_user, u.email, u.trang_thai, u.ngay_dk,
               r.ten_role
        FROM user u
        JOIN role r ON u.ma_role = r.ma_role
        ORDER BY u.ma_user DESC
    """)
    users = cursor.fetchall()

    # Tìm chủ đề: theo id nếu là số, hoặc theo tên (LIKE)
    topics = []
    try:
        if topic.isdigit():
            cursor.execute(
                """
                SELECT c.ma_chude, c.ten_chude, COUNT(t.ma_tu) AS so_tu, c.cap_do
                FROM chude c
                LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
                WHERE c.ma_chude = %s
                GROUP BY c.ma_chude, c.ten_chude, c.cap_do
                """,
                (int(topic),)
            )
            row = cursor.fetchone()
            if row:
                topics = [row]
        else:
            like_topic = f"%{topic}%"
            cursor.execute(
                """
                SELECT c.ma_chude, c.ten_chude, COUNT(t.ma_tu) AS so_tu, c.cap_do
                FROM chude c
                LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
                WHERE c.ten_chude LIKE %s
                GROUP BY c.ma_chude, c.ten_chude, c.cap_do
                """,
                (like_topic,)
            )
            topics = cursor.fetchall()
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi tìm kiếm chủ đề: {e}", "error_search_topic")
        return redirect(url_for('vocabulary_page', section='vocabulary'))

    # Load full vocabularies (for the table) and prepare highlighted ids
    cursor.execute("""
        SELECT 
            c.ma_chude,
            c.ten_chude,
            COUNT(t.ma_tu) AS so_tu,
            c.cap_do
        FROM chude c
        LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
        GROUP BY c.ma_chude, c.ten_chude, c.cap_do
        ORDER BY c.ma_chude DESC
    """)
    vocabularies = cursor.fetchall()

    highlighted_ids = [t['ma_chude'] for t in topics] if topics else []

    if not topics:
        flash(f'Không tìm thấy chủ đề nào với từ khóa "{topic}".', 'error_search1_topic')
        # Nếu không tìm thấy, quay lại trang admin với danh sách đầy đủ
        return redirect(url_for('admin_page', section='vocabulary'))
        
    return render_template('admin/vocabulary_page', users=users, vocabularies=vocabularies, active_section='vocabulary', highlighted_ids=highlighted_ids)

@app.route('/admin/search_test', methods=['POST'])
def search_test():
    q = request.form.get('q', '').strip()

    if not q:
        return redirect(url_for('admin_page', section='tests'))

    # Tải dữ liệu cần thiết khác để render trang admin
    cursor.execute("""
        SELECT u.ma_user, u.ten_user, u.email, u.trang_thai, u.ngay_dk, r.ten_role
        FROM user u JOIN role r ON u.ma_role = r.ma_role ORDER BY u.ma_user DESC
    """)
    users = cursor.fetchall()
    cursor.execute("""
        SELECT c.ma_chude, c.ten_chude, COUNT(t.ma_tu) AS so_tu, c.cap_do
        FROM chude c LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
        GROUP BY c.ma_chude, c.ten_chude, c.cap_do ORDER BY c.ma_chude DESC
    """)
    vocabularies = cursor.fetchall()
    cursor.execute("""
        SELECT p.id, u.ten_user AS user, p.noidung, p.loai, p.trangthai 
        FROM phanhoi AS p 
        JOIN user u ON p.ma_user = u.ma_user 
        ORDER BY p.id DESC
    """)
    feedbacks = cursor.fetchall()

    # Tìm kiếm bài kiểm tra
    tests = []
    try:
        if q.isdigit():
            cursor.execute(
                """
                SELECT k.ma_baikt, k.tieu_de, c.ten_chude, c.cap_do AS dokho
                FROM baikiemtra AS k JOIN chude AS c ON k.ma_chude = c.ma_chude
                WHERE k.ma_baikt = %s
                """,
                (int(q),)
            )
            row = cursor.fetchone()
            if row:
                tests = [row]
        else:
            like_q = f"%{q}%"
            cursor.execute(
                """
                SELECT k.ma_baikt, k.tieu_de, c.ten_chude, c.cap_do AS dokho
                FROM baikiemtra AS k JOIN chude AS c ON k.ma_chude = c.ma_chude
                WHERE k.tieu_de LIKE %s OR c.ten_chude LIKE %s
                """,
                (like_q, like_q)
            )
            tests = cursor.fetchall()
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi tìm kiếm bài kiểm tra: {e}", "error_search_test")
        return redirect(url_for('admin_page', section='tests'))

    highlighted_ids = [t['ma_baikt'] for t in tests] if tests else []

    if not tests:
        flash(f'Không tìm thấy bài kiểm tra nào với từ khóa "{q}".', 'error_search1_test')
        return redirect(url_for('admin_page', section='tests'))

    return render_template(
        'admin/admin.html',
        users=users,
        vocabularies=vocabularies,
        tests=tests,
        feedbacks=feedbacks,
        active_section='tests',
        highlighted_ids=highlighted_ids
    )

# THAO TÁC XÓA BÀI KIỂM TRA (DELETE TEST)
@app.route('/admin/delete_test/<int:test_id>', methods=['POST'])
def delete_test(test_id):

    try:
        cursor.execute("DELETE FROM baikiemtra WHERE ma_baikt = %s", (test_id,))
        db.commit()
        flash(f"Đã xóa bài kiểm tra thành công!", "success_delete_test")
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi xóa bài kiểm tra: {e}", "error_delete_test")

    return redirect(url_for("admin_page", section='tests'))

# THAO TÁC XÓA CHỦ ĐỀ (DELETE TOPIC)
@app.route('/admin/delete_topic/<int:chude_id>', methods=['POST'])
def delete_topic(chude_id):
    try:
        # 2. Xóa từ vựng thuộc chủ đề trước (để tránh lỗi khóa ngoại nếu DB không set cascade)
        cursor.execute("DELETE FROM tuvung WHERE ma_chude = %s", (chude_id,))
        # 3. Xóa chủ đề
        cursor.execute("DELETE FROM chude WHERE ma_chude = %s", (chude_id,))
        db.commit()
        flash(f"Đã xóa chủ đề thành công!", "success_delete_topic")
    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi xóa chủ đề: {e}", "error_delete_topic")

    return redirect(url_for("vocabulary_page", section='vocabulary'))

# THAO TÁC XÓA NGƯỜI DÙNG (DELETE)

@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    # 1. Kiểm tra quyền Admin
    if session.get("role") != "Admin":
        flash("Bạn không có quyền thực hiện thao tác này!", "error")
        return redirect(url_for("users_page"))

    try:
        # 2. Thực hiện truy vấn DELETE
        sql = "DELETE FROM user WHERE ma_user = %s"
        cursor.execute(sql, (user_id,))
        db.commit()
        flash(f"Đã xóa người dùng có ID {user_id} thành công!", "success_delete_user")

    except Exception as e:
        db.rollback()
        flash(f"Lỗi khi xóa người dùng: {e}", "error_delete_user")
    
    return redirect(url_for("admin_page", section='users'))


# TRANG USER

@app.route('/student')
def student_page():
    if "role" not in session:
        return redirect(url_for("auth"))
    # Lấy các chủ đề nổi bật để hiển thị trên trang người học (ví dụ: lấy 6 chủ đề mới nhất)
    cursor.execute("""
        SELECT 
            c.ma_chude,
            c.ten_chude,
            COUNT(t.ma_tu) AS so_tu,
            c.cap_do
        FROM chude c
        LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
        GROUP BY c.ma_chude, c.ten_chude, c.cap_do
        ORDER BY c.ma_chude DESC
        LIMIT 6
    """)
    topics = cursor.fetchall()

    # Lấy danh sách chủ đề do user hiện tại tạo
    ma_user = session.get("ma_user")
    cursor.execute("""
        SELECT 
            c.ma_chude,
            c.ten_chude,
            COUNT(t.ma_tu) AS so_tu,
            c.cap_do
        FROM chude c
        LEFT JOIN tuvung t ON c.ma_chude = t.ma_chude
        WHERE c.ma_user = %s
        GROUP BY c.ma_chude, c.ten_chude, c.cap_do
        ORDER BY c.ma_chude DESC
    """, (ma_user,))
    user_topics = cursor.fetchall()

    # Lấy lịch sử luyện tập (từ bảng KetQua)
    cursor.execute("""
        SELECT k.diem_so, k.tong_cau_hoi, k.ngay_lam, c.ten_chude
        FROM ketqua k
        JOIN chude c ON k.ma_chude = c.ma_chude
        WHERE k.ma_user = %s
        ORDER BY k.ngay_lam DESC
        LIMIT 10
    """, (ma_user,))
    quiz_history = cursor.fetchall()

    return render_template("student/student.html", topics=topics, user_topics=user_topics, quiz_history=quiz_history)

# --- CÁC ROUTE CHO STUDENT TẠO CHỦ ĐỀ (GIAO DIỆN) ---

@app.route('/student/create_topic')
def student_create_topic():
    """Hiển thị form tạo chủ đề cho Student"""
    if "role" not in session:
        flash("Vui lòng đăng nhập!", "error")
        return redirect(url_for("auth"))
    return render_template('student/add_chude.html')

@app.route('/student/save_chude', methods=['POST'])
def student_save_chude():
    """Lưu chủ đề do Student tạo"""
    ten_chude = request.form.get('ten_chude', '').strip()
    cap_do = request.form.get('cap_do', 'Sơ cấp').strip()
    mo_ta = request.form.get('mo_ta', '').strip()
    ma_user = session.get("ma_user")

    if not ten_chude:
        flash("Vui lòng nhập tên chủ đề!", "add_topic_error")
        return redirect(url_for('student_create_topic'))

    try:
        sql = "INSERT INTO chude (ten_chude, cap_do, mo_ta, ma_user) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (ten_chude, cap_do, mo_ta, ma_user))
        db.commit()
        
        cursor.execute("SELECT LAST_INSERT_ID() as id")
        result = cursor.fetchone()
        chude_id = result['id']
        
        flash(f"Đã tạo chủ đề '{ten_chude}'. Hãy thêm từ vựng!", "add_topic_success")
        return redirect(url_for('student_add_vocab', chude_id=chude_id))
    except Exception as e:
        db.rollback()
        flash(f"Lỗi: {e}", "error")
        return redirect(url_for('student_create_topic'))

@app.route('/student/add_vocab/<int:chude_id>')
def student_add_vocab(chude_id):
    """Hiển thị form thêm từ vựng cho Student"""
    if "role" not in session:
        return redirect(url_for("auth"))
    
    # Kiểm tra chủ đề có thuộc về user này không
    cursor.execute("SELECT * FROM chude WHERE ma_chude=%s AND ma_user=%s", (chude_id, session.get('ma_user')))
    chude = cursor.fetchone()
    
    if not chude:
        flash("Chủ đề không tồn tại hoặc bạn không có quyền!", "error_check_topic")
        return redirect(url_for('student_page'))
    
    return render_template('student/add_tuvung.html', chude=chude)

@app.route('/student/save_vocab_to_topic/<int:chude_id>', methods=['POST'])
def student_save_vocab_to_topic(chude_id):
    """Lưu từ vựng cho Student"""
    try:
        form_data = request.form.to_dict()
        vocab_count = 0
        
        for key in sorted(form_data.keys()):
            if key.startswith('term_'):
                card_num = key.split('_')[1]
                term = form_data.get(f'term_{card_num}', '').strip()
                definition = form_data.get(f'definition_{card_num}', '').strip()
                example = form_data.get(f'example_{card_num}', '').strip()
                
                if term and definition:
                    sql = "INSERT INTO tuvung (ma_user, ma_chude, tu_vung, nghia, anh_mota, vi_du) VALUES (%s, %s, %s, %s, %s, %s)"
                    cursor.execute(sql, (session.get("ma_user"), chude_id, term, definition, '', example))
                    vocab_count += 1
        
        db.commit()
        flash(f"Đã thêm {vocab_count} từ vựng thành công!", "add_vocab_success")
        # Quay lại trang chủ đề hoặc trang thêm tiếp
        return redirect(url_for('student_chude', chude_id=chude_id)) 
    except Exception as e:
        db.rollback()
        flash(f"Lỗi: {e}", "error")
        return redirect(url_for('student_add_vocab', chude_id=chude_id))



@app.route('/student/chude/<int:chude_id>')
def student_chude(chude_id):
    """Hiển thị chi tiết chủ đề và từ vựng cho Student"""
    # Lấy thông tin chủ đề
    cursor.execute("SELECT * FROM chude WHERE ma_chude=%s", (chude_id,))
    chude = cursor.fetchone()

    # Lấy tất cả từ vựng thuộc chủ đề
    cursor.execute("SELECT * FROM tuvung WHERE ma_chude=%s ORDER BY ma_tu ASC", (chude_id,))
    words = cursor.fetchall()

    return render_template('student/topic_detail.html', chude=chude, words=words)


# --- CHỨC NĂNG HỌC TẬP (FLASHCARD & QUIZ) ---

@app.route('/study/flashcard/<int:chude_id>')
def study_flashcard(chude_id):
    """Hiển thị giao diện học Flashcard"""
    # Lấy thông tin chủ đề
    cursor.execute("SELECT * FROM chude WHERE ma_chude=%s", (chude_id,))
    chude = cursor.fetchone()

    # Lấy danh sách từ vựng
    cursor.execute("SELECT * FROM tuvung WHERE ma_chude=%s", (chude_id,))
    words = cursor.fetchall()

    return render_template('study/flashcard.html', chude=chude, words=words)

@app.route('/study/quiz/<int:chude_id>')
def study_quiz(chude_id):
    """Hiển thị giao diện làm bài trắc nghiệm (Quiz)"""
    if "role" not in session:
        return redirect(url_for("auth"))

    # Lấy thông tin chủ đề
    cursor.execute("SELECT * FROM chude WHERE ma_chude=%s", (chude_id,))
    chude = cursor.fetchone()

    cursor.execute("SELECT * FROM tuvung WHERE ma_chude=%s", (chude_id,))
    words = cursor.fetchall()

    return render_template('study/quiz.html', chude=chude, words=words)

@app.route('/study/save_result', methods=['POST'])
def save_quiz_result():
    """API lưu kết quả bài luyện tập (Practice)"""
    if "ma_user" not in session:
        return jsonify({'status': 'error', 'message': 'Bạn chưa đăng nhập'}), 401

    data = request.get_json()
    ma_chude = data.get('ma_chude')
    diem_so = data.get('diem_so')       # Số câu đúng
    tong_cau_hoi = data.get('tong_cau') # Tổng số câu

    try:
        sql = """
            INSERT INTO ketqua (ma_user, ma_chude, diem_so, tong_cau_hoi, ngay_lam)
            VALUES (%s, %s, %s, %s, NOW())
        """
        cursor.execute(sql, (session['ma_user'], ma_chude, diem_so, tong_cau_hoi))
        db.commit()
        return jsonify({'status': 'success', 'message': 'Đã lưu kết quả'})
    except Exception as e:
        db.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500

# --- CHỨC NĂNG LÀM BÀI KIỂM TRA CỐ ĐỊNH (TEST) ---

@app.route('/test/take/<int:test_id>')
def take_test(test_id):
    """Hiển thị bài kiểm tra cố định"""
    if "role" not in session:
        return redirect(url_for("auth"))

    # 1. Lấy thông tin bài kiểm tra
    cursor.execute("""
        SELECT k.ma_baikt, k.tieu_de, c.ten_chude, c.cap_do AS dokho
        FROM baikiemtra k
        JOIN chude c ON k.ma_chude = c.ma_chude
        WHERE k.ma_baikt = %s
    """, (test_id,))
    test = cursor.fetchone()

    if not test:
        flash("Bài kiểm tra không tồn tại!", "error")
        return redirect(url_for("student_page"))

    # 2. Lấy danh sách câu hỏi và đáp án
    # Giả định bảng: CauHoi(ma_cauhoi, ma_baikt, noi_dung) 
    # và DapAn(ma_dapan, ma_cauhoi, noi_dung, dung_sai)
    cursor.execute("""
        SELECT q.ma_cauhoi, q.noi_dung as noi_dung_cauhoi, 
               a.ma_dapan, a.noi_dung as noi_dung_dapan
        FROM cauhoi q
        JOIN dapan a ON q.ma_cauhoi = a.ma_cauhoi
        WHERE q.ma_baikt = %s
        ORDER BY q.ma_cauhoi ASC, RAND()
    """, (test_id,))
    
    rows = cursor.fetchall()

    # 3. Xử lý dữ liệu: Gom nhóm đáp án theo câu hỏi
    questions_map = {}
    for row in rows:
        q_id = row['ma_cauhoi']
        if q_id not in questions_map:
            questions_map[q_id] = {
                'ma_cauhoi': q_id,
                'noi_dung': row['noi_dung_cauhoi'],
                'answers': []
            }
        questions_map[q_id]['answers'].append({
            'ma_dapan': row['ma_dapan'],
            'noi_dung': row['noi_dung_dapan']
        })
    
    questions = list(questions_map.values())

    return render_template('test/test.html', test=test, questions=questions)

@app.route('/test/submit/<int:test_id>', methods=['POST'])
def submit_test_result(test_id):
    """Xử lý nộp bài và chấm điểm"""
    if "ma_user" not in session:
        return jsonify({'status': 'error', 'message': 'Chưa đăng nhập'}), 401

    user_answers = request.get_json() # Dạng { "ma_cauhoi": "ma_dapan", ... }
    
    # Lấy đáp án đúng từ DB để chấm điểm
    cursor.execute("""
        SELECT q.ma_cauhoi, a.ma_dapan 
        FROM cauhoi q
        JOIN dapan a ON q.ma_cauhoi = a.ma_cauhoi
        WHERE q.ma_baikt = %s AND a.dung_sai = 1
    """, (test_id,))
    correct_answers = cursor.fetchall() # List các dict
    
    score_count = 0
    total_questions = len(correct_answers)

    # Chấm điểm
    for ca in correct_answers:
        q_id_str = str(ca['ma_cauhoi'])
        # Kiểm tra xem user có trả lời câu này không và đáp án có khớp không
        if q_id_str in user_answers and int(user_answers[q_id_str]) == ca['ma_dapan']:
            score_count += 1
    
    # Tính điểm thang 10
    final_score = round((score_count / total_questions) * 10, 2) if total_questions > 0 else 0

    # Lưu vào bảng usertest
    try:
        cursor.execute("""
            INSERT INTO usertest (ma_user, ma_baikt, diem, ngay_lam)
            VALUES (%s, %s, %s, NOW())
        """, (session['ma_user'], test_id, final_score))
        db.commit()
        
        return jsonify({
            'status': 'success',
            'score': final_score,
            'correct_count': score_count,
            'total_questions': total_questions
        })
    except Exception as e:
        db.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500

# API LẤY DỮ LIỆU TỪ VỰNG (JSON) CHO FLASHCARD
@app.route('/api/vocab/<int:chude_id>')
def get_vocab_data(chude_id):
    cursor.execute("SELECT * FROM tuvung WHERE ma_chude=%s", (chude_id,))
    words = cursor.fetchall()
    return jsonify(words)

# Debug route (temporary) - check user status by email
@app.route('/debug/status')
def debug_status():
    email = request.args.get('email')
    if not email:
        return jsonify({'error': 'email query param required'}), 400
    cursor.execute("SELECT email, trang_thai FROM user WHERE email=%s", (email,))
    row = cursor.fetchone()
    if not row:
        return jsonify({'error': 'user not found'}), 404
    return jsonify(row)


# ĐĂNG XUẤT
@app.route('/logout')
def logout():

    if "user" in session:
        cursor.execute(
            "UPDATE user SET trang_thai = 'offline' WHERE email=%s", (session["user"],)
        )
        db.commit()
        
    session.clear()
    flash("Đã đăng xuất!", "logout_success")
    return redirect(url_for("home"))

# ------------------------------
if __name__ == "__main__":
    app.run(debug=True)
