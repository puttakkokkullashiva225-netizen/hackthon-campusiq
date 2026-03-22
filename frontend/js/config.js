const CONFIG = {
  API_URL: "http://127.0.0.1:8000",
  USER_ID: localStorage.getItem("user_id") || "",
  USER_NAME: localStorage.getItem("user_name") || "Student",
  USER_EMAIL: localStorage.getItem("user_email") || "",
};

function saveUser(user_id, name, email) {
  localStorage.setItem("user_id", user_id);
  localStorage.setItem("user_name", name);
  localStorage.setItem("user_email", email);
  CONFIG.USER_ID = user_id;
  CONFIG.USER_NAME = name;
  CONFIG.USER_EMAIL = email;
}

function getUser() {
  return {
    id: localStorage.getItem("user_id"),
    name: localStorage.getItem("user_name"),
    email: localStorage.getItem("user_email"),
  };
}

function logout() {
  localStorage.clear();
  window.location.href = "index.html";
}

function checkAuth() {
  const user_id = localStorage.getItem("user_id");
  if (!user_id) {
    window.location.href = "index.html";
  }
  return user_id;
}
