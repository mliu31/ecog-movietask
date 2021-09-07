import json
import os
import random
import pygame
import serial
from gtts import gTTS
from psychopy import core, visual, gui, data, event
from psychopy.tools.filetools import fromFile, toFile
from time import sleep

"""
memory retrieval portion of movie task 2.1 
Epilepsy and Cognition Lab at Dartmouth-Hitchcock  
@author Megan Liu 
@date Summer 2021 
"""

# add other functionalities?
# delete subj
# clear subjects.json
# push to gh
# stats on gathered data

TRIALS = 5
TOTAL_QUESTIONS = 105
QUES_CATEGORIES_AMT = 3


def setup():
    # imports info from last exp run ("try" block) unless pgm hasn't been run before
    # "except" block contains default data
    try:
        exp_info = fromFile('data/lastParams.pickle')
    except FileNotFoundError:
        exp_info = {'subjectID': "1", 'trialNumber': 1, 'programTest': False}
    exp_info['dateStr'] = data.getDateStr()  # curr time

    # dialog box for user to change exp metadata
    dlg = gui.DlgFromDict(exp_info, title='ECOG Memory Task', fixed=['dateStr'])
    if dlg.OK:
        toFile('data/lastParams.pickle', exp_info)
    else:
        core.quit()

    # create output file (for each trial for each subject -- 5 csv files for each subj)
    file_name = "subj" + exp_info['subjectID'] + "_trial" + str(exp_info['trialNumber']) + "_" + exp_info['dateStr']
    data_file = open('outputs/' + file_name + '.csv', 'w', encoding='windows-1252')
    data_file.write('qID, q, qMemType, qCategory, likert, answer, rt\n')

    # open subject and question files
    with open('data/subjects.json', encoding="utf-8") as subj_file:
        subjects = json.load(subj_file)
    with open('data/questions.json', encoding="utf-8") as ques_file:
        questions = json.load(ques_file)

    return subjects, questions, exp_info, data_file


def handle_subj(subjects, exp_info):
    if exp_info['subjectID'] not in subjects:
        subjects[exp_info['subjectID']] = {"trial1": False,
                                           "trial2": False,
                                           "trial3": False,
                                           "trial4": False,
                                           "trial5": False,
                                           "qAsked": []
                                           }

    inputted_trial = "trial" + str(exp_info['trialNumber'])

    # user didn't input trial/subject ID number
    if not exp_info['trialNumber'] or not exp_info['subjectID']:
        print("ERROR: Please input a user/trial number ")
        core.quit()
    # prevent trial num outside accepted range
    if exp_info['trialNumber'] not in range(1, TRIALS + 1):
        print("ERROR: The inputted trial number is not within the range of 1 to " + str(TRIALS) + " trials. ")
        core.quit()
    # prevent overwriting prev subj data
    if subjects[exp_info['subjectID']][inputted_trial]:
        print("ERROR: Subject " + exp_info['subjectID'] + " already finished trial " +
              str(exp_info['trialNumber']) + ".")
        core.quit()
    # warn user to go in order for trial numbering
    for i in range(1, exp_info['trialNumber']):
        if not subjects[exp_info['subjectID']]["trial" + str(i)]:
            print("WARNING: Subject " + str(exp_info['subjectID']) + " has not completed trial " + str(i) +
                  ". Remember to go in order for trial numbering.")

    subjects[exp_info['subjectID']][inputted_trial] = True
    save_json()


def experiment(questions, subjects, exp_info, data_file):
    mywin = visual.Window(screen=1, allowGUI=False, units="norm", fullscr=True)
    mymouse = event.Mouse()

    start_page(mywin, mymouse)

    instructions_page(mywin, mymouse)

    practice(mywin, mymouse, data_file)

    ask_questions(mywin, mymouse, questions, subjects, exp_info, data_file)

    end_page(mywin)

    data_file.close()
    mywin.close()
    core.quit()


