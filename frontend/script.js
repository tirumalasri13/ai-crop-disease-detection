// ============================================================================
// 🌱 CropDoctor AI - JavaScript Functionality
// ============================================================================

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:5000';

// DOM Elements
const elements = {
    // Upload Section
    uploadArea: document.getElementById('uploadArea'),
    fileInput: document.getElementById('fileInput'),
    browseBtn: document.getElementById('browseBtn'),
    imagePreview: document.getElementById('imagePreview'),
    previewImage: document.getElementById('previewImage'),
    removeBtn: document.getElementById('removeBtn'),
    analyzeBtn: document.getElementById('analyzeBtn'),
    
    // Results Section
    resultsSection: document.getElementById('resultsSection'),
    resultPreview: document.getElementById('resultPreview'),
    diseaseName: document.getElementById('diseaseName'),
    confidenceValue: document.getElementById('confidenceValue'),
    cropType: document.getElementById('cropType'),
    severityLevel: document.getElementById('severityLevel'),
    confidenceLevel: document.getElementById('confidenceLevel'),
    healthStatus: document.getElementById('healthStatus'),
    
    // Advice Tabs
    tabBtns: document.querySelectorAll('.tab-btn'),
    tabPanes: document.querySelectorAll('.tab-pane'),
    
    // Advice Lists
    immediateActions: document.getElementById('immediateActions'),
    preventiveMeasures: document.getElementById('preventiveMeasures'),
    organicTreatments: document.getElementById('organicTreatments'),
    chemicalTreatments: document.getElementById('chemicalTreatments'),
    
    // Action Buttons
    newAnalysisBtn: document.getElementById('newAnalysisBtn'),
    downloadReportBtn: document.getElementById('downloadReportBtn'),
    
    // Loading
    loadingOverlay: document.getElementById('loadingOverlay')
};

// Current state
let currentFile = null;

// ============================================================================
// 🎯 EVENT LISTENERS
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    checkAPIHealth();
});

function initializeEventListeners() {
    // File upload events
    elements.browseBtn.addEventListener('click', () => elements.fileInput.click());
    elements.fileInput.addEventListener('change', handleFileSelect);
    elements.uploadArea.addEventListener('click', () => elements.fileInput.click());
    
    // Drag and drop events
    elements.uploadArea.addEventListener('dragover', handleDragOver);
    elements.uploadArea.addEventListener('dragleave', handleDragLeave);
    elements.uploadArea.addEventListener('drop', handleFileDrop);
    
    // Remove image
    elements.removeBtn.addEventListener('click', removeImage);
    
    // Analyze button
    elements.analyzeBtn.addEventListener('click', analyzeImage);
    
    // Tab switching
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });
    
    // Action buttons
    elements.newAnalysisBtn.addEventListener('click', resetAnalysis);
    elements.downloadReportBtn.addEventListener('click', downloadReport);
}

// ============================================================================
// 📁 FILE HANDLING
// ============================================================================

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        validateAndPreviewFile(file);
    }
}

function handleDragOver(event) {
    event.preventDefault();
    elements.uploadArea.classList.add('drag-over');
}

function handleDragLeave(event) {
    event.preventDefault();
    elements.uploadArea.classList.remove('drag-over');
}

function handleFileDrop(event) {
    event.preventDefault();
    elements.uploadArea.classList.remove('drag-over');
    
    const file = event.dataTransfer.files[0];
    if (file) {
        validateAndPreviewFile(file);
    }
}

function validateAndPreviewFile(file) {
    // Check file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp'];
    if (!validTypes.includes(file.type)) {
        showNotification('Please select a valid image file (JPG, PNG, GIF, BMP)', 'error');
        return;
    }
    
    // Check file size (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
        showNotification('File size must be less than 5MB', 'error');
        return;
    }
    
    currentFile = file;
    previewImage(file);
    elements.analyzeBtn.disabled = false;
}

function previewImage(file) {
    const reader = new FileReader();
    
    reader.onload = function(e) {
        elements.previewImage.src = e.target.result;
        elements.imagePreview.style.display = 'block';
        elements.uploadArea.style.display = 'none';
    };
    
    reader.readAsDataURL(file);
}

