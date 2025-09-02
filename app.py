from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import mimetypes
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
STATIC_FOLDER = 'static'
ALLOWED_EXTENSIONS = set(['txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xlsx', 'csv'])

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)
os.makedirs(os.path.join(STATIC_FOLDER, 'images'), exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def format_file_size(size_bytes):
    """Convert bytes to human readable format"""
    if size_bytes == 0:
        return "0 Bytes"
    
    size_names = ["Bytes", "KB", "MB", "GB", "TB"]
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"

# Create animal images if they don't exist
def create_animal_images():
    """Create simple animal images using SVG"""
    animals = {
        'cat': '''<svg width="300" height="300" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg">
            <circle cx="150" cy="150" r="120" fill="#FFA500" stroke="#FF8C00" stroke-width="3"/>
            <circle cx="120" cy="120" r="15" fill="#000"/>
            <circle cx="180" cy="120" r="15" fill="#000"/>
            <path d="M120 170 Q150 190 180 170" stroke="#000" stroke-width="4" fill="none"/>
            <polygon points="100,80 120,60 110,100" fill="#FFA500"/>
            <polygon points="200,80 180,60 190,100" fill="#FFA500"/>
            <text x="150" y="250" font-family="Arial" font-size="32" fill="#000" text-anchor="middle">🐱 Cat</text>
        </svg>''',
        
        'dog': '''<svg width="300" height="300" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg">
            <circle cx="150" cy="150" r="120" fill="#D2691E" stroke="#8B4513" stroke-width="3"/>
            <circle cx="120" cy="120" r="15" fill="#000"/>
            <circle cx="180" cy="120" r="15" fill="#000"/>
            <ellipse cx="150" cy="140" rx="20" ry="15" fill="#000"/>
            <path d="M120 180 Q150 200 180 180" stroke="#000" stroke-width="4" fill="none"/>
            <ellipse cx="90" cy="100" rx="25" ry="40" fill="#D2691E"/>
            <ellipse cx="210" cy="100" rx="25" ry="40" fill="#D2691E"/>
            <text x="150" y="250" font-family="Arial" font-size="32" fill="#000" text-anchor="middle">🐶 Dog</text>
        </svg>''',
        
        'elephant': '''<svg width="300" height="300" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg">
            <circle cx="150" cy="130" r="100" fill="#A9A9A9" stroke="#696969" stroke-width="3"/>
            <circle cx="125" cy="110" r="12" fill="#000"/>
            <circle cx="175" cy="110" r="12" fill="#000"/>
            <ellipse cx="150" cy="190" rx="15" ry="50" fill="#808080"/>
            <path d="M80 120 Q60 140 70 160" stroke="#696969" stroke-width="15" fill="none"/>
            <path d="M220 120 Q240 140 230 160" stroke="#696969" stroke-width="15" fill="none"/>
            <text x="150" y="260" font-family="Arial" font-size="32" fill="#000" text-anchor="middle">🐘 Elephant</text>
        </svg>'''
    }
    
    for animal, svg_content in animals.items():
        file_path = os.path.join(STATIC_FOLDER, 'images', f'{animal}.svg')
        if not os.path.exists(file_path):
            with open(file_path, 'w', encoding="utf-8") as f:
                f.write(svg_content)

# Create animal images on startup
create_animal_images()

@app.route('/')
def index():
    """Serve the main HTML page"""
    return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Animal Selection & File Upload</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Arial', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        .header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
        }

        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }

        .box {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .box:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.15);
        }

        .box h2 {
            color: #333;
            margin-bottom: 25px;
            text-align: center;
            font-size: 1.5rem;
        }

        .checkbox-group {
            display: flex;
            flex-direction: column;
            gap: 15px;
        }

        .checkbox-item {
            display: flex;
            align-items: center;
            padding: 15px;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
        }

        .checkbox-item:hover {
            border-color: #667eea;
            background-color: #f8f9ff;
        }

        .checkbox-item.selected {
            border-color: #667eea;
            background-color: #667eea;
            color: white;
        }

        .checkbox-item input[type="checkbox"] {
            margin-right: 12px;
            transform: scale(1.2);
        }

        .checkbox-item label {
            cursor: pointer;
            font-weight: 500;
            font-size: 1.1rem;
        }

        .file-upload-area {
            border: 3px dashed #ddd;
            border-radius: 15px;
            padding: 40px 20px;
            text-align: center;
            transition: all 0.3s ease;
            cursor: pointer;
        }

        .file-upload-area:hover {
            border-color: #667eea;
            background-color: #f8f9ff;
        }

        .file-input {
            display: none;
        }

        .upload-text {
            font-size: 1.1rem;
            color: #666;
            margin-bottom: 10px;
        }

        .upload-icon {
            font-size: 3rem;
            color: #ddd;
            margin-bottom: 15px;
        }

        .results {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
        }

        .result-box {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            min-height: 200px;
        }

        .animal-display {
            text-align: center;
        }

        .animal-image {
            max-width: 100%;
            max-height: 300px;
            border-radius: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        }

        .file-info {
            background: #f8f9fa;
            border-radius: 12px;
            padding: 20px;
            margin-top: 15px;
        }

        .file-info h3 {
            color: #333;
            margin-bottom: 15px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }

        .info-item {
            display: flex;
            justify-content: space-between;
            margin-bottom: 10px;
            padding: 8px 0;
            border-bottom: 1px solid #eee;
        }

        .info-label {
            font-weight: bold;
            color: #555;
        }

        .info-value {
            color: #333;
        }

        @media (max-width: 768px) {
            .main-content, .results {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🐾 Animal Selection & File Upload</h1>
            <p>Select your favorite animal and upload any file!</p>
        </div>

        <div class="main-content">
            <div class="box">
                <h2>🎯 Choose Your Favorite Animal</h2>
                <div class="checkbox-group">
                    <div class="checkbox-item" data-animal="cat">
                        <input type="checkbox" id="cat" name="animal" value="cat">
                        <label for="cat">🐱 Cat</label>
                    </div>
                    <div class="checkbox-item" data-animal="dog">
                        <input type="checkbox" id="dog" name="animal" value="dog">
                        <label for="dog">🐶 Dog</label>
                    </div>
                    <div class="checkbox-item" data-animal="elephant">
                        <input type="checkbox" id="elephant" name="animal" value="elephant">
                        <label for="elephant">🐘 Elephant</label>
                    </div>
                </div>
            </div>

            <div class="box">
                <h2>📁 Upload Your File</h2>
                <form id="uploadForm" enctype="multipart/form-data">
                    <div class="file-upload-area" id="fileUploadArea">
                        <div class="upload-icon">📤</div>
                        <div class="upload-text">
                            <strong>Click to browse</strong> or drag and drop your file here
                        </div>
                        <input type="file" id="fileInput" name="file" class="file-input">
                    </div>
                </form>
            </div>
        </div>

        <div class="results">
            <div class="result-box">
                <h3>🖼️ Animal Display</h3>
                <div class="animal-display" id="animalDisplay">
                    <p style="color: #666; text-align: center; margin-top: 50px;">Select an animal to see its image!</p>
                </div>
            </div>

            <div class="result-box">
                <h3>📋 File Information</h3>
                <div id="fileInfo">
                    <p style="color: #666; text-align: center; margin-top: 50px;">Upload a file to see its details!</p>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Animal selection logic
        const checkboxes = document.querySelectorAll('input[name="animal"]');
        const checkboxItems = document.querySelectorAll('.checkbox-item');
        const animalDisplay = document.getElementById('animalDisplay');

        checkboxes.forEach((checkbox, index) => {
            checkbox.addEventListener('change', function() {
                checkboxes.forEach((cb, i) => {
                    if (i !== index) {
                        cb.checked = false;
                        checkboxItems[i].classList.remove('selected');
                    }
                });

                if (this.checked) {
                    checkboxItems[index].classList.add('selected');
                    showAnimal(this.value);
                } else {
                    checkboxItems[index].classList.remove('selected');
                    animalDisplay.innerHTML = '<p style="color: #666; text-align: center; margin-top: 50px;">Select an animal to see its image!</p>';
                }
            });
        });

        function showAnimal(animal) {
            fetch(`/animal/${animal}`)
                .then(response => response.json())
                .then(data => {
                    animalDisplay.innerHTML = `
                        <h4 style="margin-bottom: 20px; color: #333; text-transform: capitalize;">${data.name}</h4>
                        <img src="${data.image_url}" alt="${data.name}" class="animal-image">
                    `;
                })
                .catch(error => {
                    console.error('Error:', error);
                    animalDisplay.innerHTML = '<p style="color: red;">Error loading animal image</p>';
                });
        }

        // File upload logic
        const fileInput = document.getElementById('fileInput');
        const fileUploadArea = document.getElementById('fileUploadArea');
        const fileInfo = document.getElementById('fileInfo');
        const uploadForm = document.getElementById('uploadForm');

        fileUploadArea.addEventListener('click', () => {
            fileInput.click();
        });

        fileUploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            fileUploadArea.style.borderColor = '#667eea';
            fileUploadArea.style.backgroundColor = '#f8f9ff';
        });

        fileUploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            fileUploadArea.style.borderColor = '#ddd';
            fileUploadArea.style.backgroundColor = 'transparent';
        });

        fileUploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            fileUploadArea.style.borderColor = '#ddd';
            fileUploadArea.style.backgroundColor = 'transparent';
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                uploadFile(files[0]);
            }
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                uploadFile(e.target.files[0]);
            }
        });

        function uploadFile(file) {
            const formData = new FormData();
            formData.append('file', file);

            // Show uploading state
            fileUploadArea.style.borderColor = '#ffc107';
            fileUploadArea.innerHTML = `
                <div class="upload-icon" style="color: #ffc107;">⏳</div>
                <div class="upload-text" style="color: #856404;">
                    <strong>Uploading...</strong><br>
                    ${file.name}
                </div>
            `;

            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Show success
                    fileUploadArea.style.borderColor = '#28a745';
                    fileUploadArea.style.backgroundColor = '#d4edda';
                    fileUploadArea.innerHTML = `
                        <div class="upload-icon" style="color: #28a745;">✅</div>
                        <div class="upload-text" style="color: #155724;">
                            <strong>File uploaded successfully!</strong><br>
                            ${data.filename}
                        </div>
                    `;

                    // Show file info
                    fileInfo.innerHTML = `
                        <div class="file-info">
                            <h3>📄 File Details</h3>
                            <div class="info-item">
                                <span class="info-label">Name:</span>
                                <span class="info-value">${data.filename}</span>
                            </div>
                            <div class="info-item">
                                <span class="info-label">Size:</span>
                                <span class="info-value">${data.size}</span>
                            </div>
                            <div class="info-item">
                                <span class="info-label">Type:</span>
                                <span class="info-value">${data.type}</span>
                            </div>
                            <div class="info-item">
                                <span class="info-label">Uploaded:</span>
                                <span class="info-value">${new Date().toLocaleString()}</span>
                            </div>
                        </div>
                    `;
                } else {
                    // Show error
                    fileUploadArea.style.borderColor = '#dc3545';
                    fileUploadArea.innerHTML = `
                        <div class="upload-icon" style="color: #dc3545;">❌</div>
                        <div class="upload-text" style="color: #721c24;">
                            <strong>Upload failed!</strong><br>
                            ${data.error}
                        </div>
                    `;
                }
            })
            .catch(error => {
                console.error('Error:', error);
                fileUploadArea.style.borderColor = '#dc3545';
                fileUploadArea.innerHTML = `
                    <div class="upload-icon" style="color: #dc3545;">❌</div>
                    <div class="upload-text" style="color: #721c24;">
                        <strong>Upload failed!</strong><br>
                        Network error
                    </div>
                `;
            });
        }
    </script>