def start_page(win, mouse):
    start_button = visual.ButtonStim(win, text="Start", fillColor="lightgrey", font="Calibri", bold=False,
                                     color="black", size=(0.17, 0.17), padding=.03)
    start_button.draw()
    win.flip()

    while True:
        if mouse.isPressedIn(start_button, buttons=[0]):
            break
        end_if_escape_pressed()


def instructions_page(mywin, mymouse):
    title = visual.TextStim(mywin, pos=[0, +0.5], text='Instructions', bold=True, color="black", font="Calibri")
    instr_text = "You will now answer a series of questions about the movie. Each question will be presented with a " \
                 "frame from the movie to refresh your memory. \n\nIf there's a textbox and you know the answer to a " \
                 "question, type your answer in the textbox and rate your confidence in your selection on the scale " \
                 "provided. Then press the \"Submit\" button. \n\nIf there are options provided and you know the " \
                 "answer, click your answer and rate your confidence in your selection on the scale provided. Then " \
                 "press the \"Submit\" button.\n\nIf you don't know the answer, click the \"Don't know\" button. " \
                 "\n\nIf you have any questions about these instructions, please ask the experimenter now. "

    paragraph = visual.TextStim(mywin, pos=[0, 0], text=instr_text, height=0.04, color="black", font="Calibri")

    next_step = visual.TextStim(mywin, pos=[0, -0.45], text='Now press any key to continue.', color="black", bold=True,
                                height=0.045, font="Calibri")
    replay_audio_button = visual.ButtonStim(mywin, text="Replay Audio", fillColor="lightgrey", bold=False,
                                            font="Calibri", color="black", pos=[0, -0.6], size=(0.16, 0.08),
                                            letterHeight=0.04)

    title.draw()
    paragraph.draw()
    next_step.draw()
    replay_audio_button.draw()
    mywin.flip()

    if not os.path.isfile('task_instructions.mp3'):
        myobj = gTTS(text=instr_text, lang='en', slow=False)
        myobj.save("task_instructions.mp3")

    # play instructions speech to text
    play_instr_audio()

    while True:
        if len(event.getKeys()) > 0:  # pressed any key to continue
            break
        end_if_escape_pressed()
        if mymouse.isPressedIn(replay_audio_button, buttons=[0]):  # pressed "Replay Audio" button
            play_instr_audio()
            mymouse = event.Mouse()  # need to reset the mymouse.isPressed()--looking for a cleaner soln
    stop_instr_audio()


def practice(mywin, mymouse, data_file):
    prac_instr(mywin)
    prac_recall(mywin, mymouse, data_file)
    prac_recognition(mywin, mymouse, data_file)


def prac_instr(mywin):
    prac_instructions = visual.TextStim(mywin, pos=[0, 0.05],
                                        text="The next two questions are samples to familiarize you with the question "
                                             "format.", height=0.04, color="black", font="Calibri")
    prac_instr_next = visual.TextStim(mywin, pos=[0, -0.05], text="Press any key to continue.", height=0.04,
                                      color="black", font="Calibri", bold=True)

    prac_instructions.draw()
    prac_instr_next.draw()
    mywin.flip()
    event.waitKeys()


def prac_recall(mywin, mymouse, data_file):
    # Q: What is the capital of Missouri?
    # A: Jefferson City
    # img src: pixabay
    ques = {"question": "What is the capital of Missouri?", "file": "/img/missouri1.jpg", "type": 'practice', "id": -1}
    stim_tracker = None
    display_recall_ques(mywin, mymouse, data_file, ques, stim_tracker)


def prac_recognition(mywin, mymouse, data_file):
    # How many hours a day does a panda spend eating?
    # option 1: 8 hours
    # option 2: 12 hours (correct answer)
    # img src: pexels
    ques = {"question": "How many hours a day does a panda spend eating?", "file": "/img/panda.jpg", "type": 'practice',
            "id": -1, 'option1': "8 hours", "option2": "12 hours"}
    stim_tracker = None
    display_recog_ques(mywin, mymouse, data_file, ques, stim_tracker)


