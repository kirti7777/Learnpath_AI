
"""
LearnPath AI - Career Paths and Skill Assessment
Career information, assessment questions, adaptive roadmaps
and direct learning resources.
"""

# ============================================================
# 1. CAREER INFORMATION AND ASSESSMENT QUESTIONS
# ============================================================

def make_career(title, career_id, icon, badge, description,
                duration, demand, affinity, prefix, skill_data):

    skills = []
    questions = []

    for i, (name, desc, question, beginner,
            intermediate, advanced) in enumerate(skill_data, 1):

        skills.append({
            "name": name,
            "desc": desc
        })

        questions.append({
            "id": f"q_{prefix}_{i}",
            "skill": name,
            "question_text": question,
            "options": [
                {
                    "level": 1,
                    "label": "Beginner (Level 1)",
                    "text": beginner
                },
                {
                    "level": 2,
                    "label": "Intermediate (Level 2)",
                    "text": intermediate
                },
                {
                    "level": 3,
                    "label": "Advanced (Level 3)",
                    "text": advanced
                }
            ]
        })

    return {
        "id": career_id,
        "title": title,
        "icon": icon,
        "badge": badge,
        "short_description": description,
        "duration": duration,
        "demand": demand,
        "affinity": affinity,
        "skills": skills,
        "questions": questions
    }


