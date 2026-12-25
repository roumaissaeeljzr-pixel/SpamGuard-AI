const form = document.getElementById("prediction-form");
const message = document.getElementById("message");
const result = document.getElementById("result");
const submit = document.getElementById("submit");
document.querySelectorAll("[data-example]").forEach(button => {
  button.addEventListener("click", () => { message.value = button.dataset.example; message.focus(); });
});
function display(kind, heading, details) {
  result.hidden = false;
  result.className = "result " + kind;
  const title = document.createElement("strong");
  title.textContent = heading;
  const description = document.createElement("p");
  description.textContent = details;
  result.replaceChildren(title, description);
}
form.addEventListener("submit", async event => {
  event.preventDefault();
  submit.disabled = true;
  try {
    const response = await fetch("/predict", {method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({text: message.value})});
    const data = await response.json();
    if (!response.ok) {
      display("error", "Entrée invalide", "Saisissez un message non vide de 2 000 caractères maximum (HTTP " + response.status + ").");
      return;
    }
    display(data.prediction, data.prediction === "spam" ? "Spam détecté" : "Message légitime", "Confiance du modèle : " + (data.confidence*100).toFixed(1) + " % · Modèle : " + data.model_version);
  } catch (error) {
    display("error", "Service indisponible", "Réessayez dans quelques instants.");
  } finally {
    submit.disabled = false;
  }
});