def display_recall_ques(mywin, mymouse, data_file, ques, stim_tracker):
    ques_text = ques['question']
    ques_img_path = ques['file'][1:]
    ques_category = ques['type']
    ques_id = ques['id']

    img_stim = visual.ImageStim(mywin, image=ques_img_path, size=0.6, pos=[0, 0.5])
    recall_prac_ques = visual.TextStim(mywin, pos=[0, 0.05], text=ques_text, color="black",
                                       font="calibri", height=0.07)
    answer_box = visual.Rect(mywin, width=0.6, height=0.1, fillColor='white', lineColor='black', pos=[0, -0.1])
    likert = visual.Slider(mywin, ticks=(1, 2, 3, 4, 5, 6, 7),
                           labels=('1\nCompletely\nGuessing', '2', '3', '4', '5', '6', '7\nExtremely\nConfident\n'),
                           size=(0.6, 0.05), pos=(0, -0.3), style='rating', font='Calibri', color='black',
                           borderColor='black', fillColor='red', granularity=1)
    submit_button = visual.ButtonStim(mywin, text="Submit", fillColor="lightgrey", font="Calibri", bold=False,
                                      color="black", pos=[0, -0.5], letterHeight=0.045, size=(0.12, 0.09))
    dont_know_button = visual.ButtonStim(mywin, text="Don't know", fillColor="lightgrey", font="Calibri", bold=False,
                                         color="black", size=(0.13, 0.07), pos=[0, -0.75], letterHeight=0.035)

    txt_inpt, likert_choice, rt = record_text_input(mywin, mymouse, stim_tracker, likert, submit_button,
                                                    dont_know_button, recall_prac_ques, img_stim, answer_box)

    if ques_category != "practice":
        data_file.write(f"{ques_id}, '''{ques_text}''', recall, {ques_category}, {likert_choice}, {txt_inpt}, {rt}\n")


def display_recog_ques(mywin, mymouse, data_file, ques, stim_tracker):
    ques_text = ques['question']
    ques_img_path = ques['file'][1:]
    ques_category = ques['type']
    ques_id = ques['id']
    opt1 = ques['option1']
    opt2 = ques['option2']

    img_stim = visual.ImageStim(mywin, image=ques_img_path, size=0.6, pos=[0, 0.5])
    recog_prac_ques = visual.TextStim(mywin, pos=[0, 0.05], text=ques_text,
                                      color="black", font="Calibri", height=0.07)
    option1 = visual.ButtonStim(mywin, text=opt1, fillColor="lightgrey", bold=False,
                                font="Calibri", color="black", pos=[-0.2, -0.08], size=(0.3, None),
                                letterHeight=0.025, units="height")
    option2 = visual.ButtonStim(mywin, text=opt2, fillColor="lightgrey", bold=False,
                                font="Calibri", color="black", pos=[0.2, -0.08], size=(0.3, None),
                                letterHeight=0.025, units="height")
    likert = visual.Slider(mywin, ticks=(1, 2, 3, 4, 5, 6, 7),
                           labels=('1\nCompletely\nGuessing', '2', '3', '4', '5', '6', '7\nExtremely\nConfident\n'),
                           size=(0.6, 0.05), pos=(0, -0.4), style='rating', font='Calibri', color='black',
                           borderColor='black', fillColor='red', granularity=1)
    submit_button = visual.ButtonStim(mywin, text="Submit", fillColor="lightgrey", font="Calibri", bold=False,
                                      color="black", size=(None, None), pos=[0, -0.4], letterHeight=0.025,
                                      units="height")

    choice, mymouse, likert_choice, rt = record_choice_input(mywin, mymouse, stim_tracker, likert, submit_button,
                                                             option1, option2,
                                                             img_stim, recog_prac_ques)

    if ques_category != "practice":
        data_file.write(
            f"{ques_id}, '''{ques_text}''', recognition, {ques_category}, {likert_choice}, {choice}, {rt}\n")


