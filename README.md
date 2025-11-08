# Tên: Tất Gia Huy
# MSSV: 24127050
# Lớp: 24C01


# Travel Planner Cloudflare

# GOOGLE COLLAB LINK: https://colab.research.google.com/drive/1zj8EhdWD9Lk-aNXPRxlgZIEWJGXbnpW9?usp=sharing

## Tổng quan hệ thống
Dự án **Travel Planner Cloudflare** là một ứng dụng web giúp người dùng lên kế hoạch du lịch thông minh.  
Ứng dụng kết hợp mô hình AI (Mistral qua Ollama), hệ thống đăng nhập Firebase và giao diện Streamlit.

Hệ thống bao gồm các chức năng chính:
- **Đăng nhập và đăng ký tài khoản** (qua Firebase Authentication).
- **Lưu trữ dữ liệu người dùng** và **lịch sử chat** trên Firestore.
- **Lên kế hoạch du lịch thông minh** dựa trên mô hình AI Mistral.
- **Hiển thị ngày và thời gian hiện tại** trong ứng dụng.
- **Giao diện web tương tác** được xây dựng bằng Streamlit.
- **Triển khai public an toàn** qua Cloudflare Tunnel.
- **Tự động hóa việc cài đặt và khởi chạy môi trường.**

---

## Mô tả các cell trong notebook

- **Cell 1**: Cài đặt các công cụ cần thiết (Ollama và Cloudflare Tunnel).
- **Cell 2**: Thiết lập biến môi trường và khởi chạy dịch vụ Ollama.
- **Cell 3**: Tải mô hình AI `mistral` để phục vụ ứng dụng.
- **Cell 4**: Tạo file `app.py` — chứa mã giao diện web Streamlit của ứng dụng.
- **Cell 5**: Khởi động dịch vụ Cloudflare Tunnel để public ứng dụng ra Internet.
- **Cell 6** *(nếu có)*: Thực thi hoặc kiểm tra trạng thái chạy của ứng dụng.

---

## Hướng dẫn chạy trên máy local

### 1️ Chuẩn bị môi trường
- Cài **Python 3.10+**
- Cài **pip** và **virtualenv**
- Clone repo về máy:
  ```bash
  git clone <repo-link>
  cd Travel_Planner_Cloudfare
  ```

### 2️ Tạo môi trường ảo và cài đặt gói
```bash
python -m venv venv
source venv/bin/activate  # (Windows dùng: venv\Scripts\activate)
pip install -r requirements.txt
```

### 3️ Cài đặt Ollama và Cloudflare Tunnel
Chạy các lệnh trong **Cell 1** của notebook:
```bash
curl -fsSL https://ollama.com/install.sh | sh
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb
```

### 4️ Tải mô hình AI
```bash
ollama pull mistral
```

### 5️ Chạy ứng dụng Streamlit
```bash
streamlit run app.py
```
Mặc định sẽ chạy tại `http://localhost:8501`

### 6️ Mở ứng dụng ra Internet (tuỳ chọn)
```bash
cloudflared tunnel --url http://localhost:8501
```
Lệnh này sẽ trả về 1 URL công khai để bạn truy cập từ bất cứ đâu.

---