CAREER_PATHS = {

    "Data Scientist": make_career(
        "Data Scientist", "data-scientist",
        "bi-bar-chart-steps", "High Growth",
        "Understand data, discover patterns and make predictions.",
        "20 - 24 Weeks", "High Demand", 91, "ds",
        [
            ("Python & Data Handling", "Python, Pandas and NumPy",
             "How comfortable are you with Python and data?",
             "I know basic Python and can read a CSV file.",
             "I can clean and analyse data using Pandas.",
             "I can prepare datasets for machine learning."),

            ("Statistics", "Mean, median, probability and graphs",
             "How well do you understand statistics?",
             "I know mean, median and basic graphs.",
             "I can calculate averages and basic probability.",
             "I can interpret distributions and statistical results."),

            ("Data Analysis", "Finding patterns in datasets",
             "How do you analyse information?",
             "I can understand simple tables and datasets.",
             "I can identify trends and compare information.",
             "I can perform detailed exploratory data analysis."),

            ("Machine Learning", "Basic prediction algorithms",
             "What do you know about machine learning?",
             "I understand the basic idea of machine learning.",
             "I can train simple regression and classification models.",
             "I can evaluate and improve machine learning models."),

            ("Data Visualization", "Charts, graphs and dashboards",
             "How do you present data visually?",
             "I can create basic charts.",
             "I can create charts using Python libraries.",
             "I can create interactive dashboards.")
        ]
    ),

    "Machine Learning Engineer": make_career(
        "Machine Learning Engineer", "machine-learning-engineer",
        "bi-cpu", "High Demand",
        "Learn to build, train and use machine learning models.",
        "20 - 24 Weeks", "High Demand", 94, "mle",
        [
            ("Python Programming", "Python basics and functions",
             "How comfortable are you with Python?",
             "I know variables, loops and basic functions.",
             "I can write programs using functions and lists.",
             "I can develop organised Python applications."),

            ("Mathematics", "Basic algebra, graphs and matrices",
             "How comfortable are you with mathematics?",
             "I understand basic algebra and graphs.",
             "I understand basic matrices and probability.",
             "I can apply mathematical concepts to ML problems."),

            ("Data Handling", "NumPy, Pandas and data preparation",
             "How do you work with datasets?",
             "I can open and understand a CSV file.",
             "I can clean and prepare datasets using Pandas.",
             "I can prepare data for model training."),

            ("Machine Learning", "Regression and classification",
             "How much do you know about machine learning?",
             "I understand what machine learning means.",
             "I can train basic ML models using Scikit-learn.",
             "I can compare and improve different ML models."),

            ("Model Evaluation", "Accuracy and model performance",
             "How do you check model performance?",
             "I know what accuracy means.",
             "I can use accuracy, precision and recall.",
             "I can compare models using evaluation metrics.")
        ]
    ),

    "Python Developer": make_career(
        "Python Developer", "python-developer",
        "bi-filetype-py", "Core Tech",
        "Develop applications and automate tasks using Python.",
        "16 - 20 Weeks", "High Demand", 88, "py",
        [
            ("Python Basics", "Variables, loops and conditions",
             "How comfortable are you with Python?",
             "I know basic variables and print statements.",
             "I can use loops, conditions and functions.",
             "I can write organised and reusable Python programs."),

            ("Data Structures", "Lists, tuples, dictionaries and sets",
             "How much do you know about Python data structures?",
             "I know lists and dictionaries.",
             "I can use lists, tuples, sets and dictionaries.",
             "I can choose suitable data structures for programs."),

            ("Object-Oriented Programming", "Classes and objects",
             "What do you know about OOP?",
             "I understand the basic idea of classes and objects.",
             "I can create classes and use inheritance.",
             "I can design reusable object-oriented programs."),

            ("Database & SQL", "Storing and retrieving information",
             "How much database knowledge do you have?",
             "I understand tables and basic SQL.",
             "I can insert, update and retrieve records.",
             "I can connect Python applications to databases."),

            ("Web Development with Flask", "Routes and web applications",
             "Have you worked with Flask?",
             "I know what Flask is.",
             "I can create routes and simple web pages.",
             "I can build database-connected Flask applications.")
        ]
    ),

    "Web Developer": make_career(
        "Web Developer", "web-developer",
        "bi-code-slash", "Core Tech",
        "Create responsive and interactive websites.",
        "16 - 20 Weeks", "High Demand", 86, "wd",
        [
            ("HTML", "Web page structure and elements",
             "How well do you know HTML?",
             "I know basic HTML tags.",
             "I can create complete web page structures and forms.",
             "I can create organised and accessible page structures."),

            ("CSS & Bootstrap", "Styling and responsive layouts",
             "How comfortable are you with CSS?",
             "I can apply colours, fonts and basic styling.",
             "I can create layouts using Flexbox and Bootstrap.",
             "I can create responsive and polished website layouts."),

            ("JavaScript", "Variables, functions and events",
             "How much JavaScript do you know?",
             "I know variables and basic functions.",
             "I can handle events and update web page content.",
             "I can create interactive website features."),

            ("Backend Development", "Flask and server-side programming",
             "What do you know about backend development?",
             "I understand what a backend does.",
             "I can create routes and handle form submissions.",
             "I can connect frontend pages with backend services."),

            ("Database & Web Security", "SQL, login and password protection",
             "How much do you know about website databases and security?",
             "I understand basic database tables and login systems.",
             "I can use SQL and password hashing.",
             "I can manage sessions and protect user information.")
        ]
    ),

    "Data Analyst": make_career(
        "Data Analyst", "data-analyst",
        "bi-graph-up", "High Demand",
        "Analyse information and find useful business insights.",
        "18 - 22 Weeks", "Growing Demand", 89, "da",
        [
            ("Excel & Spreadsheets", "Formulas, tables and sorting",
             "How comfortable are you with Excel?",
             "I can enter data and use basic formulas.",
             "I can use sorting, filtering and lookup functions.",
             "I can create reports using pivot tables."),

            ("SQL", "Queries and database information",
             "How much SQL do you know?",
             "I can write basic SELECT queries.",
             "I can use WHERE, GROUP BY and JOIN.",
             "I can write advanced queries for analysis."),

            ("Statistics", "Averages, percentages and probability",
             "How well do you understand statistics?",
             "I know averages and percentages.",
             "I can calculate probability and interpret graphs.",
             "I can interpret statistical results."),

            ("Python for Data Analysis", "Python and Pandas",
             "How do you use Python for data analysis?",
             "I know basic Python.",
             "I can clean and analyse data using Pandas.",
             "I can automate data analysis tasks."),

            ("Data Visualization", "Charts and Power BI",
             "How do you present your findings?",
             "I can create basic charts.",
             "I can create dashboards using Power BI.",
             "I can build interactive reports and explain insights.")
        ]
    ),

    "Software Developer": make_career(
        "Software Developer", "software-developer",
        "bi-terminal", "Versatile",
        "Build useful software applications through programming.",
        "22 - 26 Weeks", "High Demand", 87, "sd",
        [
            ("Programming Fundamentals", "Variables, loops and functions",
             "How comfortable are you with programming?",
             "I can write simple programs.",
             "I can use functions, loops and conditions.",
             "I can write organised and reusable code."),

            ("Data Structures", "Arrays, lists, stacks and queues",
             "How much do you know about data structures?",
             "I understand arrays and lists.",
             "I can use stacks and queues.",
             "I can solve problems using different data structures."),

            ("Object-Oriented Programming", "Classes and objects",
             "What do you know about OOP?",
             "I understand classes and objects.",
             "I can use inheritance and encapsulation.",
             "I can design modular applications."),

            ("Database Management", "SQL and database operations",
             "How much database knowledge do you have?",
             "I understand tables and basic SQL queries.",
             "I can use joins and manage records.",
             "I can design relational databases."),

            ("Git & Software Projects", "Version control and application development",
             "How much do you know about Git and software development?",
             "I know what Git and GitHub are.",
             "I can save code using commits and build small applications.",
             "I can manage branches and collaborate on projects.")
        ]
    )
}