def ask_questions(mywin, mymouse, questions, subjects, exp_info, data_file):
    task_instr = visual.TextStim(mywin, pos=[0, 0.05],
                                 text="You will now answer questions related to the movie.", height=0.05, color="black",
                                 font="Calibri")
    task_instr_next = visual.TextStim(mywin, pos=[0, -0.05], text="Press any key to continue.", height=0.05,
                                      color="black", font="Calibri", bold=True)

    task_instr.draw()
    task_instr_next.draw()
    mywin.flip()
    event.waitKeys()

    # create stim tracker if not testing
    stim_tracker = None
    if not exp_info['programTest']:
        import pyxid2 as pyxid
        ss = serial.Serial('/dev/cu.usbserial-A900a32n')
        stim_tracker = pyxid.get_xid_devices()[0]

    #  question category counters (max 7)
    episodic_count = 0
    verbal_count = 0
    visual_count = 0

    # question memory type counters (max 11)
    recall_count = 0
    recog_count = 0

    for i in range(1, int(TOTAL_QUESTIONS / TRIALS) + 1):
        curr_subj_id = exp_info['subjectID']

        # choose random question
        rand_ques_index = random.randint(0, 104)
        ques = questions[rand_ques_index]
        while unacceptable_ques_category(ques, episodic_count, verbal_count, visual_count, subjects[curr_subj_id]):
            rand_ques_index = random.randint(0, 104)
            ques = questions[rand_ques_index]

        # add curr question to subject's already asked list
        q_id = ques['id']
        q_asked = subjects[curr_subj_id]['qAsked']
        q_asked.append(q_id)

        # choose memory type (recall/recognition)
        rand_ques_mem_type_choice = random.randint(1, 2)
        while unacceptable_mem_type(rand_ques_mem_type_choice, recall_count, recog_count):
            rand_ques_mem_type_choice = random.randint(1, 2)

        if rand_ques_mem_type_choice == 1:
            recall_count += 1
            display_recall_ques(mywin, mymouse, data_file, ques, stim_tracker)
        elif rand_ques_mem_type_choice == 2:
            recog_count += 1
            display_recog_ques(mywin, mymouse, data_file, ques, stim_tracker)
        core.wait(0.5)
    save_json()


def end_page(mywin):
    ending_msg = visual.TextStim(mywin, pos=[0, 0.05],
                                 text="You have finished the task. Thank you!", height=0.05, color="black",
                                 font="Calibri")
    ending_instr = visual.TextStim(mywin, pos=[0, -0.05], text="Press any key to close the window.", height=0.05,
                                   color="black", font="Calibri", bold=True)

    ending_msg.draw()
    ending_instr.draw()
    mywin.flip()
    event.waitKeys()


# helper functions

def save_json():
    with open('data/subjects.json', 'w') as out_file:
        json.dump(subj, out_file)


def end_if_escape_pressed():
    if "escape" in event.getKeys():
        core.quit()


def play_instr_audio():
    pygame.mixer.init()
    pygame.mixer.music.load('task_instructions.mp3')
    pygame.mixer.music.play()


def stop_instr_audio():
    pygame.mixer.quit()


def autodraw(stim_list):
    for stim in stim_list:
        stim.autoDraw = True


def stop_autodraw(stim_list):
    for stim in stim_list:
        stim.autoDraw = False


def unacceptable_mem_type(rand_ques_mem_type_choice, recall_count, recog_count):
    if rand_ques_mem_type_choice == 1:  # recall
        if recall_count < 11:
            return False
    if rand_ques_mem_type_choice == 2:  # recog
        if recog_count < 11:
            return False
    return True


def unacceptable_ques_category(ques, episodic_count, verbal_count, visual_count, subjects):
    # each question category count doesn't exceed 7
    if ques['type'] == 'episodic':
        if episodic_count < 7:
            return False
    elif ques['type'] == 'verbal':
        if verbal_count < 7:
            return False
    elif ques['type'] == 'visual':
        if visual_count < 7:
            return False

    # not a repeat question
    if ques['id'] not in subjects['qAsked']:
        return False
    return True


