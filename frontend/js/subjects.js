const SUBJECTS = {
  "Computer Science": {
    1: [
      "Mathematics I",
      "Physics",
      "C Programming",
      "Digital Logic",
      "English Communication",
    ],
    2: [
      "Data Structures",
      "Database Management",
      "Operating Systems",
      "Computer Networks",
      "Discrete Mathematics",
    ],
    3: [
      "Machine Learning",
      "Artificial Intelligence",
      "Cloud Computing",
      "Software Engineering",
      "Web Technologies",
    ],
    4: [
      "Deep Learning",
      "Blockchain",
      "IoT",
      "Project Work",
      "Professional Elective",
    ],
  },
  "Information Technology": {
    1: [
      "Mathematics I",
      "Physics",
      "Programming Fundamentals",
      "Digital Logic",
      "English",
    ],
    2: [
      "Data Structures",
      "DBMS",
      "Operating Systems",
      "Computer Networks",
      "OOP with Java",
    ],
    3: [
      "Web Development",
      "Mobile App Development",
      "Cloud Computing",
      "Cyber Security",
      "Data Analytics",
    ],
    4: [
      "Big Data",
      "DevOps",
      "Project Work",
      "Professional Elective",
      "Entrepreneurship",
    ],
  },
  "Electronics & Communication": {
    1: [
      "Mathematics I",
      "Physics",
      "Basic Electronics",
      "English",
      "Programming in C",
    ],
    2: [
      "Signals & Systems",
      "Analog Circuits",
      "Digital Electronics",
      "Electromagnetic Theory",
      "Network Analysis",
    ],
    3: [
      "VLSI Design",
      "Microprocessors",
      "Digital Signal Processing",
      "Wireless Communication",
      "Embedded Systems",
    ],
    4: [
      "IoT",
      "5G Communications",
      "MEMS",
      "Project Work",
      "Professional Elective",
    ],
  },
  "Electrical Engineering": {
    1: [
      "Mathematics I",
      "Physics",
      "Basic Electrical Engineering",
      "English",
      "Engineering Drawing",
    ],
    2: [
      "Circuit Theory",
      "Electrical Machines",
      "Power Systems",
      "Control Systems",
      "Measurements",
    ],
    3: [
      "Power Electronics",
      "High Voltage Engineering",
      "Electric Drives",
      "Renewable Energy",
      "PLC & SCADA",
    ],
    4: [
      "Smart Grid",
      "Electric Vehicles",
      "Project Work",
      "Professional Elective",
      "Energy Audit",
    ],
  },
  "Mechanical Engineering": {
    1: [
      "Mathematics I",
      "Physics",
      "Engineering Drawing",
      "Workshop",
      "English",
    ],
    2: [
      "Thermodynamics",
      "Fluid Mechanics",
      "Manufacturing Processes",
      "Material Science",
      "Mechanics of Solids",
    ],
    3: [
      "Heat Transfer",
      "Machine Design",
      "CAD/CAM",
      "Industrial Engineering",
      "Dynamics of Machinery",
    ],
    4: [
      "Robotics",
      "Automobile Engineering",
      "Project Work",
      "Professional Elective",
      "Quality Engineering",
    ],
  },
  "Civil Engineering": {
    1: [
      "Mathematics I",
      "Physics",
      "Engineering Drawing",
      "English",
      "Surveying",
    ],
    2: [
      "Structural Analysis",
      "Fluid Mechanics",
      "Geotechnical Engineering",
      "Building Materials",
      "Engineering Geology",
    ],
    3: [
      "RCC Design",
      "Transportation Engineering",
      "Environmental Engineering",
      "Irrigation",
      "Construction Management",
    ],
    4: [
      "Bridge Engineering",
      "Urban Planning",
      "Project Work",
      "Professional Elective",
      "Earthquake Engineering",
    ],
  },
  "Data Science": {
    1: [
      "Mathematics I",
      "Statistics",
      "Python Programming",
      "Data Literacy",
      "English",
    ],
    2: [
      "Data Structures",
      "Database Management",
      "Machine Learning Basics",
      "Data Visualization",
      "Probability",
    ],
    3: [
      "Deep Learning",
      "NLP",
      "Big Data Analytics",
      "Computer Vision",
      "Time Series Analysis",
    ],
    4: [
      "MLOps",
      "AI Ethics",
      "Project Work",
      "Professional Elective",
      "Research Methods",
    ],
  },
  "Artificial Intelligence": {
    1: [
      "Mathematics I",
      "Statistics",
      "Python Programming",
      "Logic & Reasoning",
      "English",
    ],
    2: [
      "Data Structures",
      "Machine Learning",
      "Computer Vision",
      "NLP Fundamentals",
      "Probability & Statistics",
    ],
    3: [
      "Deep Learning",
      "Reinforcement Learning",
      "AI Ethics",
      "Robotics",
      "Generative AI",
    ],
    4: [
      "LLMs",
      "AI in Healthcare",
      "Project Work",
      "Professional Elective",
      "Autonomous Systems",
    ],
  },
};

function getSubjects(branch, year) {
  const branchData = SUBJECTS[branch];
  if (!branchData) return [];
  return branchData[parseInt(year)] || [];
}

function getAllBranches() {
  return Object.keys(SUBJECTS);
}

function saveEnrolledCourses(courses) {
  localStorage.setItem("enrolled_courses", JSON.stringify(courses));
}

function getEnrolledCourses() {
  const stored = localStorage.getItem("enrolled_courses");
  return stored ? JSON.parse(stored) : [];
}
