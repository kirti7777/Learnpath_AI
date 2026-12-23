"""
LearnPath AI – CSV Generator for Custom Career-Skill Dataset
Generates properly quoted CSV files using Python's csv module to avoid comma-in-field issues.
Run once from project root: python ml/generate_custom_data.py
"""

import csv
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOM_DIR = os.path.join(PROJECT_ROOT, "data", "custom")
os.makedirs(CUSTOM_DIR, exist_ok=True)

# ─────────────────────────────────────────────────────────────────────────────
# career_skills.csv
# Fields: career_name, skill_name, current_proficiency, required_proficiency,
#         skill_gap, topic_name, topic_description, prerequisite_topic,
#         priority, estimated_hours, resource_url
# ─────────────────────────────────────────────────────────────────────────────

CAREER_SKILLS = [
    # DATA SCIENTIST
    ["Data Scientist","Python & Data Wrangling",1,3,2,"Python Basics for Data Science","Learn Python syntax, data types, control flow and functions as the foundation for data science work.","None",1,10,"https://www.kaggle.com/learn/python"],
    ["Data Scientist","Python & Data Wrangling",1,3,2,"Pandas for Data Manipulation","Master DataFrame creation, indexing, filtering, groupby, merge and reshaping operations.","Python Basics for Data Science",1,12,"https://www.kaggle.com/learn/pandas"],
    ["Data Scientist","Python & Data Wrangling",1,3,2,"NumPy for Numerical Computing","Understand ndarrays, vectorized operations, broadcasting and linear algebra routines.","Pandas for Data Manipulation",2,8,"https://numpy.org/doc/stable/user/quickstart.html"],
    ["Data Scientist","Python & Data Wrangling",2,3,1,"Advanced Data Cleaning Pipelines","Build reusable preprocessing pipelines: imputation, outlier detection and type correction.","NumPy for Numerical Computing",2,10,"https://scikit-learn.org/stable/modules/preprocessing.html"],
    ["Data Scientist","Statistical Modeling & Inference",1,3,2,"Descriptive Statistics","Compute and interpret mean, median, variance, standard deviation, skewness and kurtosis.","None",1,6,"https://www.khanacademy.org/math/statistics-probability"],
    ["Data Scientist","Statistical Modeling & Inference",1,3,2,"Probability Distributions","Study normal, binomial, Poisson distributions and the Central Limit Theorem.","Descriptive Statistics",1,8,"https://www.statmethods.net/stats/distributions.html"],
    ["Data Scientist","Statistical Modeling & Inference",2,3,1,"Hypothesis Testing & A/B Testing","Formulate null/alternate hypotheses, run t-tests, chi-square tests and interpret p-values.","Probability Distributions",2,10,"https://www.coursera.org/learn/inferential-statistics-intro"],
    ["Data Scientist","Statistical Modeling & Inference",2,3,1,"Bayesian Inference","Understand prior, likelihood, posterior and apply Bayesian reasoning to real-world problems.","Hypothesis Testing & A/B Testing",3,10,"https://www.probabilisticprogramming.org/"],
    ["Data Scientist","Machine Learning Algorithms",1,3,2,"Scikit-Learn Fundamentals","Learn the fit/predict API, train-test splits, cross-validation and evaluation metrics.","None",1,10,"https://scikit-learn.org/stable/getting_started.html"],
    ["Data Scientist","Machine Learning Algorithms",1,3,2,"Supervised Learning – Regression","Implement linear regression, ridge, lasso and evaluate with RMSE and R-squared.","Scikit-Learn Fundamentals",1,10,"https://www.kaggle.com/learn/intro-to-machine-learning"],
    ["Data Scientist","Machine Learning Algorithms",2,3,1,"Supervised Learning – Classification","Apply logistic regression, decision trees, random forest and evaluate with ROC-AUC and F1.","Supervised Learning – Regression",2,12,"https://www.kaggle.com/learn/intermediate-machine-learning"],
    ["Data Scientist","Machine Learning Algorithms",2,3,1,"Unsupervised Learning","Learn k-means, DBSCAN, hierarchical clustering and PCA dimensionality reduction.","Supervised Learning – Classification",2,10,"https://scikit-learn.org/stable/unsupervised_learning.html"],
    ["Data Scientist","Machine Learning Algorithms",3,3,0,"Model Tuning & Selection","Perform GridSearchCV, RandomizedSearchCV, feature importance with SHAP and handle class imbalance.","Unsupervised Learning",3,12,"https://machinelearningmastery.com/hyperparameter-optimization-with-random-search-and-grid-search/"],
    ["Data Scientist","Data Visualization & Storytelling",1,3,2,"Matplotlib Fundamentals","Create line, bar, scatter, histogram and pie charts using the Matplotlib OOP API.","None",1,6,"https://matplotlib.org/stable/tutorials/index.html"],
    ["Data Scientist","Data Visualization & Storytelling",1,3,2,"Seaborn for Statistical Plots","Build heatmaps, pair plots, violin plots and regression plots using Seaborn.","Matplotlib Fundamentals",2,6,"https://seaborn.pydata.org/tutorial.html"],
    ["Data Scientist","Data Visualization & Storytelling",2,3,1,"Interactive Dashboards with Plotly","Create interactive charts and deploy dashboards using Plotly Express and Dash.","Seaborn for Statistical Plots",3,10,"https://plotly.com/python/"],
    ["Data Scientist","SQL & Analytical Querying",1,3,2,"SQL Basics","Write SELECT, WHERE, ORDER BY, GROUP BY and simple aggregations.","None",1,8,"https://www.w3schools.com/sql/"],
    ["Data Scientist","SQL & Analytical Querying",1,3,2,"Multi-table Joins & Subqueries","Write INNER/LEFT/FULL joins, nested subqueries and CASE WHEN conditional logic.","SQL Basics",1,8,"https://mode.com/sql-tutorial/"],
    ["Data Scientist","SQL & Analytical Querying",2,3,1,"Window Functions & CTEs","Master ROW_NUMBER, RANK, LAG, LEAD and Common Table Expressions (CTEs).","Multi-table Joins & Subqueries",2,8,"https://www.sqlitetutorial.net/sqlite-window-functions/"],
    # MACHINE LEARNING ENGINEER
    ["Machine Learning Engineer","Python for ML Engineering",1,3,2,"Python OOP & Modules","Learn classes, inheritance, decorators, generators and packaging Python modules.","None",1,10,"https://realpython.com/python3-object-oriented-programming/"],
    ["Machine Learning Engineer","Python for ML Engineering",2,3,1,"Python Performance Optimization","Profile code with cProfile, use NumPy vectorization and multiprocessing for data pipelines.","Python OOP & Modules",2,8,"https://realpython.com/python-concurrency/"],
    ["Machine Learning Engineer","Deep Learning & Neural Networks",1,3,2,"Neural Network Fundamentals","Understand perceptrons, activation functions, forward/back propagation and gradient descent.","None",1,12,"https://www.3blue1brown.com/topics/neural-networks"],
    ["Machine Learning Engineer","Deep Learning & Neural Networks",1,3,2,"PyTorch Basics","Build and train neural networks using tensors, autograd and nn.Module in PyTorch.","Neural Network Fundamentals",1,14,"https://pytorch.org/tutorials/beginner/basics/intro.html"],
    ["Machine Learning Engineer","Deep Learning & Neural Networks",2,3,1,"CNNs & Computer Vision","Implement convolutional neural networks for image classification and object detection.","PyTorch Basics",2,16,"https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html"],
    ["Machine Learning Engineer","Deep Learning & Neural Networks",2,3,1,"RNNs & Sequential Modelling","Build recurrent networks and LSTMs for time-series and natural language tasks.","CNNs & Computer Vision",2,14,"https://pytorch.org/tutorials/intermediate/char_rnn_classification_tutorial.html"],
    ["Machine Learning Engineer","Deep Learning & Neural Networks",3,3,0,"Transformers & Attention","Study self-attention, multi-head attention and fine-tune pre-trained transformer models.","RNNs & Sequential Modelling",3,16,"https://huggingface.co/learn/nlp-course/chapter1"],
    ["Machine Learning Engineer","MLOps & Model Deployment",1,3,2,"Git & Version Control for ML","Track experiments using Git, DVC and manage large model artifacts.","None",1,8,"https://dvc.org/doc/start"],
    ["Machine Learning Engineer","MLOps & Model Deployment",1,3,2,"Model Serialization & APIs","Save models using pickle/joblib, build REST APIs with Flask and serve predictions.","Git & Version Control for ML",2,10,"https://flask.palletsprojects.com/"],
    ["Machine Learning Engineer","MLOps & Model Deployment",2,3,1,"Docker for ML Services","Containerize ML applications with Docker, write Dockerfiles and compose multi-service stacks.","Model Serialization & APIs",2,10,"https://docker-curriculum.com/"],
    ["Machine Learning Engineer","MLOps & Model Deployment",2,3,1,"CI/CD for ML Pipelines","Automate testing, model validation and deployment using GitHub Actions.","Docker for ML Services",3,10,"https://docs.github.com/en/actions"],
    ["Machine Learning Engineer","Data Pipelines & Feature Engineering",1,3,2,"Feature Engineering Techniques","Apply encoding, scaling, polynomial features and feature selection methods.","None",1,10,"https://www.kaggle.com/learn/feature-engineering"],
    ["Machine Learning Engineer","Data Pipelines & Feature Engineering",2,3,1,"Automated ML Pipelines","Build end-to-end pipelines using Scikit-Learn Pipeline and ColumnTransformer.","Feature Engineering Techniques",2,10,"https://scikit-learn.org/stable/modules/compose.html"],
    ["Machine Learning Engineer","Model Evaluation & Optimization",1,3,2,"Evaluation Metrics Deep Dive","Understand precision, recall, F1, ROC-AUC, RMSE for classification and regression tasks.","None",1,8,"https://scikit-learn.org/stable/modules/model_evaluation.html"],
    ["Machine Learning Engineer","Model Evaluation & Optimization",2,3,1,"Hyperparameter Tuning at Scale","Apply Optuna, Ray Tune or Hyperopt for large-scale hyperparameter search.","Evaluation Metrics Deep Dive",2,12,"https://optuna.org/"],
    ["Machine Learning Engineer","Model Evaluation & Optimization",2,3,1,"Interpretable ML with SHAP","Explain model predictions globally and locally using SHAP values.","Hyperparameter Tuning at Scale",3,10,"https://shap.readthedocs.io/"],
    # PYTHON DEVELOPER
    ["Python Developer","Python Core Proficiency",1,3,2,"Python Syntax & Control Flow","Learn variables, loops, conditionals, functions and built-in data structures.","None",1,8,"https://docs.python.org/3/tutorial/"],
    ["Python Developer","Python Core Proficiency",1,3,2,"Object-Oriented Python","Write classes, use inheritance, dunder methods, properties and abstract base classes.","Python Syntax & Control Flow",1,10,"https://realpython.com/python3-object-oriented-programming/"],
    ["Python Developer","Python Core Proficiency",2,3,1,"Python Standard Library","Master file I/O, os, sys, datetime, collections, itertools and functools modules.","Object-Oriented Python",2,8,"https://docs.python.org/3/library/"],
    ["Python Developer","Python Core Proficiency",2,3,1,"Python Testing with pytest","Write unit tests, fixtures, parametrize and mock external dependencies.","Python Standard Library",2,8,"https://docs.pytest.org/en/stable/"],
    ["Python Developer","Python Core Proficiency",3,3,0,"Python Packaging & Distribution","Structure packages, write setup.cfg, publish to PyPI and manage virtual environments.","Python Testing with pytest",3,8,"https://packaging.python.org/en/latest/tutorials/packaging-projects/"],
    ["Python Developer","Web Frameworks",1,3,2,"Flask Fundamentals","Build web applications with Flask routes, templates, forms and sessions.","None",1,10,"https://flask.palletsprojects.com/en/stable/quickstart/"],
    ["Python Developer","Web Frameworks",2,3,1,"REST API Design with Flask","Design RESTful routes, handle JSON, authentication and error handling.","Flask Fundamentals",2,10,"https://flask.palletsprojects.com/en/stable/api/"],
    ["Python Developer","Web Frameworks",2,3,1,"FastAPI for Modern APIs","Build async APIs with automatic OpenAPI docs, Pydantic models and dependency injection.","REST API Design with Flask",3,10,"https://fastapi.tiangolo.com/tutorial/"],
    ["Python Developer","Database Integration",1,3,2,"SQLite & SQLAlchemy Basics","Connect Python to databases using SQLAlchemy ORM and raw SQLite queries.","None",1,8,"https://www.sqlalchemy.org/"],
    ["Python Developer","Database Integration",2,3,1,"Database Migrations with Alembic","Manage schema migrations, versioning and rollbacks with Alembic.","SQLite & SQLAlchemy Basics",2,8,"https://alembic.sqlalchemy.org/en/latest/tutorial.html"],
    ["Python Developer","Automation & Scripting",1,3,2,"Python Automation Basics","Automate file operations, scheduling and web scraping with requests and BeautifulSoup.","None",1,8,"https://automatetheboringstuff.com/"],
    ["Python Developer","Automation & Scripting",2,3,1,"Web Scraping with Scrapy","Build structured web spiders with Scrapy for large-scale data collection.","Python Automation Basics",2,10,"https://docs.scrapy.org/en/latest/intro/tutorial.html"],
    # WEB DEVELOPER
    ["Web Developer","HTML5 & Semantic Markup",1,3,2,"HTML5 Document Structure","Write semantic HTML using header, main, article, section, nav and accessibility attributes.","None",1,6,"https://developer.mozilla.org/en-US/docs/Learn/HTML"],
    ["Web Developer","HTML5 & Semantic Markup",1,3,2,"HTML Forms & Input Validation","Build forms with validation, fieldsets, labels and ARIA accessibility attributes.","HTML5 Document Structure",1,6,"https://developer.mozilla.org/en-US/docs/Learn/Forms"],
    ["Web Developer","CSS3 & Responsive Design",1,3,2,"CSS Fundamentals","Apply selectors, box model, specificity, flexbox and CSS grid layouts.","None",1,8,"https://developer.mozilla.org/en-US/docs/Learn/CSS"],
    ["Web Developer","CSS3 & Responsive Design",1,3,2,"Responsive Design with Bootstrap","Use Bootstrap 5 grid, components, utilities and customization via Sass variables.","CSS Fundamentals",1,8,"https://getbootstrap.com/docs/5.3/getting-started/introduction/"],
    ["Web Developer","CSS3 & Responsive Design",2,3,1,"CSS Animations & Transitions","Create keyframe animations, transitions, transforms and scroll-triggered effects.","Responsive Design with Bootstrap",2,8,"https://developer.mozilla.org/en-US/docs/Web/CSS/animation"],
    ["Web Developer","JavaScript",1,3,2,"JavaScript Fundamentals","Master ES6+ syntax, closures, promises, async/await, fetch API and event handling.","None",1,12,"https://javascript.info/"],
    ["Web Developer","JavaScript",2,3,1,"DOM Manipulation & Events","Select, traverse and modify DOM elements and implement form validation.","JavaScript Fundamentals",2,8,"https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model"],
    ["Web Developer","JavaScript",2,3,1,"Fetch API & REST Consumption","Call REST APIs using fetch, handle responses, errors and update the UI dynamically.","DOM Manipulation & Events",2,8,"https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API"],
    ["Web Developer","JavaScript",3,3,0,"JavaScript Testing with Jest","Write unit tests, integration tests and mock functions using Jest.","Fetch API & REST Consumption",3,8,"https://jestjs.io/docs/getting-started"],
    ["Web Developer","Backend with Flask/Python",1,3,2,"Flask Routing & Templates","Build server-rendered pages with Flask routes, Jinja2 templates and static assets.","None",1,10,"https://flask.palletsprojects.com/"],
    ["Web Developer","Backend with Flask/Python",2,3,1,"User Authentication in Flask","Implement login, registration, hashed passwords and session management.","Flask Routing & Templates",2,10,"https://flask-login.readthedocs.io/"],
    ["Web Developer","Backend with Flask/Python",2,3,1,"SQLite Database Integration","Design relational schemas, write CRUD queries and connect Flask to SQLite.","User Authentication in Flask",2,8,"https://www.sqlite.org/docs.html"],
    ["Web Developer","Deployment & DevOps",1,3,2,"Git & GitHub Workflow","Learn branching, commits, pull requests and basic collaboration workflows.","None",1,6,"https://docs.github.com/en/get-started/quickstart"],
    ["Web Developer","Deployment & DevOps",2,3,1,"Deploying Flask to Cloud","Deploy Flask apps to Render, Railway or Heroku with environment variable management.","Git & GitHub Workflow",2,8,"https://render.com/docs"],
    # DATA ANALYST
    ["Data Analyst","SQL for Data Analysis",1,3,2,"SQL Basics & Aggregations","Write SELECT, WHERE, GROUP BY, HAVING and simple aggregation functions.","None",1,8,"https://www.w3schools.com/sql/"],
    ["Data Analyst","SQL for Data Analysis",1,3,2,"Advanced SQL Queries","Use multi-table joins, subqueries, EXISTS, IN and CASE WHEN for complex analysis.","SQL Basics & Aggregations",1,10,"https://mode.com/sql-tutorial/"],
    ["Data Analyst","SQL for Data Analysis",2,3,1,"Window Functions & Analytics","Write ROW_NUMBER, RANK, NTILE, LAG, LEAD for ranking and time-series analysis.","Advanced SQL Queries",2,10,"https://www.sqlitetutorial.net/sqlite-window-functions/"],
    ["Data Analyst","SQL for Data Analysis",3,3,0,"Database Query Optimization","Analyze query plans, create indexes and optimize joins for large datasets.","Window Functions & Analytics",3,8,"https://use-the-index-luke.com/"],
    ["Data Analyst","Excel & Spreadsheet Analysis",1,3,2,"Excel Functions & Formulas","Master VLOOKUP, HLOOKUP, INDEX/MATCH, SUMIF, COUNTIF and pivot tables.","None",1,6,"https://support.microsoft.com/en-us/excel"],
    ["Data Analyst","Excel & Spreadsheet Analysis",2,3,1,"Advanced Excel Dashboards","Build dynamic dashboards with charts, slicers, conditional formatting and data validation.","Excel Functions & Formulas",2,6,"https://www.excel-easy.com/"],
    ["Data Analyst","Python for Analytics",1,3,2,"Python Basics & Pandas","Learn Python fundamentals and use Pandas for data loading, cleaning and aggregation.","None",1,10,"https://www.kaggle.com/learn/pandas"],
    ["Data Analyst","Python for Analytics",2,3,1,"Exploratory Data Analysis (EDA)","Conduct EDA: summary statistics, distributions, correlation analysis and outlier identification.","Python Basics & Pandas",2,10,"https://www.kaggle.com/learn/data-visualization"],
    ["Data Analyst","Python for Analytics",2,3,1,"Automation of Reports with Python","Automate recurring reports using Pandas, openpyxl and schedule modules.","Exploratory Data Analysis (EDA)",3,8,"https://openpyxl.readthedocs.io/"],
    ["Data Analyst","Data Visualization",1,3,2,"Chart Types & Best Practices","Select appropriate chart types for distributions, comparisons, composition and relationships.","None",1,6,"https://www.data-to-viz.com/"],
    ["Data Analyst","Data Visualization",1,3,2,"Matplotlib & Seaborn","Build publication-quality visualizations and annotated statistical charts.","Chart Types & Best Practices",1,8,"https://seaborn.pydata.org/tutorial.html"],
    ["Data Analyst","Data Visualization",2,3,1,"Power BI or Tableau Basics","Build interactive dashboards and reports using Power BI Desktop or Tableau Public.","Matplotlib & Seaborn",2,10,"https://app.powerbi.com/"],
    ["Data Analyst","Business & Domain Knowledge",1,3,2,"KPIs & Business Metrics","Understand common KPIs: revenue, churn rate, conversion rate, NPS and cohort analysis.","None",1,6,"https://www.hubspot.com/marketing-statistics"],
    ["Data Analyst","Business & Domain Knowledge",2,3,1,"Data-Driven Decision Making","Translate data insights into recommendations using structured storytelling and slide decks.","KPIs & Business Metrics",2,8,"https://www.coursera.org/learn/data-driven-decision-making"],
    # SOFTWARE DEVELOPER
    ["Software Developer","Data Structures & Algorithms",1,3,2,"Big-O Complexity Analysis","Analyze time and space complexity using Big-O notation and benchmarking.","None",1,8,"https://www.bigocheatsheet.com/"],
    ["Software Developer","Data Structures & Algorithms",1,3,2,"Arrays, Linked Lists & Stacks","Implement core linear data structures and understand time complexities for operations.","Big-O Complexity Analysis",1,10,"https://visualgo.net/en"],
    ["Software Developer","Data Structures & Algorithms",2,3,1,"Trees & Graphs","Implement binary trees, BST, BFS/DFS traversals and basic graph algorithms.","Arrays, Linked Lists & Stacks",2,12,"https://leetcode.com/explore/learn/card/data-structure-tree/"],
    ["Software Developer","Data Structures & Algorithms",2,3,1,"Dynamic Programming","Solve memoization and tabulation problems: knapsack, LCS, coin change.","Trees & Graphs",3,12,"https://leetcode.com/explore/learn/card/dynamic-programming/"],
    ["Software Developer","Object-Oriented Design",1,3,2,"OOP Principles","Apply encapsulation, abstraction, inheritance and polymorphism in a language of choice.","None",1,8,"https://realpython.com/python3-object-oriented-programming/"],
    ["Software Developer","Object-Oriented Design",2,3,1,"SOLID Design Principles","Implement Single Responsibility, Open/Closed, Liskov Substitution and Dependency Inversion.","OOP Principles",2,10,"https://www.digitalocean.com/community/conceptual-articles/s-o-l-i-d-the-first-five-principles-of-object-oriented-design"],
    ["Software Developer","Object-Oriented Design",2,3,1,"Design Patterns","Implement creational, structural and behavioral patterns: Singleton, Factory, Observer, Strategy.","SOLID Design Principles",3,10,"https://refactoring.guru/design-patterns"],
    ["Software Developer","Software Engineering Practices",1,3,2,"Git Version Control","Master branching, merging, rebasing, pull requests and resolving merge conflicts.","None",1,6,"https://learngitbranching.js.org/"],
    ["Software Developer","Software Engineering Practices",1,3,2,"Unit Testing & TDD","Write unit tests with pytest or JUnit; apply Test-Driven Development with red-green-refactor.","Git Version Control",2,8,"https://docs.pytest.org/en/stable/"],
    ["Software Developer","Software Engineering Practices",2,3,1,"Code Review & Collaboration","Conduct effective code reviews, write clear commit messages and document APIs.","Unit Testing & TDD",2,6,"https://google.github.io/eng-practices/review/"],
    ["Software Developer","Software Engineering Practices",2,3,1,"Continuous Integration Basics","Set up automated build and test pipelines with GitHub Actions or GitLab CI.","Code Review & Collaboration",3,8,"https://docs.github.com/en/actions"],
    ["Software Developer","System Design Fundamentals",1,3,2,"Client-Server Architecture","Understand HTTP, TCP/IP, DNS, REST and how clients and servers communicate.","None",1,8,"https://developer.mozilla.org/en-US/docs/Learn/Server-side"],
    ["Software Developer","System Design Fundamentals",2,3,1,"Database Design & Normalization","Design normalized relational schemas, write efficient queries and understand indexing.","Client-Server Architecture",2,10,"https://www.databasestar.com/database-normalization/"],
    ["Software Developer","System Design Fundamentals",2,3,1,"Scalability & High Availability","Learn load balancing, caching strategies, horizontal scaling and CAP theorem basics.","Database Design & Normalization",3,10,"https://www.educative.io/courses/grokking-the-system-design-interview"],
    ["Software Developer","Python or Java Proficiency",1,3,2,"Core Language Fundamentals","Master the syntax, standard library and idiomatic patterns for Python or Java.","None",1,10,"https://docs.python.org/3/tutorial/"],
    ["Software Developer","Python or Java Proficiency",2,3,1,"Concurrency & Multithreading","Implement threading, multiprocessing and async patterns for concurrent applications.","Core Language Fundamentals",2,10,"https://realpython.com/python-concurrency/"],
]

