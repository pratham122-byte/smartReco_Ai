async function recordInteraction(id, action) {
  const feedback = document.getElementById("feedback");
  if (feedback) feedback.textContent = "Updating your recommendation profile...";
  try {
    const response = await fetch(`/interact/${id}/${action}`, {method:"POST"});
    const data = await response.json();
    if (feedback) feedback.textContent = data.message || data.error;
  } catch (e) {
    if (feedback) feedback.textContent = "Could not save interaction. Please try again.";
  }
}
async function trainModel() {
  const target = document.getElementById("train-result");
  target.textContent = "Training model...";
  try {
    const response = await fetch("/api/train", {method:"POST"});
    const data = await response.json();
    target.textContent = `Training complete · ${data.products} products · ${data.interactions} interactions · ${data.method}`;
  } catch (e) {
    target.textContent = "Training failed. Check the Flask terminal.";
  }
}
