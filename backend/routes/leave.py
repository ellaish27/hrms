from flask import Blueprint, request, jsonify
from models import db, LeaveRequest, Employee
from routes.employees import auth_required
from flask import current_app
from models import AuditLog

leave_bp = Blueprint('leaves', __name__)

@leave_bp.route('/', methods=['POST'])
@auth_required(roles=['employee'])
def submit_leave():
    data = request.json or {}
    required = ['leave_type','start_date','end_date']
    for r in required:
        if r not in data:
            return jsonify({'message': f'{r} required'}), 400
    lr = LeaveRequest(employee_id=request.user['id'], leave_type=data['leave_type'], start_date=data['start_date'], end_date=data['end_date'], reason=data.get('reason'))
    db.session.add(lr)
    db.session.commit()
    # log
    log = AuditLog(action_by='HR', action_type='Leave Submitted', description=f'Employee {request.user["id"]} submitted leave {lr.id}')
    db.session.add(log)
    db.session.commit()
    return jsonify({'message':'Leave submitted', 'id': lr.id}), 201

@leave_bp.route('/my', methods=['GET'])
@auth_required(roles=['employee'])
def my_leaves():
    leaves = LeaveRequest.query.filter_by(employee_id=request.user['id']).all()
    res = [{'id':l.id, 'leave_type': l.leave_type, 'start_date': str(l.start_date), 'end_date': str(l.end_date), 'status': l.status} for l in leaves]
    return jsonify(res)

@leave_bp.route('/<int:id>/approve', methods=['PUT'])
@auth_required(roles=['hrOfficer'])
def approve(id):
    lr = LeaveRequest.query.get(id)
    if not lr: return jsonify({'message':'Not found'}), 404
    lr.status = 'Approved'
    db.session.commit()
    log = AuditLog(action_by='HR', action_type='Leave Approved', description=f'Leave {id} approved')
    db.session.add(log)
    db.session.commit()
    # push notification will be emitted by frontend polling/socket
    return jsonify({'message':'Approved'})

@leave_bp.route('/<int:id>/deny', methods=['PUT'])
@auth_required(roles=['hrOfficer'])
def deny(id):
    lr = LeaveRequest.query.get(id)
    if not lr: return jsonify({'message':'Not found'}), 404
    lr.status = 'Denied'
    db.session.commit()
    log = AuditLog(action_by='HR', action_type='Leave Denied', description=f'Leave {id} denied')
    db.session.add(log)
    db.session.commit()
    return jsonify({'message':'Denied'})

@leave_bp.route('/', methods=['GET'])
@auth_required(roles=['hrOfficer','admin'])
def list_all():
    leaves = LeaveRequest.query.all()
    res = [{'id':l.id, 'employee_id': l.employee_id, 'leave_type': l.leave_type, 'start_date': str(l.start_date), 'end_date': str(l.end_date), 'status': l.status} for l in leaves]
    return jsonify(res)
