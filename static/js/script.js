const menuButton = document.getElementById("menuButton");
const dropdownMenu = document.getElementById("dropdownMenu");
const arrow = document.querySelector(".arrow");


// Open / close menu
menuButton.addEventListener("click", function () {

    dropdownMenu.classList.toggle("active");

    if (dropdownMenu.classList.contains("active")) {
        arrow.style.transform = "rotate(180deg)";
    } else {
        arrow.style.transform = "rotate(0deg)";
    }

});


// Close menu after selecting a section
const menuLinks = document.querySelectorAll(".dropdown-menu a");

menuLinks.forEach(function (link) {

    link.addEventListener("click", function () {
        dropdownMenu.classList.remove("active");
        arrow.style.transform = "rotate(0deg)";
    });

});