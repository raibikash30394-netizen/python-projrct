from flask import Flask
import subprocess
import sys
import os

app = Flask(__name__)

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, 'source_code', 'main.py')
if not os.path.exists(MAIN):
    MAIN = os.path.join(HERE, 'main.py')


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
    flags = subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
    subprocess.Popen([sys.executable, MAIN], cwd=os.path.dirname(MAIN), creationflags=flags)
    return "Bot Started - enter the password in the new black window"


app.run(host="0.0.0.0", port=5000)
