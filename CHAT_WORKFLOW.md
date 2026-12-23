# Leave Desk chat (Steps 1–5)

The web app also handles casual conversation and policy explanations in one chat. The terminal example below covers the local advisory workflow.

This separate terminal entry point reuses the existing read-only lookup tools and Python decision logic.
It does not change Streamlit, approve leave, submit leave, or deduct a balance.

Run from the Project folder in your own VS Code PowerShell terminal:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -B Core\advisory_chat.py --groq

The private ZIP includes a demo key. To use your own key, set GROQ_API_KEY in your local environment. The optional Groq connection uses openai/gpt-oss-20b. Without credentials the local Python checks still work.

To run entirely offline, omit --groq. The optional model categorizes policy
questions using allowlisted words only. It receives no employee ID, raw chat,
dates, database records, or policy document. Python validates inputs, checks
the relevant numbered policy sections, computes the recommendation using the
existing evaluator, and renders the citations. Unsupported topics or missing
sources give an explicit no-evidence response. This is a sample workflow, not
real HR advice.

Try: Can I take Casual Leave on May 12?
Then: EMP03000 2027
Expected on the supplied dataset: 1 working day, a policy citation and an
advisory answer. For document retrieval, try: How are weekends counted?

Dates can be YYYY-MM-DD, May 12, 2027, or 12 May 2027. A single date requests one day. Use /new to clear the conversation and
/quit to exit. Follow-ups are kept only in process memory, separated by a
LangGraph thread ID. Closing the terminal clears them.

Tests:

    .\.venv\Scripts\python.exe -B -m unittest discover -s Tests -p test_advisory_chat.py -v

A live Groq test requires a valid key; the automated suite uses a fake client.

## Step 6: Streamlit

From Project, run:

    .\.venv\Scripts\python.exe -B -m streamlit run UI/app.py --server.address 127.0.0.1

Expand **Ask AI** above Leave request history. Each signed-in session has its
own conversation thread. Use **New conversation** before an unrelated
question; follow-ups otherwise continue the current conversation. Starting a
new check in the leave form resets the old chat context.

Both the form and Ask AI use the read-only LangGraph workflow. The form
passes the signed-in employee and structured fields directly to the graph.
Only the separate **Confirm and submit** action can write a Pending approval
record, after rechecking rules. A human reviewer makes the approval decision.

Under **Details and sources**, policy evidence shows the filename and section,
its relevance grade, and why. If evidence is insufficient, the workflow tries
related wording once, then stops rather than making up an answer. Try asking
whether unused Earned Leave carries over.

If Groq is unconfigured or an attempted connection fails, Ask AI shows a
local-only notice. In standard mode Groq receives limited topic words or fixed explanation
labels. The separate mentor demo can also use fictional dates, balances and statuses. Conversation memory is cleared when the app restarts.

## Local demo sign-in

The web app starts at the login page. Refreshing the browser creates a fresh
Streamlit session. Use the dedicated mentor demo login shown on the local sign-in page.
Never reuse the publicly displayed demo PIN for a personal account.

Accounts use the employee_accounts table in SQL_Connection/leave_accounts.sqlite3.
The database stores a salted PIN hash, not the PIN. Too many wrong attempts
lock the account for five minutes, even after a browser refresh. Only the
signed-in employee can be used by the web form, calendar, history, and chat.

To provision another existing sample employee, run from Project as the person
who manages the local files:

    .\.venv\Scripts\python.exe -B SQL_Connection\employee_login.py EMP00002

Enter a different four-digit demo PIN twice at the hidden prompts. Existing
PINs are not overwritten. Only provision accounts for the demo. The terminal
chat is a developer-only test interface, not an authenticated screen. Keep the
Streamlit server bound to 127.0.0.1 for this demo. A production version needs
company sign-in and production access controls.
