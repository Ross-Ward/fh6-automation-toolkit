# FH6 Automation Toolkit

A **Python + image recognition + input automation** visual scripting tool for FH6.  
Supports **race looping / bulk car buying / super spin / vehicle removal / module chaining / unattended farming**.

> For personal use and Python automation learning only. Do not use for commercial purposes or to disrupt game balance.  
> Any consequences arising from use of this tool (including but not limited to bans, errors, or losses) are the sole responsibility of the user.

---

## Overview

FH6 Automation Toolkit  is a desktop automation tool built around game UI recognition and flow control.  
**Image recognition** is the core decision engine, avoiding the risks of blind keypress scripting.

The tool works by:

- Screenshotting and identifying the current game state
- Dynamically checking whether the target screen has been reached
- Triggering keyboard / mouse actions
- Automatically attempting recovery if something goes wrong

Compared to traditional keypress scripts, this project offers better stability, adaptability, and control.

---

## Modules

### 1. Race Loop
- Automatically enters the menu
- Navigates to EventLab / Creative Hub
- Inputs the blueprint share code
- Matches and selects the target vehicle
- Loops race starts automatically
- Repeats for a configurable number of times

### 2. Bulk Car Buy
- Enters the car collection screen
- Locates the target brand
- Selects the specified vehicle
- Repeatedly purchases it
- Supports bulk execution for a set count

### 3. Super Spin
- Enters the buy car flow
- Locates the target vehicle
- Navigates to Upgrades / Car Mastery
- Follows a configurable skill path to spend skill points
- Ends the module automatically when skill points run out

### 4. Full Loop (AFK Farming)
Supports chaining all modules into a complete pipeline:

**Race Loop → Buy Cars → Super Spin → Reset Counters → Next Round**

Configurable options:
- Whether to continue to the next module
- Whether to loop all three modules
- Total loop count
- Effectively unlimited AFK execution

---

## Usage

### 1. Before You Start

#### Vehicle Setup
Purchase a **Subaru Impreza 22B-STi Version** for use as the racing vehicle, then:

- Tune it to **S2 900**
- Add it to your Favourites
- Do not apply any livery

#### Pre-run Checklist
- **Disable any filters or HDR settings that affect colours**
- The game must already be running
- Set the game language to **Simplified Chinese** (required for OCR targets)
- Switch your keyboard input to **English**
- Recommended in-game settings: **Auto Steering**, **Automatic Transmission**, difficulty **Unbeatable**
- Keep the game window stable and in focus
- Do not switch to other windows during execution, as it will interfere with image recognition

---

### 2. Configuring Parameters

In the main UI you can set:

- Race count
- Car buy count
- Spin count
- Blueprint share code
- Total loop count
- Whether to chain the next module
- Whether to enable the full three-module loop
- Whether to enable auto-restart
- Auto-restart command

---

### 3. Setting the Skill Path

In the Super Spin module area:

- Click the directional buttons to add steps to the skill path
- Click **Clear Matrix** to reset the path
- Blue cells represent the current skill route

---

### 4. Running a Single Module

Any module can be started independently:

- Race Loop
- Bulk Car Buy
- Super Spin

The program will begin execution from that module.

---

### 5. Running Chained Modules

If the **Continue** checkbox next to the arrow is ticked, modules chain automatically:

- Race Loop finishes → continues to Buy Cars
- Buy Cars finishes → continues to Super Spin

If **LOOP → Reset** is also ticked, all three modules will restart automatically after completing.

---

### 6. Stopping the Script

You can stop at any time by:

- Clicking the **Stop** button in the UI
- Pressing **F8** on the keyboard

On stop, the program will attempt to:
- Halt the current thread
- Release all held keys
- Restore the main UI state

---

## Image Templates

The project supports replacing key image templates. Common customisable images:

- `CCbrand.png` — Brand logo of the consumable car
- `consumablecar.png` — The consumable car used for super spin skill points
- `newCC.png` — The "new car" tagged consumable car
- `skillcar.png` — The car used for racing to earn skill points  
  > This car must be in your Favourites and the Favourites icon must be visible in the image

### Image Loading Strategy
The `images` template folder supports:

- External `images/` folder (alongside the exe) is checked first
- Falls back to the bundled internal images if no external folder exists
- On first launch, bundled images are automatically extracted to the external folder

This means you can:

- Replace templates with your own screenshots
- Fine-tune matching for different resolutions, quality settings, or UI states
- Iterate easily without rebuilding the exe

---

## Error Handling and Recovery

If any of the following occur during execution:

- Image recognition fails
- The game is on an unexpected screen
- The flow is interrupted
- The game crashes

The program will attempt to:

1. Check the game process
2. Focus the game window
3. Navigate back to freeroam / the menu
4. Resume execution from a known-good state

If auto-restart is enabled:

- The configured launch command will be used to restart the game
- The script will wait for the continue / welcome screen
- Execution will resume automatically

> Auto-recovery is not guaranteed 100% of the time, but it is significantly more robust than an unprotected keypress script.

---

## Key Features

### Python Image Recognition
This is not a simple fixed-coordinate clicker. It uses:

- `pyautogui` for screenshotting
- `opencv-python (cv2)` for template matching
- `numpy` for image array processing

The current game screen is recognised before any action is taken, giving the tool much higher adaptability than a raw script.

### Minimising Blind Input Risks
Common problems with traditional scripts:

- No page-state validation
- Mechanical keypresses regardless of what is on screen
- Any UI hang causes the script to drift completely off course

This project validates before acting:

- Is the game in freeroam?
- Has the main menu been reached?
- Was the target button found?
- Is the Upgrades page open?
- Is the Continue / Welcome / Restart screen visible?

Only when the correct state is confirmed does the next action execute.

### Multi-Layer Error Protection

#### 1. State Validation
Before critical steps, the script confirms:
- The menu was successfully entered
- The target screen was recognised
- The required image template was found
- The run is still active

#### 2. Interruption Recovery
When a module fails, the script attempts:
- Detecting whether the game process still exists
- Auto-focusing the game window
- Navigating back to the menu / freeroam
- Resuming the remaining flow from the point of failure

#### 3. Auto-Restart (Experimental)
When the game process is not detected:
- Executes a custom launch command
- Waits for the game to start
- Identifies the welcome / continue screen
- Attempts to resume execution

#### 4. Forced Key Release
On stop, all held keys are explicitly released:
- Arrow keys
- Enter / Esc / Backspace / Space
- Held W key (throttle)

This prevents "stuck key" issues after an unexpected exit.

### Unlimited AFK Farming
Think of it as a small configurable farming pipeline:

- Race first to earn credits
- Auto-buy cars
- Auto-spend mastery points for spins
- Loop into the next round

With a high enough loop count, this effectively runs unattended indefinitely.

### Customisable Skill Matrix
The Super Spin module supports a fully configurable skill-point path.  
Use the directional buttons in the UI to set:

- Up
- Down
- Left
- Right

This builds a path matrix that can be adapted for different vehicles' mastery trees.

---

## Tech Stack

- **customtkinter** — Modern desktop UI
- **opencv-python** — Template matching / image recognition
- **numpy** — Image array processing
- **pyautogui** — Screenshots and basic automation
- **pydirectinput** — Game-friendly input simulation
- **ctypes / win32gui** — Window focus, DPI handling, low-level input
- **threading** — Background task execution
- **PIL** — Image loading
- **requests** — Update version check

---

## Platform Notes

- Windows only
- Supports multi-resolution template scaling
- DPI-aware to reduce coordinate drift on high-DPI displays
- Supports minimised-window execution
- **F8** emergency stop hotkey
