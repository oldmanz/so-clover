import os
import csv, random

from flask import Flask, render_template, request
from uuid import uuid4
import json

app = Flask(__name__)

class Card:
    def __init__(self, word1, word2, word3, word4):
        self.word1 = word1
        self.word2 = word2
        self.word3 = word3
        self.word4 = word4


def read_csv(file_path):
    with open(file_path, mode='r', newline='') as file:
        reader = csv.reader(file)
        data = [Card(row[1], row[2], row[3], row[4]) for row in reader]
    return data


@app.route("/")
def categorize():
    data = {
        "id": str(uuid4())[0:4]
    }
    cards = read_csv('cards.csv')
    my_cards = random.sample(cards, 4)
    data['my_cards'] = [vars(card) for card in my_cards]
    starters = [random.randint(1,4) for _ in range(4)]
    data['starters'] = starters
    data['cat1'] = {
        "word1": getattr(my_cards[0], "word{}".format(starters[0])),
        "word2": getattr(my_cards[1], "word{}".format(starters[1] - 1 if starters[1] > 1 else 4))
    }
    data['cat2'] = {
        "word1": getattr(my_cards[1], "word{}".format(starters[1])),
        "word2": getattr(my_cards[2], "word{}".format(starters[2] - 1 if starters[2] > 1 else 4))
    }
    data['cat3'] = {
        "word1": getattr(my_cards[2], "word{}".format(starters[2])),
        "word2": getattr(my_cards[3], "word{}".format(starters[3] - 1 if starters[3] > 1 else 4))
    }
    data['cat4'] = {
        "word1": getattr(my_cards[3], "word{}".format(starters[3])),
        "word2": getattr(my_cards[0], "word{}".format(starters[0] -1 if starters[0] > 1 else 4))
    }
    with open(f"{data['id']}.json", "w") as json_file:
        json.dump(data, json_file)

    return render_template('index.html', 
                           data=data)


@app.route("/<id>", methods=['POST'])
def submit(id):
    with open(f"{id}.json", "r") as json_file:
        data = json.load(json_file)
        data['submission'] = {
            "cat1": request.form['word1'],
            "cat2": request.form['word2'],
            "cat3": request.form['word3'],
            "cat4": request.form['word4']
        }
    with open(f"completed_{id}.json", "w") as json_file:
        json.dump(data, json_file)
    os.remove(f"{id}.json")

    return "Submission received! Thank you."


@app.route("/show/<id>")
def show(id):
    with open(f"completed_{id}.json", "r") as json_file:
        data = json.load(json_file)
    return render_template('show.html', data=data)


if __name__ == "__main__":
    
    app.run(debug=True, host='0.0.0.0', port=5000)