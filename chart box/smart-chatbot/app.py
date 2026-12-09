"""
Flask web application for SmartBot – Customer Support Assistant.

Provides web pages for Home, Chat, and About alongside JSON endpoints for
sending chat messages, retrieving conversation history, and clearing history.
"""

import os
from flask import Flask, jsonify, render_template, request

from chatbot import WELCOME_MESSAGE, get_bot_response
from database import (
    DEFAULT_DB_PATH,
    clear_chat_history,
    get_chat_history,
    init_db,
    save_message,
)


def create_app(db_path: str = DEFAULT_DB_PATH) -> Flask:
    """Application factory creating and configuring the Flask app."""
    app = Flask(__name__)
    app.config["DATABASE_PATH"] = db_path
    app.config["JSON_SORT_KEYS"] = False

    init_db(app.config["DATABASE_PATH"])

    @app.route("/", methods=["GET"])
    def home():
        """Render the SaaS landing page."""
        return render_template("index.html")

    @app.route("/chat", methods=["GET", "POST"])
    def chat():
        """Render the chat interface (GET) or process a user message (POST)."""
        if request.method == "GET":
            try:
                history = get_chat_history(app.config["DATABASE_PATH"])
            except RuntimeError:
                history = []
            return render_template(
                "chat.html",
                history=history,
                welcome_message=WELCOME_MESSAGE,
            )

        # Handle POST message submission from JSON fetch or standard form
        payload = request.get_json(silent=True)
        if isinstance(payload, dict):
            raw_message = payload.get("message", "")
        else:
            raw_message = request.form.get("message", "")

        if not isinstance(raw_message, str) or not raw_message.strip():
            return (
                jsonify(
                    {
                        "status": "error",
                        "error": "Please enter a message before sending.",
                    }
                ),
                400,
            )

        user_message = raw_message.strip()
        if len(user_message) > 1000:
            return (
                jsonify(
                    {
                        "status": "error",
                        "error": "Message is too long. Please keep it under 1000 characters.",
                    }
                ),
                400,
            )

        try:
            bot_response = get_bot_response(user_message)
            saved_record = save_message(
                user_message=user_message,
                bot_response=bot_response,
                db_path=app.config["DATABASE_PATH"],
            )
            return jsonify({"status": "success", **saved_record}), 200
        except Exception as exc:
            app.logger.error("Error processing chat message: %s", exc)
            return (
                jsonify(
                    {
                        "status": "error",
                        "error": "An internal error occurred while processing your message.",
                    }
                ),
                500,
            )

    @app.route("/history", methods=["GET"])
    def history():
        """Return all stored conversations from SQLite as JSON."""
        try:
            records = get_chat_history(app.config["DATABASE_PATH"])
            return (
                jsonify(
                    {
                        "status": "success",
                        "count": len(records),
                        "history": records,
                    }
                ),
                200,
            )
        except Exception as exc:
            app.logger.error("Error fetching chat history: %s", exc)
            return (
                jsonify(
                    {
                        "status": "error",
                        "error": "Unable to retrieve chat history.",
                    }
                ),
                500,
            )

    @app.route("/clear-history", methods=["POST"])
    def clear_history():
        """Delete all saved conversations from SQLite."""
        try:
            deleted_count = clear_chat_history(app.config["DATABASE_PATH"])
            return (
                jsonify(
                    {
                        "status": "success",
                        "deleted_count": deleted_count,
                        "message": "Conversation history cleared.",
                    }
                ),
                200,
            )
        except Exception as exc:
            app.logger.error("Error clearing chat history: %s", exc)
            return (
                jsonify(
                    {
                        "status": "error",
                        "error": "Unable to clear chat history.",
                    }
                ),
                500,
            )

    @app.route("/about", methods=["GET"])
    def about():
        """Render the About page."""
        return render_template("about.html")

    @app.errorhandler(404)
    def handle_not_found(_error):
        """Return JSON for API clients or redirect/render a clean message."""
        if request.path in ("/history", "/clear-history") or request.is_json:
            return jsonify({"status": "error", "error": "Resource not found."}), 404
        return render_template("index.html"), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        """Return a structured error for unsupported HTTP methods."""
        return (
            jsonify(
                {
                    "status": "error",
                    "error": "HTTP method not allowed for this endpoint.",
                }
            ),
            405,
        )

    @app.errorhandler(500)
    def handle_internal_error(_error):
        """Handle unexpected server errors cleanly."""
        if request.is_json or request.path in ("/chat", "/history", "/clear-history"):
            return (
                jsonify(
                    {
                        "status": "error",
                        "error": "Unexpected server error occurred.",
                    }
                ),
                500,
            )
        return "An unexpected error occurred. Please try again later.", 500

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=True)