# ============================================================
# 2. ROADMAP TOPIC HELPER
# ============================================================

def make_topic(phase, phase_title, weeks, title,
               description, kind, hours, priority,
               prerequisite, order, skill, difficulty):

    return (
        phase,
        phase_title,
        weeks,
        title,
        description,
        kind,
        hours,
        priority,
        prerequisite,
        order,
        skill,
        difficulty
    )


# ============================================================
# 3. CAREER-SPECIFIC ROADMAPS
# Each topic is linked to an assessed skill and difficulty.
# Four phases, with a maximum of three topics per phase.
# ============================================================

CAREER_ROADMAPS = {

    "Data Scientist": [

        make_topic(1, "Python & Data Basics", "Weeks 1 - 4",
                   "Introduction to Python Programming",
                   "Learn variables, data types, input and output.",
                   "lecture", 3, "High", 0, 1,
                   "Python & Data Handling", "Basic"),

        make_topic(1, "Python & Data Basics", "Weeks 1 - 4",
                   "Lists, Loops and Functions",
                   "Practise loops, conditions, lists and simple functions.",
                   "lab", 4, "High", 1, 2,
                   "Python & Data Handling", "Intermediate"),

        make_topic(2, "Working with Data", "Weeks 5 - 8",
                   "Introduction to NumPy and Pandas",
                   "Learn arrays, DataFrames and reading CSV files.",
                   "lecture", 4, "High", 2, 3,
                   "Python & Data Handling", "Intermediate"),

        make_topic(2, "Working with Data", "Weeks 5 - 8",
                   "Data Cleaning and Preparation",
                   "Practise handling missing values and organising datasets.",
                   "lab", 4, "High", 3, 4,
                   "Data Analysis", "Basic"),

        make_topic(3, "Statistics & Visualization", "Weeks 9 - 13",
                   "Basic Statistics for Data Science",
                   "Learn mean, median, mode, percentages and probability.",
                   "lecture", 4, "High", 4, 5,
                   "Statistics", "Basic"),

        make_topic(3, "Statistics & Visualization", "Weeks 9 - 13",
                   "Creating Charts using Matplotlib",
                   "Create bar charts, line charts and histograms.",
                   "lab", 4, "Medium", 5, 6,
                   "Data Visualization", "Basic"),

        make_topic(4, "Introduction to Machine Learning", "Weeks 14 - 20",
                   "Introduction to Machine Learning",
                   "Understand datasets, features, labels and model training.",
                   "lecture", 4, "High", 6, 7,
                   "Machine Learning", "Basic"),

        make_topic(4, "Introduction to Machine Learning", "Weeks 14 - 20",
                   "Build a Simple Data Prediction Project",
                   "Analyse a small dataset and create a basic prediction model.",
                   "capstone", 6, "High", 7, 8,
                   "Machine Learning", "Advanced")
    ],

    "Machine Learning Engineer": [

        make_topic(1, "Python Foundations", "Weeks 1 - 4",
                   "Python Programming Basics",
                   "Learn variables, data types, conditions and loops.",
                   "lecture", 3, "High", 0, 1,
                   "Python Programming", "Basic"),

        make_topic(1, "Python Foundations", "Weeks 1 - 4",
                   "Python Functions and Data Structures",
                   "Practise functions, lists, dictionaries and basic programs.",
                   "lab", 4, "High", 1, 2,
                   "Python Programming", "Intermediate"),

        make_topic(2, "Mathematics & Data Handling", "Weeks 5 - 8",
                   "Basic Mathematics for Machine Learning",
                   "Understand algebra, graphs, averages and basic probability.",
                   "lecture", 4, "High", 2, 3,
                   "Mathematics", "Basic"),

        make_topic(2, "Mathematics & Data Handling", "Weeks 5 - 8",
                   "Introduction to NumPy and Pandas",
                   "Work with arrays, tables and simple datasets.",
                   "lab", 4, "High", 3, 4,
                   "Data Handling", "Basic"),

        make_topic(3, "Machine Learning Fundamentals", "Weeks 9 - 14",
                   "Understanding Machine Learning",
                   "Learn supervised and unsupervised learning with examples.",
                   "lecture", 3, "High", 4, 5,
                   "Machine Learning", "Basic"),

        make_topic(3, "Machine Learning Fundamentals", "Weeks 9 - 14",
                   "First ML Model using Scikit-learn",
                   "Train a simple model using a sample dataset.",
                   "lab", 5, "High", 5, 6,
                   "Machine Learning", "Intermediate"),

        make_topic(4, "Model Building & Practice", "Weeks 15 - 22",
                   "Introduction to Regression and Classification",
                   "Understand and practise two common prediction methods.",
                   "lab", 5, "High", 6, 7,
                   "Machine Learning", "Advanced"),

        make_topic(4, "Model Building & Practice", "Weeks 15 - 22",
                   "Build a Student Performance Prediction Project",
                   "Create a basic machine learning project and evaluate its results.",
                   "capstone", 6, "High", 7, 8,
                   "Model Evaluation", "Advanced")
    ],

    "Python Developer": [

        make_topic(1, "Python Programming Basics", "Weeks 1 - 4",
                   "Getting Started with Python",
                   "Learn variables, data types, operators and input/output.",
                   "lecture", 3, "High", 0, 1,
                   "Python Basics", "Basic"),

        make_topic(1, "Python Programming Basics", "Weeks 1 - 4",
                   "Conditions, Loops and Functions",
                   "Write small programs using conditions, loops and functions.",
                   "lab", 4, "High", 1, 2,
                   "Python Basics", "Intermediate"),

        make_topic(2, "Python Programming Practice", "Weeks 5 - 8",
                   "Lists, Dictionaries and File Handling",
                   "Store information using collections and read/write files.",
                   "lab", 4, "High", 2, 3,
                   "Data Structures", "Intermediate"),

        make_topic(2, "Python Programming Practice", "Weeks 5 - 8",
                   "Introduction to Object-Oriented Programming",
                   "Understand classes, objects and basic inheritance.",
                   "lecture", 4, "Medium", 3, 4,
                   "Object-Oriented Programming", "Basic"),

        make_topic(3, "Database & Web Development", "Weeks 9 - 14",
                   "SQL and SQLite Fundamentals",
                   "Create tables and practise inserting and retrieving records.",
                   "lab", 4, "High", 4, 5,
                   "Database & SQL", "Basic"),

        make_topic(3, "Database & Web Development", "Weeks 9 - 14",
                   "Introduction to Flask",
                   "Create a simple web application using Flask routes.",
                   "lab", 5, "High", 5, 6,
                   "Web Development with Flask", "Basic"),

        make_topic(4, "Application Development", "Weeks 15 - 20",
                   "Connecting Flask with SQLite",
                   "Build a small application that saves and displays information.",
                   "lab", 5, "High", 6, 7,
                   "Database & SQL", "Advanced"),

        make_topic(4, "Application Development", "Weeks 15 - 20",
                   "Build a Python Student Record System",
                   "Create an application to add, view and manage student records.",
                   "capstone", 6, "High", 7, 8,
                   "Web Development with Flask", "Advanced")
    ],

    "Web Developer": [

        make_topic(1, "HTML Foundations", "Weeks 1 - 4",
                   "Introduction to HTML",
                   "Learn headings, paragraphs, links, images and lists.",
                   "lecture", 3, "High", 0, 1,
                   "HTML", "Basic"),

        make_topic(1, "HTML Foundations", "Weeks 1 - 4",
                   "HTML Forms and Tables",
                   "Create forms, tables and structured web pages.",
                   "lab", 4, "High", 1, 2,
                   "HTML", "Intermediate"),

        make_topic(2, "CSS & Responsive Design", "Weeks 5 - 8",
                   "CSS Fundamentals",
                   "Learn colours, fonts, margins, padding and borders.",
                   "lecture", 3, "High", 2, 3,
                   "CSS & Bootstrap", "Basic"),

        make_topic(2, "CSS & Responsive Design", "Weeks 5 - 8",
                   "Flexbox and Bootstrap Basics",
                   "Create responsive layouts using Flexbox and Bootstrap.",
                   "lab", 4, "High", 3, 4,
                   "CSS & Bootstrap", "Intermediate"),

        make_topic(3, "JavaScript Fundamentals", "Weeks 9 - 13",
                   "JavaScript Basics",
                   "Learn variables, functions, conditions and loops.",
                   "lecture", 4, "High", 4, 5,
                   "JavaScript", "Basic"),

        make_topic(3, "JavaScript Fundamentals", "Weeks 9 - 13",
                   "DOM Manipulation and Events",
                   "Make web pages interactive using buttons and events.",
                   "lab", 4, "Medium", 5, 6,
                   "JavaScript", "Intermediate"),

        make_topic(4, "Website Development Project", "Weeks 14 - 20",
                   "Introduction to Flask and Backend",
                   "Understand routes, forms and basic server-side operations.",
                   "lab", 5, "High", 6, 7,
                   "Backend Development", "Basic"),

        make_topic(4, "Website Development Project", "Weeks 14 - 20",
                   "Build a Responsive Student Website",
                   "Create a website with multiple pages and interactive features.",
                   "capstone", 6, "High", 7, 8,
                   "Backend Development", "Advanced")
    ],

    "Data Analyst": [

        make_topic(1, "Spreadsheet Fundamentals", "Weeks 1 - 4",
                   "Introduction to Excel",
                   "Learn cells, rows, columns and basic spreadsheet operations.",
                   "lecture", 3, "High", 0, 1,
                   "Excel & Spreadsheets", "Basic"),

        make_topic(1, "Spreadsheet Fundamentals", "Weeks 1 - 4",
                   "Excel Formulas and Data Sorting",
                   "Practise SUM, AVERAGE, COUNT, sorting and filtering.",
                   "lab", 4, "High", 1, 2,
                   "Excel & Spreadsheets", "Intermediate"),

        make_topic(2, "SQL & Database Basics", "Weeks 5 - 8",
                   "Introduction to Databases and SQL",
                   "Understand tables and basic SELECT queries.",
                   "lecture", 4, "High", 2, 3,
                   "SQL", "Basic"),

        make_topic(2, "SQL & Database Basics", "Weeks 5 - 8",
                   "SQL Filtering and Grouping",
                   "Practise WHERE, ORDER BY and GROUP BY queries.",
                   "lab", 4, "High", 3, 4,
                   "SQL", "Intermediate"),

        make_topic(3, "Data Analysis with Python", "Weeks 9 - 14",
                   "Python Basics for Data Analysis",
                   "Learn basic Python and work with simple CSV files.",
                   "lecture", 4, "High", 4, 5,
                   "Python for Data Analysis", "Basic"),

        make_topic(3, "Data Analysis with Python", "Weeks 9 - 14",
                   "Data Cleaning using Pandas",
                   "Clean datasets and calculate useful information.",
                   "lab", 5, "High", 5, 6,
                   "Python for Data Analysis", "Intermediate"),

        make_topic(4, "Data Visualization & Reporting", "Weeks 15 - 20",
                   "Charts and Data Visualization",
                   "Create and understand charts using Excel or Python.",
                   "lab", 4, "Medium", 6, 7,
                   "Data Visualization", "Basic"),

        make_topic(4, "Data Visualization & Reporting", "Weeks 15 - 20",
                   "Build a Sales Data Analysis Dashboard",
                   "Analyse sample sales data and present useful findings.",
                   "capstone", 6, "High", 7, 8,
                   "Data Visualization", "Advanced")
    ],

    "Software Developer": [

        make_topic(1, "Programming Fundamentals", "Weeks 1 - 4",
                   "Introduction to Programming",
                   "Understand variables, data types, operators and input/output.",
                   "lecture", 3, "High", 0, 1,
                   "Programming Fundamentals", "Basic"),

        make_topic(1, "Programming Fundamentals", "Weeks 1 - 4",
                   "Conditions, Loops and Functions",
                   "Practise solving simple programming problems.",
                   "lab", 4, "High", 1, 2,
                   "Programming Fundamentals", "Intermediate"),

        make_topic(2, "Data Structures & OOP", "Weeks 5 - 9",
                   "Basic Data Structures",
                   "Learn arrays, lists, stacks and queues with examples.",
                   "lecture", 4, "High", 2, 3,
                   "Data Structures", "Basic"),

        make_topic(2, "Data Structures & OOP", "Weeks 5 - 9",
                   "Object-Oriented Programming",
                   "Understand classes, objects, inheritance and encapsulation.",
                   "lab", 4, "High", 3, 4,
                   "Object-Oriented Programming", "Basic"),

        make_topic(3, "Database & Version Control", "Weeks 10 - 15",
                   "Database and SQL Fundamentals",
                   "Create tables and practise basic database operations.",
                   "lab", 4, "High", 4, 5,
                   "Database Management", "Basic"),

        make_topic(3, "Database & Version Control", "Weeks 10 - 15",
                   "Introduction to Git and GitHub",
                   "Learn repositories, commits and saving code changes.",
                   "lab", 3, "Medium", 5, 6,
                   "Git & Software Projects", "Basic"),

        make_topic(4, "Software Project Development", "Weeks 16 - 22",
                   "Software Testing and Debugging Basics",
                   "Find common errors and test simple application features.",
                   "lab", 4, "High", 6, 7,
                   "Programming Fundamentals", "Intermediate"),

        make_topic(4, "Software Project Development", "Weeks 16 - 22",
                   "Build a Student Management Application",
                   "Create an application to add, update and manage student records.",
                   "capstone", 6, "High", 7, 8,
                   "Programming Fundamentals", "Advanced")
    ]
}


