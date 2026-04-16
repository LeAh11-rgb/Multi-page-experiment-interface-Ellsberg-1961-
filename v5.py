import csv
import os
import sys
import random
from PyQt6 import uic
from PyQt6.QtGui import QMovie
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QApplication

app = QApplication([])
window = uic.loadUi("gamev2.ui")

# Begin at first page
window.stackedWidget.setCurrentIndex(0)
window.Finish_button.setVisible(False)

# === GLOBAL VARIABLES === #
conditions = ['0', '1', '2']  # 0 = 2 marbles, 1 = 10 marbles, 2 = 100 marbles
participant_counts = {"0": 0, "1": 0, "2": 0}
choose = ['A', 'B']
known_in_urn_A = random.choice(choose)
user_choice = {"marble_color": "", "urn_type": ""}
participant_id = 1
state_file = "last_allocated_condition.txt"

csv_file_path = "experiment_results.csv"


# === CSV === #
def initialize_csv():
    global participant_id
    #check if the file already exists
    if not os.path.exists(csv_file_path):
        #create the CSV file and write the header row
        with open(csv_file_path, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                "Participant ID",
                "Age",
                "Gender",
                "Condition",
                "Urn Position",
                "Selected Urn",
                "Marble Color"
            ])
            print(f"CSV file created: {csv_file_path}")
    else:
        with open(csv_file_path, mode="r") as file:
            participant_id = sum(1 for _ in file)
            participant_id -= 1


initialize_csv()

# === Condition Allocation === #
def allocate_condition():
    #check if the state file exists
    if os.path.exists(state_file):
        #read the last allocated condition from the file
        with open(state_file, 'r') as f:
            last_allocated_condition = int(f.read().strip())
    else:
        last_allocated_condition = 0
    #calculate next condition allocation
    next_condition = (last_allocated_condition + 1) % len(conditions)

    participant_counts[str(next_condition)] += 1
    print(f"Allocated condition: {next_condition}")

    with open(state_file, 'w') as f:
        f.write(str(next_condition))

    return str(next_condition)

allocated_condition = allocate_condition()

# === Record Data === #
def record_participant_data():
    global participant_id
    #collect data from demographics page
    age = window.age_response.text().strip()
    gender = window.sex_response.currentText()

    #urn position and user choice
    urn_position = 1 if known_in_urn_A == "A" else 0
    selected_urn = user_choice["urn_type"]
    marble_color = user_choice["marble_color"]

    with open(csv_file_path, mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            participant_id,
            age,
            gender,
            allocated_condition,
            urn_position,
            selected_urn,
            marble_color
        ])
        print(f"Data recorded for Participant ID {participant_id}")
    participant_id += 1

# ===== PAGE 1: Information Page ===== #
def enable_continue_button_on_scroll():
    scroll_area = window.Information_scrollArea
    continue_button = window.Continue_button
    scroll_bar = scroll_area.verticalScrollBar()
    continue_button.setEnabled(scroll_bar.value() == scroll_bar.maximum())

scroll_area = window.Information_scrollArea
scroll_area.verticalScrollBar().valueChanged.connect(enable_continue_button_on_scroll)
window.Continue_button.setEnabled(False)

# === PAGE 2: Consent Page === #
def on_consent_page_load():
    for question in window.questions:
        for checkbox in question:
            checkbox.setChecked(False)
    window.consent_final_checkbox.setChecked(False)
    validate_consent_page()

window.questions = [
    [window.consent_q1_yes, window.consent_q1_no],
    [window.consent_q2_yes, window.consent_q2_no],
    [window.consent_q3_yes, window.consent_q3_no],
    [window.consent_q4_yes, window.consent_q4_no],
    [window.consent_q5_yes, window.consent_q5_no],
    [window.consent_q6_yes, window.consent_q6_no],
]

