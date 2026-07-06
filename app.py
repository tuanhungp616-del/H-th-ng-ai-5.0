import os
import random
import time
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

# Khởi tạo ứng dụng Flask
app = Flask(__name__)
CORS(app)

# Thư mục gốc chứa file mã nguồn để định vị tệp index.html chính xác trên đám mây
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==========================================
# 🗄️ DATABASE LƯU TRỮ KEY (IN-MEMORY)
# ==========================================
KEYS_DB = {
    "hungcaliadmin": {"role": "admin", "active": True},
    "nhatchimbe": {"role": "guest", "active": True}
}

# ==========================================
# 📡 CỔNG API HỆ THỐNG
# ==========================================

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json or {}
    key = data.get("key", "").strip()
    
    if key not in KEYS_DB:
        return jsonify({"status": "error", "msg": "Key không tồn tại trên hệ thống!"})
    if not KEYS_DB[key]["active"]:
        return jsonify({"status": "error", "msg": "Tài khoản của bạn đã bị Admin khoá!"})
        
    return jsonify({"status": "success", "role": KEYS_DB[key]["role"], "msg": "Đăng nhập thành công!"})


@app.route("/api/admin/toggle", methods=["POST"])
def toggle_key():
    data = request.json or {}
    admin_key = data.get("admin_key", "")
    target_key = "nhatchimbe" 
    
    if KEYS_DB.get(admin_key, {}).get("role") != "admin":
        return jsonify({"status": "error", "msg": "BẠN KHÔNG PHẢI LÀ ADMIN!"})
        
    current_status = KEYS_DB[target_key]["active"]
    KEYS_DB[target_key]["active"] = not current_status
    
    new_status = "ĐÃ MỞ KHÓA" if KEYS_DB[target_key]["active"] else "ĐÃ BỊ KHOÁ"
    return jsonify({"status": "success", "msg": f"Key {target_key} {new_status}!"})


@app.route("/api/admin/status", methods=["POST"])
def get_status():
    return jsonify({"active": KEYS_DB["nhatchimbe"]["active"]})


@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.json or {}
    key = data.get("key", "")
    history = data.get("history", [])
    
    if key not in KEYS_DB or not KEYS_DB[key]["active"]:
        return jsonify({"status": "error", "msg": "Mã Key vô hiệu hoá hoặc đã bị Admin khoá!"})
        
    # Giả lập AI quét dữ liệu sâu (Delay nhẹ tạo độ uy tín cho Tool)
    time.sleep(1.0) 
    
    if len(history) >= 3 and history[-1] == history[-2] == history[-3]:
        prediction = "TÀI" if history[-1] == "XỈU" else "XỈU"
        rate = random.uniform(88.5, 98.4)
    else:
        prediction = random.choice(["TÀI", "XỈU"])
        rate = random.uniform(62.0, 79.5)
        
    return jsonify({
        "status": "success", 
        "prediction": prediction, 
        "rate": round(rate, 1)
    })

# Giao diện chính phục vụ Render
@app.route("/")
def home():
    index_path = os.path.join(BASE_DIR, "index.html")
    if os.path.exists(index_path):
        return send_file(index_path)
    return "<h3 style='color:red; text-align:center; margin-top:50px;'>LỖI: Chưa tìm thấy file index.html cùng cấp thư mục!</h3>", 404

if __name__ == "__main__":
    # Đọc biến môi trường PORT từ Render, mặc định chọn 8080 nếu chạy local
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