# ============================================================
# 4. CAREER HELPER FUNCTIONS
# ============================================================

def get_career_by_title(title):
    """Return career details for a given title."""

    return CAREER_PATHS.get(
        title,
        CAREER_PATHS["Machine Learning Engineer"]
    )


def get_all_careers():
    """Return all available careers."""

    return list(CAREER_PATHS.values())


def get_roadmap_blueprint(career_title):
    """Return roadmap topics for the selected career."""

    return CAREER_ROADMAPS.get(
        career_title,
        CAREER_ROADMAPS["Machine Learning Engineer"]
    )


# ============================================================
# 5. DIRECT DOCUMENTATION LINKS
# ============================================================

DOCUMENTATION_RESOURCES = {

    "Python & Data Handling":
        "https://docs.python.org/3/tutorial/",

    "Python Programming":
        "https://docs.python.org/3/tutorial/",

    "Python Basics":
        "https://docs.python.org/3/tutorial/",

    "Python for Data Analysis":
        "https://pandas.pydata.org/docs/getting_started/index.html",

    "Statistics":
        "https://www.khanacademy.org/math/statistics-probability",

    "Data Analysis":
        "https://pandas.pydata.org/docs/getting_started/index.html",

    "Data Visualization":
        "https://matplotlib.org/stable/tutorials/index.html",

    "Machine Learning":
        "https://scikit-learn.org/stable/user_guide.html",

    "Mathematics":
        "https://www.khanacademy.org/math",

    "Data Handling":
        "https://pandas.pydata.org/docs/",

    "Model Evaluation":
        "https://scikit-learn.org/stable/modules/model_evaluation.html",

    "Data Structures":
        "https://docs.python.org/3/tutorial/datastructures.html",

    "Object-Oriented Programming":
        "https://docs.python.org/3/tutorial/classes.html",

    "Database & SQL":
        "https://www.w3schools.com/sql/",

    "Database Management":
        "https://www.sqlite.org/docs.html",

    "Web Development with Flask":
        "https://flask.palletsprojects.com/en/stable/tutorial/",

    "HTML":
        "https://developer.mozilla.org/en-US/docs/Web/HTML",

    "CSS & Bootstrap":
        "https://developer.mozilla.org/en-US/docs/Web/CSS",

    "JavaScript":
        "https://developer.mozilla.org/en-US/docs/Web/JavaScript",

    "Backend Development":
        "https://flask.palletsprojects.com/en/stable/",

    "Database & Web Security":
        "https://developer.mozilla.org/en-US/docs/Web/Security",

    "Excel & Spreadsheets":
        "https://support.microsoft.com/en-us/excel",

    "SQL":
        "https://www.w3schools.com/sql/",

    "Programming Fundamentals":
        "https://docs.python.org/3/tutorial/",

    "Git & Software Projects":
        "https://git-scm.com/doc"
}


