# PDF Data Extractor - Usage Guide

This guide provides detailed instructions on how to use the PDF Data Extractor application.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Uploading PDFs](#uploading-pdfs)
3. [Text Extraction](#text-extraction)
4. [Table Extraction](#table-extraction)
5. [Metadata Extraction](#metadata-extraction)
6. [Searching Text](#searching-text)
7. [Exporting Data](#exporting-data)
8. [API Usage](#api-usage)
9. [Troubleshooting](#troubleshooting)

---

## Getting Started

### Accessing the Application

Once the application is running, open your web browser and navigate to:
- **Local Development**: `http://localhost:5000`
- **Docker**: `http://localhost:5000`
- **Production**: Your configured domain

### Interface Overview

The main interface consists of:
1. **Header** - Application title and description
2. **Upload Section** - Drag-and-drop or click to upload PDFs
3. **Options Section** - Select extraction types
4. **Results Section** - View and export extracted data

---

## Uploading PDFs

### Method 1: Drag and Drop

1. Locate your PDF file in your file manager
2. Drag the file over the upload area
3. Drop the file when the area highlights
4. Wait for the upload confirmation

### Method 2: Click to Browse

1. Click the "Browse Files" button
2. Navigate to your PDF file in the file dialog
3. Select the file and click "Open"
4. Wait for the upload confirmation

### File Requirements

- **Format**: PDF files only (`.pdf`)
- **Maximum Size**: 50MB (configurable)
- **Encryption**: Unencrypted PDFs work best; some encrypted PDFs may have limited extraction

### After Upload

Once uploaded successfully, you'll see:
- File name displayed
- File size information
- "Remove" button to clear the file
- Extraction options become visible

---

## Text Extraction

### Extracting All Text

1. Upload your PDF file
2. Select "Text" from the extraction options (or "All" for everything)
3. Click "Extract Data"
4. View results in the "Text" tab

### Text Results Include

- **Full Text**: Complete text content from all pages
- **Page Breakdown**: Text organized by page number
- **Statistics**: Word count and character count
- **Formatting**: Preserved paragraph structure

### Tips for Better Text Extraction

- **Scanned PDFs**: May require OCR (not included in basic extraction)
- **Complex Layouts**: Multi-column PDFs may merge columns
- **Special Characters**: Unicode characters are preserved

---

## Table Extraction

### Extracting Tables

1. Upload your PDF file
2. Select "Tables" from extraction options
3. Click "Extract Data"
4. View results in the "Tables" tab

### Table Results Include

- **Table Count**: Total number of tables found
- **Page Location**: Which page each table appears on
- **Headers**: Automatically detected header rows
- **Data**: Structured rows and columns

### Table Detection Features

- Automatic table boundary detection
- Header row identification
- Cell content preservation
- Merged cell handling

### Exporting Tables

- Click "Export CSV" to download all tables
- Each table is labeled with its page number
- Headers are preserved in the export

---

## Metadata Extraction

### Extracting Document Metadata

1. Upload your PDF file
2. Select "Metadata" from extraction options
3. Click "Extract Data"
4. View results in the "Metadata" tab

### Metadata Categories

#### File Information
- Filename and path
- File size
- Creation date
- Last modified date

#### Document Properties
- Title
- Author
- Subject
- Keywords
- Creator application
- PDF producer
- Creation date
- Modification date

#### Page Information
- Total page count
- Page dimensions
- Page orientation

---

## Searching Text

### Performing a Search

1. Upload and extract data from your PDF
2. Enter your search term in the search box
3. Click "Search" or press Enter
4. View results in the "Search Results" tab

### Search Features

- **Case-Insensitive**: Searches ignore capitalization by default
- **Context Display**: Shows text surrounding each match
- **Match Highlighting**: Search terms are highlighted
- **Page References**: Shows which pages contain matches
- **Match Count**: Displays total matches found

### Search Tips

- Use specific terms for better results
- Partial words are supported
- Multiple words search for the exact phrase

---

## Exporting Data

### Export to JSON

1. Complete your extraction
2. Click "Export JSON"
3. Save the downloaded file

**JSON Export Contains:**
- All extracted text
- All tables with structure
- Complete metadata
- Statistics and counts

### Export to CSV

1. Complete your extraction
2. Click "Export CSV"
3. Save the downloaded file

**CSV Export Contains:**
- Text content (truncated for large documents)
- Tables in tabular format
- Metadata as key-value pairs

### Generating Reports

For comprehensive HTML reports:

```bash
curl -X POST http://localhost:5000/api/export/report \
  -H "Content-Type: application/json" \
  -d '{"filepath": "/path/to/uploaded/file.pdf"}'
```

---

## API Usage

### Upload a PDF

```bash
curl -X POST http://localhost:5000/api/pdf/upload \
  -F "file=@/path/to/document.pdf"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "filename": "document_abc123.pdf",
    "filepath": "/app/uploads/document_abc123.pdf",
    "size": 1024000,
    "size_formatted": "1000.00 KB"
  }
}
```

### Extract Text

```bash
curl -X POST http://localhost:5000/api/pdf/extract/text \
  -H "Content-Type: application/json" \
  -d '{"filepath": "/app/uploads/document_abc123.pdf"}'
```

### Extract Tables

```bash
curl -X POST http://localhost:5000/api/pdf/extract/tables \
  -H "Content-Type: application/json" \
  -d '{"filepath": "/app/uploads/document_abc123.pdf"}'
```

### Extract Metadata

```bash
curl -X POST http://localhost:5000/api/pdf/extract/metadata \
  -H "Content-Type: application/json" \
  -d '{"filepath": "/app/uploads/document_abc123.pdf"}'
```

### Search Text

```bash
curl -X POST http://localhost:5000/api/pdf/search \
  -H "Content-Type: application/json" \
  -d '{
    "filepath": "/app/uploads/document_abc123.pdf",
    "query": "search term",
    "case_sensitive": false
  }'
```

### Export to JSON

```bash
curl -X POST http://localhost:5000/api/export/json \
  -H "Content-Type: application/json" \
  -d '{
    "filepath": "/app/uploads/document_abc123.pdf",
    "include": ["text", "tables", "metadata"],
    "download": true
  }' \
  -o export.json
```

---

## Troubleshooting

### Common Issues

#### "File type not allowed"
- Ensure your file has a `.pdf` extension
- Check that the file is a valid PDF

#### "File too large"
- Default limit is 50MB
- Compress your PDF or contact administrator

#### "No text extracted"
- PDF may be image-based (scanned)
- Try OCR processing first

#### "No tables found"
- Tables must have visible borders or clear structure
- Complex layouts may not be detected

#### "Upload failed"
- Check your internet connection
- Verify server is running
- Check server logs for errors

### Getting Help

1. Check the console for error messages
2. Review server logs
3. Test with a known-working PDF
4. Contact support with error details

### Server Logs

For Docker deployments:
```bash
docker-compose logs pdf-extractor
```

For local development:
Check the terminal where Flask is running.

---

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Search | `Enter` in search box |
| New Extraction | Click "New Extraction" button |

---

## Best Practices

1. **Use small PDFs for testing** - Verify extraction works before processing large files
2. **Check table structure** - Not all tables are detected automatically
3. **Review extracted text** - Some formatting may be lost
4. **Export regularly** - Save your work frequently
5. **Clear old files** - Remove uploaded files when done

---

*Last Updated: August 2025*
