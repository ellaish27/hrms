from flask import Blueprint, request, jsonify
from models import db, User
import jwt, os
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json or {}
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({'message':'Email and password required'}), 400
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'message':'Invalid credentials'}), 401
    if user.account_locked:
        return jsonify({'message':'Account locked. Contact HR/Admin.'}), 403
    if not user.check_password(password):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.account_locked = True
        db.session.commit()
        return jsonify({'message':'Invalid credentials'}), 401
    # reset failed attempts
    user.failed_login_attempts = 0
    db.session.commit()
    token = jwt.encode({'id': user.id, 'email': user.email, 'role': user.role, 'exp': datetime.utcnow() + timedelta(hours=8)}, os.getenv('SECRET_KEY','devkey'), algorithm='HS256')
    return jsonify({'token': token, 'role': user.role})
