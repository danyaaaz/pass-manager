// Auth forms handling
document.addEventListener('DOMContentLoaded', function() {
    // Login form
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }

    // Register form
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }

    // Dashboard functionality
    if (document.getElementById('generateBtn')) {
        initDashboard();
    }
});

async function handleLogin(e) {
    e.preventDefault();
    
    const form = e.target;
    const button = form.querySelector('button[type="submit"]');
    const messageDiv = document.getElementById('message');
    
    const formData = new FormData(form);
    const data = {
        username: formData.get('username'),
        password: formData.get('password')
    };

    showLoading(button, true);
    clearMessage(messageDiv);

    try {
        const response = await fetch('/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams(data)
        });

        const result = await response.json();

        if (result.success) {
            showMessage(messageDiv, result.message, 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 1000);
        } else {
            showMessage(messageDiv, result.message, 'error');
        }
    } catch (error) {
        showMessage(messageDiv, 'An error occurred. Please try again.', 'error');
    } finally {
        showLoading(button, false);
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const form = e.target;
    const button = form.querySelector('button[type="submit"]');
    const messageDiv = document.getElementById('message');
    
    const formData = new FormData(form);
    const data = {
        username: formData.get('username'),
        password: formData.get('password'),
        confirm_password: formData.get('confirm_password')
    };

    showLoading(button, true);
    clearMessage(messageDiv);

    try {
        const response = await fetch('/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams(data)
        });

        const result = await response.json();

        if (result.success) {
            showMessage(messageDiv, result.message, 'success');
            setTimeout(() => {
                window.location.href = '/login';
            }, 1500);
        } else {
            showMessage(messageDiv, result.message, 'error');
        }
    } catch (error) {
        showMessage(messageDiv, 'An error occurred. Please try again.', 'error');
    } finally {
        showLoading(button, false);
    }
}

function initDashboard() {
    // Password generator
    const generateBtn = document.getElementById('generateBtn');
    const lengthSlider = document.getElementById('lengthSlider');
    const lengthValue = document.getElementById('lengthValue');
    const generatedPassword = document.getElementById('generatedPassword');
    const copyBtn = document.getElementById('copyPassword');
    
    // Add password form
    const addPasswordForm = document.getElementById('addPasswordForm');
    
    // Update length value display
    lengthSlider.addEventListener('input', function() {
        lengthValue.textContent = this.value;
    });
    
    // Generate password
    generateBtn.addEventListener('click', generatePassword);
    
    // Copy password
    copyBtn.addEventListener('click', copyPassword);
    
    // Add password
    addPasswordForm.addEventListener('submit', addPassword);
    
    // Initialize event listeners for password items
    initPasswordItems();
}

async function generatePassword() {
    const length = document.getElementById('lengthSlider').value;
    const uppercase = document.getElementById('uppercase').checked;
    const numbers = document.getElementById('numbers').checked;
    const symbols = document.getElementById('symbols').checked;
    
    try {
        const response = await fetch('/generate_password', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                length: parseInt(length),
                uppercase: uppercase,
                numbers: numbers,
                symbols: symbols
            })
        });
        
        const result = await response.json();
        document.getElementById('generatedPassword').value = result.password;
        document.getElementById('loginPassword').value = result.password;
    } catch (error) {
        alert('Error generating password');
    }
}

function copyPassword() {
    const passwordField = document.getElementById('generatedPassword');
    passwordField.select();
    document.execCommand('copy');
    
    // Visual feedback
    const originalText = copyBtn.textContent;
    copyBtn.textContent = 'Copied!';
    setTimeout(() => {
        copyBtn.textContent = originalText;
    }, 2000);
}

async function addPassword(e) {
    e.preventDefault();
    
    const website = document.getElementById('website').value;
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    if (!website || !username || !password) {
        alert('Please fill all fields');
        return;
    }
    
    try {
        const response = await fetch('/add_password', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                website: website,
                username: username,
                password: password
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Reload the page to show the new password
            window.location.reload();
        } else {
            alert('Error: ' + result.message);
        }
    } catch (error) {
        alert('Error adding password');
    }
}

function initPasswordItems() {
    // Show/hide password
    document.querySelectorAll('.btn-show').forEach(btn => {
        btn.addEventListener('click', function() {
            const passwordField = this.parentElement.querySelector('.password-field');
            if (passwordField.type === 'password') {
                passwordField.type = 'text';
                this.textContent = 'Hide';
            } else {
                passwordField.type = 'password';
                this.textContent = 'Show';
            }
        });
    });
    
    // Delete password
    document.querySelectorAll('.btn-delete').forEach(btn => {
        btn.addEventListener('click', async function() {
            const passwordItem = this.closest('.password-item');
            const passwordId = passwordItem.dataset.id;
            
            if (confirm('Are you sure you want to delete this password?')) {
                try {
                    const response = await fetch(`/delete_password/${passwordId}`, {
                        method: 'DELETE'
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        passwordItem.remove();
                    } else {
                        alert('Error: ' + result.message);
                    }
                } catch (error) {
                    alert('Error deleting password');
                }
            }
        });
    });
}

function showLoading(button, isLoading) {
    if (isLoading) {
        button.classList.add('loading');
        button.disabled = true;
    } else {
        button.classList.remove('loading');
        button.disabled = false;
    }
}

function showMessage(messageDiv, text, type) {
    messageDiv.textContent = text;
    messageDiv.className = type === 'success' ? 'message-success' : 'message-error';
}

function clearMessage(messageDiv) {
    messageDiv.className = 'message-hidden';
    messageDiv.textContent = '';
}