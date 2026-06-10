### VERTICAL 1: FINANCE AND ADMINISTRATIVE AUTOMATION
Objective: Create the backend and business logic for the Finance and Administration vertical.
Business Context: Targeted at financial controllers, accountants, and corporate/condo administrators who want to automate reconciliations and eliminate excessive reliance on Excel.

Code Instructions for Claude Code:
1. Review the current relational database in Django and add/modify the schema to support the Finance module. Ensure compatibility with the lesson system and user progress tracking.
2. Configure the integrated AI Agent prompts to act as an Advanced Financial Consultant. The agent must guide the user to structure balance sheets, income statements, and cash flows.
3. Develop the Capstone project logic: The Intelligent Financial Dashboard. Implement a Python/Django script that receives structured files (e.g., CSV/JSON of bank movements), inserts the information into the centralized database, performs automatic reconciliation using the LLM API to categorize expenses, and runs a basic anomaly detection algorithm (such as unusual cost variations or duplicate amounts).