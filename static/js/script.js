// static/js/script.js

// Document ready function
document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initComponents();
});

// Initialize all components
function initComponents() {
    // Initialize tooltips
    initTooltips();
    
    // Initialize image preview functionality
    initImagePreview();
    
    // Initialize smooth scrolling
    initSmoothScrolling();
    
    // Initialize loading animations
    initLoadingAnimations();
    
    // Initialize progress bar
    initProgressBar();
    
    // Initialize scroll animations
    initScrollAnimations();
    
    // Initialize particle effect
    initParticleEffect();
    
    // Initialize theme switcher
    initThemeSwitcher();
}

// Tooltip initialization
function initTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
}

function showTooltip(e) {
    const tooltipText = this.getAttribute('data-tooltip');
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = tooltipText;
    document.body.appendChild(tooltip);
    
    const rect = this.getBoundingClientRect();
    tooltip.style.top = (rect.top - tooltip.offsetHeight - 10) + 'px';
    tooltip.style.left = (rect.left + (rect.width - tooltip.offsetWidth) / 2) + 'px';
}

function hideTooltip() {
    const tooltip = document.querySelector('.tooltip');
    if (tooltip) {
        tooltip.remove();
    }
}

// Image preview functionality
function initImagePreview() {
    const fileInput = document.getElementById('file-input');
    const previewContainer = document.getElementById('preview-container');
    const previewImage = document.getElementById('preview-image');
    const dropZone = document.getElementById('drop-zone');
    
    if (fileInput && previewContainer && previewImage && dropZone) {
        // Drag and drop events
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, preventDefaults, false);
        });
        
        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, highlight, false);
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, unhighlight, false);
        });
        
        dropZone.addEventListener('drop', handleDrop, false);
        
        // File input change event
        fileInput.addEventListener('change', function() {
            handleFiles(this.files);
        });
        
        // Click on drop zone to open file dialog
        dropZone.addEventListener('click', function() {
            fileInput.click();
        });
    }
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function highlight() {
    const dropZone = document.getElementById('drop-zone');
    dropZone.classList.add('drag-over');
}

function unhighlight() {
    const dropZone = document.getElementById('drop-zone');
    dropZone.classList.remove('drag-over');
}

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    const fileInput = document.getElementById('file-input');
    fileInput.files = files;
    handleFiles(files);
}

function handleFiles(files) {
    if (files.length > 0) {
        const file = files[0];
        if (file.type.match('image.*')) {
            const reader = new FileReader();
            
            reader.onload = function(e) {
                const previewImage = document.getElementById('preview-image');
                const previewContainer = document.getElementById('preview-container');
                
                previewImage.src = e.target.result;
                previewContainer.style.display = 'block';
                
                // Apply some image enhancement for X-rays
                enhanceImagePreview(previewImage);
                
                // Animate the preview container
                previewContainer.style.opacity = '0';
                previewContainer.style.transform = 'scale(0.8)';
                
                setTimeout(() => {
                    previewContainer.style.opacity = '1';
                    previewContainer.style.transform = 'scale(1)';
                    previewContainer.classList.add('animate__pulse');
                }, 100);
            }
            
            reader.readAsDataURL(file);
        }
    }
}

// Simple image enhancement for X-ray preview
function enhanceImagePreview(imgElement) {
    imgElement.style.filter = 'contrast(1.2) brightness(1.1) grayscale(0.1)';
}

// Smooth scrolling for navigation
function initSmoothScrolling() {
    const navLinks = document.querySelectorAll('a[href^="#"]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Loading animations
function initLoadingAnimations() {
    // Add loading animation to form submission
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitButton = this.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                submitButton.disabled = true;
                submitButton.classList.add('loading');
            }
        });
    });
}

// Progress bar for page loading
function initProgressBar() {
    // Create progress bar
    const progressBar = document.createElement('div');
    progressBar.className = 'progress-bar';
    document.body.appendChild(progressBar);
    
    // Update progress bar on scroll
    window.addEventListener('scroll', function() {
        const winHeight = window.innerHeight;
        const docHeight = document.documentElement.scrollHeight;
        const winScroll = window.scrollY;
        const scrolled = (winScroll / (docHeight - winHeight)) * 100;
        progressBar.style.width = scrolled + '%';
    });
}

// Scroll animations for elements
function initScrollAnimations() {
    const animatedElements = document.querySelectorAll('.feature-card, .tech-item, .about-section');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1
    });
    
    animatedElements.forEach(element => {
        observer.observe(element);
    });
}