def record_text_input(mywin, mouse, stim_tracker, likert, submit, dont_know, *args):
    text_input = visual.TextStim(win=mywin, name='text_input', font='Calibri', pos=[0, -0.1], height=0.04,
                                 wrapWidth=None, ori=0, color='black', colorSpace='rgb', opacity=1, depth=-1.0)
    remind_full_ans = visual.TextStim(win=mywin, text="Please type an answer and provide the rating of your confidence",
                                      name='text_input', font='Calibri', pos=[0, -0.9], height=0.04, bold=True,
                                      wrapWidth=None, ori=0, color='black', colorSpace='rgb', opacity=1, depth=-1.0)
    text_input.text = ''
    dynamic_stim = [text_input, likert, submit, dont_know]

    args = list(args)
    args.extend(dynamic_stim)
    autodraw(args)  # need to use .autoDraw, otherwise user input lags

    modify = False  # for uppercase text input

    mywin.flip()
    timer = core.Clock()  # start timer for reaction time
    if not exp_meta['programTest']:  # not a test, add sync markers
        stim_tracker.activate_line(1)

    while True:
        keys = event.getKeys()
        if mouse.isPressedIn(submit, buttons=[0]) and likert.getRating() is not None and len(text_input.text) > 0:
            break
        if mouse.isPressedIn(submit, buttons=[0]) and (likert.getRating() is None or len(text_input.text) == 0):
            args.append(remind_full_ans)
            autodraw([remind_full_ans])
        if mouse.isPressedIn(dont_know, buttons=[0]):
            stop_autodraw(args)
            rt = timer.getTime()
            return 0, 0, rt  # option 0, likert 0 (user doesn't know)
        if len(keys):
            if 'space' in keys:
                text_input.text = text_input.text + ' '
            elif 'backspace' in keys:
                text_input.text = text_input.text[:-1]
            elif 'lshift' in keys or 'rshift' in keys:
                modify = True
            elif 'escape' in keys:
                core.quit()
            else:
                if modify:
                    text_input.text += keys[0].upper()
                    modify = False
                else:
                    text_input.text += keys[0]
        mywin.flip()

    rt = timer.getTime()
    stop_autodraw(args)
    return text_input.text, likert.getRating(), rt


def record_choice_input(mywin, mouse, stim_tracker, likert, submit, opt1, opt2, *args):
    remind_full_ans = visual.TextStim(win=mywin, text="Please type an answer and provide the rating of your confidence",
                                      name='text_input', font='Calibri', pos=[0, -0.9], height=0.04, bold=True,
                                      wrapWidth=None, ori=0, color='black', colorSpace='rgb', opacity=1, depth=-1.0)

    dynamic_stim = [submit, likert, opt1, opt2]

    args = list(args)
    args.extend(dynamic_stim)
    autodraw(args)  # need to use .autoDraw (instead of .draw()), otherwise user input lags

    choice = None

    mywin.flip()
    timer = core.Clock()  # start timer for reaction time
    if not exp_meta['programTest']:  # not a test, add sync markers
        for i in range(2):
            stim_tracker.activate_line(1)
            sleep(0.002)  # Assuming a spike is 1 millisecond long, we sleep 2ms.

    while True:
        if mouse.isPressedIn(opt1, buttons=[0]):
            mouse = event.Mouse()  # need to reset the mouse.isPressed()--looking for a cleaner solution
            choice = 1
            opt1.fillColor = "yellow"
            opt2.fillColor = "lightgrey"
        if mouse.isPressedIn(opt2, buttons=[0]):
            mouse = event.Mouse()  # need to reset the mouse.isPressed()--looking for a cleaner solution
            choice = 2
            opt1.fillColor = "lightgrey"
            opt2.fillColor = "yellow"
        if mouse.isPressedIn(submit, buttons=[0]) and choice is not None and likert.getRating():
            break
        if mouse.isPressedIn(submit, buttons=[0]) and (likert.getRating() is None or choice is None):
            args.append(remind_full_ans)
            autodraw([remind_full_ans])
        end_if_escape_pressed()
        mywin.flip()
    rt = timer.getTime()
    stop_autodraw(args)
    return choice, mouse, likert.getRating(), rt


if __name__ == '__main__':
    subj, question, exp_meta, output_file = setup()
    handle_subj(subj, exp_meta)
    experiment(question, subj, exp_meta, output_file)
