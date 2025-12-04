from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask import current_app
import bcrypt
from sqlalchemy.dialects.mysql import ENUM, DATETIME

db = None

def init_db(_db):
    global db
    db = _db

class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    manager_name = db.Column(db.String(100))
    employee_count = db.Column(db.Integer, default=0)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, hrOfficer, employee
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    failed_login_attempts = db.Column(db.Integer, default=0)
    account_locked = db.Column(db.Boolean, default=False)

    def set_password(self, raw):
        hashed = bcrypt.hashpw(raw.encode('utf-8'), bcrypt.gensalt())
        self.password = hashed.decode('utf-8')

    def check_password(self, raw):
        return bcrypt.checkpw(raw.encode('utf-8'), self.password.encode('utf-8'))

class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    position = db.Column(db.String(100), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    salary = db.Column(db.Numeric(12,2))
    hire_date = db.Column(db.Date)
    avatar_url = db.Column(db.String(255))
    status = db.Column(ENUM('Active','On Leave','Inactive'), default='Active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    department = db.relationship('Department')

class LeaveRequest(db.Model):
    __tablename__ = 'leave_requests'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    leave_type = db.Column(ENUM('Vacation','Sick','Personal','Unpaid'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text)
    status = db.Column(ENUM('Pending','Approved','Denied'), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee')

class Attendance(db.Model):
    __tablename__ = 'attendance_records'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    check_in = db.Column(db.Time)
    check_out = db.Column(db.Time)
    status = db.Column(ENUM('Present','Late','Absent'), default='Present')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee')

class Payroll(db.Model):
    __tablename__ = 'payrolls'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    pay_period = db.Column(db.String(50))
    gross_pay = db.Column(db.Numeric(12,2))
    deductions = db.Column(db.Numeric(12,2))
    net_pay = db.Column(db.Numeric(12,2))
    status = db.Column(ENUM('Paid','Pending','Failed'), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee')

class Warning(db.Model):
    __tablename__ = 'warnings'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    type = db.Column(ENUM('First Warning','Final Warning'))
    reason = db.Column(db.Text)
    issued_by = db.Column(ENUM('HR','Admin'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee')

class Document(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    type = db.Column(ENUM('Contract','ID Copy','Certificate','Other'))
    url = db.Column(db.String(255))
    expiry_date = db.Column(db.Date)
    uploaded_by = db.Column(ENUM('HR','Admin'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee')

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    id = db.Column(db.Integer, primary_key=True)
    action_by = db.Column(ENUM('HR','Admin'))
    action_type = db.Column(db.String(100))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