// Particle effect for hero section
function initParticleEffect() {
    const heroSection = document.querySelector('.hero');
    if (!heroSection) return;
    
    const canvas = document.createElement('canvas');
    canvas.id = 'particle-canvas';
    canvas.style.position = 'absolute';
    canvas.style.top = '0';
    canvas.style.left = '0';
    canvas.style.width = '100%';
    canvas.style.height = '100%';
    canvas.style.zIndex = '0';
    canvas.style.pointerEvents = 'none';
    
    heroSection.appendChild(canvas);
    heroSection.style.position = 'relative';
    
    const ctx = canvas.getContext('2d');
    canvas.width = heroSection.offsetWidth;
    canvas.height = heroSection.offsetHeight;
    
    const particles = [];
    const particleCount = 30;
    
    for (let i = 0; i < particleCount; i++) {
        particles.push({
            x: Math.random() * canvas.width,
            y: Math.random() * canvas.height,
            radius: Math.random() * 2 + 1,
            speed: Math.random() * 0.5 + 0.1,
            opacity: Math.random() * 0.5 + 0.1
        });
    }
    
    function animateParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        particles.forEach(particle => {
            ctx.beginPath();
            ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(255, 255, 255, ${particle.opacity})`;
            ctx.fill();
            
            particle.y += particle.speed;
            
            if (particle.y > canvas.height) {
                particle.y = 0;
                particle.x = Math.random() * canvas.width;
            }
        });
        
        requestAnimationFrame(animateParticles);
    }
    
    animateParticles();
    
    // Resize canvas when window resizes
    window.addEventListener('resize', function() {
        canvas.width = heroSection.offsetWidth;
        canvas.height = heroSection.offsetHeight;
    });
}

// Theme switcher
function initThemeSwitcher() {
    const themeToggle = document.createElement('button');
    themeToggle.id = 'theme-toggle';
    themeToggle.innerHTML = '<i class="fas fa-moon"></i>';
    themeToggle.style.position = 'fixed';
    themeToggle.style.bottom = '20px';
    themeToggle.style.right = '20px';
    themeToggle.style.zIndex = '1000';
    themeToggle.style.background = 'var(--primary)';
    themeToggle.style.color = 'white';
    themeToggle.style.border = 'none';
    themeToggle.style.borderRadius = '50%';
    themeToggle.style.width = '50px';
    themeToggle.style.height = '50px';
    themeToggle.style.cursor = 'pointer';
    themeToggle.style.boxShadow = 'var(--shadow)';
    themeToggle.style.transition = 'var(--transition)';
    
    themeToggle.addEventListener('click', function() {
        document.body.classList.toggle('dark-theme');
        if (document.body.classList.contains('dark-theme')) {
            this.innerHTML = '<i class="fas fa-sun"></i>';
        } else {
            this.innerHTML = '<i class="fas fa-moon"></i>';
        }
    });
    
    document.body.appendChild(themeToggle);
}

// Notification system
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Remove notification after animation
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Export functionality
function exportResults(data, filename = 'pneumonia-detection-results.json') {
    const dataStr = JSON.stringify(data, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    
    const exportFileDefaultName = filename;
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
}

// Initialize when window is fully loaded
window.onload = function() {
    // Add animation to elements
    const animateElements = document.querySelectorAll('.feature-card, .cta-button');
    animateElements.forEach((element, index) => {
        element.style.animationDelay = `${index * 0.1}s`;
        element.classList.add('animate-in');
    });
    
    // Removed the welcome notification
};

// Add dark theme styles
const darkThemeStyles = `
    <style id="dark-theme-styles">
        .dark-theme {
            --light: #2c3e50;
            --dark: #ecf0f1;
            --gray: #bdc3c7;
            --light-gray: #7f8c8d;
            --white: #2c3e50;
        }
        
        .dark-theme body {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #ecf0f1;
        }
        
        .dark-theme .feature-card,
        .dark-theme .upload-container,
        .dark-theme .result-container,
        .dark-theme .about-content {
            background: #1e272e;
            color: #ecf0f1;
        }
        
        .dark-theme .tech-item {
            background: #2c3e50;
        }
        
        .dark-theme .result-explanation {
            background: #2c3e50;
        }
        
        .dark-theme .image-card {
            background: #2c3e50;
        }
        
        .dark-theme .disclaimer {
            background: #34495e;
            border-left-color: #f39c12;
        }
        
        .dark-theme .disclaimer p {
            color: #f1c40f;
        }
    </style>
`;

document.head.insertAdjacentHTML('beforeend', darkThemeStyles);