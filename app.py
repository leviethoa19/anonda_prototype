from flask import Flask, request, jsonify, session, render_template
import random
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # Khóa bí mật cho session

# Dữ liệu giả: Danh sách user
users = {}  # {"username": {"age": int, "job": str, "hobbies": list, "photo": str (url giả)}}
# Lưu trữ yêu cầu manual match: {"room_id": {"user1": bool, "user2": bool}}
match_requests = {}
# Chat storage: {"room_id": [{"sender": username, "message": text}]}
chats = {}

# Route trang chủ
@app.route('/')
def home():
    return render_template('index.html')

# Route đăng ký
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = "user_" + str(random.randint(1000, 9999))
    users[username] = {
        "age": data['age'],
        "job": data['job'],
        "hobbies": data['hobbies'],
        "photo": data['photo']
    }
    session['username'] = username
    return jsonify({"message": "Registered!", "username": username})

# Route ghép đôi random
@app.route('/match_random', methods=['GET'])
def match_random():
    current_user = session.get('username')
    if not current_user:
        return jsonify({"error": "Not logged in"}), 401
    
    other_users = [u for u in users if u != current_user]
    if not other_users:
        return jsonify({"error": "No other users"})
    
    match_user = random.choice(other_users)
    session['match'] = match_user
    return jsonify({"message": f"Matched with hidden user! Start chatting."})

# Hàm tính tương thích (0-100%)
def calculate_compatibility(user1, user2):
    score = 0
    if abs(user1['age'] - user2['age']) <= 5:
        score += 30
    if user1['job'].lower() == user2['job'].lower():
        score += 30
    common_hobbies = set(user1['hobbies']) & set(user2['hobbies'])
    if len(common_hobbies) >= 2:
        score += 40
    return score

# Route check tương thích
@app.route('/check_compatibility', methods=['GET'])
def check_compatibility():
    current_user = session.get('username')
    match_user = session.get('match')
    if not current_user or not match_user:
        return jsonify({"error": "No match"}), 400
    
    score = calculate_compatibility(users[current_user], users[match_user])
    if score > 70:
        return jsonify({"match": True, "score": score, "info": users[match_user]})
    return jsonify({"match": False, "score": score})

# Route gửi yêu cầu manual match
@app.route('/manual_match', methods=['POST'])
def manual_match():
    current_user = session.get('username')
    match_user = session.get('match')
    if not current_user or not match_user:
        return jsonify({"error": "No match"}), 400
    
    room = sorted([current_user, match_user])
    room_id = "_".join(room)
    
    if room_id not in match_requests:
        match_requests[room_id] = {current_user: False, match_user: False}
    
    match_requests[room_id][current_user] = True
    
    if match_requests[room_id][current_user] and match_requests[room_id][match_user]:
        return jsonify({
            "match": True,
            "info": users[match_user],
            "message": "Both users agreed! Match confirmed."
        })
    else:
        return jsonify({
            "match": False,
            "message": "Waiting for the other user to agree."
        })

# Route kiểm tra trạng thái manual match
@app.route('/check_manual_match', methods=['GET'])
def check_manual_match():
    current_user = session.get('username')
    match_user = session.get('match')
    if not current_user or not match_user:
        return jsonify({"error": "No match"}), 400
    
    room = sorted([current_user, match_user])
    room_id = "_".join(room)
    
    if room_id not in match_requests:
        return jsonify({"match": False, "message": "No match request yet"})
    
    if match_requests[room_id][current_user] and match_requests[room_id][match_user]:
        return jsonify({
            "match": True,
            "info": users[match_user],
            "message": "Both users agreed! Match confirmed."
        })
    return jsonify({
        "match": False,
        "message": "Waiting for the other user to agree."
    })

# Route gửi message
@app.route('/send_message', methods=['POST'])
def send_message():
    current_user = session.get('username')
    match_user = session.get('match')
    if not current_user or not match_user:
        return jsonify({"error": "No match"}), 400
    
    room = sorted([current_user, match_user])
    room_id = "_".join(room)
    if room_id not in chats:
        chats[room_id] = []
    
    message = request.json.get('message')
    if not message or not message.strip():
        return jsonify({"error": "Message cannot be empty"}), 400
    chats[room_id].append({"sender": current_user, "message": message})
    return jsonify({"message": "Sent"})

# Route lấy chat
@app.route('/get_chat', methods=['GET'])
def get_chat():
    current_user = session.get('username')
    match_user = session.get('match')
    if not current_user or not match_user:
        return jsonify({"error": "No match"}), 400
    
    room = sorted([current_user, match_user])
    room_id = "_".join(room)
    chat_history = chats.get(room_id, [])
    labeled_chat = []
    for msg in chat_history:
        label = "You" if msg["sender"] == current_user else "Other"
        labeled_chat.append(f"{label}: {msg['message']}")
    return jsonify({"chat": labeled_chat})

# Route debug session (giúp kiểm tra lỗi)
@app.route('/debug_session', methods=['GET'])
def debug_session():
    return jsonify({"username": session.get('username'), "match": session.get('match')})

# Route logout để reset session
@app.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})

if __name__ == '__main__':
    app.run(debug=True)