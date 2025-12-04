from flask import Blueprint, request, jsonify
from models import db, Employee, User
from functools import wraps
import jwt, os

emp_bp = Blueprint('employees', __name__)

def auth_required(roles=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth = request.headers.get('Authorization', None)
            if not auth: return jsonify({'message':'Missing token'}), 401
            try:
                token = auth.split()[1]
                payload = jwt.decode(token, os.getenv('SECRET_KEY','devkey'), algorithms=['HS256'])
            except Exception as e:
                return jsonify({'message':'Invalid token'}), 401
            if roles and payload.get('role') not in roles:
                return jsonify({'message':'Forbidden'}), 403
            request.user = payload
            return f(*args, **kwargs)
        return wrapper
    return decorator

@emp_bp.route('/', methods=['GET'])
@auth_required(roles=['hrOfficer','admin'])
def list_employees():
    emps = Employee.query.all()
    result = []
    for e in emps:
        result.append({'id': e.id, 'first_name': e.first_name, 'last_name': e.last_name, 'email': e.email, 'position': e.position})
    return jsonify(result)

@emp_bp.route('/<int:id>', methods=['GET'])
@auth_required(roles=['hrOfficer','admin'])
def get_employee(id):
    e = Employee.query.get(id)
    if not e: return jsonify({'message':'Not found'}), 404
    return jsonify({'id': e.id, 'first_name': e.first_name, 'last_name': e.last_name, 'email': e.email, 'position': e.position})

@emp_bp.route('/', methods=['POST'])
@auth_required(roles=['hrOfficer'])
def create_employee():
    data = request.json or {}
    required = ['first_name','last_name','email','position']
    for r in required:
        if r not in data:
            return jsonify({'message': f'{r} required'}), 400
    e = Employee(first_name=data['first_name'], last_name=data['last_name'], email=data['email'], position=data['position'])
    db.session.add(e)
    db.session.commit()
    return jsonify({'message':'Employee created', 'id': e.id}), 201

@emp_bp.route('/<int:id>', methods=['PUT'])
@auth_required(roles=['hrOfficer','admin'])
def update_employee(id):
    data = request.json or {}
    e = Employee.query.get(id)
    if not e: return jsonify({'message':'Not found'}), 404
    for k,v in data.items():
        if hasattr(e,k):
            setattr(e,k,v)
    db.session.commit()
    return jsonify({'message':'Updated'})

@emp_bp.route('/<int:id>', methods=['DELETE'])
@auth_required(roles=['admin'])
def delete_employee(id):
    e = Employee.query.get(id)
    if not e: return jsonify({'message':'Not found'}), 404
    db.session.delete(e)
    db.session.commit()
    return jsonify({'message':'Deleted'})
