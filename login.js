document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const togglePassword = document.getElementById('togglePassword');
    const toggleIcon = document.getElementById('toggleIcon');
    const loginButton = document.getElementById('loginButton');
    const buttonText = document.getElementById('buttonText');
    const buttonLoader = document.getElementById('buttonLoader');
    const formError = document.getElementById('formError');
    const emailError = document.getElementById('emailError');
    const passwordError = document.getElementById('passwordError');

    // Toggle password visibility
    togglePassword.addEventListener('click', function() {
        const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
        passwordInput.setAttribute('type', type);
        toggleIcon.textContent = type === 'password' ? '👁️' : '👁️‍🗨️';
    });

    // Clear errors on input
    [emailInput, passwordInput].forEach(input => {
        input.addEventListener('input', function() {
            input.classList.remove('error');
            if (input === emailInput) {
                emailError.textContent = '';
            } else {
                passwordError.textContent = '';
            }
            formError.textContent = '';
        });
    });

    // Form validation
    function validateForm() {
        let isValid = true;
        emailError.textContent = '';
        passwordError.textContent = '';
        formError.textContent = '';

        // Email validation
        if (!emailInput.value.trim()) {
            emailError.textContent = 'Email is required';
            emailInput.classList.add('error');
            isValid = false;
        } else if (!/\S+@\S+\.\S+/.test(emailInput.value)) {
            emailError.textContent = 'Email is invalid';
            emailInput.classList.add('error');
            isValid = false;
        }

        // Password validation
        if (!passwordInput.value) {
            passwordError.textContent = 'Password is required';
            passwordInput.classList.add('error');
            isValid = false;
        }

        return isValid;
    }

    // Handle form submission
    loginForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        if (!validateForm()) {
            return;
        }

        // Disable button and show loader
        loginButton.disabled = true;
        buttonText.style.display = 'none';
        buttonLoader.style.display = 'block';

        try {
            const response = await fetch('/api/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    email: emailInput.value.trim(),
                    password: passwordInput.value
                })
            });

            const data = await response.json();

            if (data.success) {
                // Success - redirect to dashboard
                window.location.href = '/dashboard';
            } else {
                // Show error message
                formError.textContent = data.message || 'Login failed. Please try again.';
                emailInput.classList.add('error');
                passwordInput.classList.add('error');
            }
        } catch (error) {
            console.error('Error:', error);
            formError.textContent = 'An error occurred. Please try again.';
        } finally {
            // Re-enable button and hide loader
            loginButton.disabled = false;
            buttonText.style.display = 'block';
            buttonLoader.style.display = 'none';
        }
    });
});

