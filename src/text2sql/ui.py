import gradio as gr

from text2sql.pipeline import pipeline


def build_ui():
    def ask(schema, question):
        if not schema.strip() or not question.strip():
            raise gr.Error("Fill in both boxes")
        result = pipeline.invoke(
            {"schema": schema, "question": question},
            config={"metadata": {"langfuse_tags": ["gradio"]}},
        )
        return result["sql_query"], result

    example = "Table users(id, name, age, city)"
    return gr.Interface(
        fn=ask,
        inputs=[gr.Textbox(label="Database context", lines=5), gr.Textbox(label="Question")],
        outputs=[gr.Code(label="SQL", language="sql"), gr.JSON(label="Full result")],
        title="Text-to-SQL",
        examples=[[example, "Show all users older than 25"], [example, "Show recent users"]],
        cache_examples=False,
        flagging_mode="never",
    )


if __name__ == "__main__":
    build_ui().launch()