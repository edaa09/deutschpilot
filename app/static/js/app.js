// Small progressive-enhancement helpers. The app works without JavaScript;
// this just makes a couple of screens nicer.

document.addEventListener("DOMContentLoaded", () => {
  setupWordCounter();
  setupQuizHighlight();
});

// Live word count for the writing editor.
function setupWordCounter() {
  const textarea = document.querySelector("textarea[data-word-count]");
  const output = document.getElementById("word-count");
  if (!textarea || !output) return;

  const min = parseInt(textarea.dataset.minWords || "0", 10);

  const update = () => {
    const words = textarea.value.trim().split(/\s+/).filter(Boolean).length;
    let text = `${words} word${words === 1 ? "" : "s"}`;
    if (min > 0) {
      text += words >= min ? ` (target of ${min} reached)` : ` (aim for ${min})`;
    }
    output.textContent = text;
  };

  textarea.addEventListener("input", update);
  update();
}

// Highlight the selected quiz option for clearer feedback while answering.
function setupQuizHighlight() {
  const options = document.querySelectorAll(".question .option");
  options.forEach((option) => {
    const input = option.querySelector("input[type=radio]");
    if (!input) return;
    input.addEventListener("change", () => {
      option
        .closest(".options")
        .querySelectorAll(".option")
        .forEach((o) => o.classList.remove("selected"));
      if (input.checked) option.classList.add("selected");
    });
  });
}
