<div align="center">

# StarHive

**A Streamlit app to explore, manage and ask an AI about the public repositories of the Python organisation on GitHub.**

[Demo Video](<docs/CST1510_CW2_VideoDemo.mp4>)

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

StarHive lets a logged-in user explore data about the Python organisation's GitHub repositories (language, stars, forks, open issues). The data comes from the GitHub REST API and is stored in SQLite.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data, Dashboard and Manage pages** – search, charts, add, edit and delete
- **AI chat page** – ask questions about the data using the Groq API
- **16 pytest tests** – run with `python -m pytest`

## Tech Stack

Python 3.11+, Streamlit, SQLite, bcrypt, pandas, requests, Groq API (`openai` library), pytest

## Getting Started

```bash
git clone https://github.com/Vida-Cyber-prog/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your key. **Never commit this file.**

## Usage

1. **Register** and **log in**.
2. Use the **Data**, **Dashboard** and **Manage** pages.
3. Open **Ask AI** to ask questions about the data.

<img src="docs/screenshot-chat.png" alt="Ask AI page" width="500">

## Project Structure

```text
CST1510_CW2/
├── main.py            # login / register / home
├── pages/             # 1_Data, 1_Dashboard, 3_Manage, 4_Ask AI
├── app_model/         # db, schema, users (User class), records, session, ai
├── tests/             # pytest tests
├── DATA/              # raw.csv and the SQLite file (not committed)
├── docs/              # screenshots
├── fetch_data.py      # DataFetcher class
├── load_data.py       # loads the data into SQLite
└── requirements.txt
```

## Security

- Passwords are hashed and salted with **bcrypt**.
- All SQL uses **parameterised queries**.
- API keys are in `.streamlit/secrets.toml`, which is in `.gitignore`.
- Protected pages call `require_login()`.

## Author

**Vida Hariz** · M01106060 · [GitHub](https://github.com/Vida-Cyber-prog)
Built for **CST1510_CW2**, Middlesex University.

## Acknowledgements

- **Data:** [GitHub REST API](https://docs.github.com/en/rest/repos/repos)
- **Libraries:** requests, Streamlit, bcrypt, pandas, pytest
- **Generative AI:** Claude helped debug the classes, the Ask AI page and the tests. I tested the code and can explain it.