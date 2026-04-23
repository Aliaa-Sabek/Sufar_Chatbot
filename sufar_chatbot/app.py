from flask import Flask, render_template,request,jsonify

from flask_cors import CORS
import chat as c


app = Flask(__name__)
CORS(app)

@app.route("/")
def index():
    return render_template("index.html")

chat_history = []

@app.post("/predict")
def predict():
    global chat_history
    text = request.get_json().get("message")
    response = c.get_response(text, chat_history)
    chat_history.append({"role": "user", "content": text})
    chat_history.append({"role": "assistant", "content": response})
    if len(chat_history) > 10:  # Keep only last 5 message pairs instead of 10
        chat_history = chat_history[-10:]
    message = {"answer": response}
    return jsonify(message)

if __name__ == "__main__":
    app.run(debug=True)
