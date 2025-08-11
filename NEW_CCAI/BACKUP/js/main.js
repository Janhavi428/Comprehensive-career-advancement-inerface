// Main JavaScript for Career Advancement Interface

// Wait for the DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    
    // Enable Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });
    
    // Enable Bootstrap popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'))
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl)
    });
    
    // Add active class to current nav item
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    
    navLinks.forEach(link => {
        const linkPath = new URL(link.href).pathname;
        if (currentPath === linkPath) {
            link.classList.add('active');
        }
    });
    
    // Initialize job search filtering
    const jobSearchInput = document.getElementById('job-search');
    if (jobSearchInput) {
        jobSearchInput.addEventListener('input', function() {
            filterJobs(this.value.toLowerCase());
        });
    }
    
    // Initialize course filtering
    const courseSearchInput = document.getElementById('course-search');
    if (courseSearchInput) {
        courseSearchInput.addEventListener('input', function() {
            filterCourses(this.value.toLowerCase());
        });
    }
    
    // Initialize connections filtering
    const connectionSearchInput = document.getElementById('connection-search');
    if (connectionSearchInput) {
        connectionSearchInput.addEventListener('input', function() {
            filterConnections(this.value.toLowerCase());
        });
    }
    
    // Password confirmation validation
    const passwordField = document.getElementById('password');
    const confirmPasswordField = document.getElementById('confirm_password');
    const registerForm = document.getElementById('register-form');
    
    if (registerForm && passwordField && confirmPasswordField) {
        registerForm.addEventListener('submit', function(event) {
            if (passwordField.value !== confirmPasswordField.value) {
                event.preventDefault();
                const errorDiv = document.createElement('div');
                errorDiv.className = 'alert alert-danger';
                errorDiv.textContent = 'Passwords do not match!';
                
                // Remove any existing error messages
                const existingErrors = document.querySelectorAll('.alert-danger');
                existingErrors.forEach(error => error.remove());
                
                registerForm.prepend(errorDiv);
            }
        });
    }
    
    // File input display for resumes
    const resumeInput = document.getElementById('resume');
    const resumeLabel = document.querySelector('.resume-label');
    
    if (resumeInput && resumeLabel) {
        resumeInput.addEventListener('change', function() {
            if (this.files && this.files[0]) {
                resumeLabel.textContent = this.files[0].name;
            } else {
                resumeLabel.textContent = 'Choose file';
            }
        });
    }
    
    // Assessment chart initialization
    const assessmentResults = document.getElementById('assessment-results-chart');
    if (assessmentResults && window.Chart) {
        renderAssessmentChart();
    }
    
    // Skill tags input enhancement
    const skillInput = document.getElementById('skills');
    const skillsContainer = document.getElementById('skills-container');
    
    if (skillInput && skillsContainer) {
        initSkillTags();
    }
});

// Function to filter jobs based on search input
function filterJobs(query) {
    const jobCards = document.querySelectorAll('.job-card');
    
    jobCards.forEach(card => {
        const jobTitle = card.querySelector('.job-title').textContent.toLowerCase();
        const jobCompany = card.querySelector('.job-company').textContent.toLowerCase();
        const jobLocation = card.querySelector('.job-location').textContent.toLowerCase();
        
        if (jobTitle.includes(query) || jobCompany.includes(query) || jobLocation.includes(query)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Function to filter courses based on search input
function filterCourses(query) {
    const courseCards = document.querySelectorAll('.course-card');
    
    courseCards.forEach(card => {
        const courseTitle = card.querySelector('.course-title').textContent.toLowerCase();
        const courseCategory = card.querySelector('.course-category').textContent.toLowerCase();
        
        if (courseTitle.includes(query) || courseCategory.includes(query)) {
            card.closest('.col-md-4').style.display = 'block';
        } else {
            card.closest('.col-md-4').style.display = 'none';
        }
    });
}

// Function to filter connections based on search input
function filterConnections(query) {
    const connectionCards = document.querySelectorAll('.connection-card');
    
    connectionCards.forEach(card => {
        const connectionName = card.querySelector('.connection-name').textContent.toLowerCase();
        const connectionCompany = card.querySelector('.connection-company').textContent.toLowerCase();
        const connectionPosition = card.querySelector('.connection-position').textContent.toLowerCase();
        
        if (connectionName.includes(query) || connectionCompany.includes(query) || connectionPosition.includes(query)) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Function to render assessment results chart
function renderAssessmentChart() {
    // Get data from the data attributes
    const chartElement = document.getElementById('assessment-results-chart');
    if (!chartElement) return;
    
    const chartData = chartElement.dataset.results;
    if (!chartData) return;
    
    try {
        const parsedData = JSON.parse(chartData);
        const labels = Object.keys(parsedData);
        const values = Object.values(parsedData);
        
        const ctx = chartElement.getContext('2d');
        new Chart(ctx, {
            type: 'radar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Assessment Results',
                    data: values,
                    backgroundColor: 'rgba(66, 133, 244, 0.2)',
                    borderColor: 'rgba(66, 133, 244, 1)',
                    borderWidth: 2,
                    pointBackgroundColor: 'rgba(66, 133, 244, 1)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        angleLines: {
                            display: true
                        },
                        suggestedMin: 0,
                        suggestedMax: 10
                    }
                }
            }
        });
    } catch (e) {
        console.error('Failed to parse chart data:', e);
    }
}

// Function to initialize skill tags input
function initSkillTags() {
    const skillInput = document.getElementById('skills');
    const hiddenSkillsInput = document.getElementById('skills_hidden');
    const skillsContainer = document.getElementById('skills-container');
    
    if (!skillInput || !skillsContainer) return;
    
    // Initialize with existing skills if any
    if (hiddenSkillsInput && hiddenSkillsInput.value) {
        const existingSkills = hiddenSkillsInput.value.split(',');
        existingSkills.forEach(skill => {
            if (skill.trim()) addSkillTag(skill.trim());
        });
    }
    
    skillInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ',') {
            e.preventDefault();
            const skill = this.value.trim();
            if (skill) {
                addSkillTag(skill);
                this.value = '';
                updateHiddenInput();
            }
        }
    });
    
    function addSkillTag(skill) {
        const tag = document.createElement('span');
        tag.className = 'skill-tag me-2 mb-2';
        tag.textContent = skill;
        
        const removeBtn = document.createElement('button');
        removeBtn.type = 'button';
        removeBtn.className = 'btn-close btn-close-sm ms-2';
        removeBtn.setAttribute('aria-label', 'Remove');
        removeBtn.addEventListener('click', function() {
            tag.remove();
            updateHiddenInput();
        });
        
        tag.appendChild(removeBtn);
        skillsContainer.appendChild(tag);
    }
    
    function updateHiddenInput() {
        if (!hiddenSkillsInput) return;
        
        const skills = [];
        document.querySelectorAll('.skill-tag').forEach(tag => {
            skills.push(tag.textContent.trim());
        });
        
        hiddenSkillsInput.value = skills.join(',');
    }
}