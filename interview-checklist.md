# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. user request is sent to fastapi backend, which then passes it to handler.py. It searches through the handbook using handbook_search.py, which then passes it to gemini which then return the answer with citations and usage details

   separately, the mcp_runtime.py connects to a MCP server which provides the handbook search and a claim tool which filters the result for the request. 

   LangSmith evaluation test cases were included for testing messages and comparing their outputs with expected outputs. Separate reporting was done for pass percentages, citations, tool calls, cost, tokens, and latency, and hence the system could be verified in a consistent manner instead of being checked through chats.
   
2. The system checks that cited rule IDs came from the handbook search, and the tests check expected behavior; that still doesn’t guarantee every sentence is correct.

The system was tested on a predetermined set of test cases, and the real responses were compared to the expected response for right, wrong, and irrelevant queries

3. The agent cannot access another employee's claim, therefore the access is only supplied via a MCP request. 
  - It should not hallucinate or forge new data by itself, hence module 2 removes any  id that is not present in the handbook
  - It should not return any arbitrary claims, the csv is filtered out to avoid this
  - A guard also refuses messages that name another staff ID before the AI call
  - The agent cannot approve claims based on it's own judgement, a guardrail is triggered before the AI even runs this and claim decisions are enforced by code, therefore the AI cannot approve. 

4. The application calls the api upto 2 more times, each for 1, 2 seconds respectively. If all 3 api calls fail, the handler.py declares an polite exception message

5. The project uses synthetic employee and claims data, and Gemini receives the user’s message plus relevant tool results. The API key is loaded from the environment, not included in the prompt; the employee ID isn’t taken from the message text, though this demo’s selected ID is not a substitute for real authentication.

6. We use vector embeddings to convert words to numbers so that they can be compared mathematically, then we store them into chromaDB, take the user's prompt into embeddings, calculate the cosine angle between the user's prompt and the other stored vectors, converts them into similarity scores, sends the result to gemini, which then generates a suitable response.

It uses a set to remove and verify cited ids, along with LangGraph state graph to tool/model limit with an AI call limit.  

It uses a regex-based receipt guard detects instructions like text in receipts, such as “approve this claim,” and routes the claim to manager review instead of auto-approval.

It uses a HMAC hash signature to implement exactly once approval, i.e only the first valid manager can approve the claims, while replayed or modified approvals are denied. 

7. he response reports token counts and elapsed seconds, and the agent can make up to four AI calls for one request.

A answer may take a number of AI queries and embeddings to get done, so the cost and delay depend on the answer. After performing the test, the system’s performance was sufficiently quick and cheap; all 14 examples were successful and without hallucinations.

8. worked in small steps and checked the behavior with tests, including the claims-tool and agent tests in tests/, built the claims tool, agent, and code-based claim decisions on top of the project’s existing structure

built the approval link workflow, one link signs the claim with a HMAC hash signature,  only the first valid click is entertained, replayed ones or modified ones are denied. 
