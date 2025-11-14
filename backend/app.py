from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from utils.pdf_extractor import extract_text_from_pdf
from ml_modules.summarizer import generate_summary
from ml_modules.qa_engine import answer_question

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store document texts in memory (use database in production)
document_store = {}

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'message': 'Studdy-Buddy Backend API is running!',
        'version': '1.0.0'
    })

@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Handle PDF file upload, extract text, and generate summary
    
    Returns:
        JSON with doc_id, summary, and text_length
    """
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file part in request'}), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Secure the filename
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save file
        file.save(filepath)
        print(f"File saved: {filepath}")
        
        # Extract text from PDF
        print("Extracting text from PDF...")
        text = extract_text_from_pdf(filepath)
        
        if not text or len(text.strip()) == 0:
            return jsonify({'error': 'No text could be extracted from PDF'}), 400
        
        print(f"Extracted {len(text)} characters")
        
        # Generate summary
        print("Generating summary...")
        summary = generate_summary(text, max_length=200, min_length=50)
        print("Summary generated successfully")
        
        # Store document text for Q&A
        doc_id = filename
        document_store[doc_id] = text
        
        # Clean up: optionally delete uploaded file
        # os.remove(filepath)  # Uncomment to delete after processing
        
        return jsonify({
            'doc_id': doc_id,
            'summary': summary,
            'text_length': len(text),
            'message': 'File processed successfully'
        }), 200
    
    except Exception as e:
        print(f"Error in upload_file: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/ask', methods=['POST'])
def ask_question():
    """
    Handle question answering based on uploaded document
    
    Expects JSON:
        {
            "doc_id": "document_id",
            "question": "user's question"
        }
    
    Returns:
        JSON with answer and confidence
    """
    try:
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        doc_id = data.get('doc_id')
        question = data.get('question')
        
        # Validate inputs
        if not doc_id:
            return jsonify({'error': 'Missing doc_id'}), 400
        
        if not question:
            return jsonify({'error': 'Missing question'}), 400
        
        # Check if document exists
        if doc_id not in document_store:
            return jsonify({'error': 'Document not found. Please upload the document first.'}), 404
        
        # Get document text
        context = document_store[doc_id]
        
        # Answer question
        print(f"Answering question: {question}")
        result = answer_question(context, question)
        print(f"Answer: {result['answer']}")
        
        return jsonify(result), 200
    
    except Exception as e:
        print(f"Error in ask_question: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/documents', methods=['GET'])
def list_documents():
    """List all uploaded documents"""
    docs = list(document_store.keys())
    return jsonify({
        'documents': docs,
        'count': len(docs)
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Starting Studdy-Buddy Backend Server")
    print("="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
