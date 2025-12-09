document.addEventListener('DOMContentLoaded', function() {
    const signupForm = document.getElementById('signupForm');
    const fullNameInput = document.getElementById('full_name');
    const usernameInput = document.getElementById('username');
    const emailInput = document.getElementById('email');
    const phoneInput = document.getElementById('phone');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    const togglePassword = document.getElementById('togglePassword');
    const toggleConfirmPassword = document.getElementById('toggleConfirmPassword');
    const toggleIcon = document.getElementById('toggleIcon');
    const toggleConfirmIcon = document.getElementById('toggleConfirmIcon');
    const signupButton = document.getElementById('signupButton');
    const buttonText = document.getElementById('buttonText');
    const buttonLoader = document.getElementById('buttonLoader');
    const formError = document.getElementById('formError');

    // Toggle password visibility
    togglePassword.addEventListener('click', function() {
        const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
        passwordInput.setAttribute('type', type);
        toggleIcon.textContent = type === 'password' ? '👁️' : '👁️‍🗨️';
    });

    toggleConfirmPassword.addEventListener('click', function() {
        const type = confirmPasswordInput.getAttribute('type') === 'password' ? 'text' : 'password';
        confirmPasswordInput.setAttribute('type', type);
        toggleConfirmIcon.textContent = type === 'password' ? '👁️' : '👁️‍🗨️';
    });

    // Clear errors on input
    const inputs = [fullNameInput, usernameInput, emailInput, phoneInput, passwordInput, confirmPasswordInput];
    inputs.forEach(input => {
        input.addEventListener('input', function() {
            input.classList.remove('error');
            const errorElement = document.getElementById(input.id + 'Error');
            if (errorElement) {
                errorElement.textContent = '';
            }
            formError.textContent = '';
        });
    });

    // Form validation
    function validateForm() {
        let isValid = true;
        formError.textContent = '';

        // Clear all error messages
        inputs.forEach(input => {
            const errorElement = document.getElementById(input.id + 'Error');
            if (errorElement) {
                errorElement.textContent = '';
            }
            input.classList.remove('error');
        });

        // Full name validation
        if (!fullNameInput.value.trim()) {
            document.getElementById('fullNameError').textContent = 'Full name is required';
            fullNameInput.classList.add('error');
            isValid = false;
        }

        // Username validation
        if (!usernameInput.value.trim()) {
            document.getElementById('usernameError').textContent = 'Username is required';
            usernameInput.classList.add('error');
            isValid = false;
        } else if (usernameInput.value.length < 3) {
            document.getElementById('usernameError').textContent = 'Username must be at least 3 characters';
            usernameInput.classList.add('error');
            isValid = false;
        }

        // Email validation
        if (!emailInput.value.trim()) {
            document.getElementById('emailError').textContent = 'Email is required';
            emailInput.classList.add('error');
            isValid = false;
        } else if (!/\S+@\S+\.\S+/.test(emailInput.value)) {
            document.getElementById('emailError').textContent = 'Email is invalid';
            emailInput.classList.add('error');
            isValid = false;
        }

        // Phone validation (optional)
        if (phoneInput.value && !/^[\d\s\-\+\(\)]+$/.test(phoneInput.value)) {
            document.getElementById('phoneError').textContent = 'Phone number is invalid';
            phoneInput.classList.add('error');
            isValid = false;
        }

        // Password validation
        if (!passwordInput.value) {
            document.getElementById('passwordError').textContent = 'Password is required';
            passwordInput.classList.add('error');
            isValid = false;
        } else if (passwordInput.value.length < 6) {
            document.getElementById('passwordError').textContent = 'Password must be at least 6 characters';
            passwordInput.classList.add('error');
            isValid = false;
        }

        // Confirm password validation
        if (!confirmPasswordInput.value) {
            document.getElementById('confirmPasswordError').textContent = 'Please confirm your password';
            confirmPasswordInput.classList.add('error');
            isValid = false;
        } else if (passwordInput.value !== confirmPasswordInput.value) {
            document.getElementById('confirmPasswordError').textContent = 'Passwords do not match';
            confirmPasswordInput.classList.add('error');
            isValid = false;
        }

        return isValid;
    }

    // Handle form submission
    signupForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        if (!validateForm()) {
            return;
        }

        // Disable button and show loader
        signupButton.disabled = true;
        buttonText.style.display = 'none';
        buttonLoader.style.display = 'block';

        try {
            const response = await fetch('/api/signup', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    full_name: fullNameInput.value.trim(),
                    username: usernameInput.value.trim(),
                    email: emailInput.value.trim(),
                    phone: phoneInput.value.trim(),
                    password: passwordInput.value
                })
            });

            const data = await response.json();

            if (data.success) {
                // Success - redirect to dashboard
                window.location.href = '/dashboard';
            } else {
                // Show error message
                formError.textContent = data.message || 'Signup failed. Please try again.';
                
                // Highlight specific fields if needed
                if (data.message && data.message.includes('Username')) {
                    usernameInput.classList.add('error');
                }
                if (data.message && data.message.includes('email')) {
                    emailInput.classList.add('error');
                }
            }
        } catch (error) {
            console.error('Error:', error);
            formError.textContent = 'An error occurred. Please try again.';
        } finally {
            // Re-enable button and hide loader
            signupButton.disabled = false;
            buttonText.style.display = 'block';
            buttonLoader.style.display = 'none';
        }
    });
});

