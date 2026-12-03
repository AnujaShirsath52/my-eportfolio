const $ = id => document.getElementById(id);
const nav = $("nav");
const hamburger = $("hamb");
if (hamburger && nav) hamburger.addEventListener("click", () => nav.classList.toggle("open"));
if (nav) nav.querySelectorAll("a").forEach(link => link.addEventListener("click", () => nav.classList.remove("open")));
const progress = $("progress");
if (progress) window.addEventListener("scroll", () => {
  const max = document.documentElement.scrollHeight - window.innerHeight;
  progress.style.width = (max > 0 ? window.scrollY / max * 100 : 0) + "%";
});
// Interactive fictional SOC investigation challenge
const scenarioButtons = document.querySelectorAll('.scenario-options button');
const scenarioFeedback = document.getElementById('scenario-feedback');
const scenarioReset = document.getElementById('scenario-reset');
if (scenarioButtons.length && scenarioFeedback) {
  scenarioButtons.forEach(button => button.addEventListener('click', () => {
    scenarioButtons.forEach(option => { option.disabled = true; });
    if (button.dataset.answer === 'correct') {
      button.classList.add('correct-choice');
      scenarioFeedback.className = 'scenario-feedback feedback-correct';
      scenarioFeedback.textContent = 'Good decision. Preserve the relevant logs and timestamps, validate whether the successful login was legitimate, check for related activity, and promptly escalate or contain according to the organization’s incident-response playbook. This is a training scenario—real responses depend on context and authorization.';
    } else {
      button.classList.add('wrong-choice');
      scenarioFeedback.className = 'scenario-feedback feedback-wrong';
      scenarioFeedback.textContent = 'Not the best response. This pattern could indicate credential guessing followed by a successful login. Avoid dismissing or destroying evidence; preserve logs, validate the activity and follow the escalation/containment playbook. Try again after resetting.';
    }
  }));
}
if (scenarioReset && scenarioFeedback) scenarioReset.addEventListener('click', () => {
  scenarioButtons.forEach(option => { option.disabled = false; option.classList.remove('correct-choice', 'wrong-choice'); });
  scenarioFeedback.className = 'scenario-feedback';
  scenarioFeedback.textContent = 'Select an action to reveal the investigation feedback.';
});
