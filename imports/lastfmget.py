from flask import Flask, request, jsonify
from threading import Lock

app = Flask(__name__)