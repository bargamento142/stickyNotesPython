import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'devkey')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stickynotes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@app.context_processor
def inject_datetime():
    return {'datetime': datetime}

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150))
    body = db.Column(db.Text)
    color = db.Column(db.String(20), default="#fef3c7")
    pinned = db.Column(db.Boolean, default=False)
    archived = db.Column(db.Boolean, default=False)
    trashed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/archive')
@login_required
def archive():
    search_query = request.args.get('q', '')
    notes = Note.query.filter_by(user_id=current_user.id, archived=True, trashed=False)
    
    if search_query:
        notes = notes.filter((Note.title.contains(search_query)) | (Note.body.contains(search_query)))
    
    notes = notes.order_by(Note.updated_at.desc()).all()
    return render_template('archive.html', notes=notes, search_query=search_query)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash("Email already exists!", "danger")
        else:
            hashed_pw = generate_password_hash(password, method='pbkdf2:sha256', salt_length=8)
            user = User(email=email, password=hashed_pw)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Logged in successfully!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials.", "danger")
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "success")
    return redirect(url_for('landing'))

@app.route('/dashboard')
@login_required
def dashboard():
    search_query = request.args.get('q', '')
    notes = Note.query.filter_by(user_id=current_user.id, trashed=False, archived=False)
    
    if search_query:
        notes = notes.filter((Note.title.contains(search_query)) | (Note.body.contains(search_query)))
    
    notes = notes.order_by(Note.updated_at.desc()).all()
    return render_template('index.html', notes=notes, search_query=search_query)

@app.route('/note/create', methods=['POST'])
@login_required
def create_note():
    title = request.form.get('title')
    body = request.form.get('body')
    color = request.form.get('color', '#fef3c7')
    note = Note(title=title, body=body, color=color, user_id=current_user.id)
    db.session.add(note)
    db.session.commit()
    flash("Note created!", "success")
    return redirect(url_for('dashboard'))

@app.route('/note/<int:id>/pin', methods=['POST'])
@login_required
def toggle_pin(id):
    note = Note.query.get_or_404(id)
    if note.user_id != current_user.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('dashboard'))
    note.pinned = not note.pinned
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/note/<int:id>/archive', methods=['POST'])
@login_required
def toggle_archive(id):
    note = Note.query.get_or_404(id)
    if note.user_id != current_user.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('dashboard'))
    note.archived = not note.archived
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/note/<int:id>/trash', methods=['POST'])
@login_required
def move_trash(id):
    note = Note.query.get_or_404(id)
    if note.user_id != current_user.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('dashboard'))
    note.trashed = True
    db.session.commit()
    return redirect(url_for('dashboard'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
