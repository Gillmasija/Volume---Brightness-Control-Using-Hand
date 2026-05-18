import cv2
import mediapipe as mp
import numpy as np
import math #mathematical operations
import pyautogui #control your keyboard
import subprocess
import platform
mp_hands=mp.solutions.hands
hands=mp_hands.Hands(max_num_hands=1)
mp_draw=mp.solutions.drawing_utils
cap=cv2.VideoCapture(0)
#calculate the distance between fingers
def distance(p1,p2):
    return math.hypot(p2[0]-p1[0],p2[1]-p1[1])

def set_brightness(level):
    level = max(0, min(100, int(level)))
    try:
        import screen_brightness_control as sbc
        sbc.set_brightness(level)
    except Exception:
        if platform.system() == 'Windows':
            subprocess.run([
                'powershell',
                '-Command',
                f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})"
            ], capture_output=True)
#main loop
current_brightness = None
while True:
    success,img=cap.read()
    img=cv2.flip(img,1)
    rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    #Get the height,width of the image
    h,w,c=img.shape
    results=hands.process(rgb)
    #hand detection
    if results.multi_hand_landmarks:
        for handlms in results.multi_hand_landmarks:
            #store all the landmarks
            landmarks=[]
            #joints
            for id, lm in enumerate(handlms.landmark):
                #convert them to starting points
                x=int(lm.x*w)
                y=int(lm.y*h)
                #save each position
                landmarks.append((x,y))
            #draw the hand outline
            mp_draw.draw_landmarks(img,handlms,mp_hands.HAND_CONNECTIONS)
            #Setup the brightness control
            thumb_tip=landmarks[4]
            index_tip=landmarks[8]
            #calculate the distance between the thumb and index 
            vol_dist=distance(thumb_tip,index_tip)
            if vol_dist<40:#mute
                pyautogui.press("volumemute")
                cv2.putText(img,"MUTE",(50,50),cv2.FONT_HERSHEY_SCRIPT_COMPLEX,1,(255,255,255),3)
            #fingers apart-increase the volume
            elif vol_dist>120:
                pyautogui.press("volumeup")
                cv2.putText(img,"VOLUME UP",(50,50),cv2.FONT_HERSHEY_SCRIPT_COMPLEX,1,(255,255,255),3)
            #decrease volume
            else:
                pyautogui.press("volumedown")
                cv2.putText(img,"VOLUME DOWN",(50,50),cv2.FONT_HERSHEY_SCRIPT_COMPLEX,1,(255,255,255),3)
            #brightness control
            index_y=index_tip[1] #y position of the tip of the index finger
            if index_y < h // 3:
                brightness = 100
                label = "BRIGHTNESS HIGH"
                label_pos = (50, 50)
                color = (255, 255, 255)
            elif index_y < (2 * h) // 3:
                brightness = 50
                label = "BRIGHTNESS MEDIUM"
                label_pos = (50, 100)
                color = (200, 200, 200)
            else:
                brightness = 20
                label = "BRIGHTNESS LOW"
                label_pos = (50, 100)
                color = (200, 200, 200)
            if brightness != current_brightness:
                set_brightness(brightness)
                current_brightness = brightness
            cv2.putText(img, label, label_pos, cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    #OUTPUT
    cv2.imshow("Brightness and Volume Control",img)
    if cv2.waitKey(1) & 0XFF==ord('q'):
        break
cap.release()
cv2.destroyAllWindows()