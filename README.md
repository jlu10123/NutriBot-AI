
# 🥗 NutriBot AI

### AI Food and Nutrition Intelligence

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-AI-4285F4?logo=google&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)

## 📌 Project Overview

NutriBot is an AI-powered food and nutrition chatbot
that combines structured nutritional data with
generative AI to provide accessible food insights,
food comparisons and dietary guidance.

## 📊 Project Highlights

| Feature | Details |
|---|---|
| Food Items | 2,395 |
| Nutritional Features | 34 |
| Food Groups | 5 |
| Application Modules | 4 |
| AI Integration | Google Gemini API |

## 🚀 Key Features

- Conversational AI chatbot
- Calories and nutritional information
- Head-to-head food comparisons
- Instant food lookup
- Interactive dataset explorer
- Nutrient analytics and visualization
- Secure API key management

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- Pandas
- Altair
- CSV Dataset
- Visual Studio Code
- Git and GitHub

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Query] --> B[Streamlit Interface]
    B --> C[Python Backend]
    C --> D{Query Processing}
    D --> E[CSV Nutrition Dataset]
    D --> F[Gemini API]
    E --> G[Formatted Response]
    F --> G
    G --> H[User Interface]
```

## 💻 Installation and Setup

Clone the repository:

```bash
git clone https://github.com/jlu10123/NutriBot-AI.git
cd NutriBot-AI
```

Create a virtual environment:

```bash
python -m venv .venv
```

Install dependencies on Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Generate your Gemini API key:

https://aistudio.google.com/apikey

Copy `.env.example` to `.env` and enter your own
Gemini API key.

Run the application:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## 🔐 Security

API credentials are stored locally using environment
variables. Users must provide their own API key.

## 🔮 Future Improvements

- Personalized meal planning
- Food image recognition
- Multilingual support
- Improved nutrition recommendations
- Cloud deployment

## ⚠️ Disclaimer

NutriBot is designed for educational and informational
purposes. It is not a substitute for professional
medical or dietary advice.

## 👨‍💻 Developer

**Shivam Kudare**

B.Tech. Artificial Intelligence

Jagran Lakecity University

## References

- https://ai.google.dev
- https://docs.streamlit.io
- https://pandas.pydata.org
- https://altair-viz.github.io

Copyright © 2026 Shivam Kudare.
All rights reserved for original work.
Third-party datasets and libraries retain their
respective licenses.
