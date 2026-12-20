import { initializeApp } from "https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js";
import {
  getAuth,
  GoogleAuthProvider,
  onAuthStateChanged,
  signInWithPopup,
  signOut,
} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js";

const root = document.getElementById("root");
let auth;
let currentArgs = {};
let authObserverStarted = false;

function newEventId() {
  return `${Date.now()}-${crypto.randomUUID()}`;
}

function sendValue(value) {
  window.parent.postMessage(
    { isStreamlitMessage: true, type: "streamlit:setComponentValue", value },
    "*",
  );
}

function render() {
  root.replaceChildren();
  root.dataset.variant = currentArgs.variant || "header";
  const user = currentArgs.user || {};
  if (currentArgs.authenticated) {
    const userBox = document.createElement("div");
    userBox.className = "user";
    const identity = user.email || user.name;
    userBox.setAttribute(
      "aria-label",
      identity ? `Signed in as ${identity}` : "Signed in",
    );
    if (user.photo_url) {
      const avatar = document.createElement("img");
      avatar.className = "avatar";
      avatar.src = user.photo_url;
      avatar.alt = "";
      userBox.append(avatar);
    }
    if (identity) {
      const email = document.createElement("span");
      email.className = "email";
      email.textContent = identity;
      userBox.append(email);
    }
    const logout = document.createElement("button");
    logout.type = "button";
    logout.textContent = "Sign out";
    logout.addEventListener("click", async () => {
      logout.disabled = true;
      try {
        await signOut(auth);
        sendValue({ event: "signed_out", eventId: newEventId() });
      } catch {
        logout.disabled = false;
        showError("Could not sign out. Please try again.");
      }
    });
    userBox.append(logout);
    root.append(userBox);
    return;
  }

  const login = document.createElement("button");
  login.type = "button";
  if (currentArgs.variant === "primary") login.classList.add("primary");
  login.innerHTML = '<svg class="google-mark" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.76 7.18l7.73 6C44.42 38.12 46.98 31.9 46.98 24.55z"/><path fill="#FBBC05" d="M10.53 28.59A14.4 14.4 0 0 1 9.75 24c0-1.59.27-3.13.76-4.59l-7.98-6.19A23.9 23.9 0 0 0 0 24c0 3.87.93 7.53 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.91-5.8l-7.73-6c-2.14 1.45-4.89 2.3-8.18 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>Continue with Google';
  login.addEventListener("click", async () => {
    login.disabled = true;
    try {
      const result = await signInWithPopup(auth, new GoogleAuthProvider());
      const idToken = await result.user.getIdToken();
      sendValue({
        event: "signed_in",
        eventId: newEventId(),
        idToken,
      });
    } catch (error) {
      login.disabled = false;
      const message = error?.code === "auth/popup-closed-by-user"
        ? "Sign-in was cancelled."
        : "Google sign-in failed. Check Firebase's authorized domains and try again.";
      showError(message);
    }
  });
  root.append(login);
}

function showError(message) {
  const error = document.createElement("span");
  error.className = "error";
  error.textContent = message;
  root.prepend(error);
}

function setFrameHeight() {
  window.parent.postMessage(
    { isStreamlitMessage: true, type: "streamlit:setFrameHeight", height: 56 },
    "*",
  );
}

window.addEventListener("message", (event) => {
  if (event.data?.type !== "streamlit:render") return;
  currentArgs = event.data.args || {};
  if (!auth) {
    auth = getAuth(initializeApp(currentArgs.config));
  }
  render();
  setFrameHeight();
  if (!authObserverStarted && currentArgs.observe !== false) {
    authObserverStarted = true;
    onAuthStateChanged(auth, async (user) => {
      if (!user || currentArgs.authenticated) return;
      try {
        sendValue({
          event: "signed_in",
          eventId: newEventId(),
          idToken: await user.getIdToken(),
        });
      } catch {
        showError("Could not refresh your sign-in. Please sign in again.");
      }
    });
  }
});

window.parent.postMessage(
  { isStreamlitMessage: true, type: "streamlit:componentReady", apiVersion: 1 },
  "*",
);
