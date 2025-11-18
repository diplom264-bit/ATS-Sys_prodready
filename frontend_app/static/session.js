// Session Management
class SessionManager {
    static KEYS = {
        SESSION_ID: 'current_session_id',
        RESUME_ID: 'current_resume_id',
        ANALYSIS_DATA: 'current_analysis_data'
    };

    static setSession(sessionId, resumeId = null) {
        if (sessionId) {
            localStorage.setItem(this.KEYS.SESSION_ID, sessionId);
        }
        if (resumeId) {
            localStorage.setItem(this.KEYS.RESUME_ID, resumeId);
        }
    }

    static getSessionId() {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get('session_id') || localStorage.getItem(this.KEYS.SESSION_ID);
    }

    static getResumeId() {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get('id') || localStorage.getItem(this.KEYS.RESUME_ID);
    }

    static storeAnalysisData(data) {
        localStorage.setItem(this.KEYS.ANALYSIS_DATA, JSON.stringify(data));
    }

    static getAnalysisData() {
        const stored = localStorage.getItem(this.KEYS.ANALYSIS_DATA);
        return stored ? JSON.parse(stored) : null;
    }

    static clear() {
        Object.values(this.KEYS).forEach(key => localStorage.removeItem(key));
    }

    static buildUrl(path, params = {}) {
        const url = new URL(path, window.location.origin);
        Object.entries(params).forEach(([key, value]) => {
            if (value) url.searchParams.set(key, value);
        });
        return url.toString();
    }
}

// Navigation Helper
class NavigationHelper {
    static redirectToScreening(sessionId = null) {
        const url = SessionManager.buildUrl('/screening', { 
            session_id: sessionId || SessionManager.getSessionId() 
        });
        window.location.href = url;
    }

    static redirectToCandidateDetails(resumeId) {
        const url = SessionManager.buildUrl('/candidate-details', { id: resumeId });
        window.location.href = url;
    }

    static redirectToUpload() {
        window.location.href = '/';
    }
}

// Loading State Manager
class LoadingManager {
    static show(elementId, message = 'Loading...') {
        const element = document.getElementById(elementId);
        if (element) {
            element.classList.remove('hidden');
            const messageEl = element.querySelector('.loading-message');
            if (messageEl) messageEl.textContent = message;
        }
    }

    static hide(elementId) {
        const element = document.getElementById(elementId);
        if (element) {
            element.classList.add('hidden');
        }
    }

    static setButtonLoading(buttonId, isLoading, loadingText = 'Loading...') {
        const button = document.getElementById(buttonId);
        if (!button) return;

        if (isLoading) {
            button.dataset.originalText = button.textContent;
            button.textContent = loadingText;
            button.disabled = true;
        } else {
            button.textContent = button.dataset.originalText || button.textContent;
            button.disabled = false;
        }
    }
}