SKILLS_HEADER = ["career_name","skill_name","current_proficiency","required_proficiency",
                  "skill_gap","topic_name","topic_description","prerequisite_topic",
                  "priority","estimated_hours","resource_url"]

# ─────────────────────────────────────────────────────────────────────────────
# career_topics.csv
# ─────────────────────────────────────────────────────────────────────────────

CAREER_TOPICS = [
    # DATA SCIENTIST
    ["Data Scientist","Python Basics for Data Science",1,"Foundation",1,10,"project","None","https://www.kaggle.com/learn/python"],
    ["Data Scientist","Descriptive Statistics",1,"Foundation",1,6,"quiz","None","https://www.khanacademy.org/math/statistics-probability"],
    ["Data Scientist","SQL Basics",1,"Foundation",1,8,"quiz","None","https://www.w3schools.com/sql/"],
    ["Data Scientist","Pandas for Data Manipulation",1,"Foundation",1,12,"project","Python Basics for Data Science","https://www.kaggle.com/learn/pandas"],
    ["Data Scientist","NumPy for Numerical Computing",1,"Foundation",2,8,"quiz","Pandas for Data Manipulation","https://numpy.org/doc/stable/user/quickstart.html"],
    ["Data Scientist","Probability Distributions",2,"Core Skills",1,8,"quiz","Descriptive Statistics","https://www.statmethods.net/stats/distributions.html"],
    ["Data Scientist","Hypothesis Testing & A/B Testing",2,"Core Skills",2,10,"project","Probability Distributions","https://www.coursera.org/learn/inferential-statistics-intro"],
    ["Data Scientist","Multi-table Joins & Subqueries",2,"Core Skills",1,8,"quiz","SQL Basics","https://mode.com/sql-tutorial/"],
    ["Data Scientist","Scikit-Learn Fundamentals",2,"Core Skills",1,10,"project","NumPy for Numerical Computing","https://scikit-learn.org/stable/getting_started.html"],
    ["Data Scientist","Supervised Learning – Regression",2,"Core Skills",1,10,"project","Scikit-Learn Fundamentals","https://www.kaggle.com/learn/intro-to-machine-learning"],
    ["Data Scientist","Matplotlib Fundamentals",2,"Core Skills",1,6,"project","Pandas for Data Manipulation","https://matplotlib.org/stable/tutorials/index.html"],
    ["Data Scientist","Supervised Learning – Classification",3,"Advanced Application",2,12,"project","Supervised Learning – Regression","https://www.kaggle.com/learn/intermediate-machine-learning"],
    ["Data Scientist","Unsupervised Learning",3,"Advanced Application",2,10,"project","Supervised Learning – Classification","https://scikit-learn.org/stable/unsupervised_learning.html"],
    ["Data Scientist","Bayesian Inference",3,"Advanced Application",3,10,"quiz","Hypothesis Testing & A/B Testing","https://www.probabilisticprogramming.org/"],
    ["Data Scientist","Seaborn for Statistical Plots",3,"Advanced Application",2,6,"project","Matplotlib Fundamentals","https://seaborn.pydata.org/tutorial.html"],
    ["Data Scientist","Window Functions & CTEs",3,"Advanced Application",2,8,"quiz","Multi-table Joins & Subqueries","https://www.sqlitetutorial.net/sqlite-window-functions/"],
    ["Data Scientist","Advanced Data Cleaning Pipelines",3,"Advanced Application",2,10,"project","NumPy for Numerical Computing","https://scikit-learn.org/stable/modules/preprocessing.html"],
    ["Data Scientist","Model Tuning & Selection",4,"Capstone",3,12,"capstone","Unsupervised Learning","https://machinelearningmastery.com/hyperparameter-optimization-with-random-search-and-grid-search/"],
    ["Data Scientist","Interactive Dashboards with Plotly",4,"Capstone",3,10,"capstone","Seaborn for Statistical Plots","https://plotly.com/python/"],
    # MACHINE LEARNING ENGINEER
    ["Machine Learning Engineer","Python OOP & Modules",1,"Foundation",1,10,"project","None","https://realpython.com/python3-object-oriented-programming/"],
    ["Machine Learning Engineer","Neural Network Fundamentals",1,"Foundation",1,12,"quiz","None","https://www.3blue1brown.com/topics/neural-networks"],
    ["Machine Learning Engineer","Git & Version Control for ML",1,"Foundation",1,8,"project","None","https://dvc.org/doc/start"],
    ["Machine Learning Engineer","Feature Engineering Techniques",1,"Foundation",1,10,"project","None","https://www.kaggle.com/learn/feature-engineering"],
    ["Machine Learning Engineer","Evaluation Metrics Deep Dive",1,"Foundation",1,8,"quiz","None","https://scikit-learn.org/stable/modules/model_evaluation.html"],
    ["Machine Learning Engineer","PyTorch Basics",2,"Core Skills",1,14,"project","Neural Network Fundamentals","https://pytorch.org/tutorials/beginner/basics/intro.html"],
    ["Machine Learning Engineer","Model Serialization & APIs",2,"Core Skills",2,10,"project","Git & Version Control for ML","https://flask.palletsprojects.com/"],
    ["Machine Learning Engineer","Automated ML Pipelines",2,"Core Skills",2,10,"project","Feature Engineering Techniques","https://scikit-learn.org/stable/modules/compose.html"],
    ["Machine Learning Engineer","Python Performance Optimization",2,"Core Skills",2,8,"quiz","Python OOP & Modules","https://realpython.com/python-concurrency/"],
    ["Machine Learning Engineer","Hyperparameter Tuning at Scale",2,"Core Skills",2,12,"project","Evaluation Metrics Deep Dive","https://optuna.org/"],
    ["Machine Learning Engineer","CNNs & Computer Vision",3,"Advanced Application",2,16,"project","PyTorch Basics","https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html"],
    ["Machine Learning Engineer","Docker for ML Services",3,"Advanced Application",2,10,"project","Model Serialization & APIs","https://docker-curriculum.com/"],
    ["Machine Learning Engineer","RNNs & Sequential Modelling",3,"Advanced Application",2,14,"project","CNNs & Computer Vision","https://pytorch.org/tutorials/intermediate/char_rnn_classification_tutorial.html"],
    ["Machine Learning Engineer","Interpretable ML with SHAP",3,"Advanced Application",3,10,"project","Hyperparameter Tuning at Scale","https://shap.readthedocs.io/"],
    ["Machine Learning Engineer","Transformers & Attention",4,"Capstone",3,16,"capstone","RNNs & Sequential Modelling","https://huggingface.co/learn/nlp-course/chapter1"],
    ["Machine Learning Engineer","CI/CD for ML Pipelines",4,"Capstone",3,10,"capstone","Docker for ML Services","https://docs.github.com/en/actions"],
    # PYTHON DEVELOPER
    ["Python Developer","Python Syntax & Control Flow",1,"Foundation",1,8,"quiz","None","https://docs.python.org/3/tutorial/"],
    ["Python Developer","Flask Fundamentals",1,"Foundation",1,10,"project","None","https://flask.palletsprojects.com/en/stable/quickstart/"],
    ["Python Developer","SQLite & SQLAlchemy Basics",1,"Foundation",1,8,"project","None","https://www.sqlalchemy.org/"],
    ["Python Developer","Python Automation Basics",1,"Foundation",1,8,"project","None","https://automatetheboringstuff.com/"],
    ["Python Developer","Object-Oriented Python",2,"Core Skills",1,10,"project","Python Syntax & Control Flow","https://realpython.com/python3-object-oriented-programming/"],
    ["Python Developer","REST API Design with Flask",2,"Core Skills",2,10,"project","Flask Fundamentals","https://flask.palletsprojects.com/en/stable/api/"],
    ["Python Developer","Database Migrations with Alembic",2,"Core Skills",2,8,"project","SQLite & SQLAlchemy Basics","https://alembic.sqlalchemy.org/en/latest/tutorial.html"],
    ["Python Developer","Web Scraping with Scrapy",2,"Core Skills",2,10,"project","Python Automation Basics","https://docs.scrapy.org/en/latest/intro/tutorial.html"],
    ["Python Developer","Python Standard Library",2,"Core Skills",2,8,"quiz","Object-Oriented Python","https://docs.python.org/3/library/"],
    ["Python Developer","Python Testing with pytest",3,"Advanced Application",2,8,"project","Python Standard Library","https://docs.pytest.org/en/stable/"],
    ["Python Developer","FastAPI for Modern APIs",3,"Advanced Application",3,10,"project","REST API Design with Flask","https://fastapi.tiangolo.com/tutorial/"],
    ["Python Developer","Python Packaging & Distribution",4,"Capstone",3,8,"capstone","Python Testing with pytest","https://packaging.python.org/en/latest/tutorials/packaging-projects/"],
    # WEB DEVELOPER
    ["Web Developer","HTML5 Document Structure",1,"Foundation",1,6,"quiz","None","https://developer.mozilla.org/en-US/docs/Learn/HTML"],
    ["Web Developer","CSS Fundamentals",1,"Foundation",1,8,"project","None","https://developer.mozilla.org/en-US/docs/Learn/CSS"],
    ["Web Developer","JavaScript Fundamentals",1,"Foundation",1,12,"project","None","https://javascript.info/"],
    ["Web Developer","Git & GitHub Workflow",1,"Foundation",1,6,"project","None","https://docs.github.com/en/get-started/quickstart"],
    ["Web Developer","HTML Forms & Input Validation",1,"Foundation",1,6,"quiz","HTML5 Document Structure","https://developer.mozilla.org/en-US/docs/Learn/Forms"],
    ["Web Developer","Responsive Design with Bootstrap",2,"Core Skills",1,8,"project","CSS Fundamentals","https://getbootstrap.com/docs/5.3/getting-started/introduction/"],
    ["Web Developer","DOM Manipulation & Events",2,"Core Skills",2,8,"project","JavaScript Fundamentals","https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model"],
    ["Web Developer","Flask Routing & Templates",2,"Core Skills",1,10,"project","None","https://flask.palletsprojects.com/"],
    ["Web Developer","CSS Animations & Transitions",2,"Core Skills",2,8,"project","Responsive Design with Bootstrap","https://developer.mozilla.org/en-US/docs/Web/CSS/animation"],
    ["Web Developer","Fetch API & REST Consumption",3,"Advanced Application",2,8,"project","DOM Manipulation & Events","https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API"],
    ["Web Developer","User Authentication in Flask",3,"Advanced Application",2,10,"project","Flask Routing & Templates","https://flask-login.readthedocs.io/"],
    ["Web Developer","SQLite Database Integration",3,"Advanced Application",2,8,"project","User Authentication in Flask","https://www.sqlite.org/docs.html"],
    ["Web Developer","JavaScript Testing with Jest",4,"Capstone",3,8,"capstone","Fetch API & REST Consumption","https://jestjs.io/docs/getting-started"],
    ["Web Developer","Deploying Flask to Cloud",4,"Capstone",2,8,"capstone","Git & GitHub Workflow","https://render.com/docs"],
    # DATA ANALYST
    ["Data Analyst","SQL Basics & Aggregations",1,"Foundation",1,8,"quiz","None","https://www.w3schools.com/sql/"],
    ["Data Analyst","Excel Functions & Formulas",1,"Foundation",1,6,"project","None","https://support.microsoft.com/en-us/excel"],
    ["Data Analyst","Python Basics & Pandas",1,"Foundation",1,10,"project","None","https://www.kaggle.com/learn/pandas"],
    ["Data Analyst","Chart Types & Best Practices",1,"Foundation",1,6,"quiz","None","https://www.data-to-viz.com/"],
    ["Data Analyst","KPIs & Business Metrics",1,"Foundation",1,6,"quiz","None","https://www.hubspot.com/marketing-statistics"],
    ["Data Analyst","Advanced SQL Queries",2,"Core Skills",1,10,"project","SQL Basics & Aggregations","https://mode.com/sql-tutorial/"],
    ["Data Analyst","Advanced Excel Dashboards",2,"Core Skills",2,6,"project","Excel Functions & Formulas","https://www.excel-easy.com/"],
    ["Data Analyst","Exploratory Data Analysis (EDA)",2,"Core Skills",2,10,"project","Python Basics & Pandas","https://www.kaggle.com/learn/data-visualization"],
    ["Data Analyst","Matplotlib & Seaborn",2,"Core Skills",1,8,"project","Chart Types & Best Practices","https://seaborn.pydata.org/tutorial.html"],
    ["Data Analyst","Data-Driven Decision Making",2,"Core Skills",2,8,"project","KPIs & Business Metrics","https://www.coursera.org/learn/data-driven-decision-making"],
    ["Data Analyst","Window Functions & Analytics",3,"Advanced Application",2,10,"project","Advanced SQL Queries","https://www.sqlitetutorial.net/sqlite-window-functions/"],
    ["Data Analyst","Automation of Reports with Python",3,"Advanced Application",3,8,"project","Exploratory Data Analysis (EDA)","https://openpyxl.readthedocs.io/"],
    ["Data Analyst","Power BI or Tableau Basics",3,"Advanced Application",2,10,"project","Matplotlib & Seaborn","https://app.powerbi.com/"],
    ["Data Analyst","Database Query Optimization",4,"Capstone",3,8,"capstone","Window Functions & Analytics","https://use-the-index-luke.com/"],
    # SOFTWARE DEVELOPER
    ["Software Developer","Big-O Complexity Analysis",1,"Foundation",1,8,"quiz","None","https://www.bigocheatsheet.com/"],
    ["Software Developer","Git Version Control",1,"Foundation",1,6,"project","None","https://learngitbranching.js.org/"],
    ["Software Developer","Client-Server Architecture",1,"Foundation",1,8,"quiz","None","https://developer.mozilla.org/en-US/docs/Learn/Server-side"],
    ["Software Developer","Core Language Fundamentals",1,"Foundation",1,10,"project","None","https://docs.python.org/3/tutorial/"],
    ["Software Developer","OOP Principles",1,"Foundation",1,8,"project","None","https://realpython.com/python3-object-oriented-programming/"],
    ["Software Developer","Arrays, Linked Lists & Stacks",2,"Core Skills",1,10,"project","Big-O Complexity Analysis","https://visualgo.net/en"],
    ["Software Developer","Unit Testing & TDD",2,"Core Skills",2,8,"project","Git Version Control","https://docs.pytest.org/en/stable/"],
    ["Software Developer","Database Design & Normalization",2,"Core Skills",2,10,"project","Client-Server Architecture","https://www.databasestar.com/database-normalization/"],
    ["Software Developer","Concurrency & Multithreading",2,"Core Skills",2,10,"project","Core Language Fundamentals","https://realpython.com/python-concurrency/"],
    ["Software Developer","SOLID Design Principles",2,"Core Skills",2,10,"project","OOP Principles","https://www.digitalocean.com/community/conceptual-articles/s-o-l-i-d-the-first-five-principles-of-object-oriented-design"],
    ["Software Developer","Trees & Graphs",3,"Advanced Application",2,12,"project","Arrays, Linked Lists & Stacks","https://leetcode.com/explore/learn/card/data-structure-tree/"],
    ["Software Developer","Code Review & Collaboration",3,"Advanced Application",2,6,"project","Unit Testing & TDD","https://google.github.io/eng-practices/review/"],
    ["Software Developer","Scalability & High Availability",3,"Advanced Application",3,10,"project","Database Design & Normalization","https://www.educative.io/courses/grokking-the-system-design-interview"],
    ["Software Developer","Design Patterns",3,"Advanced Application",3,10,"project","SOLID Design Principles","https://refactoring.guru/design-patterns"],
    ["Software Developer","Dynamic Programming",4,"Capstone",3,12,"capstone","Trees & Graphs","https://leetcode.com/explore/learn/card/dynamic-programming/"],
    ["Software Developer","Continuous Integration Basics",4,"Capstone",3,8,"capstone","Code Review & Collaboration","https://docs.github.com/en/actions"],
]

