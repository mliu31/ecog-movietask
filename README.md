# ECoG Movie Task 2.1

| Field | Details |
| --- | --- |
| Purpose | Memory-retrieval task for accelerated long-term forgetting research in epilepsy |
| Tech stack | Python, PsychoPy, pygame, pyserial, pyxid2 |
| Task | Cued recall and recognition questions about nature-documentary clips, tracking answer, confidence, reaction time, and optional ECoG/EEG sync markers |
| Created | Summer 2021 |
| Lab | Dartmouth-Hitchcock Epilepsy and Cognition Lab |
| Author | Megan Liu |
| Mentorship | Sarah Steimel, under Principal Investigator Dr. Barbara Jobst |


## What The Task Looks Like

| Start screen | Instruction screen |
| --- | --- |
| ![Start screen](docs/screenshots/screenshot-01.png) | ![Instruction screen](docs/screenshots/screenshot-02.png) |

| Practice transition | Recall practice |
| --- | --- |
| ![Practice transition screen](docs/screenshots/screenshot-03.jpeg) | ![Recall-style practice question](docs/screenshots/screenshot-04.jpeg) |

| Recognition practice | Movie-question transition |
| --- | --- |
| ![Recognition-style practice question](docs/screenshots/screenshot-05.png) | ![Movie-question transition screen](docs/screenshots/screenshot-06.png) |


## Running The Task

### Without Sync Markers

```powershell
python -m pip install psychopy pygame gTTS pyserial
python exp_wo_sync_markers.py
```

Use this for local testing or running without marker hardware.

### With Sync Markers / Device

```powershell
python -m pip install psychopy pygame gTTS pyserial
python -m pip install pyxid2
python exp.py
```

Use this for ECoG/EEG sync-marker collection. In the startup dialog, set `programTest` to `False` only when the marker device is connected and configured.

### Startup Dialog

- `subjectID`: Participant ID.
- `trialNumber`: Trial number, from 1 to 5.
- `programTest`: Only in `exp.py`; set to `True` when testing without sync hardware.


## How It Works

Runtime flow:

1. PsychoPy opens an `ECOG Memory Task` dialog.
2. The experimenter enters `subjectID`, `trialNumber`, and, for `exp.py`, `programTest`.
3. The task creates `outputs/subj<subjectID>_trial<trialNumber>_<date>.csv`.
4. The task loads `data/subjects.json` and `data/questions.json`.
5. The task prevents duplicate completed trials and warns about skipped prior trials.
6. The participant completes start, instruction, practice, and movie-question screens.
7. The task writes each response to CSV and saves updated subject state.

Current task constants:

```python
TRIALS = 5
TOTAL_QUESTIONS = 105
QUES_CATEGORIES_AMT = 3
```

Question bank:

- 105 total questions.
- 7 movie parts with 15 questions each.
- 35 `episodic`, 35 `verbal`, and 35 `visual` questions.
- 21 questions per trial.
- Recall and recognition are randomly assigned, capped at 11 of one type and 10 of the other.

## Files

```text
.
|-- exp.py                  - PsychoPy task with sync-marker support
|-- exp_wo_sync_markers.py  - PsychoPy task without marker hardware
|-- task_instructions.mp3   - Audio instructions used by the task
|-- data/
|   |-- questions.json      - Question bank, answer options, categories, cues, IDs
|   |-- subjects.json       - Subject trial state and qAsked tracking
|   `-- lastParams.pickle   - Last PsychoPy dialog defaults
|-- docs/screenshots/       - README screenshots
|-- img/                    - Visual cue images
`-- outputs/                - Generated CSV response files
```

## Output

CSV files are written as:

```text
outputs/subj<subjectID>_trial<trialNumber>_<date>.csv
```

Columns:

```text
qID, q, qMemType, qCategory, likert, answer, rt
```

- `qID`: Question ID.
- `q`: Question text.
- `qMemType`: `recall` or `recognition`.
- `qCategory`: `episodic`, `verbal`, or `visual`.
- `likert`: 1-7 confidence rating, or 0 for `Don't know`.
- `answer`: Typed answer, selected option number, or 0 for `Don't know`.
- `rt`: Reaction time in seconds.

`data/subjects.json` stores each subject's `trial1` through `trial5` completion flags plus `qAsked`.

## Research Context

The project studied long-term memory impairment in epilepsy, especially accelerated long-term forgetting (ALF). ALF refers to a pattern where initial learning can look relatively intact, but memory decays faster than expected over longer delays.

The task also supports analysis of interictal epileptiform discharges (IEDs), brief abnormal neural events that can disrupt cognition. By pairing behavioral retrieval data with timing markers, the study can ask whether IEDs around encoding or retrieval are associated with lower accuracy, lower confidence, or slower responses.

Design details:

- Cued recall: image cue, question, typed answer, confidence slider.
- Cued recognition: image cue, question, two answer choices, confidence slider.
- Recall and recognition are both included because recall can be more sensitive to forgetting, while recognition can capture memory when free recall fails.
- Confidence is recorded because subjective certainty can diverge from objective accuracy, including false familiarity.
- Reaction time is recorded as an additional behavioral measure of retrieval difficulty.
- Delay schedules considered during design included immediate/24/48/72/96 hours, 15 minutes/3 hours/24/48/72 hours, and 30 minutes/3 hours/24/48/72/168 hours.
- The root scripts implement 5 trials; use the script constants and study protocol as the authority for actual collection.

## Sync Markers

`exp.py` is the hardware-sync version. In non-test mode it imports `pyxid2`, opens serial device `/dev/cu.usbserial-A900a32n`, and uses the first XID device. Recall questions send one marker at onset; recognition questions send two short onset markers.

Use `exp_wo_sync_markers.py` for development or runs without external marker hardware.

## Caveats

- `exp.py` opens PsychoPy on `screen=1`; change to `screen=0` for a single-monitor setup.
- `exp.py` hard-codes Mac-style serial path `/dev/cu.usbserial-A900a32n`.
- `save_json()` relies on the global `subj` variable assigned in `__main__`.
- Category balancing and repeated-question avoidance should be reviewed before new data collection because category counters are not incremented in the current root scripts.
- The output CSV is opened before subject/trial validation finishes, so invalid or duplicate trials may leave partial files.
- Do not commit or share real participant data unless approved and de-identified.
