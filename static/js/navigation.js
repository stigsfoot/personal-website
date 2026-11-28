const menuButton = document.querySelector(".navbar-toggle[aria-controls]");
const menu = document.getElementById(menuButton.getAttribute("aria-controls"));

menu.classList.add("collapse");
menuButton.hidden = false;
menuButton.addEventListener("click", () => {
  const expanded = menu.classList.toggle("in");
  menuButton.setAttribute("aria-expanded", String(expanded));
});
