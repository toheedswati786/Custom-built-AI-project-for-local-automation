import pyautogui

# Failsafe: move mouse to upper-left to abort
pyautogui.FAILSAFE = True

def move_mouse(x: int, y: int):
    pyautogui.moveTo(x, y, duration=0.5)
    return f"Mouse moved to {x}, {y}"

def click_mouse(button: str = "left"):
    pyautogui.click(button=button)
    return f"Mouse clicked with {button} button"

def type_text(text: str):
    pyautogui.write(text, interval=0.1)
    return f"Typed text: {text}"

def press_key(key: str):
    pyautogui.press(key)
    return f"Pressed key: {key}"
