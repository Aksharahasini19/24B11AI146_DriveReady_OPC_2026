"""Loomora Day 09 Telegram adapter. Day08 team graph is preserved.

Customer messages: no control over owner role. Only Telegram owner user ID
may resume a pending interrupt. Intentional demo limits: volatile pending
approvals and InMemorySaver (restart loses pending requests); single process.
"""
from __future__ import annotations
import asyncio
import logging
import os
import secrets
from dataclasses import dataclass

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CallbackQueryHandler, CommandHandler,
                          ContextTypes, MessageHandler, filters)
from langgraph.errors import GraphRecursionError
from langgraph.types import Command

from tools import make_model
from agents import build_workers
from team import build_graph, Decision
from adapters import save_with_optional_adapters
from bot_security import (owner_id_from_env, is_owner, normalize_user_message,
                          make_callback, parse_callback)

log = logging.getLogger("loomora.telegram")
GRAPH = None
OWNER_ID = None
pending = {}      # tid -> originating customer chat ID, process lifetime only
processing = set()  # avoid double-clicks in this single instance

@dataclass(frozen=True)
class Pending:
    customer_chat_id: int

def configure() -> None:
    global GRAPH,OWNER_ID
    load_dotenv(override=False)
    raw_owner = os.getenv("OWNER_CHAT_ID", "0").strip()
    # Bootstrap: /myid is available without granting approval privileges.
    OWNER_ID = 0 if raw_owner in ("", "0") else owner_id_from_env(raw_owner)
    if not os.getenv("TELEGRAM_BOT_TOKEN", "").strip():
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN privately in your .env")
    model=make_model(temperature=0)
    GRAPH=build_graph(build_workers(model,save_fn=save_with_optional_adapters),
                      decider=model.with_structured_output(Decision))

def execute(payload, tid):
    config={"configurable":{"thread_id":tid},"recursion_limit":15}
    return GRAPH.invoke(payload,config)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
    await update.message.reply_text(
        "Hi! Loomora AI is a FICTIONAL boutique demo. Ask about sample products, "
        "or send a complete demo request. No real orders, payments, or shipping.")

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
    await update.message.reply_text(f"Your Telegram user ID is {update.effective_user.id}. "
                                    "Keep it private; put it in your local OWNER_CHAT_ID.")

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_chat.type != "private":
        return
    user_id=update.effective_user.id
    try:
        message=normalize_user_message(update.message.text,user_id,OWNER_ID)
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return
    tid=secrets.token_hex(12)
    log.info("Telegram received %s demo message", "owner" if is_owner(user_id,OWNER_ID) else "customer")
    try:
        result=await asyncio.to_thread(execute,{"message":message,"done":[]},tid)
    except GraphRecursionError:
        await update.message.reply_text("Demo workflow reached its safety limit; please review manually.")
        return
    except Exception:
        log.exception("Telegram demo request failed (no confirmed save)")
        await update.message.reply_text("Demo service unavailable. No booking confirmed; contact owner before retry.")
        return
    if "__interrupt__" not in result:
        await update.message.reply_text(result.get("reply") or "Thanks for your demo enquiry!")
        return
    # Do not silently send an owner approval if the Telegram owner is not configured.
    draft=result["__interrupt__"][0].value["draft"]
    if OWNER_ID == 0:
        await update.message.reply_text(
            "Owner ID is not set. No approval sent or recorded. "
            "From the owner Telegram account send /myid, then set "
            "OWNER_CHAT_ID in .env and restart the bot.")
        return
    pending[tid]=Pending(customer_chat_id=update.effective_chat.id)
    approval=InlineKeyboardMarkup([[
        InlineKeyboardButton("Approve DEMO",callback_data=make_callback("yes",tid)),
        InlineKeyboardButton("Decline",callback_data=make_callback("no",tid))]])
    try:
        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=("OWNER ONLY — approve a FICTIONAL training draft?\n"
                  f"Demo customer: {draft['customer_name']}\n"
                  f"Item: {draft['qty']} x {draft['item']}\n"
                  f"Requested date, not confirmed: {draft['requested_date']}\n"
                  f"Demo total: INR {draft['demo_total_inr']}\n"
                  "No payment, shipping or real booking."),
            reply_markup=approval)
    except Exception:
        pending.pop(tid,None)
        log.exception("Could not deliver approval to Telegram owner")
        await update.message.reply_text("Could not ask owner for approval. No demo order confirmed.")
        return
    await update.message.reply_text("Your fictional request is awaiting OWNER approval. Nothing is booked or charged.")

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query
    if q is None:
        return
    if not is_owner(q.from_user.id,OWNER_ID):
        await q.answer("Only the configured Telegram owner can approve.",show_alert=True)
        return
    try:
        choice,tid=parse_callback(q.data)
    except ValueError:
        await q.answer("Invalid approval button",show_alert=True)
        return
    await q.answer()
    if tid not in pending or tid in processing:
        await q.edit_message_text("Approval already handled or expired; no automatic replay.")
        return
    processing.add(tid)
    customer=pending[tid].customer_chat_id
    try:
        result=await asyncio.to_thread(execute,Command(resume=choice),tid)
        if "__interrupt__" in result:
            raise RuntimeError("Unexpected repeated owner approval")
    except Exception:
        log.exception("Owner resume uncertain; check local draft CSV before any retry")
        pending.pop(tid,None)  # fail closed on uncertain outcome
        await q.edit_message_text("Outcome uncertain. Check local CSV/Sheet before manual follow-up. Do NOT reapprove.")
        return
    finally:
        processing.discard(tid)
    pending.pop(tid,None)
    summary="Approved fictional demo draft" if choice=="yes" else "Declined; no demo draft saved"
    if choice == "yes":
        receipt = str(result.get("receipt", ""))
        external_statuses = [p.strip() for p in receipt.split("|")[1:]]
        if external_statuses:
            summary += "; external adapters: " + ", ".join(external_statuses)
    await q.edit_message_text(summary+". No real order or booking.")
    await context.bot.send_message(chat_id=customer,
                                  text=result.get("reply") or "Owner reviewed your fictional request.")

def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s",
                        handlers=[logging.StreamHandler(),logging.FileHandler("team.log",encoding="utf-8")])
    logging.getLogger("httpx").setLevel(logging.WARNING)
    configure()
    application=Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).concurrent_updates(False).build()
    application.add_handler(CommandHandler("start",start))
    application.add_handler(CommandHandler("myid",myid))
    application.add_handler(CallbackQueryHandler(on_button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,on_message))
    print("Loomora Day09 Telegram demo running. Stop with Ctrl+C. Never share tokens.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__=="__main__":
    main()
