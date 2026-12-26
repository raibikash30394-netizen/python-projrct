from flask import Flask
import subprocess

app = Flask(__name__)

@app.route("/")
def home():

    return '''
    <h1>Automation Control</h1>

    <a href="/start">
        <button style="height:60px;width:200px;">
            START BOT
        </button>
    </a>
    '''

@app.route("/start")
def start():

    subprocess.Popen(
        ["python", "source_code/main.py"]
    )

    return "Bot Started"

app.run(host="0.0.0.0", port=5000)