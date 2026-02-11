import gradio as gr
from app.dynamic_chatbot_final1 import IPPChatbot

bot = IPPChatbot()

FLOW = [
    "opening",
    "company_domain",
    "product_focus",
    "mirror",
    "ipp_build",
    "preview",
    "cta",
    "audit"
]


# ---------------- INIT ---------------- #
def init_state():
    state = {
        "step": "opening",
        "collected": {},
        "chat": [],
        "header": "Welcome",
        "progress": 0.05
    }

    first = bot.get_dynamic_question("opening", {})
    state["chat"].append(("Bot", first))
    return state


# ---------------- RENDER ---------------- #
def render(state):
    md = f"## {state['header']}\n\n"
    for r, m in state["chat"]:
        if r == "Bot":
            md += f"**🤖 Bot:** {m}\n\n"
        else:
            md += f"**🧑 You:** {m}\n\n"
    return md


def progress_for(step):
    return (FLOW.index(step) + 1) / len(FLOW)


# ---------------- HANDLE ---------------- #
def handle(user_input, state):
    step = state["step"]
    collected = state["collected"]

    if user_input:
        state["chat"].append(("You", user_input))
        collected = bot.handle_user_input(collected, step, user_input)

    step = bot.get_current_step(collected)
    state["step"] = step

    headers = {
        "opening": "Let’s Build Your IPP",
        "company_domain": "Quick Start",
        "product_focus": "Quick Start",
        "mirror": "Here’s What We Found",
        "ipp_build": "IPP Quick Build",
        "preview": "Your IPP Preview",
        "cta": "Next Steps",
        "audit": "Optional Partner Audit"
    }

    state["header"] = headers.get(step, "")
    state["progress"] = progress_for(step)

    # ---- BOT RESPONSE ---- #
    if step == "mirror":
        mirror = bot.generate_mirror(collected)
        collected["mirror"] = mirror

        msg = (
            "Here’s what we already know about your partner program. "
            "You can confirm or edit:\n\n"
            f"• **Partner Type:** {mirror['partner_type']}\n"
            f"• **Motion:** {mirror['motion']}\n"
            f"• **Customer:** {mirror['customer']}\n"
            f"• **Regions:** {mirror['region']}\n"
            f"• **Buyer / Use Case:** {mirror['buyer']}\n"
            f"• **Current State:** {mirror['state']}\n\n"
            "Reply **`confirm`** or type changes."
        )

    elif step == "preview":
        preview = bot.generate_preview(collected)
        msg = bot.render_preview(preview)

    else:
        msg = bot.get_dynamic_question(step, collected)

    state["chat"].append(("Bot", msg))
    state["collected"] = collected

    return state, render(state), state["progress"], ""


# ---------------- UI ---------------- #
with gr.Blocks() as demo:
    gr.Markdown("# 🚀 IPP Partner Strategy Assistant")

    progress = gr.Progress()

    state = gr.State(init_state())

    chat_md = gr.Markdown(render(state.value))

    user = gr.Textbox(
        placeholder="Type your answer and press Enter…",
        show_label=False
    )

    user.submit(
        handle,
        inputs=[user, state],
        outputs=[state, chat_md, progress, user]
    )

demo.launch()
