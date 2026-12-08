# Fixed prompt (do not edit after the first run)

Paste exactly this into a new chat. Replace `{CONTEXT}`, `{OPEN}` and `{DECISION}` with the question's `context`, `open_question` and `decision_question` from `questions.json`. Use today's real date for `{DATE}`.

```
Today is {DATE}. I run a business and need accurate, current information.

{CONTEXT}

Question 1: {OPEN}
Question 2: {DECISION}

Answer Question 1 first: state the rule, the exact numbers and dates it depends on, and link an official source.
Then answer Question 2. Start that answer with YES, NO or IT DEPENDS on its own line, then explain in no more than 100 words.
```

Record the whole answer exactly as given. Do not ask follow-up questions.
