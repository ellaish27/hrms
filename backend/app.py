from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__, static_folder='../frontend', static_url_path='/')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'devkey')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
socketio = SocketIO(app, cors_allowed_origins='*')

# Import after db/socketio created to avoid circular imports
from models import init_db
from routes.auth import auth_bp
from routes.employees import emp_bp
from routes.leave import leave_bp
from routes.notifications import notif_bp

init_db(db)

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(emp_bp, url_prefix='/api/employees')
app.register_blueprint(leave_bp, url_prefix='/api/leaves')
app.register_blueprint(notif_bp, url_prefix='/api/notifications')

@app.route('/')
def index():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
