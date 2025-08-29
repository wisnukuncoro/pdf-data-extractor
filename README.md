# PDF Data Extractor

A comprehensive web-based tool for extracting and analyzing data from PDF documents. Built with Python Flask backend and vanilla JavaScript frontend, this application demonstrates practical data extraction, processing, and export capabilities.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

### 📝 Text Extraction
- Extract all text content from PDF documents
- Page-by-page text extraction
- Word and character count statistics
- Text search with context highlighting

### 📊 Table Extraction
- Automatic table detection in PDFs
- Structured data extraction
- Header row detection
- Export tables to CSV format

### ℹ️ Metadata Extraction
- Document properties (title, author, creation date)
- File information (size, page count)
- Security and encryption status
- Document structure and bookmarks

### 📤 Export Options
- Export to JSON format
- Export to CSV format
- Generate HTML reports
- Download individual tables

### 🔍 Search Functionality
- Full-text search within documents
- Case-sensitive/insensitive search
- Context snippets around matches
- Match highlighting

## Project Structure

```
pdf-data-extractor/
├── backend/
│   ├── app/
│   │   ├── config.py          # Application configuration
│   │   ├── main.py            # Flask app factory
│   │   ├── routes/
│   │   │   ├── main.py        # Main routes
│   │   │   ├── pdf.py         # PDF extraction routes
│   │   │   └── export.py      # Export routes
│   │   ├── services/
│   │   │   ├── text_extractor.py     # Text extraction service
│   │   │   ├── table_extractor.py    # Table extraction service
│   │   │   ├── metadata_extractor.py # Metadata extraction service
│   │   │   ├── data_exporter.py      # Export service
│   │   │   └── batch_processor.py    # Batch processing service
│   │   └── utils/
│   │       └── file_handler.py       # File utilities
│   └── requirements.txt
├── frontend/
│   ├── templates/
│   │   └── index.html         # Main HTML template
│   └── static/
│       ├── css/
│       │   └── style.css      # Application styles
│       └── js/
│           └── app.js         # Frontend JavaScript
├── tests/
│   ├── test_file_handler.py   # File handler tests
│   └── test_extractors.py     # Extractor tests
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/wisnukuncoro/pdf-data-extractor.git
cd pdf-data-extractor
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r backend/requirements.txt
```

4. Copy environment file:
```bash
cp .env.example .env
```

5. Run the application:
```bash
python -m backend.app.main
```

6. Open your browser and navigate to `http://localhost:5000`

### Using Docker

1. Build and run with Docker Compose:
```bash
docker-compose up --build
```

2. Access the application at `http://localhost:5000`

For production with Nginx:
```bash
docker-compose --profile production up --build
```

## API Endpoints

### Upload
- `POST /api/pdf/upload` - Upload a PDF file

### Extraction
- `POST /api/pdf/extract/text` - Extract text from PDF
- `POST /api/pdf/extract/tables` - Extract tables from PDF
- `POST /api/pdf/extract/metadata` - Extract metadata from PDF
- `POST /api/pdf/search` - Search text within PDF

### Export
- `POST /api/export/json` - Export results as JSON
- `POST /api/export/csv` - Export results as CSV
- `POST /api/export/report` - Generate HTML report

### Utilities
- `GET /health` - Health check endpoint
- `DELETE /api/pdf/delete/<filename>` - Delete uploaded file

## Technologies Used

### Backend
- **Flask** - Web framework
- **pdfplumber** - PDF text and table extraction
- **PyPDF2** - PDF metadata extraction
- **pandas** - Data processing
- **Gunicorn** - Production WSGI server

### Frontend
- **Vanilla JavaScript** - No framework dependencies
- **CSS3** - Modern styling with CSS Grid and Flexbox
- **Drag & Drop API** - File upload interface

### DevOps
- **Docker** - Containerization
- **Nginx** - Reverse proxy
- **pytest** - Testing framework

## Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest

# Run with coverage
pytest --cov=backend
```

## Configuration

Environment variables can be set in `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment mode | `development` |
| `SECRET_KEY` | Flask secret key | `dev-secret-key` |
| `UPLOAD_FOLDER` | Upload directory | `./uploads` |
| `TEMP_FOLDER` | Temp directory | `./temp` |
| `MAX_CONTENT_LENGTH` | Max upload size | `50MB` |

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Wisnu**
- GitHub: [@wisnukuncoro](https://github.com/wisnukuncoro)
- Email: wisnujati29@gmail.com

## Acknowledgments

- [pdfplumber](https://github.com/jsvine/pdfplumber) - Excellent PDF extraction library
- [PyPDF2](https://github.com/py-pdf/pypdf) - PDF manipulation library
- [Flask](https://flask.palletsprojects.com/) - Lightweight web framework
