from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "team_task_secret_key"

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///taskmanager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODELS ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20))  # Admin / Member


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.String(200))


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    status = db.Column(db.String(20), default="Pending")
    user_id = db.Column(db.Integer)
    project_id = db.Column(db.Integer)


# Create DB
with app.app_context():
    db.create_all()

# ---------------- ROUTES ---------------- #

@app.route('/')
def home():
    return redirect(url_for('login'))



# -------- REGISTER -------- #
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']

        user = User(name=name, email=email, password=password, role=role)
        db.session.add(user)
        db.session.commit()

        flash("Registered successfully! Please login.")
        return redirect(url_for('login'))

    return render_template('register.html')


# -------- LOGIN -------- #
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['role'] = user.role
            session['name'] = user.name

            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials")

    return render_template('login.html')


# -------- LOGOUT -------- #
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# -------- DASHBOARD -------- #
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    tasks = Task.query.all()

    projects = Project.query.all()

    total_tasks = Task.query.count()

    total_projects = Project.query.count()

    completed_tasks = Task.query.filter_by(
    status="Completed"
    ).count()

    pending_tasks = Task.query.filter_by(
    status="Pending"
    ).count()


    return render_template(
    'dashboard.html',

    tasks=tasks,
    projects=projects,

    total_tasks=total_tasks,
    total_projects=total_projects,
    completed_tasks=completed_tasks,
    pending_tasks=pending_tasks,

    name=session.get('name'),
    role=session.get('role')
)

# -------- PROJECTS -------- #
@app.route('/projects', methods=['GET', 'POST'])
def projects():


    if session.get('role') != 'Admin':
        flash("Access denied")
        return redirect(url_for('dashboard'))

    project = Project.query.get(id)

    db.session.delete(project)

    db.session.commit()

    flash("Project deleted successfully")

    return redirect(url_for('projects'))


# -------- TASKS -------- #
@app.route('/tasks', methods=['GET', 'POST'])
def tasks():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        title = request.form['title']
        user_id = request.form['user_id']
        project_id = request.form['project_id']

        task = Task(
            title=title,
            user_id=user_id,
            project_id=project_id
        )

        db.session.add(task)
        db.session.commit()

        flash("Task added successfully")

    tasks = Task.query.all()
    users = User.query.all()
    projects = Project.query.all()

    return render_template(
        'task.html',
        tasks=tasks,
        users=users,
        projects=projects
    )
# -------- UPDATE TASK STATUS -------- #
@app.route('/update_task/<int:id>')
def update_task(id):

    task = Task.query.get(id)

    if task.status == "Pending":
        task.status = "Completed"
    else:
        task.status = "Pending"

    db.session.commit()

    flash("Task status updated")

    return redirect(url_for('tasks'))
    # -------- DELETE TASK -------- #
@app.route('/delete_task/<int:id>')
def delete_task(id):

    task = Task.query.get(id)

    db.session.delete(task)

    db.session.commit()

    flash("Task deleted successfully")


    return redirect(url_for('tasks'))
    # -------- DELETE PROJECT -------- #
@app.route('/delete_project/<int:id>')
def delete_project(id):

    project = Project.query.get(id)

    db.session.delete(project)

    db.session.commit()

    flash("Project deleted successfully")

    return redirect(url_for('projects'))
    # -------- EDIT TASK -------- #
@app.route('/edit_task/<int:id>', methods=['GET', 'POST'])
def edit_task(id):

    task = Task.query.get(id)

    users = User.query.all()

    projects = Project.query.all()

    if request.method == 'POST':

        task.title = request.form['title']

        task.status = request.form['status']

        task.user_id = request.form['user_id']

        task.project_id = request.form['project_id']

        db.session.commit()

        flash("Task updated successfully")

        return redirect(url_for('tasks'))

    return render_template(
        'edit_task.html',
        task=task,
        users=users,
        projects=projects
    )

if __name__ == '__main__':
    app.run(debug=True)