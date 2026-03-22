const API = {
  async request(method, endpoint, body = null) {
    try {
      const options = {
        method,
        headers: { "Content-Type": "application/json" },
      };
      if (body) options.body = JSON.stringify(body);
      const response = await fetch(`${CONFIG.API_URL}${endpoint}`, options);
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Request failed");
      return data;
    } catch (error) {
      console.error(`API Error [${endpoint}]:`, error);
      throw error;
    }
  },

  // AUTH
  async signup(email, password, name, branch, year) {
    return this.request("POST", "/auth/signup", {
      email,
      password,
      name,
      branch,
      year,
    });
  },

  async login(email, password) {
    return this.request("POST", "/auth/login", { email, password });
  },

  async getProfile(user_id) {
    return this.request("GET", `/auth/profile/${user_id}`);
  },

  async updateProfile(user_id, data) {
    return this.request("PUT", `/auth/profile/${user_id}`, data);
  },

  // ACADEMIC
  async getDashboard(user_id, courses = "") {
    const query = courses ? `?courses=${encodeURIComponent(courses)}` : "";
    return this.request("GET", `/academic/dashboard/${user_id}${query}`);
  },

  async getAssignments(user_id, courses = "") {
    const query = courses ? `?courses=${encodeURIComponent(courses)}` : "";
    return this.request("GET", `/academic/assignments/${user_id}${query}`);
  },

  async getCourses() {
    return this.request("GET", "/academic/courses");
  },

  async getAssignments(user_id) {
    return this.request("GET", `/academic/assignments/${user_id}`);
  },

  async getGrades(user_id) {
    return this.request("GET", `/academic/grades/${user_id}`);
  },

  async getAttendance(user_id) {
    return this.request("GET", `/academic/attendance/${user_id}`);
  },

  // CHAT
  async sendMessage(student_id, message, session_id = null) {
    return this.request("POST", "/chat/send", {
      student_id,
      message,
      session_id,
    });
  },

  async getChatSessions(student_id) {
    return this.request("GET", `/chat/sessions/${student_id}`);
  },

  async getChatHistory(session_id) {
    return this.request("GET", `/chat/history/${session_id}`);
  },

  async createSession(student_id, title) {
    return this.request("POST", "/chat/session", { student_id, title });
  },

  async deleteSession(session_id) {
    return this.request("DELETE", `/chat/session/${session_id}`);
  },

  // NOTES
  async getNotes(user_id) {
    return this.request("GET", `/notes/all/${user_id}`);
  },

  async searchNotes(student_id, query) {
    return this.request("POST", "/notes/search", { student_id, query });
  },

  async summarizeNote(note_id) {
    return this.request("POST", `/notes/summarize/${note_id}`);
  },

  async deleteNote(note_id) {
    return this.request("DELETE", `/notes/${note_id}`);
  },

  // CAREER
  async getInternships(user_id) {
    return this.request("GET", `/career/internships/${user_id}`);
  },

  async applyInternship(student_id, internship_id) {
    return this.request("POST", "/career/apply", { student_id, internship_id });
  },

  async getApplications(user_id) {
    return this.request("GET", `/career/applications/${user_id}`);
  },

  async generateResume(user_id) {
    return this.request("POST", `/career/resume/generate/${user_id}`);
  },

  async getResume(user_id) {
    return this.request("GET", `/career/resume/${user_id}`);
  },

  // ADMIN
  async getFees(user_id) {
    return this.request("GET", `/admin/fees/${user_id}`);
  },

  async payFee(student_id, fee_id) {
    return this.request("POST", "/admin/fees/pay", { student_id, fee_id });
  },

  async getNotifications(user_id) {
    return this.request("GET", `/admin/notifications/${user_id}`);
  },

  async markNotificationRead(notification_id) {
    return this.request("PUT", `/admin/notifications/read/${notification_id}`);
  },

  // WELLBEING
  async logMood(student_id, score, note) {
    return this.request("POST", "/wellbeing/mood", { student_id, score, note });
  },

  async getMoodHistory(user_id) {
    return this.request("GET", `/wellbeing/mood/${user_id}`);
  },

  async updateScreenTime(student_id, duration_mins) {
    return this.request("POST", "/wellbeing/screentime", {
      student_id,
      duration_mins,
    });
  },

  async getScreenTime(user_id) {
    return this.request("GET", `/wellbeing/screentime/${user_id}`);
  },

  async getReminders(user_id) {
    return this.request("GET", `/wellbeing/reminders/${user_id}`);
  },

  async dismissReminder(reminder_id) {
    return this.request("PUT", `/wellbeing/reminders/dismiss/${reminder_id}`);
  },

  // STUDY PLAN
  async generateStudyPlan(student_id) {
    return this.request("POST", "/studyplan/generate", { student_id });
  },

  async getStudyPlan(user_id) {
    return this.request("GET", `/studyplan/${user_id}`);
  },
};
