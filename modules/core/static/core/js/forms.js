// Keeps screen readers in step with the CSS :user-invalid styling in app.css.
// A field opts in with data-error="<id of its client error message>"; the message is
// listed in aria-describedby only while it is shown.

const linkError = (field, shown) => {
  const errorId = field.dataset.error;
  if (!errorId) return;
  const ids = (field.getAttribute("aria-describedby") || "")
    .split(/\s+/)
    .filter((id) => id && id !== errorId);
  if (shown) ids.push(errorId);
  if (ids.length) field.setAttribute("aria-describedby", ids.join(" "));
  else field.removeAttribute("aria-describedby");
};

// Server-rendered errors set aria-invalid="true" themselves; leave those alone until
// the user edits the field.
const flagged = new WeakSet();

const sync = (field) => {
  if (!field.matches?.("[data-error]")) return;
  if (field.matches(":user-invalid")) {
    field.setAttribute("aria-invalid", "true");
    linkError(field, true);
    flagged.add(field);
  } else if (flagged.has(field) || field.getAttribute("aria-invalid") !== "true") {
    field.setAttribute("aria-invalid", "false");
    linkError(field, false);
    flagged.delete(field);
  }
};

document.addEventListener("blur", (event) => sync(event.target), true);
document.addEventListener("change", (event) => sync(event.target), true);
document.addEventListener("invalid", (event) => sync(event.target), true);
document.addEventListener("input", (event) => {
  const field = event.target;
  if (field.getAttribute?.("aria-invalid") === "true" && !flagged.has(field)) {
    // The user is fixing a server-side error: hand the field over to client validation.
    flagged.add(field);
  }
  if (flagged.has(field)) sync(field);
});

// Show a busy state on submit so a slow server does not invite a second click.
document.addEventListener("submit", (event) => {
  const button = event.submitter;
  if (button?.matches(".button") && event.target.checkValidity()) {
    button.setAttribute("aria-busy", "true");
  }
});
