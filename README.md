# GulfAssist AI 🇦🇪
### AI-Powered Customer Support & Ticket Management Platform

GulfAssist AI is a customer support management platform designed to help businesses in the UAE analyze customer complaints, prioritize support tickets, monitor service performance, and generate contextual customer response suggestions.

Built using Python and Streamlit, the application combines rule-based text analysis, sentiment detection, ticket classification, and customer support workflows in a single dashboard.


## 🌐 Live Demo

<badge>Live Application</badge>

Experience GulfAssist AI here:

**[🚀 Launch GulfAssist AI](https://gulfassistai-2wtwbsxm4y2gc9esv2sdzd.streamlit.app/)**

The application is deployed using Streamlit Community Cloud.

---



## 🚀 Key Features

### 📊 Executive Dashboard
- Overview of total customer tickets.
- Ticket status and priority summaries.
- Customer support performance insights.

### 🎫 Customer Ticket Management
- View and manage customer support tickets.
- Track ticket status and priority.
- Update ticket information.
- Organize customer complaints.

### ➕ Create New Ticket
- Create tickets with customer details.
- Select UAE locations.
- Automatically analyze submitted customer messages.
- Store ticket records in SQLite.

### 🤖 AI Message Analyzer
- Analyze customer message sentiment.
- Identify ticket priority: Critical, High, and Normal.
- Classify complaints into categories such as Payment, Delivery, Technical, and Booking.
- Generate contextual customer reply suggestions based on the message, category, sentiment, and priority.

### 👥 Customer Directory
- View customer information.
- Organize customer records.

### ⏱️ SLA Monitoring
- Monitor ticket response priorities.
- Track service-level targets.

### 📈 Reports & Analytics
- Visualize customer support data.
- Analyze ticket trends and performance.

### ⚙️ Settings
- Manage application configuration.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Data handling and analysis |
| Plotly | Interactive visualizations |
| VADER Sentiment | English sentiment analysis |
| SQLite | Database management |
| Regular Expressions | Text pattern detection |
| Git & GitHub | Version control |

## 🧠 How It Works

1. A customer submits a support message.
2. The application analyzes the message.
3. Sentiment, priority, and complaint category are identified.
4. A contextual customer reply suggestion is generated.
5. Support teams can review and manage the ticket.

**Note:** The current message analysis and reply generation use rule-based logic and VADER sentiment analysis. The project does not currently depend on an external LLM API.

## 📁 Project Structure

```text
GulfAssist_AI/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── data/
    └── gulfassist.db
```

The SQLite database is created locally when the application runs and is excluded from GitHub.

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/GulfAssist_AI.git
```

### 2. Navigate to the project directory

```bash
cd GulfAssist_AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🎯 Project Objective

The objective of GulfAssist AI is to demonstrate how Python-based automation, text analysis, and interactive dashboards can support customer service operations.

The platform is designed around common customer support scenarios in the UAE, including payment issues, delayed refunds, delivery complaints, technical problems, and booking requests.

## 🔮 Future Improvements

- Integrate an LLM for more advanced contextual response generation.
- Add multilingual Arabic and English NLP support.
- Implement role-based authentication.
- Add email notifications for critical tickets.
- Deploy the application to a cloud platform.
- Introduce advanced customer support analytics.

## 👩‍💻 Developer

**Radha Rani**

B.Tech Computer Science & Engineering (AI/ML)

Interests: Artificial Intelligence, Machine Learning, Python, and Generative AI.

GitHub: https://github.com/RadhaRani07

---

⭐ If you find this project interesting, consider giving it a star!

**GulfAssist AI — Smarter Customer Support for the UAE.** 🇦🇪


## 🌐 Live Demo

Try GulfAssist AI here:

[🚀 Launch GulfAssist AI](https://gulfassistai-2wtwbsxm4y2g9cesv2sdzd.streamlit.app/)

## 📸 Project Screenshots

The following screenshots showcase the main features and interface of GulfAssist AI.

| Screenshot 1 | Screenshot 2 |
|---|---|
| <img src="screenshots/screenshot-01.png" width="400"> | <img src="screenshots/screenshot-02.png" width="400"> |
| <img src="screenshots/screenshot-03.png" width="400"> | <img src="screenshots/screenshot-04.png" width="400"> |
| <img src="screenshots/screenshot-05.png" width="400"> | <img src="screenshots/screenshot-06.png" width="400"> |
| <img src="screenshots/screenshot-07.png" width="400"> | <img src="screenshots/screenshot-08.png" width="400"> |
| <img src="screenshots/screenshot-09.png" width="400"> | <img src="screenshots/screenshot-10.png" width="400"> |
| <img src="screenshots/screenshot-11.png" width="400"> | <img src="screenshots/screenshot-12.png" width="400"> |
| <img src="screenshots/screenshot-13.png" width="400"> | |

