"use strict";
const ageGroup = document.querySelector(".ages");
const trial = document.querySelector("#trial");
const courses = [...document.querySelectorAll(".curriculum article")];
const ageButtons = [...document.querySelectorAll("[data-age]")];
ageGroup.hidden = false;
trial.hidden = false;
function filter(age) {
  ageButtons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.age === age)));
  courses.forEach(course => { course.hidden = age !== "all" && (Number(age) < Number(course.dataset.min) || Number(age) > Number(course.dataset.max)); });
  document.querySelector("#results").textContent = "Подходящих направлений: " + courses.filter(course => !course.hidden).length;
}
ageButtons.forEach(button => button.addEventListener("click", () => filter(button.dataset.age)));
const limits = new Map([
  ["Робототехника", 5], ["Программирование", 7], ["Искусственный интеллект", 9],
]);
const ageFloor = new Map([["5–6 лет", 5], ["7–8 лет", 7], ["9–12 лет", 9], ["13–16 лет", 13]]);
function matchTrial(age) {
  const minimum = ageFloor.get(age);
  for (const option of trial.elements.course.options) {
    option.disabled = minimum !== undefined && minimum < (limits.get(option.value) ?? 0);
  }
  if (trial.elements.course.selectedOptions[0]?.disabled) trial.elements.course.selectedIndex = 0;
}
trial.elements.age.addEventListener("change", () => matchTrial(trial.elements.age.value));
document.querySelectorAll("[data-course-link]").forEach(link => link.addEventListener("click", () => {
  const ageState = ageButtons.find(b => b.getAttribute("aria-pressed") === "true");
  if (ageState && ageState.dataset.age !== "all") trial.elements.age.value = ageState.textContent.trim();
  else if ((ageFloor.get(trial.elements.age.value) ?? 16) < limits.get(link.dataset.courseLink)) trial.elements.age.selectedIndex = 0;
  matchTrial(trial.elements.age.value);
  trial.elements.course.value = link.dataset.courseLink;
}));
trial.addEventListener("submit", event => {
  event.preventDefault();
  const data = new FormData(trial);
  const output = document.querySelector("#confirmation");
  output.textContent = ["Черновик готов, не отправлен.", data.get("age"), data.get("course"), data.get("place")].join(" · ");
  output.hidden = false;
});