</body>
</html>'''

@app.route('/animal/<animal_name>')
def get_animal(animal_name):
    """API endpoint to get animal information"""
    animals = {
        'cat': {'name': 'Cat', 'image_url': '/static/images/cat.svg'},
        'dog': {'name': 'Dog', 'image_url': '/static/images/dog.svg'},
        'elephant': {'name': 'Elephant', 'image_url': '/static/images/elephant.svg'}
    }
    
    if animal_name.lower() in animals:
        return jsonify(animals[animal_name.lower()])
    else:
        return jsonify({'error': 'Animal not found'}), 404

@app.route('/upload', methods=['POST'])
def upload_file():
    """API endpoint to handle file uploads"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file selected'})
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if file:
            # Secure the filename
            filename = secure_filename(file.filename)
            
            # Save file
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            # Get file info
            file_size = os.path.getsize(file_path)
            file_type = mimetypes.guess_type(filename)[0] or 'Unknown'
            
            # Format file size
            def format_file_size(size_bytes):
                if size_bytes == 0:
                    return "0 Bytes"
                import math
                size_names = ["Bytes", "KB", "MB", "GB", "TB"]
                i = int(math.floor(math.log(size_bytes, 1024)))
                p = math.pow(1024, i)
                s = round(size_bytes / p, 2)
                return f"{s} {size_names[i]}"
            
            return jsonify({
                'success': True,
                'filename': filename,
                'size': format_file_size(file_size),
                'type': file_type,
                'upload_time': datetime.now().isoformat()
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(STATIC_FOLDER, filename)

if __name__ == '__main__':
    import math
    print("Starting Flask application...")
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(debug=True, host='127.0.0.1', port=5000)