# app.py - Flask web interface with File Upload
from flask import Flask, render_template, request, redirect, url_for
from study_engine import study_buddy
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# File upload configuration
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add_resource', methods=['POST'])
def add_resource():
    resource = request.form['resource']
    study_buddy.resources.append(resource)
    return redirect(url_for('index'))

@app.route('/next_resource')
def next_resource():
    iterator = study_buddy.resource_iterator()
    resources_list = list(iterator)
    return f"Resources: {', '.join(resources_list)}<br><a href='/'>Back</a>"

@app.route('/add_note', methods=['POST'])
def add_note():
    note = request.form['note']
    study_buddy.save_note(note)
    return redirect(url_for('index'))

@app.route('/view_notes')
def view_notes():
    notes = study_buddy.read_notes()
    return f"<h3>Your Notes:</h3><pre>{notes}</pre><br><a href='/'>Back</a>"

@app.route('/add_task', methods=['POST'])
def add_task():
    task = request.form['task']
    priority = int(request.form['priority'])
    study_buddy.add_task(task, priority)
    return redirect(url_for('index'))

@app.route('/next_task')
def next_task():
    task = study_buddy.get_next_task()
    return f"Next task: {task}<br><a href='/'>Back</a>"

@app.route('/add_progress', methods=['POST'])
def add_progress():
    subject = request.form['subject']
    hours = float(request.form['hours'])
    study_buddy.add_progress(subject, hours)
    return redirect(url_for('index'))

@app.route('/view_progress')
def view_progress():
    result = study_buddy.visualize_progress()
    return f"""
    <h3>{result}</h3>
    <iframe src="/static/progress_chart.html" width="800" height="400"></iframe>
    <br><a href='/'>Back</a>
    """

@app.route('/search', methods=['POST'])
def search():
    keyword = request.form['keyword']
    results = study_buddy.search_resources(keyword)
    
    # Also search uploaded files
    uploads_folder = 'static/uploads'
    if os.path.exists(uploads_folder):
        uploaded_files = os.listdir(uploads_folder)
        file_results = [f for f in uploaded_files if keyword.lower() in f.lower()]
        results.extend([f"File: {f}" for f in file_results])
    
    if results:
        return f"Search results: {', '.join(results)}<br><a href='/'>Back</a>"
    else:
        return f"No results found for '{keyword}'<br><a href='/'>Back</a>"

# NEW FILE UPLOAD FEATURE
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'No file part<br><a href="/">Back</a>'
    
    file = request.files['file']
    if file.filename == '':
        return 'No selected file<br><a href="/">Back</a>'
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        study_buddy.resources.append(f"Uploaded: {filename}")
        return f'''
        <h3>File uploaded successfully! ✅</h3>
        <p>Filename: {filename}</p>
        <p>File saved in: static/uploads/</p>
        <a href='/'>Back to Home</a>
        '''
    
    return 'Invalid file type. Allowed: txt, pdf, png, jpg, gif, doc<br><a href="/">Back</a>'

@app.route('/view_uploads')
def view_uploads():
    uploads_folder = 'static/uploads'
    if os.path.exists(uploads_folder):
        files = os.listdir(uploads_folder)
        if files:
            file_list = "<br>".join([f"📄 {f}" for f in files])
            return f"<h3>Uploaded Files:</h3>{file_list}<br><a href='/'>Back</a>"
        else:
            return "No files uploaded yet!<br><a href='/'>Back</a>"
    return "Uploads folder not found!<br><a href='/'>Back</a>"

@app.route('/random_quote')
def random_quote():
    quotes = [
        "Education is the most powerful weapon which you can use to change the world. - Nelson Mandela",
        "The capacity to learn is a gift; the ability to learn is a skill; the willingness to learn is a choice. - Brian Herbert",
        "Learning never exhausts the mind. - Leonardo da Vinci"
    ]
    import random
    return random.choice(quotes)

@app.route('/view_resources')
def view_resources():
    if study_buddy.resources:
        resource_list = "<br>".join([f"📚 {resource}" for resource in study_buddy.resources])
        return f"<h3>All Study Resources:</h3>{resource_list}<br><a href='/'>Back</a>"
    else:
        return "No resources added yet!<br><a href='/'>Back</a>"

@app.route('/view_tasks')
def view_tasks():
    if hasattr(study_buddy, 'task_queue') and study_buddy.task_queue:
        # Show tasks in priority order (lowest number = highest priority)
        tasks = []
        for priority, task in study_buddy.task_queue:
            stars = "⭐" * priority  # Show actual stars selected
            priority_text = {
                1: "⭐⭐⭐⭐⭐ (Highest)",
                2: "⭐⭐⭐⭐ (High)", 
                3: "⭐⭐⭐ (Medium)",
                4: "⭐⭐ (Low)",
                5: "⭐ (Lowest)"
            }
            tasks.append(f"{priority_text.get(priority, '⭐')}: {task}")
        
        task_list = "<br>".join(tasks)
        return f"<h3>Task Queue (Highest Priority First):</h3>{task_list}<br><a href='/'>Back</a>"
    else:
        return "No tasks in queue!<br><a href='/'>Back</a>"

if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)
