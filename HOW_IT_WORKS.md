# Project 16 | What the assignment asks for

Build an advisory agent that helps an employee decide whether to submit leave. An employee confirms the request. A human reviewer makes the final decision.

![Leave request workflow](WORKFLOW.png)

## How the app meets the guide

| Assignment | What happens in Leave Desk | Where to look |
|---|---|---|
| Find policy evidence | Retrieve numbered sections, check relevance, retry a weak match and report insufficient evidence. | Core/policy_reference.py, Core/evidence_relevance.py |
| Look up records | Read synthetic balances, office holidays and request history for the selected employee. | SQL_Connection/leave_tools.py, Datasets/ |
| Count days | calculate_leave_days counts both endpoints and removes weekends and weekday holidays once. | Core/decision_logic.py |
| Check eligibility | Compare working days with the balance, check overlaps and explain any shortfall or alternatives. | Core/decision_logic.py, Core/team_coverage.py |
| Handle follow-ups | Keep a conversation thread, clarify missing dates and recheck changes. Groq handles everyday chat and helps explain policy. Python applies the rules. | Core/advisory_chat.py, Core/free_chat.py, UI/chat_panel.py |
| Save after confirmation | Recheck the form, prevent duplicates, save a pending record and refresh CSV history. HR decides separately. | Core/application_flow.py, SQL_Connection/request_export.py, UI/hr_panel.py |
| Show test evidence | Inspect results for shortfalls, holidays, weekends, invalid dates, unknown employees and repeated submissions. | Tests/Test_Evidence.txt, WORKFLOW.md |

## Demonstrate the project

1. Extract the whole archive. Open a terminal in Project and run the following commands.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run UI/app.py --server.address 127.0.0.1
~~~

2. Use the sample account EMP03000. Ask how weekends count. Check the quoted policy.
3. Ask whether you can take Casual Leave on May 12. When prompted, enter 2027. In the original demo data, one working day fits the balance of three. Chat saves nothing.
4. Change the dates to 15 and 16 May 2027. Both are weekend days, so the count is zero.
5. Return to 12 May in the form. Review the calculation and confirm only if you want to create a demo record. Check that it appears once as pending. HR review is a separate step.

For the emergency example, use EMP03000 and EMP02900. Try 10 AM to noon and 11 AM to noon on the same date. The second request must be blocked. A noon start is adjacent. See README.md for all five accounts and WORKFLOW.png for both paths. See section 13 of Documents/Employee_Leave_Policy.docx. Official notice periods, documents and entitlements still need trainer confirmation.
