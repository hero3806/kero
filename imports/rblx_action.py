from flask import Flask, request

app = Flask(__name__)
latest_command = None

@app.route('/roblox-action', methods=['POST'])
def receive_command():
    global latest_command
    latest_command = request.json.get('action')
    return {'status': 'ok'}

@app.route('/get-action', methods=['GET'])
def get_action():
    global latest_command
    return {'action': latest_command or ''}

if __name__ == "__main__":
    app.run()