function removeImage() {
    currentFile = null;
    elements.fileInput.value = '';
    elements.imagePreview.style.display = 'none';
    elements.uploadArea.style.display = 'block';
    elements.analyzeBtn.disabled = true;
}

// ============================================================================
// ============================================================================
// 🔍 IMAGE ANALYSIS
// ============================================================================

async function analyzeImage() {
    if (!currentFile) {
        showNotification('Please select an image first', 'error');
        return;
    }

    showLoading(true);
    
    try {
        const formData = new FormData();
        formData.append('file', currentFile);
        
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result);
            showNotification('Analysis completed successfully!', 'success');
        } else {
            throw new Error(result.error || 'Analysis failed');
        }
        
    } catch (error) {
        console.error('Analysis error:', error);
        showNotification(`Analysis failed: ${error.message}`, 'error');
        // Show demo results for testing
        displayDemoResults();
    } finally {
        showLoading(false);
    }
}

function displayResults(data) {
    // Update main results
    elements.resultPreview.src = elements.previewImage.src;
    elements.diseaseName.textContent = formatDiseaseName(data.prediction.disease);
    elements.confidenceValue.textContent = `${(data.prediction.confidence * 100).toFixed(1)}%`;
    elements.cropType.textContent = data.prediction.crop;
    elements.severityLevel.textContent = data.prediction.severity;
    elements.confidenceLevel.textContent = `${(data.prediction.confidence * 100).toFixed(1)}%`;
    
    // Update health status
    if (data.prediction.is_healthy) {
        elements.healthStatus.innerHTML = '<i class="fas fa-check-circle"></i><span>Your plant appears healthy!</span>';
        elements.healthStatus.style.background = 'var(--success)';
    } else {
        elements.healthStatus.innerHTML = '<i class="fas fa-exclamation-triangle"></i><span>Disease detected - treatment needed</span>';
        elements.healthStatus.style.background = 'var(--warning)';
    }
    
    // Update management advice
    updateAdviceLists(data.management_advice);
    
    // Show results section
    elements.resultsSection.style.display = 'block';
    
    // Scroll to results
    elements.resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function updateAdviceLists(advice) {
    // Clear existing lists
    elements.immediateActions.innerHTML = '';
    elements.preventiveMeasures.innerHTML = '';
    elements.organicTreatments.innerHTML = '';
    elements.chemicalTreatments.innerHTML = '';
    
    // Populate advice lists
    if (advice.immediate_actions) {
        advice.immediate_actions.forEach(action => {
            const li = document.createElement('li');
            li.textContent = action;
            elements.immediateActions.appendChild(li);
        });
    }
    
    if (advice.preventive_measures) {
        advice.preventive_measures.forEach(measure => {
            const li = document.createElement('li');
            li.textContent = measure;
            elements.preventiveMeasures.appendChild(li);
        });
    }
    
    if (advice.organic_treatments) {
        advice.organic_treatments.forEach(treatment => {
            const li = document.createElement('li');
            li.textContent = treatment;
            elements.organicTreatments.appendChild(li);
        });
    }
    
    if (advice.chemical_treatments) {
        advice.chemical_treatments.forEach(treatment => {
            const li = document.createElement('li');
            li.textContent = treatment;
            elements.chemicalTreatments.appendChild(li);
        });
    }
}

// ============================================================================
// 🎯 TAB MANAGEMENT
// ============================================================================

function switchTab(tabName) {
    // Update active tab button
    elements.tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    // Show active tab pane
    elements.tabPanes.forEach(pane => {
        pane.classList.toggle('active', pane.id === `${tabName}-tab`);
    });
}

// ============================================================================
// ============================================================================
// 🔧 UTILITY FUNCTIONS
// ============================================================================

function formatDiseaseName(disease) {
    // Convert "Tomato___Early_blight" to "Tomato Early Blight"
    return disease.replace(/___/g, ' ').replace(/_/g, ' ');
}

function showLoading(show) {
    elements.loadingOverlay.style.display = show ? 'flex' : 'none';
}

function showNotification(message, type = 'info') {
    // Remove existing notification
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }
    
    // Create new notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
        </div>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 100px;
        right: 20px;
        background: ${getNotificationColor(type)};
        color: white;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: var(--shadow-lg);
        z-index: 10000;
        max-width: 400px;
        animation: slideInRight 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }
    }, 5000);
}

function getNotificationIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        warning: 'exclamation-triangle',
        info: 'info-circle'
    };
    return icons[type] || 'info-circle';
}

function getNotificationColor(type) {
    const colors = {
        success: 'var(--success)',
        error: 'var(--danger)',
        warning: 'var(--warning)',
        info: 'var(--secondary)'
    };
    return colors[type] || 'var(--secondary)';
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// ============================================================================
// 🔄 RESET & DOWNLOAD
// ============================================================================

function resetAnalysis() {
    // Reset file input
    removeImage();
    
    // Hide results section
    elements.resultsSection.style.display = 'none';
    
    // Scroll back to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    showNotification('Ready for new analysis', 'info');
}

function downloadReport() {
    // Create a simple report
    const diseaseName = elements.diseaseName.textContent;
    const confidence = elements.confidenceValue.textContent;
    const cropType = elements.cropType.textContent;
    
    const report = `
Crop Disease Analysis Report
============================

Disease: ${diseaseName}
Confidence: ${confidence}
Crop Type: ${cropType}
Date: ${new Date().toLocaleDateString()}
Time: ${new Date().toLocaleTimeString()}

Management Recommendations:
- ${Array.from(elements.immediateActions.children).map(li => li.textContent).join('\n- ')}

Generated by CropDoctor AI
    `;
    
    // Create and download file
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `crop-analysis-${new Date().getTime()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showNotification('Report downloaded successfully', 'success');
}

// ============================================================================
// 🧪 DEMO MODE (Fallback when API is not available)
// ============================================================================

function displayDemoResults() {
    const demoResults = {
        prediction: {
            disease: 'Tomato___Early_blight',
            confidence: 0.89,
            crop: 'Tomato',
            severity: 'High',
            is_healthy: false
        },
        management_advice: {
            immediate_actions: [
                'Remove and destroy infected leaves immediately',
                'Avoid overhead watering to prevent spread',
                'Improve air circulation around plants'
            ],
            preventive_measures: [
                'Practice crop rotation (3-4 years)',
                'Use disease-resistant tomato varieties',
                'Ensure proper plant spacing for air flow',
                'Water at soil level, not on leaves'
            ],
            organic_treatments: [
                'Copper-based fungicide spray every 7-10 days',
                'Baking soda solution (1 tbsp per gallon of water)',
                'Neem oil application as preventive measure'
            ],
            chemical_treatments: [
                'Chlorothalonil (Daconil) applied early in season',
                'Mancozeb fungicide for severe infections',
                'Follow label instructions carefully'
            ]
        }
    };
    
    displayResults(demoResults);
    showNotification('Demo results shown (API connection issue)', 'warning');
}

// ============================================================================
// 🔍 API HEALTH CHECK
// ============================================================================

async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ API is healthy');
        } else {
            console.warn('⚠️ API health check failed');
        }
    } catch (error) {
        console.warn('⚠️ API connection failed, demo mode available');
    }
}

// ============================================================================
// 📱 RESPONSIVE DESIGN ENHANCEMENTS
// ============================================================================

function handleResponsiveDesign() {
    // Adjust layout for mobile
    if (window.innerWidth < 768) {
        document.querySelector('.hero-container').style.gridTemplateColumns = '1fr';
        document.querySelector('.results-grid').style.gridTemplateColumns = '1fr';
        document.querySelector('.steps-grid').style.gridTemplateColumns = '1fr';
        document.querySelector('.action-buttons').style.flexDirection = 'column';
    } else {
        document.querySelector('.hero-container').style.gridTemplateColumns = '1fr 1fr';
        document.querySelector('.results-grid').style.gridTemplateColumns = '1fr 1fr';
        document.querySelector('.steps-grid').style.gridTemplateColumns = 'repeat(3, 1fr)';
        document.querySelector('.action-buttons').style.flexDirection = 'row';
    }
}

// Initialize responsive design
window.addEventListener('resize', handleResponsiveDesign);
window.addEventListener('load', handleResponsiveDesign);

// ============================================================================
// 🎉 APPLICATION READY
// ============================================================================

console.log('🌱 CropDoctor AI Frontend Loaded Successfully!');
console.log('🚀 API Base URL:', API_BASE_URL);