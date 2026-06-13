document.addEventListener('DOMContentLoaded', () => {
    const themeToggle = document.getElementById('theme-toggle');
    const prefersDarkScheme = window.matchMedia('(prefers-color-scheme: dark)');
    
    // Check local storage or OS preference
    const currentTheme = localStorage.getItem('theme');
    if (currentTheme === 'dark') {
        document.documentElement.classList.add('dark-mode');
    } else if (currentTheme === 'light') {
        document.documentElement.classList.remove('dark-mode');
    } else if (prefersDarkScheme.matches) {
        document.documentElement.classList.add('dark-mode');
    }

    if (themeToggle) {
        // Update icon based on current state
        updateToggleIcon();

        themeToggle.addEventListener('click', () => {
            document.documentElement.classList.toggle('dark-mode');
            let theme = 'light';
            if (document.documentElement.classList.contains('dark-mode')) {
                theme = 'dark';
            }
            localStorage.setItem('theme', theme);
            updateToggleIcon();
        });
    }

    function updateToggleIcon() {
        if (!themeToggle) return;
        if (document.documentElement.classList.contains('dark-mode')) {
            themeToggle.innerHTML = '<i class="fa-solid fa-sun"></i>';
        } else {
            themeToggle.innerHTML = '<i class="fa-solid fa-moon"></i>';
        }
    }
});
