// Frontend Configuration
const CONFIG = {
    API_BASE_URL: window.location.origin,
    ENDPOINTS: {
        PARSE_JD: '/api/parse-jd-file',
        ANALYZE: '/api/analyze',
        SCREENING_LIST: '/api/screening-list',
        CANDIDATE_DETAILS: '/api/candidate-details',
        GENERATE_REPORT: '/api/generate-report'
    },
    FILE_TYPES: {
        RESUME: ['.pdf', '.docx', '.txt'],
        JD: ['.pdf', '.docx', '.txt']
    },
    LIMITS: {
        MAX_FILE_SIZE: 10 * 1024 * 1024,
        AUTO_DISMISS_TIME: 5000
    },
    TIMEOUTS: {
        UPLOAD: 30000,
        ANALYSIS: 60000
    },
    UI: {
        ERROR_CONTAINER_ID: 'error-container',
        ALERT_CLASSES: {
            error: 'bg-red-100 text-red-700 border border-red-300',
            success: 'bg-green-100 text-green-700 border border-green-300',
            warning: 'bg-yellow-100 text-yellow-700 border border-yellow-300'
        }
    }
};

// API Client with proper error handling
class APIClient {
    static async request(endpoint, options = {}) {
        const url = `${CONFIG.API_BASE_URL}${endpoint}`;
        const defaultOptions = {
            timeout: CONFIG.TIMEOUTS.UPLOAD,
            headers: {
                'Accept': 'application/json'
            }
        };

        try {
            const response = await fetch(url, { ...defaultOptions, ...options });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            }
            return response;
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    }

    static async uploadFile(endpoint, formData) {
        return this.request(endpoint, {
            method: 'POST',
            body: formData,
            timeout: CONFIG.TIMEOUTS.ANALYSIS
        });
    }
}

// Error Handler
class ErrorHandler {
    static show(message, type = 'error') {
        const container = document.getElementById(CONFIG.UI.ERROR_CONTAINER_ID) || this.createErrorContainer();
        const alert = this.createAlert(message, type);
        container.appendChild(alert);
        
        setTimeout(() => {
            if (alert.parentNode) alert.remove();
        }, CONFIG.LIMITS.AUTO_DISMISS_TIME);
    }

    static createAlert(message, type) {
        const alert = document.createElement('div');
        const alertClass = CONFIG.UI.ALERT_CLASSES[type] || CONFIG.UI.ALERT_CLASSES.error;
        alert.className = `alert mb-4 p-4 rounded-md ${alertClass}`;
        
        const messageSpan = document.createElement('span');
        messageSpan.textContent = message;
        
        const closeBtn = document.createElement('button');
        closeBtn.textContent = '×';
        closeBtn.className = 'ml-4 text-lg cursor-pointer';
        closeBtn.addEventListener('click', () => alert.remove());
        
        const wrapper = document.createElement('div');
        wrapper.className = 'flex justify-between items-center';
        wrapper.appendChild(messageSpan);
        wrapper.appendChild(closeBtn);
        
        alert.appendChild(wrapper);
        return alert;
    }

    static createErrorContainer() {
        const container = document.createElement('div');
        container.id = CONFIG.UI.ERROR_CONTAINER_ID;
        container.className = 'fixed top-20 right-4 z-50 max-w-md';
        document.body.appendChild(container);
        return container;
    }

    static clear() {
        const container = document.getElementById(CONFIG.UI.ERROR_CONTAINER_ID);
        if (container) container.innerHTML = '';
    }
}

// File Validator
class FileValidator {
    static validate(file, allowedTypes = CONFIG.FILE_TYPES.RESUME) {
        if (!file) {
            throw new Error('No file selected');
        }

        const extension = '.' + file.name.split('.').pop().toLowerCase();
        if (!allowedTypes.includes(extension)) {
            throw new Error(`Invalid file type. Allowed: ${allowedTypes.join(', ')}`);
        }

        if (file.size > CONFIG.LIMITS.MAX_FILE_SIZE) {
            const maxSizeMB = CONFIG.LIMITS.MAX_FILE_SIZE / 1024 / 1024;
            throw new Error(`File too large. Maximum size: ${maxSizeMB}MB`);
        }

        return true;
    }
}