import os
import jwt
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from model import SentimentModel
from database import (
    init_db,
    add_message,
    get_history,
    clear_history,
    get_stats,
    create_user,
    get_user_by_username,
    get_history_by_user,
    get_stats_by_user,
    get_all_messages_count,
    get_resolved_pending_counts,
    get_sentiment_distribution_all,
    update_message_status,
    get_message_by_id,
    save_reply,
)


def create_app():
    app = Flask(__name__)
    CORS(app)

    # Secret key for JWT
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

    init_db()

    model = None
    try:
        model = SentimentModel()
    except Exception:
        model = None

    def generate_token(user_id: int, role: str, username: str = None):
        payload = {
            'sub': str(user_id),  # JWT 'sub' must be string
            'role': role,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }
        if username:
            payload['username'] = username
        token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')
        # ensure str
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        return token


    def decode_token(token: str):
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            return payload
        except Exception:
            return None

    def token_required(f):
        from functools import wraps

        @wraps(f)
        def decorated(*args, **kwargs):
            auth = request.headers.get('Authorization', '')
            if not auth.startswith('Bearer '):
                return jsonify({'error': 'Missing or invalid token'}), 401
            token = auth.split(' ', 1)[1]
            payload = decode_token(token)
            if not payload:
                return jsonify({'error': 'Invalid or expired token'}), 401
            # Convert sub back to int
            try:
                user_id = int(payload.get('sub', 0)) if payload.get('sub') else None
            except (ValueError, TypeError):
                user_id = None
            request.user = {'id': user_id, 'role': payload.get('role')}
            return f(*args, **kwargs)

        return decorated

    def admin_required(f):
        from functools import wraps

        @wraps(f)
        def decorated(*args, **kwargs):
            auth = request.headers.get('Authorization', '')
            if not auth.startswith('Bearer '):
                return jsonify({'error': 'Missing or invalid token'}), 401
            token = auth.split(' ', 1)[1]
            payload = decode_token(token)
            if not payload or payload.get('role') != 'admin':
                return jsonify({'error': 'Admin privileges required'}), 403
            # Convert sub back to int
            try:
                user_id = int(payload.get('sub', 0)) if payload.get('sub') else None
            except (ValueError, TypeError):
                user_id = None
            request.user = {'id': user_id, 'role': payload.get('role')}
            return f(*args, **kwargs)

        return decorated

    @app.route("/predict", methods=["POST"])
    def predict():
        try:
            data = request.get_json(force=True)
            text = data.get("message", "")
            if not text:
                return jsonify({"error": "Empty message"}), 400
            if not model or not model.model:
                return jsonify({"error": "Model not available. Train the model first."}), 500
            label, confidence = model.predict(text)
            timestamp = datetime.utcnow().isoformat() + "Z"
            # associate with logged in user if provided via Bearer token
            user_id = None
            auth = request.headers.get('Authorization', '')
            if auth.startswith('Bearer '):
                token = auth.split(' ', 1)[1]
                payload = decode_token(token)
                if payload:
                    # Convert 'sub' from string back to int
                    try:
                        user_id = int(payload.get('sub', 0)) if payload.get('sub') else None
                    except (ValueError, TypeError):
                        user_id = None
                    # fallback: if sub missing but username present, resolve id
                    if not user_id and payload.get('username'):
                        try:
                            u = get_user_by_username(payload.get('username'))
                            if u:
                                user_id = u.get('id')
                        except Exception:
                            pass
            # additional fallback: allow client to send username in request body
            if not user_id:
                try:
                    body_username = data.get('username')
                    if body_username:
                        u = get_user_by_username(body_username)
                        if u:
                            user_id = u.get('id')
                except Exception:
                    pass
            # persist message with status Pending and return saved record
            msg_id = add_message(text, label, timestamp, user_id)
            saved = None
            try:
                from database import get_message_by_id
                saved = get_message_by_id(msg_id)
            except Exception:
                saved = None
            response = {"sentiment": label, "confidence": round(confidence, 4), "timestamp": timestamp}
            if saved:
                response['saved'] = saved
            return jsonify(response)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/history", methods=["GET"])
    @admin_required
    def history():
        try:
            rows = get_history()
            return jsonify(rows)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/stats", methods=["GET"])
    @admin_required
    def stats():
        try:
            s = get_stats()
            return jsonify(s)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/history", methods=["DELETE"])
    @admin_required
    def delete_history():
        try:
            clear_history()
            return jsonify({"status": "cleared"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # Authentication endpoints
    @app.route('/register', methods=['POST'])
    def register():
        try:
            data = request.get_json(force=True)
            username = data.get('username')
            password = data.get('password')
            role = data.get('role', 'customer')
            if not username or not password:
                return jsonify({'error': 'username and password required'}), 400
            existing = get_user_by_username(username)
            if existing:
                return jsonify({'error': 'user exists'}), 400
            ph = generate_password_hash(password)
            user_id = create_user(username, ph, role)
            token = generate_token(user_id, role, username)
            return jsonify({'token': token, 'role': role, 'username': username})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/login', methods=['POST'])
    def login():
        try:
            data = request.get_json(force=True)
            username = data.get('username')
            password = data.get('password')
            if not username or not password:
                return jsonify({'error': 'username and password required'}), 400
            user = get_user_by_username(username)
            if not user or not check_password_hash(user['password_hash'], password):
                return jsonify({'error': 'invalid credentials'}), 401
            token = generate_token(user['id'], user['role'], user['username'])
            return jsonify({'token': token, 'role': user['role'], 'username': user['username']})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # Customer endpoints
    @app.route('/my-history', methods=['GET'])
    @token_required
    def my_history():
        try:
            user_id = request.user['id']
            rows = get_history_by_user(user_id)
            return jsonify(rows)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/my-stats', methods=['GET'])
    @token_required
    def my_stats():
        try:
            user_id = request.user['id']
            s = get_stats_by_user(user_id)
            return jsonify(s)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # Admin endpoints
    @app.route('/admin-dashboard', methods=['GET'])
    @admin_required
    def admin_dashboard():
        try:
            total = get_all_messages_count()
            rp = get_resolved_pending_counts()
            sentiment = get_sentiment_distribution_all()
            return jsonify({
                'total_messages': total,
                'resolved': rp.get('Resolved', 0),
                'pending': rp.get('Pending', 0),
                'total_resolved': rp.get('Resolved', 0),
                'total_pending': rp.get('Pending', 0),
                'sentiment_distribution': sentiment,
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/update-status/<int:message_id>', methods=['PUT'])
    @admin_required
    def update_status(message_id):
        try:
            data = request.get_json(force=True)
            status = data.get('status')
            if status not in ('Pending', 'Resolved'):
                return jsonify({'error': 'invalid status'}), 400
            ok = update_message_status(message_id, status)
            if not ok:
                return jsonify({'error': 'message not found'}), 404
            return jsonify({'status': 'updated'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/reply/<int:message_id>', methods=['PUT'])
    @admin_required
    def reply_to_message(message_id):
        try:
            data = request.get_json(force=True)
            reply_text = data.get('reply')
            if not reply_text:
                return jsonify({'error': 'reply text required'}), 400
            reply_timestamp = datetime.utcnow().isoformat() + "Z"
            ok = save_reply(message_id, reply_text, reply_timestamp)
            if not ok:
                return jsonify({'error': 'message not found'}), 404
            # Return updated message
            msg = get_message_by_id(message_id)
            return jsonify(msg)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