# Validate the consent page
def validate_consent_page():
    consent_final_checkbox = window.consent_final_checkbox

    all_questions_valid = True
    all_yes_selected = True

    # Validate that exactly one checkbox per question is checked
    for question in window.questions:
        checked_count = sum(checkbox.isChecked() for checkbox in question)
        if checked_count != 1:
            all_questions_valid = False
            break
        if not question[0].isChecked():
            all_yes_selected = False

    # Enable the Continue button only if all questions are valid and final consent is checked
    window.Continue_button.setEnabled(all_questions_valid and consent_final_checkbox.isChecked())
    return all_questions_valid and consent_final_checkbox.isChecked(), all_yes_selected

# === PAGE 3: Demographics Page === #
def on_demographics_page_load():
    # window.Continue_button.setEnabled(False)
    window.age_response.clear()  # Clear the age input
    window.sex_response.setCurrentIndex(0)  # Reset sex dropdown
    window.luck_response.setCurrentIndex(0)  # Reset luck dropdown

    # Clear existing error messages
    window.age_error.setText("")
    window.sex_error.setText("")
    window.luck_error.setText("")

on_demographics_page_load()

def validate_demographics_page():
    age_response = window.age_response.text().strip()
    sex_index = window.sex_response.currentIndex()
    luck_index = window.luck_response.currentIndex()

    # Clear existing error messages
    window.age_error.clear()
    window.sex_error.setText("")
    window.luck_error.setText("")

    # Initialize validity flags
    age_valid = True
    sex_valid = True
    luck_valid = True

    # Validate age
    if age_response == "01/01/2000":
        age_valid = False
        window.age_error.setText("Error: please select a valid date.")
        window.age_error.setStyleSheet("color: red; font-size: 13px;")
    else:
        window.age_error.clear()
        age_valid = True

    # Validate sex
    if sex_index == 0:
        sex_valid = False
        window.sex_error.setText("Error: please select a valid option.")
        window.sex_error.setStyleSheet("color: red; font-size: 13px;")
    else:
        window.sex_error.setText("")
        sex_valid = True

    # Validate luck
    if luck_index == 0:
        luck_valid = False
        window.luck_error.setText("Error: please select a valid option.")
        window.luck_error.setStyleSheet("color: red; font-size: 13px;")
    else:
        window.luck_error.setText("")
        luck_valid = True

    window.Continue_button.setEnabled(age_valid and sex_valid and luck_valid)
    return age_valid and sex_valid and luck_valid

