# Leave Desk workflow and acceptance checklist

The check uses calculate_leave_days after office calendar validation. Emergency hours use a separate form. See section 13 for the demo limits.

The Streamlit app sends form and chat requests to LangGraph. Each chat has a separate temporary thread. Groq helps interpret questions and explain verified facts. Python checks the rules. Starting a new conversation clears the active context.

[Open the labelled workflow diagram](WORKFLOW.png)

Session memory lasts for one chat. Saved requests and decisions remain in SQLite.

| Component | Implementation |
|---|---|
| Knowledge sources | Documents/Employee_Leave_Policy.docx, Documents/Project_Coverage_Guidance.md and the four synthetic CSVs in Datasets |
| LangChain | SQL_Connection/leave_tools.py supplies four lookups. Core/decision_logic.py exposes calculate_leave_days. |
| LangGraph and memory | Core/advisory_chat.py uses StateGraph for conditional routing and InMemorySaver for each chat thread. |
| RAG and Groq LLM | Core/policy_reference.py and Core/evidence_relevance.py retrieve and check passages. Core/free_chat.py asks Groq to explain them. Python verifies calculations. |
| Advanced checks | Core/team_coverage.py and Core/emergency_leave.py check conflicts. Core/application_flow.py checks alternative dates and confirms requests. |
| SQLite and CSV | Core/hr_review.py records decisions. Core/approval_ledger.py applies deductions. SQL_Connection/request_export.py refreshes the CSV. |

```mermaid
flowchart TD
    A["Sign in to Streamlit<br/>Streamlit and SQLite"] --> B{"What do you need?<br/>LangGraph routing"}
    B -->|Ask AI| C["Interpret question in this thread<br/>InMemorySaver session memory"]
    B -->|Emergency hours| EA["Today or tomorrow, 1 to 3 hours within office hours<br/>Python hourly tool"]
    EA --> EB{"Valid hours and no personal or coworker overlap?<br/>Team coverage and SQLite"}
    EB -->|No| H
    EB -->|Yes| P
    B -->|Full-day form| D["Validate employee, type and dates<br/>Python validation"]
    C -->|General question| AI["Reply in chat<br/>Groq LLM"]
    C -->|Check dates| D
    C -->|Policy question| E["Retrieve and grade policy sections<br/>RAG and Word policy"]
    C -->|Balance or history| L["Look up signed-in employee records<br/>CSV and SQLite"]
    L --> M["Show verified facts or explain missing data<br/>Streamlit"]
    D -->|Missing or unclear| F["Ask for clarification<br/>LangGraph"]
    F --> D
    D -->|Valid| E
    E -->|Weak match| G["Retry once with related wording<br/>Retrieval retry"]
    G -->|Still insufficient| H["Stop and explain what HR must verify<br/>Guardrails"]
    G -->|Relevant| I{"Question or request?<br/>LangGraph"}
    E -->|Relevant| I
    I -->|Policy| J["Explain with section references<br/>Groq LLM and RAG"]
    I -->|Request| K["Check balance, office holidays and overlaps<br/>LangChain tools and CSV"]
    K --> N["Python counts days and applies rules<br/>Python and LangChain"]
    N -->|Conflict or missing records| H
    N -->|Shortfall| O["Explain gap and checked alternatives<br/>Alternative dates"]
    O -->|Edit dates| D
    N -->|Fits| P["Show calculation, sources and next step<br/>Streamlit"]
    P -->|Chat only or no confirmation| Q["Finish without saving<br/>Read-only advice"]
    P -->|Employee confirms in form| R["Recheck and prevent duplicate writes<br/>Python validation"]
    R -->|Changed or conflicting| H
    R -->|Valid new request| S["Save once in SQLite as Pending approval<br/>SQLite"]
    S --> U["Refresh CSV history<br/>CSV export"]
    U --> T["Human HR reviewer decides<br/>HR dashboard"]
    T -->|Reject| V["Release time without deduction<br/>SQLite history"]
    T -->|Approve after recheck| W{"Leave unit<br/>Python approval rules"}
    W -->|Hours| X["Record hours separately<br/>Hourly records"]
    W -->|Days| Y["Deduct working days once for that year and type<br/>Approval ledger"]
    S -->|Employee withdraws before approval| V
    V --> Z["Update SQLite and refresh CSV history<br/>SQLite and Streamlit"]
    X --> Z
    Y --> Z
```

| Acceptance case | Observable pass condition |
|---|---|
| Hourly overlap | For the same project and role, 10 AM to noon blocks an 11 AM start. A noon start is allowed if otherwise clear. |
| Mixed requests | Pending or approved full-day leave blocks emergency hours on the same working day and vice versa. |
| Different projects | The same hours on another project do not cause a coworker conflict. |
| Decision | Approval records hours separately or reduces the applicable day balance once. Rejection and withdrawal release the slot. |
| Follow-up | Ask about 12 May without a year in a fresh chat. Supply 2027 and verify that the date is retained. |
| Normal / eligible | For EMP03000, Casual Leave, 12 May 2027, show 1 working day against 3 available and only save on confirm. |
| Insufficient balance | A fixture with 10 working days and 8 available explains a shortfall of 2 and suggests fewer days. |
| Holiday | A fixture labelled Diwali falls on a weekday and is excluded; the supplied calendar is also tested with 10 May 2027. The fixture is not a claim about the festival date. |
| Weekend only | A Saturday–Sunday range shows 0 working days and cannot be submitted. |
| Reversed dates | Stop before looking up any records. |
| Unknown employee | Report no usable balance and do not continue to the calendar or treat it as zero. |
| Repeated submission | No write before confirmation; repeated confirmation gives the existing ID, one row and no balance deduction. |
| Evidence | Show date math and data sources; policy search shows document and section or a no-match message. |
| Scope and privacy | No auto-approval, HR messaging, or medical details. Groq is optional; chat can send prompts and sample context to Groq. Use fictional information only. Missing rules are not assumed. |

Run with `python -B -m unittest discover -s Tests -p "test_*.py" -v`. The new acceptance cases log called lookup functions; see Tests/Test_Evidence.txt. The suite is Python unittest (also pytest-collectable), so pytest is not required. Tests write pending requests only into temporary folders.
