// main.js - Placement Preparation Hub
console.log("Placement Preparation Hub Loaded successfully.");

// Example functionality: Add a simple scroll listener to the navbar
document.addEventListener("DOMContentLoaded", () => {
    const navbar = document.querySelector(".navbar");
    window.addEventListener("scroll", () => {
        if (window.scrollY > 10) {
            navbar.style.boxShadow = "0 10px 15px -3px rgba(0, 0, 0, 0.1)";
        } else {
            navbar.style.boxShadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)";
        }
    });
});