# === PAGE 4: Instructions/ game === #
def define_condition_instruct_game_page():
    pixmap = QPixmap("urn-removebg-preview.png")
    window.right_urnpic.setPixmap(pixmap)
    window.left_urnpic.setPixmap(pixmap)

    # Hide all instructions initially
    window.Instruct_c2_container.setVisible(False)
    window.Instruct_c2_title.setVisible(False)
    window.Instruct_c10_container.setVisible(False)
    window.Instruct_c10_title.setVisible(False)
    window.Instruct_c100_container.setVisible(False)
    window.Instruct_c100_title.setVisible(False)

    # Hide all labels initially
    window.known_c2_urnA.setVisible(False)
    window.known_c2_urnB.setVisible(False)
    window.known_c10_urnA.setVisible(False)
    window.known_c10_urnB.setVisible(False)
    window.known_c100_urnA.setVisible(False)
    window.known_c100_urnB.setVisible(False)
    window.unknown_urnA.setVisible(False)
    window.unknown_urnB.setVisible(False)

    # Hide all game.text initially
    window.game_c2_text.setVisible(False)
    window.game_c10_text.setVisible(False)
    window.game_c100_text.setVisible(False)

    # Hide all game.label initially
    window.game_known_c2_urnA.setVisible(False)
    window.game_known_c10_urnA.setVisible(False)
    window.game_known_c100_urnA.setVisible(False)
    window.game_known_c2_urnB.setVisible(False)
    window.game_known_c10_urnB.setVisible(False)
    window.game_known_c100_urnB.setVisible(False)

    window.game_unknown_urnA.setVisible(False)
    window.game_unknown_urnB.setVisible(False)

    if allocated_condition == '0':
        window.Instruct_c2_title.setVisible(True)
        window.Instruct_c2_container.setVisible(True)
        window.game_c2_text.setVisible(True)
        if known_in_urn_A == 'A':
            window.known_c2_urnA.setVisible(True)
            window.unknown_urnB.setVisible(True)
            window.game_known_c2_urnA.setVisible(True)
            window.game_unknown_urnB.setVisible(True)
        else:
            window.known_c2_urnB.setVisible(True)
            window.unknown_urnA.setVisible(True)
            window.game_unknown_urnA.setVisible(True)
            window.game_known_c2_urnB.setVisible(True)

    elif allocated_condition == '1':
        window.Instruct_c10_title.setVisible(True)
        window.Instruct_c10_container.setVisible(True)
        window.game_c10_text.setVisible(True)
        if known_in_urn_A == 'A':
            window.known_c10_urnA.setVisible(True)
            window.unknown_urnB.setVisible(True)
            window.game_known_c10_urnA.setVisible(True)
            window.game_unknown_urnB.setVisible(True)
        else:
            window.known_c10_urnB.setVisible(True)
            window.unknown_urnA.setVisible(True)
            window.game_unknown_urnA.setVisible(True)
            window.game_known_c10_urnB.setVisible(True)

    elif allocated_condition == '2':
        window.Instruct_c100_title.setVisible(True)
        window.Instruct_c100_container.setVisible(True)
        window.game_c100_text.setVisible(True)
        if known_in_urn_A == 'A':
            window.known_c100_urnA.setVisible(True)
            window.unknown_urnB.setVisible(True)
            window.game_known_c100_urnA.setVisible(True)
            window.game_unknown_urnB.setVisible(True)
        else:
            window.known_c100_urnB.setVisible(True)
            window.unknown_urnA.setVisible(True)
            window.game_unknown_urnA.setVisible(True)
            window.game_known_c100_urnB.setVisible(True)
    else:
        print("Error: failed instruction page.")

def game_clickable_label(label, callback):
    def handler(event):
        callback()
    label.mousePressEvent = handler

def setup_game_urns():
    global user_choice
    pixmap2 = QPixmap("urn-removebg-preview.png")
    window.game_urnright.setPixmap(pixmap2)
    window.game_urnleft.setPixmap(pixmap2)
    # Callback for known urn
    def choose_known_urn():

        print("Known urn clicked!")
        marble_color = random.randint(0, 1)  # 0 = red, 1 = blue
        user_choice["marble_color"] = "blue" if marble_color == 1 else "red"
        user_choice["urn_type"] = "1"  # Known

        print(f"Random draw: {user_choice['marble_color']} marble.")
        if marble_color == 1:  # Blue marble
            window.stackedWidget.setCurrentIndex(5)  # win
            print("Navigating to Page 6 (Blue marble).")
        else:  # Red marble
            window.stackedWidget.setCurrentIndex(6)  # loss
            print("Navigating to Page 7 (Red marble).")

    # Callback for unknown urn
    def choose_unknown_urn():

        print("Unknown urn clicked!")
        if allocated_condition == "0":
            total_marbles = 2
        elif allocated_condition == "1":
            total_marbles = 10
        elif allocated_condition == "2":
            total_marbles = 100
        else:
            raise ValueError("Invalid condition.")

        blue_ratio = random.randint(0, total_marbles)
        red_ratio = total_marbles - blue_ratio
        user_choice["urn_type"] = "0"  # Unknown
        user_choice["condition"] = allocated_condition

        print(f"Random ratio: {red_ratio} red marbles, {blue_ratio} blue marbles.")

        # Draw a marble based on the ratio
        marble_color = random.choices([0, 1], weights=[red_ratio, blue_ratio])[0]
        user_choice["marble_color"] = "blue" if marble_color == 1 else "red"

        print(f"Random draw: {user_choice['marble_color']} marble.")
        if marble_color == 1:  #blue
            window.stackedWidget.setCurrentIndex(5)  # win
            print("Navigating to Page 6 (Blue marble).")
        else:  #red
            window.stackedWidget.setCurrentIndex(6)  # loss
            print("Navigating to Page 7 (Red marble).")

    # Make the QLabel clickable
    if known_in_urn_A:
        game_clickable_label(window.game_urnleft, choose_known_urn)
        game_clickable_label(window.game_urnright, choose_unknown_urn)
    else:
        game_clickable_label(window.game_urnright, choose_known_urn)
        game_clickable_label(window.game_urnleft, choose_unknown_urn)

