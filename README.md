# 🍽️ Noor Bistro — Restaurant AI Agent

### Smart Service, Better Dining Experience
**Live Demo:** https://noorbistrorestaurantaiagent-jkbu5cr7oebz7equ9uignz.streamlit.app/
**Noor Bistro** is an AI-powered restaurant management and customer assistance application developed using Python, Streamlit, Pydantic AI, and Google Gemini.

The application provides an interactive restaurant experience where customers can explore the menu, ask questions, place food orders, reserve tables, track orders, and register complaints. It also includes a secure staff dashboard for monitoring restaurant activities.

---

## ✨ Key Features

### 🤖 1. AI Restaurant Concierge
- Powered by Google Gemini and Pydantic AI.
- Answers restaurant-related customer questions.
- Provides menu details, prices, opening hours, address, and delivery areas.
- Uses a restaurant knowledge base for accurate information.

### 🛍️ 2. Order Management
- Interactive food menu with prices.
- Customer name, email, and delivery address validation.
- Item quantity selection.
- Automatic order total calculation.
- Unique Order ID generation.
- Saves order records in CSV files.

### 📅 3. Smart Table Reservation
- Customers can reserve restaurant tables.
- Validates reservation date and opening hours.
- Checks party size and table capacity.
- Prevents overlapping 90-minute reservations.
- Generates unique Reservation IDs.

### 📦 4. Order Tracking
- Customers can track orders using Order ID and email.
- Verifies customer information.
- Displays order status and basic order details.

### 📝 5. Complaint Management
- Customers can register complaints about existing orders.
- Validates Order ID and customer email.
- Generates unique Complaint IDs.
- Stores complaint records.

### 🔐 6. Staff Dashboard
- Password-protected staff access.
- Displays order records.
- Displays table reservations.
- Displays customer complaints.
- Provides an overview of restaurant activity.

---

## 🧰 Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| Streamlit | Interactive web application |
| Pydantic AI | AI agent framework |
| Google Gemini | AI language model |
| Pandas | Data processing |
| Python-dotenv | Environment variable management |
| JSON | Restaurant knowledge base |
| CSV | Data storage |

---

## 📁 Project Structure

```text
NoorBistro_Restaurant_AI_Agent/
│
├── app.py
├── agent.py
├── requirements.txt
├── README.md
├── TEST_CASES.md
├── .gitignore
├── .env.example
│
├── data/
│   ├── orders.csv
│   ├── reservations.csv
│   └── complaints.csv
│
└── knowledge_base/
    └── restaurant_kb.json
```

---

## 🏗️ System Architecture

```text
             Customer
                 |
                 v
        Streamlit Web Interface
               app.py
                 |
                 v
          Restaurant Agent
               agent.py
                 |
        ---------------------
        |         |         |
        v         v         v
     Gemini    Knowledge   Agent
      AI         Tool      Tools
        |         |         |
        v         v         v
     AI Reply   JSON      CSV Files
                Knowledge  |
                Base       |
                     ----------------
                     |       |      |
                     v       v      v
                   Orders Reservations Complaints
```

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd NoorBistro_Restaurant_AI_Agent
```

### 3. Create a virtual environment

```powershell
py -3.11 -m venv .venv
```

### 4. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 5. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file using `.env.example`.

Add your own Gemini API key and a secure staff dashboard password:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
STAFF_DASHBOARD_PASSWORD=your_secure_password
```

**Security Note:** Never upload `.env` or real API keys to GitHub.

### 7. Run the application

```powershell
streamlit run app.py
```

Open the local URL displayed in the terminal.

---

## 🧪 Project Testing

The following core functionalities have been tested successfully:

| Test | Result |
|---|---|
| Gemini AI Concierge | Passed |
| Restaurant information questions | Passed |
| Food order creation | Passed |
| Unique Order ID generation | Passed |
| Order tracking | Passed |
| Table reservation | Passed |
| Reservation confirmation | Passed |
| Complaint registration | Passed |
| Unique Complaint ID generation | Passed |
| Staff Dashboard authentication | Passed |
| Staff records overview | Passed |

Additional test scenarios are documented in `TEST_CASES.md`.

---

## 🔒 Security and Data Management

- API keys are stored in environment variables.
- `.env` is excluded through `.gitignore`.
- Order tracking uses Order ID and email verification.
- Complaint registration validates customer order details.
- Staff Dashboard requires password authentication.
- Orders, reservations, and complaints are stored in CSV files.

---

## 🚀 Deployment

Noor Bistro is designed to be deployed using **Streamlit Community Cloud**.

Deployment steps:

1. Upload the project to GitHub.
2. Connect the GitHub repository to Streamlit Community Cloud.
3. Configure required API credentials using Streamlit Secrets.
4. Deploy the application.
5. Test the public website URL.

---

## 📌 Project Information

| Detail | Information |
|---|---|
| Project Name | Noor Bistro Restaurant AI Agent |
| Project Category | Generative AI / Agentic AI |
| Programming Language | Python |
| AI Framework | Pydantic AI |
| AI Model | Google Gemini |
| Frontend | Streamlit |
| Data Storage | CSV and JSON |
| Development Environment | Visual Studio Code |

---

## 🎯 Project Objective

The main objective of Noor Bistro is to demonstrate how AI agents can improve restaurant customer service and automate common restaurant operations through an interactive web application.

**Developed as an academic AI Agent project.**

*Noor Bistro — Smart Service, Better Dining Experience.*