# ============================================================
# 6. DIRECT YOUTUBE VIDEO LINKS
# These are video URLs, not YouTube search-result URLs.
# ============================================================

YOUTUBE_RESOURCES = {

    "Introduction to Python Programming":
        "https://www.youtube.com/watch?v=kqtD5dpn9C8",

    "Lists, Loops and Functions":
        "https://www.youtube.com/watch?v=_uQrJ0TkZlc",

    "Introduction to NumPy and Pandas":
        "https://www.youtube.com/watch?v=vmEHCJofslg",

    "Data Cleaning and Preparation":
        "https://www.youtube.com/watch?v=vmEHCJofslg",

    "Basic Statistics for Data Science":
        "https://www.youtube.com/watch?v=xxpc-HPKN28",

    "Creating Charts using Matplotlib":
        "https://www.youtube.com/watch?v=3Xc3CA655Y4",

    "Introduction to Machine Learning":
        "https://www.youtube.com/watch?v=0B5eIE_1vpU",

    "First ML Model using Scikit-learn":
        "https://www.youtube.com/watch?v=0B5eIE_1vpU",

    "Introduction to Regression and Classification":
        "https://www.youtube.com/watch?v=pqNCD_5r0IU",

    "Build a Simple Data Prediction Project":
        "https://www.youtube.com/watch?v=0B5eIE_1vpU",

    "Python Programming Basics":
        "https://www.youtube.com/watch?v=kqtD5dpn9C8",

    "Python Functions and Data Structures":
        "https://www.youtube.com/watch?v=_uQrJ0TkZlc",

    "Basic Mathematics for Machine Learning":
        "https://www.youtube.com/watch?v=xxpc-HPKN28",

    "Understanding Machine Learning":
        "https://www.youtube.com/watch?v=0B5eIE_1vpU",

    "Build a Student Performance Prediction Project":
        "https://www.youtube.com/watch?v=pqNCD_5r0IU",

    "Getting Started with Python":
        "https://www.youtube.com/watch?v=kqtD5dpn9C8",

    "Conditions, Loops and Functions":
        "https://www.youtube.com/watch?v=_uQrJ0TkZlc",

    "Lists, Dictionaries and File Handling":
        "https://www.youtube.com/watch?v=_uQrJ0TkZlc",

    "Introduction to Object-Oriented Programming":
        "https://www.youtube.com/watch?v=JeznW_7DlB0",

    "SQL and SQLite Fundamentals":
        "https://www.youtube.com/watch?v=HXV3zeRR3h4",

    "Introduction to Flask":
        "https://www.youtube.com/watch?v=Z1RJmh_OqeA",

    "Connecting Flask with SQLite":
        "https://www.youtube.com/watch?v=byHcYRpMgI4",

    "Build a Python Student Record System":
        "https://www.youtube.com/watch?v=Z1RJmh_OqeA",

    "Introduction to HTML":
        "https://www.youtube.com/watch?v=kUMe1FH4CHE",

    "HTML Forms and Tables":
        "https://www.youtube.com/watch?v=fNcJuPIZ2WE",

    "CSS Fundamentals":
        "https://www.youtube.com/watch?v=1PnVor36_40",

    "Flexbox and Bootstrap Basics":
        "https://www.youtube.com/watch?v=-qfEOE4vtxE",

    "JavaScript Basics":
        "https://www.youtube.com/watch?v=W6NZfCO5SIk",

    "DOM Manipulation and Events":
        "https://www.youtube.com/watch?v=y17RuWkWdn8",

    "Introduction to Flask and Backend":
        "https://www.youtube.com/watch?v=Z1RJmh_OqeA",

    "Build a Responsive Student Website":
        "https://www.youtube.com/watch?v=kUMe1FH4CHE",

    "Introduction to Excel":
        "https://www.youtube.com/watch?v=Vl0H-qTclOg",

    "Excel Formulas and Data Sorting":
        "https://www.youtube.com/watch?v=Vl0H-qTclOg",

    "Introduction to Databases and SQL":
        "https://www.youtube.com/watch?v=HXV3zeRR3h4",

    "SQL Filtering and Grouping":
        "https://www.youtube.com/watch?v=HXV3zeRR3h4",

    "Python Basics for Data Analysis":
        "https://www.youtube.com/watch?v=vmEHCJofslg",

    "Data Cleaning using Pandas":
        "https://www.youtube.com/watch?v=vmEHCJofslg",

    "Charts and Data Visualization":
        "https://www.youtube.com/watch?v=3Xc3CA655Y4",

    "Build a Sales Data Analysis Dashboard":
        "https://www.youtube.com/watch?v=TmhQCQr_ebQ",

    "Introduction to Programming":
        "https://www.youtube.com/watch?v=kqtD5dpn9C8",

    "Basic Data Structures":
        "https://www.youtube.com/watch?v=RBSGKlAvoiM",

    "Object-Oriented Programming":
        "https://www.youtube.com/watch?v=pTB0EiLXUC8",

    "Introduction to Git and GitHub":
        "https://www.youtube.com/watch?v=RGOj5yH7evk",

    "Software Testing and Debugging Basics":
        "https://www.youtube.com/watch?v=byaxgHK4nTk",

    "Build a Student Management Application":
        "https://www.youtube.com/watch?v=Z1RJmh_OqeA"
}


# ============================================================
# 7. RESOURCE HELPER FUNCTIONS
# ============================================================

def get_documentation_url(skill_name):
    """Return direct documentation for a skill."""

    return DOCUMENTATION_RESOURCES.get(
        skill_name,
        "https://developer.mozilla.org/"
    )


def get_youtube_url(topic_title):
    """Return an exact YouTube video URL for a roadmap topic."""

    return YOUTUBE_RESOURCES.get(topic_title)


def get_learning_resources(topic_title, skill_name):
    """Return documentation and video links for a topic."""

    return {
        "docs": get_documentation_url(skill_name),
        "video": get_youtube_url(topic_title)
    }
