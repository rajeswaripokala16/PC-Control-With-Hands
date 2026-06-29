import cv2
import mediapipe as mp
import pyautogui
import subprocess
import webbrowser

# Apps or URLs to open
apps = {
    "explorer": "explorer.exe",
    "chrome": r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "youtube": "https://youtube.com",
    "github": "https://github.com/rajeswaripokala16",
    "gmail": "https://mail.google.com",
    "stackoverflow": "https://stackoverflow.com"
}

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

def fingers_up(hand_landmarks):
    tips = [4, 8, 12, 16, 20]
    fingers = []
    # Thumb (compare x; works if hand oriented palm toward camera, otherwise you can adjust logic)
    fingers.append(hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0]-1].x)
    # Index, Middle, Ring, Pinky (compare y)
    for i in range(1,5):
        fingers.append(hand_landmarks.landmark[tips[i]].y < hand_landmarks.landmark[tips[i]-2].y)
    return fingers

def run_action(action):
    if action == "explorer":
        subprocess.Popen(apps["explorer"])
    elif action == "chrome":
        subprocess.Popen(apps["chrome"])
    elif action in ["youtube", "github", "gmail", "stackoverflow"]:
        webbrowser.open(apps[action])
    elif action == "minimize":
        pyautogui.hotkey('win', 'down')
    elif action == "maximize":
        pyautogui.hotkey('win', 'up')
    elif action == "desktop":
        pyautogui.hotkey('win', 'd')
    elif action == "lock":
        pyautogui.hotkey('win', 'l')
    elif action == "close_window":
        pyautogui.hotkey('alt', 'f4')
    elif action == "copy":
        pyautogui.hotkey('ctrl', 'c')
    elif action == "paste":
        pyautogui.hotkey('ctrl', 'v')
    elif action == "undo":
        pyautogui.hotkey('ctrl', 'z')
    elif action == "refresh":
        pyautogui.hotkey('f5')
    elif action == "next_tab":
        pyautogui.hotkey('ctrl', 'tab')
    elif action == "prev_tab":
        pyautogui.hotkey('ctrl', 'shift', 'tab')
    elif action == "vol_up":
        pyautogui.press('volumeup')
    elif action == "vol_down":
        pyautogui.press('volumedown')

last_gesture = ''
while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    gesture_name = ''
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = fingers_up(hand_landmarks)
            
            gesture_name = "No recognized gesture"
            # Map gestures to PC actions
            if fingers == [True, True, True, True, True]:
                gesture_name = "File Explorer"
                if last_gesture != gesture_name:
                    run_action("explorer")
            elif fingers == [False, True, True, False, False]:
                gesture_name = "Chrome"
                if last_gesture != gesture_name:
                    run_action("chrome")
            elif abs(hand_landmarks.landmark[4].x - hand_landmarks.landmark[8].x) < 0.04:
                gesture_name = "YouTube"
                if last_gesture != gesture_name:
                    run_action("youtube")
            elif fingers == [True, True, True, False, False]:
                gesture_name = "GitHub"
                if last_gesture != gesture_name:
                    run_action("github")
            elif fingers == [True, False, True, False, False]:
                gesture_name = "Gmail"
                if last_gesture != gesture_name:
                    run_action("gmail")
            elif fingers == [False, True, True, False, True]:
                gesture_name = "Stack Overflow"
                if last_gesture != gesture_name:
                    run_action("stackoverflow")
            elif fingers == [False, False, False, False, False]:
                gesture_name = "Show Desktop"
                if last_gesture != gesture_name:
                    run_action("desktop")
            elif fingers == [True, False, False, False, False]:
                gesture_name = "Volume Up"
                if last_gesture != gesture_name:
                    run_action("vol_up")
            # Add more gestures/actions here!

            last_gesture = gesture_name
            
    # Draw gesture/action overlay
    cv2.putText(img, f"Gesture: {gesture_name}", (10,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
    cv2.imshow("Finger Gesture PC Controller", img)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