# === lottery === #
def setup_lottery_on_load():
    # Initialize the GIF
    movie = QMovie("lottery.gif")
    window.lottery_gif.setMovie(movie)

    window.lottery_win_response.setVisible(False)
    window.lottery_lose_response.setVisible(False)

    movie.start()
    window.lottery_gif.setVisible(True)

def lottery_click_button():
    # Randomly pick a number (1, 2, or 3)
    result = random.randint(1, 3)
    print(f"Lottery result: {result}")

    if result == 1:
        # Display win response
        window.lottery_win_response.setVisible(True)
        window.lottery_lose_response.setVisible(False)
        print("Player won!")
    else:
        # Display lose response
        window.lottery_lose_response.setVisible(True)
        window.lottery_win_response.setVisible(False)
        print("Player lost.")

# === general page moving === #
def reset_scroll_area_to_top():
    for scroll_area in [
        window.Information_scrollArea,
        window.consent_scrollArea,
    ]:
        scroll_area.verticalScrollBar().setValue(0)

def move_pages():
    # Get the current page index
    current_page = window.stackedWidget.currentIndex()

    # General move pages logic
    next_page = current_page + 1

    if next_page < window.stackedWidget.count():
        window.stackedWidget.setCurrentIndex(next_page)
    else:
        window.stackedWidget.setCurrentIndex(0)  # Wrap around to the first page
        reset_scroll_area_to_top()

    if current_page == 1:  # Consent Page
        consent_valid, all_yes_selected = validate_consent_page()
        if consent_valid and all_yes_selected:
            window.stackedWidget.setCurrentIndex(2)  # Demographics page
        else:
            window.stackedWidget.setCurrentIndex(9)  # No Consent page
            end_page()

    if current_page == 5:  #game-win
        window.stackedWidget.setCurrentIndex(7) #lottery
        setup_lottery_on_load()
    elif current_page == 6 or current_page == 7: #game-lose
        window.stackedWidget.setCurrentIndex(8)
        end_page()

def end_page():
    window.Continue_button.hide()
    window.Finish_button.setVisible(True)

# === reset function call for each page that requires === #
page_reset_functions = {
    0: reset_scroll_area_to_top(),
    1: on_consent_page_load,
    2: on_demographics_page_load,
}
def handle_reset_page(index):
    reset_function = page_reset_functions.get(index)
    if reset_function:
        reset_function()

def restart():
    python = sys.executable  # Path to the Python interpreter
    os.execl(python, python, *sys.argv)

# -- consent -- #
for question in window.questions:
    for checkbox in question:
        checkbox.stateChanged.connect(validate_consent_page)
window.consent_final_checkbox.stateChanged.connect(validate_consent_page)

# -- demographics -- #
window.age_response.timeChanged.connect(validate_demographics_page)
window.sex_response.currentIndexChanged.connect(validate_demographics_page)
window.luck_response.currentIndexChanged.connect(validate_demographics_page)

window.stackedWidget.currentChanged.connect(handle_reset_page)
window.Continue_button.clicked.connect(move_pages)
window.Continue_button.clicked.connect(validate_demographics_page)
window.Continue_button.clicked.connect(define_condition_instruct_game_page)
window.Continue_button.clicked.connect(setup_game_urns)
window.Finish_button.clicked.connect(record_participant_data)
window.Finish_button.clicked.connect(restart)
window.lottery_clickme.clicked.connect(lottery_click_button)

window.show()
app.exec()
