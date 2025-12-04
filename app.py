"""Main Flask application"""
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
import os
import uuid
from werkzeug.utils import secure_filename
from datetime import datetime
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS, MAX_FILE_SIZE, SECRET_KEY
from database import init_db, get_db
from auth import login_user, require_admin, get_current_user

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Initialize database on startup
init_db()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """User-facing view page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = login_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            next_url = request.args.get('next', url_for('admin'))
            return redirect(next_url)
        else:
            return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/admin')
@require_admin
def admin():
    """Admin upload interface"""
    return render_template('admin.html')

@app.route('/api/evidence-items')
def get_evidence_items():
    """API endpoint to get all evidence items with file status"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            ei.id,
            ei.item_id,
            ei.parameter,
            ei.section,
            ei.description,
            ei.file_path,
            ei.original_filename,
            ei.uploaded_at,
            ei.file_size,
            u.username as uploaded_by
        FROM evidence_items ei
        LEFT JOIN users u ON ei.uploaded_by = u.id
        ORDER BY ei.parameter, ei.section, ei.item_id
    ''')
    
    items = []
    for row in cursor.fetchall():
        items.append({
            'id': row['id'],
            'item_id': row['item_id'],
            'parameter': row['parameter'],
            'section': row['section'],
            'description': row['description'],
            'file_path': row['file_path'],
            'original_filename': row['original_filename'],
            'uploaded_at': row['uploaded_at'],
            'file_size': row['file_size'],
            'uploaded_by': row['uploaded_by'],
            'has_file': row['file_path'] is not None
        })
    
    return jsonify(items)

@app.route('/api/upload', methods=['POST'])
@require_admin
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    item_id = request.form.get('item_id')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not item_id:
        return jsonify({'error': 'Item ID required'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    # Check file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large'}), 400
    
    # Get database connection
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if item exists
    cursor.execute('SELECT id FROM evidence_items WHERE item_id = ?', (item_id,))
    item = cursor.fetchone()
    if not item:
        return jsonify({'error': 'Invalid item ID'}), 400
    
    # Generate unique filename
    if '.' in file.filename:
        file_ext = file.filename.rsplit('.', 1)[1].lower()
    else:
        file_ext = 'bin'  # Default extension if none found
    unique_filename = f"{item_id}_{uuid.uuid4().hex[:8]}.{file_ext}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    
    # Save file
    file.save(file_path)
    
    # Delete old file if exists
    cursor.execute('SELECT file_path FROM evidence_items WHERE item_id = ?', (item_id,))
    old_file = cursor.fetchone()
    if old_file and old_file['file_path']:
        old_path = os.path.join(UPLOAD_FOLDER, os.path.basename(old_file['file_path']))
        if os.path.exists(old_path):
            try:
                os.remove(old_path)
            except:
                pass  # Ignore errors when deleting old file
    
    # Update database
    cursor.execute('''
        UPDATE evidence_items 
        SET file_path = ?, 
            original_filename = ?,
            uploaded_by = ?,
            uploaded_at = ?,
            file_size = ?
        WHERE item_id = ?
    ''', (
        unique_filename,
        file.filename,
        session['user_id'],
        datetime.now().isoformat(),
        file_size,
        item_id
    ))
    
    conn.commit()
    
    return jsonify({
        'success': True,
        'message': 'File uploaded successfully',
        'filename': file.filename,
        'item_id': item_id
    })

@app.route('/api/download/<item_id>')
def download_file(item_id):
    """Download file for an evidence item"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT file_path, original_filename FROM evidence_items WHERE item_id = ?', (item_id,))
    item = cursor.fetchone()
    
    if not item or not item['file_path']:
        return jsonify({'error': 'File not found'}), 404
    
    file_path = os.path.join(UPLOAD_FOLDER, item['file_path'])
    
    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found on disk'}), 404
    
    # Use original filename for download
    download_name = item['original_filename'] or item['file_path']
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=download_name
    )

@app.route('/api/view/<item_id>')
def view_file(item_id):
    """View file for an evidence item (inline)"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT file_path, original_filename FROM evidence_items WHERE item_id = ?', (item_id,))
    item = cursor.fetchone()
    
    if not item or not item['file_path']:
        return jsonify({'error': 'File not found'}), 404
    
    file_path = os.path.join(UPLOAD_FOLDER, item['file_path'])
    
    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found on disk'}), 404
    
    return send_file(file_path)

@app.route('/api/delete/<item_id>', methods=['DELETE', 'POST'])
@require_admin
def delete_file(item_id):
    """Delete file for an evidence item"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get file info before deleting
    cursor.execute('SELECT file_path FROM evidence_items WHERE item_id = ?', (item_id,))
    item = cursor.fetchone()
    
    if not item or not item['file_path']:
        return jsonify({'error': 'No file to delete'}), 404
    
    file_path = os.path.join(UPLOAD_FOLDER, item['file_path'])
    
    # Delete file from filesystem
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            return jsonify({'error': f'Failed to delete file: {str(e)}'}), 500
    
    # Update database to remove file reference
    cursor.execute('''
        UPDATE evidence_items 
        SET file_path = NULL,
            original_filename = NULL,
            uploaded_by = NULL,
            uploaded_at = NULL,
            file_size = NULL
        WHERE item_id = ?
    ''', (item_id,))
    
    conn.commit()
    
    return jsonify({
        'success': True,
        'message': 'File deleted successfully',
        'item_id': item_id
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)

