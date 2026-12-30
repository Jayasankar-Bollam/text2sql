import os

from langchain_core.prompts import ChatPromptTemplate
from langfuse import get_client

from text2sql import config

use_langfuse = bool(os.environ.get("LANGFUSE_SECRET_KEY"))

PROMPTS = {
    "intent": """Classify the request. read: asks to see or summarise data.
write: asks to add, change or delete data. off_topic: not about data.
Reply with only the label.""",

    "vague": """List the words in the question that need a definition before SQL
can be written, such as recent, top, best or active, when neither the question
nor the schema defines them. If there are none, reply with the word none.
{{format_instructions}}""",

    "missing": """List the tables or columns the question needs that are NOT in the
database context. Never assume a column exists. A date or status the question
needs counts as missing if no column holds it.""",

    "sql": """Write one PostgreSQL SELECT query for the question.
Use only tables and columns in the database context. Never guess.
If it cannot be done, leave sql_query empty and explain why.
Keep the explanation to one or two plain sentences.
List each filter in conditions_applied, for example age > 25.""",
}


def make_messages(name):
    return [
        {"role": "system", "content": PROMPTS[name]},
        {"role": "user", "content": "DATABASE CONTEXT:\n{{schema}}\nQUESTION:\n{{question}}"},
    ]


def get_prompt(name):
    if not use_langfuse:
        local = [
            (m["role"], m["content"].replace("{{", "{").replace("}}", "}"))
            for m in make_messages(name)
        ]
        return ChatPromptTemplate.from_messages(local)

    saved = get_client().get_prompt(
        "text2sql-" + name, type="chat", fallback=make_messages(name)
    )
    template = ChatPromptTemplate.from_messages(saved.get_langchain_prompt())
    template.metadata = {"langfuse_prompt": saved}
    return template


def upload_prompts():
    for name in PROMPTS:
        get_client().create_prompt(
            name="text2sql-" + name,
            type="chat",
            prompt=make_messages(name),
            labels=["production"],
        )
    print("Uploaded", len(PROMPTS), "prompts")