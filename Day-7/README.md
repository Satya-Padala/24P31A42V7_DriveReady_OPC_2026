# Santhi's Pickles - Day 8 Multi-Agent Approval Project

This VS Code project completes the five Day 8 workshop tasks using the
provided bakery tutorial's four-node LangGraph pattern, adapted for
Santhi's Pickles.

## Business details used

| Product | Price per kg |
|---|---:|
| Chicken pickle | Rs 1,000 |
| Prawn pickle | Rs 900 |
| Mango pickle | Rs 800 |

Preparation takes 5-6 days. The shop is closed on Sundays.

## Task 1 - Project setup

The project includes `.gitignore`, `.env`, `.env.example`, and all Python
source files. The `.venv` folder is created locally by the setup commands
below; virtual environments should not be uploaded to GitHub.

### Open in VS Code

1. Extract this ZIP file.
2. In VS Code, choose **File -> Open Folder** and select `Santhis_Pickles_Day8`.
3. Open **Terminal -> New Terminal**.

### Create and activate the virtual environment (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

### Add your Groq API key

Open `.env` and replace the placeholder:

```env
GROQ_API_KEY=your_real_groq_api_key
```

Do not put quotation marks around the key. Never share the key or commit
`.env`. The `.gitignore` file excludes it from Git.

## Task 2 - Two agent roles

- **Customer Support Agent:** talks to the customer, understands the pickle
  order, and creates a validated `PickleOrder` object.
- **Order Manager Agent:** receives the structured order, requests the
  owner's approval, and records the order only when it is approved.

## Task 3 - Pydantic hand-off

`models.py` defines `PickleOrder`. The Customer Support Agent validates the
customer's details with this model and passes `order.model_dump()` to the
shared LangGraph state. The Order Manager reads that same structured order.

## Task 4 - Four-node approval graph

The graph in `graph.py` contains exactly these four nodes:

1. `customer_support` - extracts and validates the order.
2. `owner_approval` - pauses using `interrupt()` and waits for yes/no.
3. `operations` - saves an approved order to `data/orders.csv`.
4. `decline` - returns a rejection message without saving the order.

The conditional edge routes YES to `operations` and NO to `decline`.

### Test both paths (no API key needed)

```powershell
python test_paths.py
```

Expected:
- YES path: one CSV data row is saved.
- NO path: zero CSV data rows are saved.
- Final message: `PASS: both approval paths behave correctly.`

The test uses a temporary CSV file and does not add test orders to the
business's real `data/orders.csv`.

### Run the customer-facing program

After adding your real Groq API key:

```powershell
python app.py
```

Provide the customer's name, product, quantity in kg, delivery date,
phone number, and full delivery address in the message. The owner is then
asked to approve or reject the order.

## Task 5 - Intentionally break and explain the graph

Run:

```powershell
python experiments/broken_approval_demo.py
```

This isolated experiment deliberately calls `save_order()` before
`interrupt()`. The first invocation saves one row and pauses. When the
owner resumes the graph, LangGraph re-executes the interrupted node from
its beginning. It therefore calls `save_order()` again, producing two
CSV data rows for one approval.

Expected output includes:

```text
CSV data rows after one approval: 2
BUG REPRODUCED: the order was saved twice.
```

The experiment uses a temporary CSV file, so it does not corrupt the
real order file.

**Correct implementation:** see `owner_approval()` in `graph.py`.
It only calls `interrupt()` and returns the decision. The saving side
effect is placed in the separate `operations` node, which runs only
after approval. Do not move `save_order()` into the approval node.

## Push to GitHub

From the project folder, run:

```powershell
git init
git add .
git status
```

Before committing, confirm `.env` and `.venv/` are NOT listed as files
to be committed. Then run:

```powershell
git commit -m "Complete Santhi's Pickles Day 8 agent workflow"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL. If the
repository already has a remote, use `git remote -v` and do not add a
duplicate remote.

After pushing, open the repository on GitHub and verify that `.env`
is not present. `.env.example` is safe to upload because it contains
only a placeholder, not your real API key.

## Project structure

```text
Santhis_Pickles_Day8/
├── .env
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── app.py
├── models.py
├── tools.py
├── graph.py
├── test_paths.py
├── data/
│   └── .gitkeep
└── experiments/
    └── broken_approval_demo.py
```

## Important notes

- `InMemorySaver` keeps graph checkpoints only while the program is running.
  It is suitable for this workshop demonstration, not durable production
  storage.
- The order CSV is a simple workshop record, not a production database.
- The live customer flow requires a valid Groq API key and internet access.
- The automated yes/no path tests and intentional bug experiment do not
  require an API key.
