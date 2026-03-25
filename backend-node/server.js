const express = require('express');
const cors = require('cors');
const multer = require('multer');
const axios = require('axios');
const fs = require('fs');
const path = require('path');
const FormData = require('form-data');

const app = express();
const PORT = process.env.PORT || 3000;
const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:8000';

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Ensure uploads directory exists
const uploadsDir = path.join(__dirname, 'uploads');
if (!fs.existsSync(uploadsDir)) {
    fs.mkdirSync(uploadsDir, { recursive: true });
}

// Configure Multer for file uploads
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, uploadsDir);
    },
    filename: (req, file, cb) => {
        const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
        cb(null, uniqueSuffix + '-' + file.originalname);
    }
});

const fileFilter = (req, file, cb) => {
    // Temporarily allow all files for debugging
    console.log(`File filter - MIME type: ${file.mimetype}, originalname: ${file.originalname}`);
    cb(null, true);
    
    // Original code (commented out for debugging)
    // const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    // if (allowedTypes.includes(file.mimetype)) {
    //     cb(null, true);
    // } else {
    //     cb(new Error('Invalid file type. Allowed: JPEG, JPG, PNG, WEBP'), false);
    // }
};

const upload = multer({ 
    storage: storage,
    fileFilter: fileFilter,
    limits: {
        fileSize: 10 * 1024 * 1024 // 10MB limit
    }
});

// Health check endpoint
app.get('/', (req, res) => {
    res.json({
        message: 'AI Document Verification API',
        status: 'running',
        version: '1.0.0'
    });
});

// Health check for Python service
app.get('/health', async (req, res) => {
    try {
        const response = await axios.get(`${PYTHON_API_URL}/health`, { timeout: 5000 });
        res.json({
            node_backend: 'healthy',
            python_service: response.data
        });
    } catch (error) {
        res.status(503).json({
            node_backend: 'healthy',
            python_service: 'unreachable',
            error: error.message
        });
    }
});

// Main analyze endpoint
app.post('/analyze', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({
                success: false,
                error: 'No file uploaded. Please provide a file in the "file" field.'
            });
        }

        const filePath = req.file.path;
        const fileName = req.file.originalname;
        const mimeType = req.file.mimetype;

        console.log(`[${new Date().toISOString()}] Processing file: ${fileName}`);
        console.log(`File path: ${filePath}`);
        console.log(`MIME type: ${mimeType}`);
        console.log(`File size: ${req.file.size} bytes`);

        // Create form data for Python API
        const formData = new FormData();
        formData.append('file', fs.createReadStream(filePath), {
            filename: fileName,
            contentType: mimeType
        });

        // Call Python API
        const pythonResponse = await axios.post(
            `${PYTHON_API_URL}/process`,
            formData,
            {
                headers: {
                    ...formData.getHeaders()
                },
                timeout: 60000, // 60 second timeout for processing
                maxBodyLength: Infinity,
                maxContentLength: Infinity
            }
        );

        // Clean up uploaded file (optional - comment out if you want to keep files)
        fs.unlink(filePath, (err) => {
            if (err) console.error('Error deleting file:', err);
        });

        // Return response
        res.json({
            success: true,
            data: pythonResponse.data
        });

    } catch (error) {
        // Clean up file if it exists
        if (req.file && req.file.path) {
            fs.unlink(req.file.path, () => {});
        }

        console.error('Error processing document:', error.message);

        if (error.response) {
            // Python API returned an error
            return res.status(error.response.status).json({
                success: false,
                error: error.response.data.detail || 'Python processing error'
            });
        }

        if (error.code === 'ECONNREFUSED') {
            return res.status(503).json({
                success: false,
                error: 'Python AI service is not running. Please start the Python service first.'
            });
        }

        res.status(500).json({
            success: false,
            error: 'Internal server error: ' + error.message
        });
    }
});

// Error handling middleware
app.use((error, req, res, next) => {
    console.error('Express error:', error);
    
    if (error instanceof multer.MulterError) {
        if (error.code === 'LIMIT_FILE_SIZE') {
            return res.status(400).json({
                success: false,
                error: 'File too large. Maximum size is 10MB.'
            });
        }
    }

    res.status(500).json({
        success: false,
        error: error.message || 'Internal server error'
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        success: false,
        error: 'Endpoint not found'
    });
});

app.listen(PORT, () => {
    console.log('='.repeat(60));
    console.log('AI Document Verification - Node.js Backend');
    console.log('='.repeat(60));
    console.log(`Server running on http://localhost:${PORT}`);
    console.log(`Python API: ${PYTHON_API_URL}`);
    console.log('='.repeat(60));
});