TOPICS_HEADER = ["career_name","topic_name","phase","phase_title","priority",
                  "estimated_hours","milestone_type","prerequisite_topic","resource_url"]

# ─────────────────────────────────────────────────────────────────────────────
# student_skill_profiles.csv
# ─────────────────────────────────────────────────────────────────────────────

STUDENT_PROFILES = [
    # DATA SCIENTIST – 3 simulated students (Beginner / Intermediate / Advanced)
    ["S001","Data Scientist","Python & Data Wrangling",1,3,2,0,5,"None",33],
    ["S001","Data Scientist","Statistical Modeling & Inference",1,3,2,0,5,"None",33],
    ["S001","Data Scientist","Machine Learning Algorithms",1,3,2,0,5,"None",33],
    ["S001","Data Scientist","Data Visualization & Storytelling",1,3,2,0,5,"None",33],
    ["S001","Data Scientist","SQL & Analytical Querying",1,3,2,0,5,"None",33],
    ["S002","Data Scientist","Python & Data Wrangling",2,3,1,6,10,"Data Analysis 101",67],
    ["S002","Data Scientist","Statistical Modeling & Inference",2,3,1,6,10,"Statistics Basics",67],
    ["S002","Data Scientist","Machine Learning Algorithms",1,3,2,6,10,"None",33],
    ["S002","Data Scientist","Data Visualization & Storytelling",2,3,1,6,10,"Data Analysis 101",67],
    ["S002","Data Scientist","SQL & Analytical Querying",2,3,1,6,10,"Database Intro",67],
    ["S003","Data Scientist","Python & Data Wrangling",3,3,0,24,15,"Python Programming",100],
    ["S003","Data Scientist","Statistical Modeling & Inference",2,3,1,24,15,"Statistics",67],
    ["S003","Data Scientist","Machine Learning Algorithms",2,3,1,24,15,"ML Fundamentals",67],
    ["S003","Data Scientist","Data Visualization & Storytelling",3,3,0,24,15,"Python Programming",100],
    ["S003","Data Scientist","SQL & Analytical Querying",3,3,0,24,15,"Database Systems",100],
    # MACHINE LEARNING ENGINEER
    ["S004","Machine Learning Engineer","Python for ML Engineering",2,3,1,12,10,"Python Programming",67],
    ["S004","Machine Learning Engineer","Deep Learning & Neural Networks",1,3,2,12,10,"None",33],
    ["S004","Machine Learning Engineer","MLOps & Model Deployment",1,3,2,12,10,"None",33],
    ["S004","Machine Learning Engineer","Data Pipelines & Feature Engineering",2,3,1,12,10,"Data Analysis",67],
    ["S004","Machine Learning Engineer","Model Evaluation & Optimization",1,3,2,12,10,"None",33],
    ["S005","Machine Learning Engineer","Python for ML Engineering",3,3,0,36,15,"Advanced Python",100],
    ["S005","Machine Learning Engineer","Deep Learning & Neural Networks",2,3,1,36,15,"ML Fundamentals",67],
    ["S005","Machine Learning Engineer","MLOps & Model Deployment",2,3,1,36,15,"Software Engineering",67],
    ["S005","Machine Learning Engineer","Data Pipelines & Feature Engineering",3,3,0,36,15,"Data Engineering",100],
    ["S005","Machine Learning Engineer","Model Evaluation & Optimization",2,3,1,36,15,"ML Fundamentals",67],
    # PYTHON DEVELOPER
    ["S006","Python Developer","Python Core Proficiency",1,3,2,0,5,"None",33],
    ["S006","Python Developer","Web Frameworks",1,3,2,0,5,"None",33],
    ["S006","Python Developer","Database Integration",1,3,2,0,5,"None",33],
    ["S006","Python Developer","Automation & Scripting",1,3,2,0,5,"None",33],
    ["S007","Python Developer","Python Core Proficiency",2,3,1,8,10,"Intro to Programming",67],
    ["S007","Python Developer","Web Frameworks",2,3,1,8,10,"Web Development Basics",67],
    ["S007","Python Developer","Database Integration",1,3,2,8,10,"None",33],
    ["S007","Python Developer","Automation & Scripting",2,3,1,8,10,"None",67],
    ["S008","Python Developer","Python Core Proficiency",3,3,0,24,12,"Python Mastery Course",100],
    ["S008","Python Developer","Web Frameworks",2,3,1,24,12,"Flask Basics",67],
    ["S008","Python Developer","Database Integration",3,3,0,24,12,"Database Systems",100],
    ["S008","Python Developer","Automation & Scripting",2,3,1,24,12,"Scripting Essentials",67],
    # WEB DEVELOPER
    ["S009","Web Developer","HTML5 & Semantic Markup",1,3,2,0,5,"None",33],
    ["S009","Web Developer","CSS3 & Responsive Design",1,3,2,0,5,"None",33],
    ["S009","Web Developer","JavaScript",1,3,2,0,5,"None",33],
    ["S009","Web Developer","Backend with Flask/Python",1,3,2,0,5,"None",33],
    ["S009","Web Developer","Deployment & DevOps",1,3,2,0,5,"None",33],
    ["S010","Web Developer","HTML5 & Semantic Markup",2,3,1,6,8,"Web Design Basics",67],
    ["S010","Web Developer","CSS3 & Responsive Design",2,3,1,6,8,"Web Design Basics",67],
    ["S010","Web Developer","JavaScript",1,3,2,6,8,"None",33],
    ["S010","Web Developer","Backend with Flask/Python",1,3,2,6,8,"None",33],
    ["S010","Web Developer","Deployment & DevOps",1,3,2,6,8,"None",33],
    ["S011","Web Developer","HTML5 & Semantic Markup",3,3,0,18,12,"Frontend Development",100],
    ["S011","Web Developer","CSS3 & Responsive Design",3,3,0,18,12,"Frontend Development",100],
    ["S011","Web Developer","JavaScript",2,3,1,18,12,"JS Essentials",67],
    ["S011","Web Developer","Backend with Flask/Python",2,3,1,18,12,"Python Basics",67],
    ["S011","Web Developer","Deployment & DevOps",1,3,2,18,12,"None",33],
    # DATA ANALYST
    ["S012","Data Analyst","SQL for Data Analysis",1,3,2,0,5,"None",33],
    ["S012","Data Analyst","Excel & Spreadsheet Analysis",1,3,2,0,5,"None",33],
    ["S012","Data Analyst","Python for Analytics",1,3,2,0,5,"None",33],
    ["S012","Data Analyst","Data Visualization",1,3,2,0,5,"None",33],
    ["S012","Data Analyst","Business & Domain Knowledge",1,3,2,0,5,"None",33],
    ["S013","Data Analyst","SQL for Data Analysis",2,3,1,10,8,"Database Intro",67],
    ["S013","Data Analyst","Excel & Spreadsheet Analysis",2,3,1,10,8,"MS Office Skills",67],
    ["S013","Data Analyst","Python for Analytics",1,3,2,10,8,"None",33],
    ["S013","Data Analyst","Data Visualization",2,3,1,10,8,"Excel Charts",67],
    ["S013","Data Analyst","Business & Domain Knowledge",2,3,1,10,8,"Business Basics",67],
    ["S014","Data Analyst","SQL for Data Analysis",3,3,0,30,10,"Advanced SQL",100],
    ["S014","Data Analyst","Excel & Spreadsheet Analysis",3,3,0,30,10,"Excel Expert Course",100],
    ["S014","Data Analyst","Python for Analytics",2,3,1,30,10,"Data Analysis 101",67],
    ["S014","Data Analyst","Data Visualization",3,3,0,30,10,"Tableau Basics",100],
    ["S014","Data Analyst","Business & Domain Knowledge",2,3,1,30,10,"Business Analytics",67],
    # SOFTWARE DEVELOPER
    ["S015","Software Developer","Data Structures & Algorithms",1,3,2,0,5,"None",33],
    ["S015","Software Developer","Object-Oriented Design",1,3,2,0,5,"None",33],
    ["S015","Software Developer","Software Engineering Practices",1,3,2,0,5,"None",33],
    ["S015","Software Developer","System Design Fundamentals",1,3,2,0,5,"None",33],
    ["S015","Software Developer","Python or Java Proficiency",1,3,2,0,5,"None",33],
    ["S016","Software Developer","Data Structures & Algorithms",2,3,1,12,10,"CS Fundamentals",67],
    ["S016","Software Developer","Object-Oriented Design",2,3,1,12,10,"OOP Course",67],
    ["S016","Software Developer","Software Engineering Practices",2,3,1,12,10,"Git Basics",67],
    ["S016","Software Developer","System Design Fundamentals",1,3,2,12,10,"None",33],
    ["S016","Software Developer","Python or Java Proficiency",2,3,1,12,10,"Python Intro",67],
    ["S017","Software Developer","Data Structures & Algorithms",3,3,0,36,12,"Advanced Algorithms",100],
    ["S017","Software Developer","Object-Oriented Design",3,3,0,36,12,"Design Patterns Course",100],
    ["S017","Software Developer","Software Engineering Practices",2,3,1,36,12,"Software Engineering",67],
    ["S017","Software Developer","System Design Fundamentals",2,3,1,36,12,"System Design Basics",67],
    ["S017","Software Developer","Python or Java Proficiency",3,3,0,36,12,"Python Advanced",100],
]

PROFILES_HEADER = ["student_id","career_name","skill_name","current_proficiency",
                   "required_proficiency","skill_gap","experience_months",
                   "study_hours_per_week","prior_coursework","assessment_score"]


def write_csv(filepath, header, rows):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"  OK Written: {filepath}  ({len(rows)} rows)")


def main():
    print("Generating custom career-skill CSV files...")
    write_csv(os.path.join(CUSTOM_DIR, "career_skills.csv"),        SKILLS_HEADER,   CAREER_SKILLS)
    write_csv(os.path.join(CUSTOM_DIR, "career_topics.csv"),         TOPICS_HEADER,   CAREER_TOPICS)
    write_csv(os.path.join(CUSTOM_DIR, "student_skill_profiles.csv"), PROFILES_HEADER, STUDENT_PROFILES)
    print("All custom CSV files generated successfully.")


if __name__ == "__main__":
    main()
