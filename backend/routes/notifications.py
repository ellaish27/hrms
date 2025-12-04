from flask import Blueprint, request, jsonify
from models import db, AuditLog
from routes.employees import auth_required
from flask_socketio import emit
from app import socketio

notif_bp = Blueprint('notifications', __name__)

@notif_bp.route('/push', methods=['POST'])
@auth_required(roles=['hrOfficer','admin'])
def push_notification():
    data = request.json or {}
    title = data.get('title','Notification')
    body = data.get('body','')
    target = data.get('target','all')  # all or user_id
    # store in audit logs for record
    log = AuditLog(action_by='HR', action_type='Push', description=f'{title} - {body}')
    db.session.add(log)
    db.session.commit()
    # emit via socketio
    socketio.emit('notification', {'title': title, 'body': body, 'target': target}, broadcast=True)
    return jsonify({'message':'Notification sent'})
