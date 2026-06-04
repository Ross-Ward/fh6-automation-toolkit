import sys
import os
# ====== ã€ OMP ã€‘ ======
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
# =======================================
import json
import time
import shutil
import ctypes
import subprocess
import webbrowser

# ã€ã€‘ï¼š UI  DPI 
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Win 8.1+
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()  # Win Vista+
    except Exception:
        pass

import customtkinter as ctk
ctk.deactivate_automatic_dpi_awareness()
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)
import cv2
import numpy as np
import pyautogui
import pydirectinput
import requests
from pynput import keyboard
from PIL import Image, ImageGrab
import win32gui
import pickle
import threading
import difflib


# ==========================================
# ---  ---
# assets: ï¼Œ
# images:  exeï¼Œ images ï¼› images
# ==========================================
def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_internal_dir():
    if hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return get_app_dir()


APP_DIR = get_app_dir()
INTERNAL_DIR = get_internal_dir()
# ã€ config ã€‘
CONFIG_DIR = os.path.join(APP_DIR, "config")
USER_CONFIG_FILE = os.path.join(APP_DIR, "config.json")      # <---  config.json
SYSTEM_OCR_FILE = os.path.join(CONFIG_DIR, "ocr_targets.json")
LOG_FILE = os.path.join(APP_DIR, "bot_log.txt")
#  OCR 
CACHE_DIR = os.path.join(APP_DIR, "cache")
OCR_MODELS_DIR = os.path.join(APP_DIR, "ocr_models")
TEMPLATE_CACHE_FILE = os.path.join(CACHE_DIR, "template_cache.pkl")
TEMPLATE_META_FILE = os.path.join(CACHE_DIR, "template_meta.json")
CURRENT_VERSION = "1.1.4"
def auto_extract_configs():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    
    # ====== ã€ï¼šï¼Œ bot_configã€‘ ======
    old_configs = [
        os.path.join(APP_DIR, "bot_config.json"),
        os.path.join(APP_DIR, "bot-config.json"),
        os.path.join(CONFIG_DIR, "bot-config.json"),
        os.path.join(CONFIG_DIR, "bot_config.json"),
        os.path.join(CONFIG_DIR, "config.json")  # <--  config ï¼Œ
    ]
    for old_path in old_configs:
        if os.path.exists(old_path):
            try:
                #  config.json ï¼Œ
                if not os.path.exists(USER_CONFIG_FILE):
                    shutil.move(old_path, USER_CONFIG_FILE)
                else:
                    # ï¼Œï¼Œ
                    os.remove(old_path)
            except Exception:
                pass
    # ====================================================================

    int_config_dir = os.path.join(INTERNAL_DIR, "assets", "config")
    
    #  ocr_targets
    int_ocr = os.path.join(int_config_dir, "ocr_targets.json")
    if os.path.exists(int_ocr) and not os.path.exists(SYSTEM_OCR_FILE):
        try: shutil.copy2(int_ocr, SYSTEM_OCR_FILE)
        except Exception: pass
        
    #  example  config.json
    int_example = os.path.join(int_config_dir, "config-example.json")
    example_dest = os.path.join(CONFIG_DIR, "config-example.json")
    if os.path.exists(int_example):
        try:
            if not os.path.exists(example_dest):
                shutil.copy2(int_example, example_dest)
            #  config.json ï¼ˆï¼‰ï¼Œ
            if not os.path.exists(USER_CONFIG_FILE):
                shutil.copy2(int_example, USER_CONFIG_FILE)
        except Exception: pass
def auto_extract_images(folder_name="images"):
    internal_dir = os.path.join(INTERNAL_DIR, folder_name)
    external_dir = os.path.join(APP_DIR, folder_name)

    if not os.path.isdir(internal_dir):
        print(f"[auto_extract_images] Internal directory not found: {internal_dir}")
        return

    try:
        os.makedirs(external_dir, exist_ok=True)

        for root, dirs, files in os.walk(internal_dir):
            rel_path = os.path.relpath(root, internal_dir)
            target_root = external_dir if rel_path == "." else os.path.join(external_dir, rel_path)
            os.makedirs(target_root, exist_ok=True)

            for file in files:
                src_file = os.path.join(root, file)
                dst_file = os.path.join(target_root, file)

                # ï¼Œ
                if not os.path.exists(dst_file):
                    shutil.copy2(src_file, dst_file)

    except Exception as e:
        print(f"[auto_extract_images] Failed to extract images: {e}")

#  OCR 
def auto_extract_ocr_models():
    internal_dir = os.path.join(INTERNAL_DIR, "assets", "ocr_models")
    external_dir = OCR_MODELS_DIR

    if not os.path.isdir(internal_dir):
        return

    try:
        os.makedirs(external_dir, exist_ok=True)
        for root, dirs, files in os.walk(internal_dir):
            rel_path = os.path.relpath(root, internal_dir)
            target_root = external_dir if rel_path == "." else os.path.join(external_dir, rel_path)
            os.makedirs(target_root, exist_ok=True)

            for file in files:
                src_file = os.path.join(root, file)
                dst_file = os.path.join(target_root, file)

                if not os.path.exists(dst_file):
                    shutil.copy2(src_file, dst_file)
    except Exception as e:
        print(f"[auto_extract_ocr_models]  ocr_models : {e}")


def get_img_path(filename):
    basename = os.path.basename(filename)

    #  imagesï¼ˆï¼‰
    ext_path = os.path.join(APP_DIR, "images", basename)
    if os.path.exists(ext_path):
        return ext_path

    #  images
    int_path = os.path.join(INTERNAL_DIR, "images", basename)
    if os.path.exists(int_path):
        return int_path

    return filename


def get_asset_path(*parts):
    """
    assets ï¼š
    - ï¼š_MEIPASS/assets
    - ï¼š/assets
    """
    asset_path = os.path.join(INTERNAL_DIR, "assets", *parts)
    if os.path.exists(asset_path):
        return asset_path

    dev_asset_path = os.path.join(get_app_dir(), "assets", *parts)
    if os.path.exists(dev_asset_path):
        return dev_asset_path

    return None


def parse_version(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0, 0, 0)

# ==========================================
# --- Ctypes  ---
# ==========================================
SendInput = ctypes.windll.user32.SendInput
PUL = ctypes.POINTER(ctypes.c_ulong)


class KeyBdInput(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class HardwareInput(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_short),
        ("wParamH", ctypes.c_ushort),
    ]


class MouseInput(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class Input_I(ctypes.Union):
    _fields_ = [
        ("ki", KeyBdInput),
        ("mi", MouseInput),
        ("hi", HardwareInput),
    ]


class Input(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("ii", Input_I),
    ]


# ---  (Scan Codes)  0-9 ---
DIK_CODES = {
    # control
    "esc": (0x01, False),
    "enter": (0x1C, False),
    "space": (0x39, False),
    "backspace": (0x0E, False),
    "tab": (0x0F, False),
    "lshift": (0x2A, False),
    "rshift": (0x36, False),
    "lctrl": (0x1D, False),
    "rctrl": (0x1D, True),
    "lalt": (0x38, False),
    "ralt": (0x38, True),
    "capslock": (0x3A, False),

    # letters
    "a": (0x1E, False),
    "b": (0x30, False),
    "c": (0x2E, False),
    "d": (0x20, False),
    "e": (0x12, False),
    "f": (0x21, False),
    "g": (0x22, False),
    "h": (0x23, False),
    "i": (0x17, False),
    "j": (0x24, False),
    "k": (0x25, False),
    "l": (0x26, False),
    "m": (0x32, False),
    "n": (0x31, False),
    "o": (0x18, False),
    "p": (0x19, False),
    "q": (0x10, False),
    "r": (0x13, False),
    "s": (0x1F, False),
    "t": (0x14, False),
    "u": (0x16, False),
    "v": (0x2F, False),
    "w": (0x11, False),
    "x": (0x2D, False),
    "y": (0x15, False),
    "z": (0x2C, False),

    # number row
    "1": (0x02, False),
    "2": (0x03, False),
    "3": (0x04, False),
    "4": (0x05, False),
    "5": (0x06, False),
    "6": (0x07, False),
    "7": (0x08, False),
    "8": (0x09, False),
    "9": (0x0A, False),
    "0": (0x0B, False),

    # arrows / navigation
    "up": (0xC8, True),
    "down": (0xD0, True),
    "left": (0xCB, True),
    "right": (0xCD, True),
    "pageup": (0xC9, True),
    "pagedown": (0xD1, True),
    "home": (0xC7, True),
    "end": (0xCF, True),
    "insert": (0xD2, True),
    "delete": (0xD3, True),

    # function keys
    "f1": (0x3B, False),
    "f2": (0x3C, False),
    "f3": (0x3D, False),
    "f4": (0x3E, False),
    "f5": (0x3F, False),
    "f6": (0x40, False),
    "f7": (0x41, False),
    "f8": (0x42, False),
    "f9": (0x43, False),
    "f10": (0x44, False),
    "f11": (0x57, False),
    "f12": (0x58, False),
}

# ---  ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")
MATCH_THRESHOLD = 0.8
pyautogui.FAILSAFE = False


class FH_UltimateBot(ctk.CTk):
    def __init__(self):
        super().__init__()
        #
        self.title(f"FH6 Automation Toolkit v{CURRENT_VERSION}")
        self.geometry("1800x800")
        #self.minsize(980, 560)
        self.attributes("-topmost", False)
        self.attributes("-alpha", 0.98)
        self.resizable(False, False)

        try:
            icon_path = get_asset_path("icon.ico")
            if icon_path:
                self.iconbitmap(icon_path)
        except Exception:
            pass

        self.is_running = False
        self.current_thread = None

        self.race_counter = 0
        self.car_counter = 0
        self.cj_counter = 0
        self.sc_count = 0
        self.global_loop_current = 0

        self.template_cache = {}
        self.scaled_template_cache = {}
        self.file_template_cache = {}
        self.last_positions = {}
        self.support_win = None
        self.edge_template_cache = {}
        self.scaled_edge_template_cache = {}

        self.init_regions()
        
        # ã€ã€‘ï¼šIO/ï¼Œ
        # 
        def background_init():
            auto_extract_images()
            auto_extract_ocr_models()
            self.prepare_template_cache()
            #self.use_ocr = self.config.get("use_ocr", True)
            #if self.use_ocr:
            #    self.init_ocr_engine()
        threading.Thread(target=background_init, daemon=True).start()
        
        #
        auto_extract_configs()  
        self.load_config()
        self.load_ocr_targets()  
        self.setup_ui()
        self.start_hotkey_listener()
        self.update_skill_grid()
        self.center_window()
        
        self.use_ocr = False  # ã€OCR ã€‘True ï¼ŒFalse 
        

        self.debug_mode = False          # ï¼šï¼Œ
        self.debug_draw = True           # 
        self.debug_last_frame = None     # 
        self.debug_last_boxes = []  
        # OCR ï¼ˆï¼‰
        self.ocr_cache = {}       # : {"": (, )}
        self.ocr_cache_ttl = 0.5  # ï¼š0.5
        self.log("Disclaimer: For personal use and Python automation learning only. Do not use for commercial gain or to disrupt game balance. Any resulting account bans or losses are the user's own responsibility.")
        self.log("Do not run the tool from a directory path containing non-ASCII characters.")
        self.log("Default race car: [Subaru Impreza 22B-STi Version] [Tune: S2 900] [Default livery] [Favourited]")
        self.log("Switch your keyboard to English before starting.")
        self.log("ã€ã€‘ã€ã€‘ï¼Œã€ã€‘")
        self.log("Image recognition drives most decisions to minimise blind-operation risk, but it cannot be fully eliminated. Please prepare accordingly.")

    # ==========================================
    # --- UI  ---
    # ==========================================
    def ui_call(self, func, *args, **kwargs):
        try:
            self.after(0, lambda: func(*args, **kwargs))
        except Exception:
            pass

    def center_window(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        gx, gy, gw, gh = self.regions["full_screen"]
        x = gx + (gw - w) // 2
        y = gy + (gh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
    def sync_buy_to_sell(self, event=None):
        try:
            val = "".join(c for c in self.entry_car.get() if c.isdigit())
            if val == "":
                val = "0"
            self.entry_sc.delete(0, "end")
            self.entry_sc.insert(0, val)
        except Exception:
            pass

    def normalize_step_entry(self, entry_widget, default_value):
        try:
            v = "".join(c for c in entry_widget.get() if c.isdigit())
            if v == "":
                v = str(default_value)
            iv = int(v)
            if iv < 1:
                iv = 1
            if iv > 4:
                iv = 4
            entry_widget.delete(0, "end")
            entry_widget.insert(0, str(iv))
        except Exception:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, str(default_value))
    # ==========================================
    # ---  Region ---
    # ==========================================
    def init_regions(self):
        sw, sh = pyautogui.size()
        self.update_regions_by_window(0, 0, sw, sh)

    def update_regions_by_window(self, x, y, w, h):
        self.regions = {
            "full_screen": (x, y, w, h),
            "top_left": (x, y, w // 2, h // 2),
            "top_right": (x + w // 2, y, w // 2, h // 2),
            "bottom_left": (x, y + h // 2, w // 2, h // 2),
            "bottom_right": (x + w // 2, y + h // 2, w // 2, h // 2),
            "top": (x, y, w, h // 2),
            "bottom": (x, y + h // 2, w, h // 2),
            "left": (x, y, w // 2, h),
            "right": (x + w // 2, y, w // 2, h),
            "center": (x + w // 4, y + h // 4, w // 2, h // 2),
        }

    # ==========================================
    # ---  ---
    # ==========================================
    def load_config(self):
        self.config = {}
        ext_path = USER_CONFIG_FILE
        int_path = os.path.join(INTERNAL_DIR, "assets", "config", "config-example.json")
        # 1. ï¼Œâ€œâ€
        try:
            with open(int_path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        except Exception as e:
            self.log(f"ï¼Œ: {e}")
            #  config-example.json ï¼Œ
            self.config = {
                "race_count": 99,
                "buy_count": 30, 
                "cj_count": 30, 
                "sc_count": 30,
                "chk_1": True, 
                "chk_2": True, 
                "chk_3": True, 
                "chk_4": True,
                "next_1": 2, 
                "next_2": 3, 
                "next_3": 1, 
                "next_4": 1,
                "global_loops": 10, 
                "skill_dirs": ["right", "up", "up", "up", "left"],
                "share_code": "890169683", 
                "auto_restart": False,
                "restart_cmd": "start steam://run/2483190", 
                "use_ocr": True, 
                "ocr_lang": ""
            }
        # 2. ï¼Œ
        if os.path.exists(ext_path):
            try:
                with open(ext_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                    # ã€ã€‘ï¼šã€‚ï¼Œ
                    self.config.update(user_config) 
            except Exception as e:
                self.log(f"âš ï¸  config.json ï¼Œ: {e}")
                
        # 3. ï¼Œ JSON
        try:
            with open(ext_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass
        #ocr json
    def load_ocr_targets(self):
        """ OCR """
        self.ocr_targets = {}
        int_path = os.path.join(INTERNAL_DIR, "assets", "config", "ocr_targets.json")
        ext_path = SYSTEM_OCR_FILE
        # 1. ï¼ˆ Github ï¼‰
        if os.path.exists(ext_path):
            try:
                with open(ext_path, "r", encoding="utf-8") as f:
                    self.ocr_targets = json.load(f)
            except Exception as e:
                self.log(f" ocr_targets.json ï¼Œ...")
        # 2. ï¼ˆã€ JSON ï¼‰ï¼Œï¼
        if not self.ocr_targets:
            try:
                with open(int_path, "r", encoding="utf-8") as f:
                    self.ocr_targets = json.load(f)
            except Exception as e:
                self.log(f"ï¼š ocr : {e}")

        #  Github 
        def update_from_cloud():
            url = "https://raw.githubusercontent.com/Ross-Ward/fh6-automation-toolkit/refs/heads/main/assets/ocr_targets.json"
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    remote_data = resp.json()
                    updated = False
                    for k, v in remote_data.items():
                        if k not in self.ocr_targets:
                            self.ocr_targets[k] = v
                            updated = True
                        else:
                            # ()()
                            if isinstance(v, dict) and isinstance(self.ocr_targets[k], dict):
                                for lang, words in v.items():
                                    if lang not in self.ocr_targets[k]:
                                        self.ocr_targets[k][lang] = words
                                        updated = True
                                    else:
                                        for word in words:
                                            if word not in self.ocr_targets[k][lang]:
                                                self.ocr_targets[k][lang].append(word)
                                                updated = True
                            elif isinstance(v, list) and isinstance(self.ocr_targets[k], list):
                                for word in v:
                                    if word not in self.ocr_targets[k]:
                                        self.ocr_targets[k].append(word)
                                        updated = True
                    if updated:
                        with open(SYSTEM_OCR_FILE, "w", encoding="utf-8") as f:
                            json.dump(self.ocr_targets, f, indent=4, ensure_ascii=False)
                        self.log("âœ… OCR ï¼")
            except Exception:
                pass
        threading.Thread(target=update_from_cloud, daemon=True).start()
     # ã€ï¼šã€‘
    def get_ocr_target(self, key):
        """UIï¼Œ"""
        lang_map = {"": "zh", "English": "en"}
        current_lang = lang_map.get(self.config.get("ocr_lang", ""), "zh")
        
        target = self.ocr_targets.get(key)
        
        # ï¼Œ
        if not target:
            return []
            
        # 
        if isinstance(target, dict):
            return target.get(current_lang, [])
        
        #  eventlab 
        elif isinstance(target, list):
            return target 
            
        return []

    def save_config(self):
        try:
            self.config["race_count"] = int(self.entry_race.get())
            self.config["buy_count"] = int(self.entry_car.get())
            self.config["cj_count"] = int(self.entry_cj.get())
            self.config["sc_count"] = int(self.entry_sc.get())
            self.config["global_loops"] = int(self.entry_global_loop.get())
            self.config["share_code"] = "".join(c for c in self.entry_share.get() if c.isdigit())
            #self.config["base_width"] = int(self.entry_base_w.get())
            self.config["next_1"] = int(self.entry_next1.get())
            self.config["next_2"] = int(self.entry_next2.get())
            self.config["next_3"] = int(self.entry_next3.get())
            self.config["next_4"] = int(self.entry_next4.get())
        except Exception:
            pass

        self.config["chk_1"] = self.var_chk1.get()
        self.config["chk_2"] = self.var_chk2.get()
        self.config["chk_3"] = self.var_chk3.get()
        self.config["chk_4"] = self.var_chk4.get()
        self.config["use_ocr"] = self.var_use_ocr.get()
        try:
            self.config["ocr_lang"] = self.var_ocr_lang.get()
        except Exception:
            pass
        self.config["auto_restart"] = self.var_auto_restart.get()
        self.config["restart_cmd"] = self.le_restart_cmd.get().strip()
        try:
            if hasattr(self, "entry_calc_a"):
                self.config["calc_a"] = self.entry_calc_a.get().strip()
                self.config["calc_b"] = self.entry_calc_b.get().strip()
                self.config["calc_c"] = self.entry_calc_c.get().strip()
        except Exception:
            pass
        try:
            with open(USER_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            self.log(f"Failed to save config: {e}")

    def auto_calculate_pipeline(self):
        val_a = self.entry_calc_a.get().strip()
        if not val_a:
            self.log("No CR entered - nothing to calculate.")
            return
            
        try:
            target_cr = int(val_a)
            val_b = self.entry_calc_b.get().strip()
            cost_per_car = int(val_b) if val_b else 81700
            
            val_c = self.entry_calc_c.get().strip()
            sp_per_car = int(val_c) if val_c else 30
        except Exception:
            self.log("Invalid input - please enter numbers only!")
            return

        if cost_per_car <= 0 or sp_per_car <= 0:
            self.log("Car cost and skill points per car cannot be 0!")
            return

        # 1. ï¼ˆ & ï¼‰
        total_cars = target_cr // cost_per_car
        total_races = (total_cars * sp_per_car) // 10

        if total_races <= 0:
            self.log(f"Target CR is too low (only enough for {total_cars} cars) - cannot generate valid races!")
            return

        # 2. 
        if total_races <= 99:
            final_loops = 1
            final_races_per_loop = total_races
        else:
            import math
            loops = math.ceil(total_races / 99)
            avg_races = total_races // loops

            # 70ï¼Œ
            if avg_races >= 70:
                final_loops = loops
                final_races_per_loop = avg_races
            # 70ï¼Œ99ï¼Œ
            else:
                final_races_per_loop = 99
                final_loops = total_races // 99 

        # 3. ã€ã€
        cars_per_loop = (final_races_per_loop * 10) // sp_per_car

        if final_loops <= 0:
            self.log("Calculated global loop count is 0.")
            return

        # 4. 
        self.entry_race.delete(0, "end")
        self.entry_race.insert(0, str(final_races_per_loop))
        
        self.entry_car.delete(0, "end")
        self.entry_car.insert(0, str(cars_per_loop))
        
        self.entry_cj.delete(0, "end")
        self.entry_cj.insert(0, str(cars_per_loop))
        
        self.entry_sc.delete(0, "end")
        self.entry_sc.insert(0, str(cars_per_loop))
        
        self.entry_global_loop.delete(0, "end")
        self.entry_global_loop.insert(0, str(final_loops))

        self.log(f"âœ… Calculation complete: {total_cars} cars needed, {total_races} total races. Split into {final_loops} global loops, {final_races_per_loop} races each, {cars_per_loop} cars per loop.")
        self.save_config()

    # ==========================================
    # --- UI  ---
    # ==========================================
    def setup_ui(self):
        self.top_container = ctk.CTkFrame(self, fg_color="transparent")
        self.top_container.pack(fill="x", padx=18, pady=(18, 10))

        self.config_frame = ctk.CTkFrame(self.top_container, fg_color="transparent")
        self.config_frame.pack(fill="x")

        def create_box(parent, title, btn_text, btn_cmd, btn_color, def_val):
            frame = ctk.CTkFrame(
                parent,
                width=210,
                height=300,
                corner_radius=12,
                border_width=1,
                border_color="#2B2B2B",
            )
            frame.pack_propagate(False)
            frame.pack(side="left", padx=8)

            ctk.CTkLabel(
                frame,
                text=title,
                font=ctk.CTkFont(weight="bold", size=20),
            ).pack(pady=(14, 10))

            btn = ctk.CTkButton(
                frame,
                text=btn_text,
                fg_color=btn_color,
                hover_color=btn_color,
                command=btn_cmd,
                width=140,
                height=38,
                corner_radius=10,
            )
            btn.pack(pady=8, padx=10)

            entry = ctk.CTkEntry(frame, width=95, height=34, justify="center", corner_radius=8)
            entry.insert(0, str(def_val))
            entry.pack(pady=8)

            lbl = ctk.CTkLabel(
                frame,
                text=f"Progress: 0 / {def_val}",
                text_color="#A0A0A0",
                font=ctk.CTkFont(size=16),
            )
            lbl.pack(pady=8)
            return frame, btn, entry, lbl

        def create_next_step(parent, var_checked, def_step, box_h=300):
            frame = ctk.CTkFrame(parent, width=120, height=box_h, corner_radius=12, border_width=1, border_color="#2B2B2B")
            frame.pack(side="left", padx=4)
            frame.pack_propagate(False)

            ctk.CTkLabel(
                frame,
                text="Next Step",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color="#5DADE2",
            ).pack(pady=(55, 10))

            entry = ctk.CTkEntry(frame, width=60, height=34, justify="center", corner_radius=8)
            entry.insert(0, str(def_step))
            entry.pack(pady=6)

            chk = ctk.CTkCheckBox(frame, text="Continue", variable=var_checked, width=60)
            chk.pack(pady=8)

            return frame, entry, chk

        self.var_chk1 = ctk.BooleanVar(value=self.config["chk_1"])
        self.var_chk2 = ctk.BooleanVar(value=self.config["chk_2"])
        self.var_chk3 = ctk.BooleanVar(value=self.config["chk_3"])
        self.var_chk4 = ctk.BooleanVar(value=self.config.get("chk_4", True))

        box_race, self.btn_race, self.entry_race, self.lbl_race = create_box(
            self.config_frame,
            "1. Race Loop",
            "",
            lambda: self.start_pipeline("race"),
            "#1F6AA5",
            self.config.get("race_count", 99),
        )
        self.entry_share = ctk.CTkEntry(box_race, width=130, justify="center", placeholder_text="Blueprint Code")
        self.entry_share.insert(0, self.config.get("share_code", "890169683"))
        self.entry_share.pack(pady=4)

        self.next_frame1, self.entry_next1, self.chk1 = create_next_step(
            self.config_frame, self.var_chk1, self.config.get("next_1", 2)
        )

        box_car, self.btn_car, self.entry_car, self.lbl_car = create_box(
            self.config_frame,
            "2. Buy Cars",
            "",
            lambda: self.start_pipeline("buy"),
            "#2EA043",
            self.config.get("buy_count", 30),
        )
        self.entry_car.bind("<KeyRelease>", self.sync_buy_to_sell)

        self.next_frame2, self.entry_next2, self.chk2 = create_next_step(
            self.config_frame, self.var_chk2, self.config.get("next_2", 3)
        )

        self.box_cj = ctk.CTkFrame(
            self.config_frame,
            width=360,
            height=300,
            corner_radius=12,
            border_width=1,
            border_color="#2B2B2B",
        )
        self.box_cj.pack_propagate(False)
        self.box_cj.pack(side="left", padx=8)

        top_cj = ctk.CTkFrame(self.box_cj, fg_color="transparent")
        top_cj.pack(fill="x", pady=10)

        left_cj = ctk.CTkFrame(top_cj, fg_color="transparent")
        left_cj.pack(side="left", padx=10)

        ctk.CTkLabel(left_cj, text="3. Super Spin", font=ctk.CTkFont(weight="bold", size=20)).pack(pady=(0, 8))

        self.btn_cj = ctk.CTkButton(
            left_cj,
            text="",
            width=120,
            height=38,
            corner_radius=10,
            fg_color="#8E44AD",
            hover_color="#8E44AD",
            command=lambda: self.start_pipeline("cj"),
        )
        self.btn_cj.pack(pady=5)

        self.entry_cj = ctk.CTkEntry(left_cj, width=95, height=34, justify="center", corner_radius=8)
        self.entry_cj.insert(0, str(self.config.get("cj_count", 30)))
        self.entry_cj.pack(pady=5)

        self.lbl_cj = ctk.CTkLabel(
            left_cj,
            text=f": 0 / {self.config.get('cj_count', 30)}",
            text_color="#A0A0A0",
            font=ctk.CTkFont(size=14),
        )
        self.lbl_cj.pack(pady=(2, 8))

        dir_frame = ctk.CTkFrame(left_cj, fg_color="transparent")
        dir_frame.pack(pady=4)

        for text, val in [("â†‘", "up"), ("â†“", "down"), ("â†", "left"), ("â†’", "right")]:
            ctk.CTkButton(
                dir_frame,
                text=text,
                width=30,
                height=28,
                corner_radius=8,
                command=lambda x=val: self.add_skill_dir(x),
            ).pack(side="left", padx=2)

        ctk.CTkButton(
            left_cj,
            text="Clear Matrix",
            width=90,
            height=28,
            corner_radius=8,
            fg_color="#C0392B",
            hover_color="#A93226",
            command=self.clear_skill_dir,
        ).pack(pady=8)

        self.grid_frame = ctk.CTkFrame(top_cj, fg_color="transparent")
        self.grid_frame.pack(side="right", padx=12)

        self.grid_labels = [[None] * 4 for _ in range(4)]
        for r in range(4):
            for c in range(4):
                lbl = ctk.CTkLabel(
                    self.grid_frame,
                    text="",
                    width=28,
                    height=28,
                    corner_radius=5,
                    fg_color="#444444",
                )
                lbl.grid(row=r, column=c, padx=4, pady=4)
                self.grid_labels[r][c] = lbl
        ctk.CTkLabel(
            self.grid_frame,
            text="Skill Tree",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#A0A0A0",
        ).grid(row=4, column=0, columnspan=4, pady=(8, 0))

        self.next_frame3, self.entry_next3, self.chk3 = create_next_step(
            self.config_frame, self.var_chk3, self.config.get("next_3", 4)
        )

        box_sc, self.btn_sc, self.entry_sc, self.lbl_sc = create_box(
            self.config_frame,
            "4. Remove Cars",
            "!! START !!",
            lambda: self.start_pipeline("sell"),
            "#D97706",
            self.config.get("sc_count", 30),
        )

        self.next_frame4, self.entry_next4, self.chk4 = create_next_step(
            self.config_frame, self.var_chk4, self.config.get("next_4", 1)
        )
                # ======  () ======
        # ã€1ã€‘ self.top_container  self
        self.global_settings_frame = ctk.CTkFrame(self, fg_color="#2B2B2B", height=45, corner_radius=10)
        # ã€2ã€‘ padx=18ï¼Œ
        self.global_settings_frame.pack(fill="x", padx=18, pady=(15, 0))
        self.global_settings_frame.pack_propagate(False)
        ctk.CTkLabel(
            self.global_settings_frame, 
            text="âš™ï¸ Loop & Recovery Settings", 
            font=ctk.CTkFont(weight="bold", size=15), 
            text_color="#F1C40F"
        ).pack(side="left", padx=(15, 20))
        ctk.CTkLabel(self.global_settings_frame, text="Global Loops:").pack(side="left", padx=(10, 5))
        self.entry_global_loop = ctk.CTkEntry(self.global_settings_frame, width=70, height=28, justify="center")
        self.entry_global_loop.insert(0, str(self.config.get("global_loops", 10)))
        self.entry_global_loop.pack(side="left", padx=(0, 20))
        self.var_auto_restart = ctk.BooleanVar(value=self.config.get("auto_restart", True))
        self.cb_auto_restart = ctk.CTkCheckBox(self.global_settings_frame, text="ï¼ˆï¼‰", variable=self.var_auto_restart)
        self.cb_auto_restart.pack(side="left", padx=(10, 20))
        ctk.CTkLabel(self.global_settings_frame, text="Launch Command (CMD):").pack(side="left", padx=(10, 5))
        self.le_restart_cmd = ctk.CTkEntry(self.global_settings_frame, width=250, height=28)
        self.le_restart_cmd.insert(0, self.config.get("restart_cmd", "start steam://run/2483190"))
        self.le_restart_cmd.pack(side="left", padx=(0, 20))
        self.var_use_ocr = ctk.BooleanVar(value=self.config.get("use_ocr", True))
        self.cb_ocr = ctk.CTkCheckBox(
            self.global_settings_frame, 
            text=" OCR ", 
            variable=self.var_use_ocr,
            command=self.on_ocr_toggle
        )
        #self.cb_ocr.pack(side="left", padx=(10, 15))
        
        self.var_ocr_lang = ctk.StringVar(value=self.config.get("ocr_lang", ""))
        self.cmb_ocr_lang = ctk.CTkOptionMenu(
            self.global_settings_frame,
            values=["", "English"],
            variable=self.var_ocr_lang,
            width=100,
            command=self.on_ocr_lang_change
        )
        #self.cmb_ocr_lang.pack(side="left", padx=(0, 15))
        # =================================


        # ====== ï¼š () ======
        # ã€1ã€‘ self.top_container  self
        self.calc_frame = ctk.CTkFrame(self, fg_color="#2B2B2B", height=45, corner_radius=10)
        # ã€2ã€‘ padx=18ï¼Œ
        self.calc_frame.pack(fill="x", padx=18, pady=(10, 0))
        self.calc_frame.pack_propagate(False)
        ctk.CTkLabel(
            self.calc_frame, 
            text="Count Calculator", 
            font=ctk.CTkFont(weight="bold", size=15), 
            text_color="#2EA043"
        ).pack(side="left", padx=(15, 20))
        ctk.CTkLabel(self.calc_frame, text="CR:").pack(side="left", padx=(0, 5))
        self.entry_calc_a = ctk.CTkEntry(self.calc_frame, width=110, height=28, placeholder_text="Leave blank to skip")
        self.entry_calc_a.insert(0, self.config.get("calc_a", ""))
        self.entry_calc_a.pack(side="left", padx=(0, 15))
        ctk.CTkLabel(self.calc_frame, text="Car Cost (CR):").pack(side="left", padx=(0, 5))
        self.entry_calc_b = ctk.CTkEntry(self.calc_frame, width=70, height=28)
        self.entry_calc_b.insert(0, self.config.get("calc_b", "81700"))
        self.entry_calc_b.pack(side="left", padx=(0, 15))
        ctk.CTkLabel(self.calc_frame, text="Skill Points / Car:").pack(side="left", padx=(0, 5))
        self.entry_calc_c = ctk.CTkEntry(self.calc_frame, width=50, height=28)
        self.entry_calc_c.insert(0, self.config.get("calc_c", "30"))
        self.entry_calc_c.pack(side="left", padx=(0, 15))
        ctk.CTkButton(
            self.calc_frame,
            text="Calculate & Apply",
            width=90,
            height=28,
            fg_color="#D35400",
            hover_color="#A04000",
            command=self.auto_calculate_pipeline
        ).pack(side="left", padx=(0, 15))
        
        # ï¼ˆï¼‰
        def limit_len(evt, widget, max_l):
            val = "".join(c for c in widget.get() if c.isdigit())
            if len(val) > max_l:
                val = val[:max_l]
            if widget.get() != val:
                widget.delete(0, "end")
                widget.insert(0, val)
        self.entry_calc_a.bind("<KeyRelease>", lambda e: limit_len(e, self.entry_calc_a, 10))
        self.entry_calc_b.bind("<KeyRelease>", lambda e: limit_len(e, self.entry_calc_b, 7))
        self.entry_calc_c.bind("<KeyRelease>", lambda e: limit_len(e, self.entry_calc_c, 2))
        # ==========================================
        #ctk.CTkLabel(self.global_settings_frame, text="ï¼ˆï¼‰:").pack(side="left", padx=(10, 5))
        #self.entry_base_w = ctk.CTkEntry(self.global_settings_frame, width=70, height=28, justify="center")
        #self.entry_base_w.insert(0, str(self.config.get("base_width", 2560)))
        #self.entry_base_w.pack(side="left", padx=(0, 20))

        self.entry_next1.bind("<FocusOut>", lambda e: self.normalize_step_entry(self.entry_next1, 2))
        self.entry_next2.bind("<FocusOut>", lambda e: self.normalize_step_entry(self.entry_next2, 3))
        self.entry_next3.bind("<FocusOut>", lambda e: self.normalize_step_entry(self.entry_next3, 4))
        self.entry_next4.bind("<FocusOut>", lambda e: self.normalize_step_entry(self.entry_next4, 1))

        if not self.entry_sc.get().strip():
            self.entry_sc.insert(0, "30")

        # === UI ===
        self.mini_frame = ctk.CTkFrame(self, fg_color="#1E1E1E", corner_radius=10)

        # 1.  (ï¼Œ)
        self.mini_log_box = ctk.CTkTextbox(self.mini_frame, state="disabled", wrap="word", font=ctk.CTkFont(size=13), fg_color="#2B2B2B")
        self.mini_log_box.pack(side="left", fill="both", expand=True, padx=(10, 5), pady=10)

        # 2.  ()
        self.mini_info_frame = ctk.CTkFrame(self.mini_frame, fg_color="transparent")
        self.mini_info_frame.pack(side="left", fill="y", padx=5, pady=10)

        self.lbl_mini_task = ctk.CTkLabel(self.mini_info_frame, text="Current Task: Idle", font=ctk.CTkFont(size=14, weight="bold"), text_color="#3498DB")
        self.lbl_mini_task.pack(pady=(5, 2), anchor="w")

        self.lbl_mini_prog = ctk.CTkLabel(self.mini_info_frame, text="Progress: 0 / 0", font=ctk.CTkFont(size=13))
        self.lbl_mini_prog.pack(pady=2, anchor="w")

        self.lbl_mini_loop = ctk.CTkLabel(self.mini_info_frame, text="Global Loop: 0 / 0", font=ctk.CTkFont(size=13))
        self.lbl_mini_loop.pack(pady=2, anchor="w")

        self.lbl_mini_time = ctk.CTkLabel(self.mini_info_frame, text="Elapsed: 00:00:00", font=ctk.CTkFont(size=13))
        self.lbl_mini_time.pack(pady=2, anchor="w")
        # 3.  ()
        self.btn_mini_stop = ctk.CTkButton(self.mini_frame, text="â¸  (F8)", fg_color="#DA3633", hover_color="#B02A37", width=90, font=ctk.CTkFont(weight="bold"), command=self.stop_all)
        self.btn_mini_stop.pack(side="left", fill="y", padx=5, pady=10)

        self.btn_mini_support = ctk.CTkButton(self.mini_frame, text="â¤ Support", fg_color="#F97316", hover_color="#EA580C", width=60, font=ctk.CTkFont(weight="bold"), command=self.open_support_window)
        self.btn_mini_support.pack(side="left", fill="y", padx=(5, 10), pady=10)


        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent", height=200)
        self.bottom_frame.pack(fill="both", expand=True, padx=18, pady=(6, 12))

        self.btn_stop = ctk.CTkButton(
            self.bottom_frame,
            text="â¸ Waiting (F8)",
            fg_color="#3A3A3A",
            hover_color="#4A4A4A",
            width=180,
            height=60,
            corner_radius=12,
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self.stop_all,
        )
        self.btn_stop.pack(side="left", padx=6)

        self.log_box = ctk.CTkTextbox(
            self.bottom_frame,
            state="disabled",
            wrap="word",
            corner_radius=12,
            height=120,
            font=ctk.CTkFont(size=18),
        )
        self.log_box.pack(side="left", fill="both", expand=True, padx=8)

        self.btn_support = ctk.CTkButton(
            self,
            text="â¤ Check for Updates",
            fg_color="#F97316",
            hover_color="#EA580C",
            height=42,
            corner_radius=12,
            font=ctk.CTkFont(weight="bold", size=15),
            command=self.open_support_window,
        )
        self.btn_support.pack(fill="x", padx=18, pady=(6, 12))
        self.sync_buy_to_sell()

        #ocr 
    def on_ocr_toggle(self):
        """ UI  OCR """
        self.use_ocr = self.var_use_ocr.get()
        self.save_config()
        if self.use_ocr and not hasattr(self, "reader"):
            self.log("OCR ï¼Œï¼Œ...")
            threading.Thread(target=self.init_ocr_engine, daemon=True).start()
        elif not self.use_ocr:
            self.log("OCR ï¼Œã€‚")

    def on_ocr_lang_change(self, choice):
        """ OCR """
        self.save_config()
        if getattr(self, "use_ocr", False):
            self.log(f"OCR  {choice}ï¼Œ...")
            self.ui_call(self.cmb_ocr_lang.configure, state="disabled") # 
            threading.Thread(target=self.init_ocr_engine, daemon=True).start()

    def init_ocr_engine(self):
        """ OCR """
        try:
            import easyocr
            lang_map = {
                "": ["ch_sim", "en"],
                "English": ["en"]
            }
            ui_lang = self.config.get("ocr_lang", "")
            ocr_langs = lang_map.get(ui_lang, ["ch_sim", "en"])
            
            os.makedirs(OCR_MODELS_DIR, exist_ok=True)
            # ã€ã€‘ï¼šgpu=Trueï¼ï¼ŒCPUï¼ŒFalseï¼
            self.reader = easyocr.Reader(
                ocr_langs, 
                gpu=True,  
                model_storage_directory=OCR_MODELS_DIR,
                download_enabled=True
            )
            self.log(f"âœ… OCR ï¼: {ui_lang} ()")
        except Exception as e:
            error_msg = str(e)
            if "WinError 10060" in error_msg or "timeout" in error_msg.lower():
                self.log(f"âŒ OCR ()ï¼Œ ocr_models ã€‚")
            else:
                self.log(f"âŒ OCR ï¼Œ: {e}")
                
            self.use_ocr = False
            self.ui_call(self.var_use_ocr.set, False)
        finally:
            if hasattr(self, "cmb_ocr_lang"):
                self.ui_call(self.cmb_ocr_lang.configure, state="normal")
    def open_support_window(self):
        if self.support_win is not None and self.support_win.winfo_exists():
            self.support_win.focus()
            return

        self.support_win = ctk.CTkToplevel(self)
        self.support_win.title("Support & Updates")
        self.support_win.geometry("340x520")
        self.support_win.attributes("-topmost", True)
        self.support_win.resizable(False, False)

        try:
            icon_path = get_asset_path("icon.ico")
            if icon_path:
                self.support_win.iconbitmap(icon_path)
        except Exception:
            pass

        self.support_win.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 340) // 2
        y = self.winfo_y() + (self.winfo_height() - 520) // 2
        self.support_win.geometry(f"+{x}+{y}")

        ctk.CTkLabel(
            self.support_win,
            text="Support & Updates",
            font=ctk.CTkFont(weight="bold", size=18),
            text_color="#F97316",
        ).pack(pady=(20, 6))

        ctk.CTkLabel(
            self.support_win,
            text="Thank you for supporting this project!",
            font=ctk.CTkFont(size=12),
        ).pack(pady=4)

        qr_path = get_asset_path("qrcode.png")
        try:
            if qr_path and os.path.exists(qr_path):
                img = Image.open(qr_path)
                qr_img = ctk.CTkImage(light_image=img, size=(210, 210))
                qr_label = ctk.CTkLabel(self.support_win, text="", image=qr_img)
                qr_label.image = qr_img
                qr_label.pack(pady=10)
            else:
                ctk.CTkLabel(self.support_win, text="(qrcode.png not found)", text_color="gray").pack(pady=40)
        except Exception:
            ctk.CTkLabel(self.support_win, text="(Failed to load QR code)", text_color="gray").pack(pady=40)

        ctk.CTkButton(
            self.support_win,
            text="View on GitHub",
            fg_color="#8E44AD",
            hover_color="#7D3C98",
            command=lambda: webbrowser.open("https://github.com/Ross-Ward/fh6-automation-toolkit"),
        ).pack(pady=5)

        ctk.CTkFrame(self.support_win, height=2, fg_color="#333333").pack(fill="x", padx=20, pady=10)

        self.lbl_version = ctk.CTkLabel(
            self.support_win,
            text=f"Current version: v{CURRENT_VERSION}",
            text_color="gray",
            font=ctk.CTkFont(size=12),
        )
        self.lbl_version.pack()

        def check_update_logic():
            self.ui_call(self.lbl_version.configure, text="Connecting to GitHub...", text_color="#3498DB")
            try:
                url = "https://raw.githubusercontent.com/Ross-Ward/fh6-automation-toolkit/refs/heads/main/version.json"
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    data = resp.json()
                    remote_ver = data.get("version", "0.0.0")
                    remote_url = data.get("url", "")

                    if parse_version(remote_ver) > parse_version(CURRENT_VERSION):
                        if remote_url.startswith("https://github.com/Ross-Ward/"):
                            self.ui_call(
                                self.lbl_version.configure,
                                text=f"New version v{remote_ver} found, opening browser!",
                                text_color="#2EA043",
                            )
                            webbrowser.open(remote_url)
                        else:
                            self.ui_call(
                                self.lbl_version.configure,
                                text="Update found but URL is untrusted, blocked",
                                text_color="#DA3633",
                            )
                    else:
                        self.ui_call(
                            self.lbl_version.configure,
                            text=f"Already on the latest version (v{CURRENT_VERSION})",
                            text_color="gray",
                        )
                else:
                    self.ui_call(
                        self.lbl_version.configure,
                        text="Update check failed (server error)",
                        text_color="#DA3633",
                    )
            except Exception:
                self.ui_call(
                    self.lbl_version.configure,
                    text="Update check failed (network timeout)",
                    text_color="#DA3633",
                )

        btn_frame = ctk.CTkFrame(self.support_win, fg_color="transparent")
        btn_frame.pack(pady=6)

        ctk.CTkButton(
            btn_frame,
            text="Check for Updates",
            width=100,
            height=30,
            fg_color="#444444",
            hover_color="#555555",
            command=lambda: threading.Thread(target=check_update_logic, daemon=True).start(),
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="GitHub",
            width=100,
            height=30,
            fg_color="#2EA043",
            hover_color="#238636",
            command=lambda: webbrowser.open("https://github.com/Ross-Ward/fh6-automation-toolkit"),
        ).pack(side="left", padx=5)
    def update_timer(self):
        if not self.is_running:
            return
        elapsed = int(time.time() - self.start_time)
        hrs = elapsed // 3600
        mins = (elapsed % 3600) // 60
        secs = elapsed % 60
        time_str = f"Elapsed: {hrs:02d}:{mins:02d}:{secs:02d}"
        try:
            self.lbl_mini_time.configure(text=time_str)
        except Exception: pass
        
        if self.is_running:
            self.after(1000, self.update_timer)

    def update_running_ui(self, task_name="", current_val=0, max_val=0):
        try:
            if task_name:
                self.ui_call(self.lbl_mini_task.configure, text=f"Current Task: {task_name}")
            if max_val > 0:
                self.ui_call(self.lbl_mini_prog.configure, text=f"Progress: {current_val} / {max_val}")
        except Exception:
            pass

    # ==========================================
    # ---  ---
    # ==========================================
    def hw_key_down(self, key):
        if key not in DIK_CODES:
            return
        scan_code, extended = DIK_CODES[key]
        flags = 0x0008 | (0x0001 if extended else 0)
        extra = ctypes.c_ulong(0)
        ii_ = Input_I()
        ii_.ki = KeyBdInput(0, scan_code, flags, 0, ctypes.pointer(extra))
        x = Input(ctypes.c_ulong(1), ii_)
        SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

    def hw_key_up(self, key):
        if key not in DIK_CODES:
            return
        scan_code, extended = DIK_CODES[key]
        flags = 0x000A | (0x0001 if extended else 0)
        extra = ctypes.c_ulong(0)
        ii_ = Input_I()
        ii_.ki = KeyBdInput(0, scan_code, flags, 0, ctypes.pointer(extra))
        x = Input(ctypes.c_ulong(1), ii_)
        SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

    def hw_press(self, key, delay=0.08):
        if not self.is_running:
            return
        self.hw_key_down(key)
        time.sleep(delay)
        self.hw_key_up(key)
    #
    def hw_mouse_move(self, x, y):
        # â€œâ€
        SM_XVIRTUALSCREEN = 76
        SM_YVIRTUALSCREEN = 77
        SM_CXVIRTUALSCREEN = 78
        SM_CYVIRTUALSCREEN = 79
        left = ctypes.windll.user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
        top = ctypes.windll.user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
        width = ctypes.windll.user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
        height = ctypes.windll.user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
        if width == 0 or height == 0:
            return
        #  0~65535 
        calc_x = int((x - left) * 65535 / width)
        calc_y = int((y - top) * 65535 / height)
        # MOUSEEVENTF_MOVE = 0x0001, MOUSEEVENTF_ABSOLUTE = 0x8000, MOUSEEVENTF_VIRTUALDESK = 0x4000
        flags = 0x0001 | 0x8000 | 0x4000 
        extra = ctypes.c_ulong(0)
        ii_ = Input_I()
        ii_.mi = MouseInput(calc_x, calc_y, 0, flags, 0, ctypes.pointer(extra))
        cmd = Input(ctypes.c_ulong(0), ii_)
        SendInput(1, ctypes.pointer(cmd), ctypes.sizeof(cmd))
    def game_click(self, pos, double=False):
        if not self.is_running or not pos:
            return
        x, y = int(pos[0]), int(pos[1])
        
        # 
        self.hw_mouse_move(x, y)
        time.sleep(0.2)
        for _ in range(2 if double else 1):
            pydirectinput.mouseDown()
            time.sleep(0.1)
            pydirectinput.mouseUp()
            time.sleep(0.1)
        time.sleep(0.1)
        #  10 ï¼Œ
        try:
            gx, gy, gw, gh = self.regions["full_screen"]
            #  5 ï¼ŒUI
            self.hw_mouse_move(gx + 5, gy + 5)
        except Exception:
            # ï¼šï¼Œ
            self.hw_mouse_move(5, 5)
        time.sleep(0.2)

    def move_to_game_coord(self, x, y):
        """
        ã€ã€‘ (x, y) ã€‚
         (5, 5)ï¼Œ 5 ã€‚
        """
        try:
            gx, gy, gw, gh = self.regions["full_screen"]
            abs_x = gx + x
            abs_y = gy + y
            self.hw_mouse_move(abs_x, abs_y)
        except Exception:
            # ï¼šï¼Œ
            self.hw_mouse_move(x, y)
    
    def add_skill_dir(self, direction):
        self.config["skill_dirs"].append(direction)
        self.update_skill_grid()
        self.save_config()

    def clear_skill_dir(self):
        self.config["skill_dirs"].clear()
        self.update_skill_grid()
        self.save_config()

    def update_skill_grid(self):
        for r in range(4):
            for c in range(4):
                self.grid_labels[r][c].configure(fg_color="#333333")

        curr_r, curr_c = 3, 0
        self.grid_labels[curr_r][curr_c].configure(fg_color="#3498DB")
        valid_dirs = []

        for d in self.config["skill_dirs"]:
            if d == "up":
                curr_r -= 1
            elif d == "down":
                curr_r += 1
            elif d == "left":
                curr_c -= 1
            elif d == "right":
                curr_c += 1

            if 0 <= curr_r < 4 and 0 <= curr_c < 4:
                self.grid_labels[curr_r][curr_c].configure(fg_color="#3498DB")
                valid_dirs.append(d)
            else:
                break

        self.config["skill_dirs"] = valid_dirs

    def log(self, message):
        curr_time = time.strftime("%H:%M:%S")
        full_msg = f"[{curr_time}] {message}"

        def write_ui():
            try:
                # 
                self.log_box.configure(state="normal")
                self.log_box.insert("end", full_msg + "\n")
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
                # 
                if hasattr(self, "mini_log_box"):
                    self.mini_log_box.configure(state="normal")
                    self.mini_log_box.insert("end", full_msg + "\n")
                    self.mini_log_box.see("end")
                    self.mini_log_box.configure(state="disabled")
            except Exception:
                pass
        self.ui_call(write_ui)
    def start_pipeline(self, start_step):
        if self.is_running:
            return

        self.is_running = True
        self.save_config()

        # 
        self.config_frame.pack_forget()
        self.global_settings_frame.pack_forget()
        self.calc_frame.pack_forget()
        self.top_container.pack_forget()
        if hasattr(self, "bottom_frame"):
            self.bottom_frame.pack_forget()
        self.btn_support.pack_forget()

        #  UI
        self.mini_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # ======  15%  40%  ======
        last_x, last_y, last_w, last_h = self.regions["full_screen"]
        if last_w <= 0: last_w = self.winfo_screenwidth()
        if last_h <= 0: last_h = self.winfo_screenheight()

        calc_w = int(last_w * 0.40)
        calc_h = int(last_h * 0.15)
        # ï¼Œ
        calc_w = max(calc_w, 650)
        calc_h = max(calc_h, 150)

        pos_x = last_x + last_w - calc_w - 20
        pos_y = last_y + 20

        self.attributes("-topmost", True)
        self.geometry(f"{calc_w}x{calc_h}+{pos_x}+{pos_y}")
        
        # 
        self.start_time = time.time()
        self.update_timer()

        
        self.update_running_ui("...")
        self.race_counter = 0
        self.car_counter = 0
        self.cj_counter = 0
        self.sc_count = 0
        self.global_loop_current = 0

        def runner():
            if not self.check_and_focus_game():
                self.stop_all()
                return

            steps = ["race", "buy", "cj", "sell"]
            curr_idx = steps.index(start_step)

            try:
                total_loops = int(self.entry_global_loop.get())
            except Exception:
                total_loops = self.config.get("global_loops", 10)
            self.global_loop_current = 1
            if hasattr(self, "lbl_mini_loop"):
                self.ui_call(self.lbl_mini_loop.configure, text=f": {self.global_loop_current} / {total_loops}")
            while self.is_running:
                step_name = steps[curr_idx]
                success = False

                try:
                    if step_name == "race":
                        success = self.logic_race(int(self.entry_race.get()))
                    elif step_name == "buy":
                        success = self.logic_buy_car(int(self.entry_car.get()))
                    elif step_name == "cj":
                        success = self.logic_super_wheelspin(int(self.entry_cj.get()))
                    elif step_name == "sell":
                        success = self.sell_consumable_car(int(self.entry_sc.get()))
                except Exception as e:
                    self.log(f"Exception while running module {step_name}: {e}")
                    success = False

                if not self.is_running:
                    break

                if not success:
                    if self.attempt_recovery():
                        continue
                    else:
                        self.log("ï¼šï¼Œã€‚")
                        break
                #v1.0.1
                # ======  ======
                next_idx = curr_idx + 1 # 
                if curr_idx == 0:
                    if self.var_chk1.get():
                        try: next_idx = max(0, min(3, int(self.entry_next1.get()) - 1))
                        except Exception: next_idx = 1
                    else: break
                elif curr_idx == 1:
                    if self.var_chk2.get():
                        try: next_idx = max(0, min(3, int(self.entry_next2.get()) - 1))
                        except Exception: next_idx = 2
                    else: break
                elif curr_idx == 2:
                    if self.var_chk3.get():
                        try: next_idx = max(0, min(3, int(self.entry_next3.get()) - 1))
                        except Exception: next_idx = 3
                    else: break
                elif curr_idx == 3:
                    if self.var_chk4.get():
                        try: next_idx = max(0, min(3, int(self.entry_next4.get()) - 1))
                        except Exception: next_idx = 0
                    else: break

                if next_idx <= curr_idx:
                    self.global_loop_current += 1
                    
                    if self.global_loop_current > total_loops:
                        self.log("Reached the configured total loop count - task complete.")
                        break
                        
                    self.log(f"Starting new global loop ({self.global_loop_current}/{total_loops})")
                    
                    if hasattr(self, "lbl_mini_loop"):
                        self.ui_call(self.lbl_mini_loop.configure, text=f": {self.global_loop_current} / {total_loops}")

                    self.race_counter = 0
                    self.car_counter = 0
                    self.cj_counter = 0
                    self.sc_count = 0
                
                curr_idx = next_idx

            self.stop_all()

        self.current_thread = threading.Thread(target=runner, daemon=True)
        self.current_thread.start()

    def stop_all(self):
        if not self.is_running:
            return

        self.is_running = False

        for key in DIK_CODES.keys():
            self.hw_key_up(key)

        for key in ["w", "e", "y", "enter", "esc", "up", "down", "left", "right", "space", "backspace"]:
            self.hw_key_up(key)

        try:
            pydirectinput.mouseUp()
        except Exception:
            pass

        def restore_ui():
            if hasattr(self, "mini_frame"):
                self.mini_frame.pack_forget()
                
            # ã€ã€‘ï¼šï¼Œ
            self.config_frame.pack_forget()
            self.global_settings_frame.pack_forget()
            self.calc_frame.pack_forget()
            
            # 1. 
            self.top_container.pack(fill="x", padx=18, pady=(18, 10))
            
            # 2. ï¼Œï¼
            self.config_frame.pack(fill="x")
            self.global_settings_frame.pack(fill="x", pady=(15, 0))
            self.calc_frame.pack(fill="x", pady=(10, 0))
            
            # 3. 
            if hasattr(self, "bottom_frame"):
                self.bottom_frame.pack(fill="both", expand=True, padx=18, pady=(6, 12))
            self.btn_support.pack(fill="x", padx=18, pady=(6, 12))
            
            # 
            self.btn_stop.configure(text=" (F8)", fg_color="#3A3A3A", hover_color="#4A4A4A")
            self.attributes("-topmost", False)
            self.geometry("1800x800")
            self.center_window()

        self.ui_call(restore_ui)
        self.log("!!! Task stopped - all physical key states have been force-reset.")

    def start_hotkey_listener(self):
        def hotkey_thread():
            def on_press(k):
                if k == keyboard.Key.f8:
                    self.stop_all()

            with keyboard.Listener(on_press=on_press) as listener:
                listener.join()

        threading.Thread(target=hotkey_thread, daemon=True).start()

   
    # ==========================================
    # ---  ---
    # ==========================================
    # ã€ã€‘ï¼š
    def set_english_input(self):
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            if not hwnd:
                return
            # 1ï¼š
            hkl = ctypes.windll.user32.LoadKeyboardLayoutW("00000409", 1)
            ctypes.windll.user32.PostMessageW(hwnd, 0x0050, 0, hkl) 
            # 2ï¼š()
            WM_IME_CONTROL = 0x0283
            IMC_SETOPENSTATUS = 0x0006
            ctypes.windll.user32.SendMessageW(hwnd, WM_IME_CONTROL, IMC_SETOPENSTATUS, 0)
            
            self.log("Switched to English keyboard / disabled IME.")
        except Exception as e:
            self.log(f"Failed to set English input mode: {e}")
    def check_and_focus_game(self):
        self.log("Checking for game process (forzahorizon6.exe)...")
        try:
            CREATE_NO_WINDOW = 0x08000000
            cmd = 'tasklist /FI "IMAGENAME eq forzahorizon6.exe" /NH /FO CSV'
            output = subprocess.check_output(cmd, shell=True, text=True, creationflags=CREATE_NO_WINDOW)

            if "forzahorizon6.exe" not in output.lower():
                self.log("forzahorizon6.exe not found! (please make sure the game is running)")
                return False

            target_pid = None
            for line in output.strip().split("\n"):
                parts = line.split('","')
                if len(parts) >= 2 and "forzahorizon6.exe" in parts[0].lower():
                    target_pid = int(parts[1].replace('"', ""))
                    break

            if not target_pid:
                self.log("Process found but PID could not be parsed!")
                return False

            hwnds = []

            def foreach_window(hwnd, lParam):
                if ctypes.windll.user32.IsWindowVisible(hwnd):
                    length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        window_pid = ctypes.c_ulong()
                        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_pid))
                        if window_pid.value == target_pid:
                            hwnds.append(hwnd)
                return True

            EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
            ctypes.windll.user32.EnumWindows(EnumWindowsProc(foreach_window), 0)

            if hwnds:
                hwnd = hwnds[0]
                if ctypes.windll.user32.IsIconic(hwnd):
                    ctypes.windll.user32.ShowWindow(hwnd, 9)
                else:
                    ctypes.windll.user32.ShowWindow(hwnd, 5)
                    
                ctypes.windll.user32.SetForegroundWindow(hwnd)
                time.sleep(0.5)
                # ====== ã€ã€‘ï¼š ======
                self.set_english_input()
                # ==========================================
                try:
                    client_rect = win32gui.GetClientRect(hwnd)
                    pt = win32gui.ClientToScreen(hwnd, (0, 0))
                    x, y = pt[0], pt[1]
                    w, h = client_rect[2], client_rect[3]
                    self.update_regions_by_window(x, y, w, h)
                    # ====== ã€ã€‘ï¼š ======
                    def snap_to_game():
                        if self.is_running:
                            calc_w = int(w * 0.40)
                            calc_h = int(h * 0.15)
                            calc_w = max(calc_w, 650)
                            calc_h = max(calc_h, 150)
                            pos_x = x + w - calc_w - 20
                            pos_y = y + 20
                            self.geometry(f"{calc_w}x{calc_h}+{pos_x}+{pos_y}")
                    self.ui_call(snap_to_game)
                    # ==========================================
                except Exception as e:
                    self.log(f"Failed to get window coordinates: {e}")

                time.sleep(1.0)
                return True

        except Exception as e:
            self.log(f"Exception while checking process: {e}")
            return False

        return False

    def restart_game_and_boot(self):
        auto_restart = getattr(self, "var_auto_restart", None)
        if auto_restart is None or not auto_restart.get():
            self.log("Auto-restart is disabled. Task ended.")
            return False

        self.log("ï¼...")
        try:
            cmd_widget = getattr(self, "le_restart_cmd", None)
            cmd_str = cmd_widget.get() if cmd_widget else self.config.get("restart_cmd", "start steam://run/2483190")
            os.system(cmd_str)
        except Exception as e:
            self.log(f": {e}")
            return False

        self.log(" (10)...")
        for _ in range(10):
            if not self.is_running:
                return False
            time.sleep(1)

        self.log(" (5)...")
        for _ in range(300):
            if not self.is_running:
                return False

            if self.find_image("horizon6.png", threshold=0.6):
                self.log("ï¼Œã€‚")
                self.hw_press("enter")
                time.sleep(4)
                continue

            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                pos_con = self.find_text(self.get_ocr_target("continue_btn"), region=self.regions["full_screen"])
            else:
                pos_con = self.find_any_image(["continue-w.png", "continue-b.png"], threshold=0.6)
            if pos_con:
                self.log("Continueï¼Œï¼")
                self.game_click(pos_con)
                time.sleep(10)
                self.log(" ESC ...")
                self.hw_press("esc")
                time.sleep(2)
                if self.enter_menu():
                    self.log("ï¼Œï¼")
                    return True
                return False

            time.sleep(2.0)

        self.log("(2)ï¼Œã€‚")
        return False


    def attempt_recovery(self):
        self.log("Task interrupted by exception - initiating recovery sequence...")
        if not self.check_and_focus_game():
            if not self.restart_game_and_boot():
                return False
        else:
            if not self.recover_to_menu():
                return False

        self.log("ï¼Continueã€‚")
        return True

    def wait_for_freeroam(self):
        self.log("Verifying freeroam state...")
        for i in range(100):
            if not self.is_running:
                return False

            if self.find_image("anna.png", region=self.regions["full_screen"], threshold=0.5):
                self.log("Verified: confirmed in freeroam.")
                return True

            self.log(f"Retrying freeroam return ({i + 1}/100)")
            self.hw_press("esc")

            for _ in range(20):
                if not self.is_running:
                    return False
                time.sleep(0.1)

        self.log("Failed to verify freeroam after multiple attempts - trying to enter menu.")
        return True

    def recover_to_menu(self):
        self.log(" (ESC)...")
        return self.enter_menu()

    def is_in_menu(self):
        # ã€ã€‘ï¼šOCRï¼Œ
        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            return self.find_text(self.get_ocr_target("menu_anchor"), region=self.regions["left"])
        
        return self.find_image_gray(
            "collectionjournal.png",
            region=self.regions["left"],
            threshold=0.70,
            fast_mode=True
        )

    def enter_menu(self):
        self.log("Trying to enter main menu (verifying with ESC)...")
        
        # 
        menu_targets = self.get_ocr_target("menu_anchor")
        if not menu_targets: menu_targets = ["", "Collection"]
        
        exit_targets = self.get_ocr_target("exit_btn")
        if not exit_targets: exit_targets = ["Back", ""]
        
        #  60 ï¼Œ 40~60 
        for i in range(60):
            if not self.is_running:
                return False
                
            # 1.  ()
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                # ã€ã€‘ï¼š menu_targetsï¼Œ find_text ï¼Œ wait_for_text ï¼
                pos_menu = self.find_text(menu_targets, region=self.regions["left"])
            else:
                pos_menu = self.find_image_gray("collectionjournal.png", region=self.regions["left"], threshold=0.70, fast_mode=True)
            
            if pos_menu:
                self.log(f"Menu anchor found! ({i + 1}/60)")
                time.sleep(0.5)
                return True
                
            # 2. / ()
            '''
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                pos_exit = self.find_text(exit_targets, region=self.regions["bottom_left"])
            else:
                pos_exit = self.find_any_image_gray(["exit.png", "exit-b.png"], region=self.regions["bottom_left"], threshold=0.80)
                
            if pos_exit:
                self.log("/ï¼Œ...")
                self.game_click(pos_exit)
                time.sleep(1.0)
                continue
                '''
            self.log(f"Not in main menu - pressing ESC... ({i + 1}/60)")
            self.hw_press("esc")
            # 
            time.sleep(1.0)
            
        self.log("60 ESC attempts failed to reach the menu - please check game state.")
        return False
    def set_debug_boxes(self, screen_bgr, boxes):
        """
        boxes: [{"type":"ocr","rect":(x,y,w,h),"label":" 0.88"}]
        """
        self.debug_last_frame = screen_bgr.copy()
        self.debug_last_boxes = boxes[:]

        if self.debug_draw and self.debug_last_frame is not None:
            for item in self.debug_last_boxes:
                x, y, w, h = item["rect"]
                label = item.get("label", "")
                color = (0, 255, 0) if item.get("type") == "ocr" else (0, 165, 255)
                cv2.rectangle(self.debug_last_frame, (x, y), (x + w, y + h), color, 2)
                if label:
                    cv2.putText(
                        self.debug_last_frame,
                        label,
                        (x, max(20, y - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        color,
                        2,
                        cv2.LINE_AA
                    )
    def save_debug_image(self, name_prefix="debug"):
        if self.debug_last_frame is None:
            return None
        ts = time.strftime("%Y%m%d_%H%M%S")
        path = f"{name_prefix}_{ts}.png"
        cv2.imwrite(path, self.debug_last_frame)
        self.log(f"[] : {path}")
        return path
    def match_ocr_results(self, results, target_texts, region=None, original_bgr=None):
        boxes = []

        for bbox, text, conf in results:
            if conf < 0.15:
                continue

            clean_text = text.replace(" ", "").lower()

            xs = [int(p[0]) for p in bbox]
            ys = [int(p[1]) for p in bbox]
            x1, y1 = min(xs), min(ys)
            x2, y2 = max(xs), max(ys)
            w, h = x2 - x1, y2 - y1

            abs_x = x1 + (region[0] if region else 0)
            abs_y = y1 + (region[1] if region else 0)

            boxes.append({
                "type": "ocr",
                "rect": (abs_x, abs_y, w, h),
                "label": f"{text} {conf:.2f}"
            })

            if getattr(self, "debug_mode", False):
                self.log(f"[OCR] text='{text}' conf={conf:.2f}")

            for target in target_texts:
                if not target:
                    continue
                clean_target = target.replace(" ", "").lower()

                if clean_target in clean_text or self.text_similar(clean_target, clean_text):
                    if original_bgr is not None:
                        self.set_debug_boxes(original_bgr, [{
                            "type": "ocr",
                            "rect": (x1, y1, w, h),
                            "label": f"{text} {conf:.2f}"
                        }])

                    self.log(f"[OCR] '{text}' -> :'{target}', conf={conf:.2f}")
                    center_x = abs_x + w // 2
                    center_y = abs_y + h // 2
                    return (center_x, center_y)

        if getattr(self, "debug_mode", False) and original_bgr is not None and boxes:
            # ï¼Œï¼Œ
            local_boxes = []
            base_x = region[0] if region else 0
            base_y = region[1] if region else 0
            for b in boxes:
                bx, by, bw, bh = b["rect"]
                local_boxes.append({
                    "type": b["type"],
                    "rect": (bx - base_x, by - base_y, bw, bh),
                    "label": b["label"]
                })
            self.set_debug_boxes(original_bgr, local_boxes)

        return None
    # ==========================================
    # ---  ---
    # ==========================================
    def load_template(self, template_path):
        actual_path = get_img_path(template_path)
        cache_key = actual_path

        if cache_key in self.template_cache:
            return self.template_cache[cache_key], actual_path

        tpl = cv2.imread(actual_path, cv2.IMREAD_COLOR)
        if tpl is not None:
            self.template_cache[cache_key] = tpl
        return tpl, actual_path
    def load_template_gray(self, template_path):
        actual_path = get_img_path(template_path)
        cache_key = ("gray", actual_path)
        if not hasattr(self, "template_gray_cache"):
            self.template_gray_cache = {}
        if cache_key in self.template_gray_cache:
            return self.template_gray_cache[cache_key]
        tpl = cv2.imread(actual_path, cv2.IMREAD_GRAYSCALE)
        if tpl is not None:
            self.template_gray_cache[cache_key] = tpl
        return tpl
    def get_images_root_dir(self):
        ext_dir = os.path.join(APP_DIR, "images")
        if os.path.isdir(ext_dir):
            return ext_dir

        int_dir = os.path.join(INTERNAL_DIR, "images")
        if os.path.isdir(int_dir):
            return int_dir

        return None

    def get_template_meta(self):
        images_dir = self.get_images_root_dir()
        meta_data = {}
        if not images_dir:
            return meta_data

        for root, _, files in os.walk(images_dir):
            for file in files:
                if not file.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                    continue

                path = os.path.join(root, file)
                rel_path = os.path.relpath(path, images_dir).replace("\\", "/")

                try:
                    stat = os.stat(path)
                    meta_data[rel_path] = {
                        "mtime": stat.st_mtime,
                        "size": stat.st_size,
                    }
                except Exception:
                    pass

        return meta_data

    def is_template_cache_valid(self):
        if not os.path.exists(TEMPLATE_CACHE_FILE) or not os.path.exists(TEMPLATE_META_FILE):
            return False

        try:
            with open(TEMPLATE_META_FILE, "r", encoding="utf-8") as f:
                old_meta = json.load(f)
        except Exception:
            return False

        new_meta = self.get_template_meta()
        return old_meta == new_meta

    def build_template_file_cache(self):
        self.log("Building template cache...")
        os.makedirs(CACHE_DIR, exist_ok=True)

        images_dir = self.get_images_root_dir()
        if not images_dir:
            self.log("images/ directory not found - cannot build template cache.")
            return False

        cache_data = {}
        meta_data = self.get_template_meta()

        scales = self.get_scales_to_try(fast_mode=False)

        for rel_path in meta_data.keys():
            img_path = os.path.join(images_dir, rel_path)
            tpl = cv2.imread(img_path, cv2.IMREAD_COLOR)
            if tpl is None:
                continue

            cache_data[rel_path] = {}
            for scale in scales:
                try:
                    if scale == 1.0:
                        scaled = tpl.copy()
                    else:
                        scaled = cv2.resize(tpl, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

                    cache_data[rel_path][str(round(scale, 3))] = scaled
                except Exception:
                    continue

        try:
            with open(TEMPLATE_CACHE_FILE, "wb") as f:
                pickle.dump(cache_data, f, protocol=pickle.HIGHEST_PROTOCOL)

            with open(TEMPLATE_META_FILE, "w", encoding="utf-8") as f:
                json.dump(meta_data, f, ensure_ascii=False, indent=2)

            self.log("Template cache build complete.")
            return True
        except Exception as e:
            self.log(f"Failed to write template cache: {e}")
            return False

    def load_template_file_cache(self):
        try:
            with open(TEMPLATE_CACHE_FILE, "rb") as f:
                self.file_template_cache = pickle.load(f)
            self.log("Template cache loaded successfully.")
            return True
        except Exception as e:
            self.log(f"Failed to load template cache: {e}")
            self.file_template_cache = {}
            return False

    def prepare_template_cache(self):
        os.makedirs(CACHE_DIR, exist_ok=True)

        if self.is_template_cache_valid():
            if self.load_template_file_cache():
                return

        self.log("Template cache missing or stale - rebuilding in background (may take a few seconds)...")
        if self.build_template_file_cache():
            self.template_cache.clear()
            self.scaled_template_cache.clear()
            self.load_template_file_cache()

    def capture_region(self, region=None):
        try:
            if region:
                x, y, w, h = region
                # ï¼Œ
                bbox = (int(x), int(y), int(x + w), int(y + h))
                # all_screens=True 
                screen = ImageGrab.grab(bbox=bbox, all_screens=True)
            else:
                screen = ImageGrab.grab(all_screens=True)
        except Exception:
            #  Pillow 
            screen = pyautogui.screenshot(region=region)
            
        return cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)

    def get_scales_to_try(self, fast_mode=True):
        full_region = self.regions.get("full_screen")
        curr_w = full_region[2] if full_region else pyautogui.size()[0]
        #  2560 ï¼Œ 2560 
        primary_base = 2560
        primary_scale = curr_w / primary_base
        scales = []
        def add_scale(s):
            s = round(float(s), 3)
            if 0.45 <= s <= 1.8 and s not in scales:
                scales.append(s)
        # â€œâ€
        add_scale(primary_scale)
        add_scale(primary_scale * 0.98)
        add_scale(primary_scale * 1.02)
        add_scale(primary_scale * 0.95)
        add_scale(primary_scale * 1.05)
        add_scale(primary_scale * 0.92)
        add_scale(primary_scale * 1.08)
        # 
        for bw in [1920, 1600]:
            s = curr_w / bw
            add_scale(s)
            add_scale(s * 0.98)
            add_scale(s * 1.02)
        # 
        for s in [1.0, 0.95, 1.05, 0.9, 1.1, 0.85, 1.15, 0.8, 0.75, 0.7]:
            add_scale(s)
        if fast_mode:
            return scales[:8]
        return scales

    def get_scaled_template(self, template_path, scale):
        actual_path = get_img_path(template_path)
        images_dir = self.get_images_root_dir()

        if images_dir and os.path.exists(actual_path):
            try:
                rel_key = os.path.relpath(actual_path, images_dir).replace("\\", "/")
            except Exception:
                rel_key = os.path.basename(actual_path)
        else:
            rel_key = os.path.basename(actual_path)

        mem_key = (actual_path, round(scale, 3))
        if mem_key in self.scaled_template_cache:
            return self.scaled_template_cache[mem_key], actual_path

        scale_key = str(round(scale, 3))
        if rel_key in self.file_template_cache:
            tpl = self.file_template_cache[rel_key].get(scale_key)
            if tpl is not None:
                self.scaled_template_cache[mem_key] = tpl
                return tpl, actual_path

        template_orig, actual_path = self.load_template(template_path)
        if template_orig is None:
            return None, actual_path

        try:
            if scale == 1.0:
                tpl = template_orig.copy()
            else:
                tpl = cv2.resize(template_orig, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

            self.scaled_template_cache[mem_key] = tpl
            return tpl, actual_path
        except Exception:
            return None, actual_path

    def find_image_in_screen(self, screen_bgr, template_path, region=None, threshold=0.75, fast_mode=True):
        try:
            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)

            for scale in scales_to_try:
                tpl_c, actual_path = self.get_scaled_template(template_path, scale)
                if tpl_c is None:
                    continue

                h, w = tpl_c.shape[:2]
                if h < 5 or w < 5:
                    continue
                if h > screen_bgr.shape[0] or w > screen_bgr.shape[1]:
                    continue

                res = cv2.matchTemplate(screen_bgr, tpl_c, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)

                if max_val >= threshold:
                    pos = (
                        max_loc[0] + w // 2 + (region[0] if region else 0),
                        max_loc[1] + h // 2 + (region[1] if region else 0),
                    )
                    self.last_positions[template_path] = pos
                    # ã€ã€‘ï¼š
                    self.log(f"[ImageMatch] : {template_path} | : {max_val:.3f} ( {threshold}) | : {scale:.3f}")
                    return pos

            return None

        except Exception as e:
            self.log(f"find_image_in_screen exception: {e}")
            return None

    def find_image(self, template_path, region=None, threshold=0.75, fast_mode=True):
        if not self.is_running:
            return None

        try:
            screen_bgr = self.capture_region(region)
            return self.find_image_in_screen(
                screen_bgr,
                template_path,
                region=region,
                threshold=threshold,
                fast_mode=fast_mode
            )
        except Exception as e:
            self.log(f"Exception during image search: {e}")
            return None

    def find_any_image(self, image_list, region=None, threshold=MATCH_THRESHOLD, fast_mode=True):
        if not self.is_running:
            return None

        try:
            screen_bgr = self.capture_region(region)
            for img_path in image_list:
                pos = self.find_image_in_screen(
                    screen_bgr,
                    img_path,
                    region=region,
                    threshold=threshold,
                    fast_mode=fast_mode
                )
                if pos:
                    return pos
            return None
        except Exception as e:
            self.log(f"find_any_image exception: {e}")
            return None

    def find_image_with_element(self, main_path, sub_path, region=None, threshold=0.85, fast_mode=True):
        if not self.is_running:
            return None
        try:
            screen_bgr = self.capture_region(region)
            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)
            for scale in scales_to_try:
                # 1. 
                main_tpl_c, _ = self.get_scaled_template(main_path, scale)
                sub_tpl_c, _ = self.get_scaled_template(sub_path, scale)
                if main_tpl_c is None or sub_tpl_c is None:
                    continue
                h_m, w_m = main_tpl_c.shape[:2]
                if h_m < 5 or w_m < 5 or h_m > screen_bgr.shape[0] or w_m > screen_bgr.shape[1]:
                    continue
                # 2. ï¼š
                res_main = cv2.matchTemplate(screen_bgr, main_tpl_c, cv2.TM_CCOEFF_NORMED)
                loc = np.where(res_main >= threshold)
                checked = set() # ã€ã€‘ï¼šï¼Œ
                for pt in zip(*loc[::-1]):
                    x, y = pt
                    #  10 
                    key = (x // 10, y // 10)
                    if key in checked:
                        continue
                    checked.add(key)
                    # 3. ï¼š 5 
                    sub_roi = screen_bgr[
                        max(0, y - 5):min(screen_bgr.shape[0], y + h_m + 5),
                        max(0, x - 5):min(screen_bgr.shape[1], x + w_m + 5),
                    ]
                    if sub_tpl_c.shape[0] > sub_roi.shape[0] or sub_tpl_c.shape[1] > sub_roi.shape[1]:
                        continue
                                        # 4. ï¼š
                    res_sub = cv2.matchTemplate(sub_roi, sub_tpl_c, cv2.TM_CCOEFF_NORMED)
                    sub_score = cv2.minMaxLoc(res_sub)[1]
                    if sub_score >= threshold:
                        # ã€ã€‘ï¼š
                        main_score = res_main[y, x]
                        self.log(f"[ComboMatch] : {main_path}+{sub_path} | : {main_score:.3f} | : {sub_score:.3f} ( {threshold}) | : {scale:.3f}")
                        return (
                            x + w_m // 2 + (region[0] if region else 0),
                            y + h_m // 2 + (region[1] if region else 0),
                        )
            return None
        except Exception as e:
            self.log(f"find_image_with_element exception: {e}")
            return None
    def find_image_with_element_stable(
        self,
        main_path,
        sub_path,
        region=None,
        main_threshold=0.60,
        verify_threshold=0.72,
        sub_threshold=0.70,
        max_candidates=15
    ):
        if not self.is_running:
            return None

        try:
            screen = pyautogui.screenshot(region=region)
            screen_gray = cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2GRAY)

            main_tpl = self.load_template_gray(main_path)
            sub_tpl = self.load_template_gray(sub_path)

            if main_tpl is None or sub_tpl is None:
                return None

            h_m, w_m = main_tpl.shape[:2]
            h_s, w_s = sub_tpl.shape[:2]

            if h_m > screen_gray.shape[0] or w_m > screen_gray.shape[1]:
                return None

            res_main = cv2.matchTemplate(screen_gray, main_tpl, cv2.TM_CCOEFF_NORMED)
            ys, xs = np.where(res_main >= main_threshold)

            if len(xs) == 0:
                return None

            candidates = [(float(res_main[y, x]), x, y) for x, y in zip(xs, ys)]
            candidates.sort(key=lambda t: t[0], reverse=True)

            checked = set()
            checked_count = 0

            for main_score, x, y in candidates:
                key = (x // 8, y // 8)
                if key in checked:
                    continue
                checked.add(key)

                checked_count += 1
                if checked_count > max_candidates:
                    break

                pad = 8
                x1 = max(0, x - pad)
                y1 = max(0, y - pad)
                x2 = min(screen_gray.shape[1], x + w_m + pad)
                y2 = min(screen_gray.shape[0], y + h_m + pad)

                sub_roi = screen_gray[y1:y2, x1:x2]
                if sub_roi.shape[0] < h_s or sub_roi.shape[1] < w_s:
                    continue

                res_sub = cv2.matchTemplate(sub_roi, sub_tpl, cv2.TM_CCOEFF_NORMED)
                sub_score = cv2.minMaxLoc(res_sub)[1]

                if main_score >= verify_threshold and sub_score >= sub_threshold:
                    cx = x + w_m // 2
                    cy = y + h_m // 2
                    if region:
                        cx += region[0]
                        cy += region[1]
                    # ã€ã€‘ï¼š
                    self.log(f"[StableMatch] : {main_path}+{sub_path} | : {main_score:.3f} (>{verify_threshold}) | : {sub_score:.3f} (>{sub_threshold})")
                    return (cx, cy)

            return None

        except Exception as e:
            self.log(f"âš ï¸ find_image_with_element_stable exception: {e}")
            return None
    
    def find_image_with_element_multi(self, main_path, sub_path, region=None, fast_mode=True,
                                      main_threshold=0.60, like_threshold=0.75, final_threshold=0.72):
        if not self.is_running:
            return None

        try:
            screen_bgr = self.capture_region(region)
            screen_gray = self.to_gray_image(screen_bgr)
            screen_edge = self.to_edge_image(screen_bgr)

            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)

            best_score = 0.0
            best_pos = None

            for scale in scales_to_try:
                main_tpl_c, _ = self.get_scaled_template(main_path, scale)
                sub_tpl_c, _ = self.get_scaled_template(sub_path, scale)

                if main_tpl_c is None or sub_tpl_c is None:
                    continue

                main_tpl_gray = self.to_gray_image(main_tpl_c)
                main_tpl_edge = self.to_edge_image(main_tpl_c)

                h_m, w_m = main_tpl_c.shape[:2]
                if h_m < 5 or w_m < 5:
                    continue
                if h_m > screen_bgr.shape[0] or w_m > screen_bgr.shape[1]:
                    continue

                # ï¼Œï¼Œ
                res_main = cv2.matchTemplate(screen_bgr, main_tpl_c, cv2.TM_CCOEFF_NORMED)
                loc = np.where(res_main >= main_threshold)

                checked_points = set()

                for pt in zip(*loc[::-1]):
                    x, y = pt

                    # 
                    key = (x // 10, y // 10)
                    if key in checked_points:
                        continue
                    checked_points.add(key)

                    roi_bgr = screen_bgr[y:y + h_m, x:x + w_m]
                    roi_gray = screen_gray[y:y + h_m, x:x + w_m]
                    roi_edge = screen_edge[y:y + h_m, x:x + w_m]

                    if roi_bgr.shape[:2] != main_tpl_c.shape[:2]:
                        continue

                    color_score = self.match_template_score(roi_bgr, main_tpl_c)
                    gray_score = self.match_template_score(roi_gray, main_tpl_gray)
                    edge_score = self.match_template_score(roi_edge, main_tpl_edge)

                    # ï¼Œ
                    roi_center = self.crop_center_ratio(roi_bgr, ratio=0.6)
                    tpl_center = self.crop_center_ratio(main_tpl_c, ratio=0.6)
                    center_score = self.match_template_score(roi_center, tpl_center)

                    # like 
                    pad = 5
                    sub_roi = screen_bgr[
                        max(0, y - pad):min(screen_bgr.shape[0], y + h_m + pad),
                        max(0, x - pad):min(screen_bgr.shape[1], x + w_m + pad),
                    ]
                    like_score = self.match_template_score(sub_roi, sub_tpl_c)

                    if like_score < like_threshold:
                        continue

                    final_score = (
                        color_score * 0.30 +
                        gray_score * 0.20 +
                        edge_score * 0.20 +
                        center_score * 0.15 +
                        like_score * 0.15
                    )

                    if final_score >= final_threshold:
                        # ã€ã€‘ï¼š
                        self.log(f"[MultiMatch] : {main_path}+{sub_path} | :{final_score:.3f}(>{final_threshold}) [:{color_score:.2f} :{gray_score:.2f} :{edge_score:.2f} :{center_score:.2f} :{like_score:.2f}] | :{scale:.3f}")
                        return (
                            x + w_m // 2 + (region[0] if region else 0),
                            y + h_m // 2 + (region[1] if region else 0),
                        )

            if best_score >= final_threshold:
                self.log(f"[multi_match]  {main_path} : {best_score:.3f}")
                return best_pos

            self.log(f"[multi_match]  {main_path}ï¼Œ: {best_score:.3f}")
            return None

        except Exception as e:
            self.log(f"find_image_with_element_multi exception: {e}")
            return None
    def find_image_with_element_fast(self, main_path, sub_path, region=None, threshold=0.70, sub_threshold=0.70):
        if not self.is_running:
            return None

        try:
            screen = pyautogui.screenshot(region=region)
            screen_gray = cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2GRAY)

            main_tpl = self.load_template_gray(main_path)
            sub_tpl = self.load_template_gray(sub_path)

            if main_tpl is None or sub_tpl is None:
                return None

            h_m, w_m = main_tpl.shape[:2]
            h_s, w_s = sub_tpl.shape[:2]

            if h_m > screen_gray.shape[0] or w_m > screen_gray.shape[1]:
                return None

            res_main = cv2.matchTemplate(screen_gray, main_tpl, cv2.TM_CCOEFF_NORMED)
            loc = np.where(res_main >= threshold)

            checked = set()

            for pt in zip(*loc[::-1]):
                x, y = pt

                # ï¼Œ
                key = (x // 10, y // 10)
                if key in checked:
                    continue
                checked.add(key)

                x1 = max(0, x - 5)
                y1 = max(0, y - 5)
                x2 = min(screen_gray.shape[1], x + w_m + 5)
                y2 = min(screen_gray.shape[0], y + h_m + 5)

                sub_roi = screen_gray[y1:y2, x1:x2]

                if sub_roi.shape[0] < h_s or sub_roi.shape[1] < w_s:
                    continue

                res_sub = cv2.matchTemplate(sub_roi, sub_tpl, cv2.TM_CCOEFF_NORMED)
                _, max_val_sub, _, _ = cv2.minMaxLoc(res_sub)

                if max_val_sub >= sub_threshold:
                    cx = x + w_m // 2
                    cy = y + h_m // 2
                    if region:
                        cx += region[0]
                        cy += region[1]
                    # ã€ã€‘ï¼š
                    main_score = res_main[y, x]
                    self.log(f"[FastMatch] : {main_path}+{sub_path} | : {main_score:.3f} (>{threshold}) | : {max_val_sub:.3f} (>{sub_threshold})")
                    return (cx, cy)

            return None

        except Exception as e:
            self.log(f"find_image_with_element_fast exception: {e}")
            return None

    def wait_for_image_with_element_multi(self, main_path, sub_path, region=None, fast_mode=True,
        main_threshold=0.60, like_threshold=0.75,
        final_threshold=0.72, timeout=30, interval=0.4):
        start = time.time()

        while self.is_running and time.time() - start < timeout:
            pos = self.find_image_with_element_multi(
                main_path=main_path,
                sub_path=sub_path,
                region=region,
                fast_mode=fast_mode,
                main_threshold=main_threshold,
                like_threshold=like_threshold,
                final_threshold=final_threshold
            )
            if pos:
                return pos

            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)

        return None

    def load_template_transparent(self, template_path):
        """ Alpha """
        actual_path = get_img_path(template_path)
        cache_key = ("transparent", actual_path)
        if not hasattr(self, "template_transparent_cache"):
            self.template_transparent_cache = {}
        if cache_key in self.template_transparent_cache:
            return self.template_transparent_cache[cache_key]
            
        #  cv2.IMREAD_UNCHANGEDï¼Œ (BGRA)
        tpl = cv2.imread(actual_path, cv2.IMREAD_UNCHANGED)
        if tpl is not None:
            self.template_transparent_cache[cache_key] = tpl
        return tpl
    def find_image_transparent(self, template_path, region=None, threshold=0.70, fast_mode=True):
        """ï¼šï¼Œ"""
        if not self.is_running:
            return None
        try:
            screen_bgr = self.capture_region(region)
            tpl_bgra = self.load_template_transparent(template_path)
            
            if tpl_bgra is None:
                return None
            # (4)ï¼Œ
            if tpl_bgra.shape[2] != 4:
                return self.find_image_in_screen(screen_bgr, template_path, region, threshold, fast_mode)
            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)
            for scale in scales_to_try:
                # 
                if scale == 1.0:
                    tpl_scaled = tpl_bgra.copy()
                else:
                    tpl_scaled = cv2.resize(tpl_bgra, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                h, w = tpl_scaled.shape[:2]
                if h < 5 or w < 5 or h > screen_bgr.shape[0] or w > screen_bgr.shape[1]:
                    continue
                #  BGR   Alpha 
                tpl_bgr = tpl_scaled[:, :, :3]
                alpha_mask = tpl_scaled[:, :, 3]
                                # ï¼š mask ï¼ï¼
                res = cv2.matchTemplate(screen_bgr, tpl_bgr, cv2.TM_CCOEFF_NORMED, mask=alpha_mask)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                if max_val >= threshold:
                    # ã€ã€‘ï¼š
                    self.log(f"[AlphaMatch] (): {template_path} | : {max_val:.3f} ( {threshold}) | : {scale:.3f}")
                    return (
                        max_loc[0] + w // 2 + (region[0] if region else 0),
                        max_loc[1] + h // 2 + (region[1] if region else 0),
                    )
            return None
        except Exception as e:
            self.log(f"find_image_transparent exception: {e}")
            return None
    def wait_for_image_transparent(self, template_path, region=None, threshold=0.70, timeout=30, interval=0.4, fast_mode=True):
        """"""
        start = time.time()
        while self.is_running and time.time() - start < timeout:
            pos = self.find_image_transparent(template_path, region, threshold, fast_mode)
            if pos:
                return pos
            time.sleep(interval)
        return None
    def wait_for_image_with_element_stable(
        self,
        main_path,
        sub_path,
        region=None,
        main_threshold=0.60,
        verify_threshold=0.72,
        sub_threshold=0.70,
        max_candidates=15,
        timeout=3,
        interval=0.2
    ):
        start = time.time()
        while self.is_running and time.time() - start < timeout:
            pos = self.find_image_with_element_stable(
                main_path=main_path,
                sub_path=sub_path,
                region=region,
                main_threshold=main_threshold,
                verify_threshold=verify_threshold,
                sub_threshold=sub_threshold,
                max_candidates=max_candidates
            )
            if pos:
                return pos
            time.sleep(interval)
        return None
    def wait_for_image_with_element_fast(
        self,
        main_path,
        sub_path,
        region=None,
        threshold=0.70,
        sub_threshold=0.70,
        timeout=4,
        interval=0.25
    ):
        start = time.time()

        while self.is_running and time.time() - start < timeout:
            pos = self.find_image_with_element_fast(
                main_path=main_path,
                sub_path=sub_path,
                region=region,
                threshold=threshold,
                sub_threshold=sub_threshold
            )
            if pos:
                return pos

            time.sleep(interval)

        return None

    def find_image_smart(self, template_path, primary_region=None, fallback_region=None, threshold=0.75, fast_mode=True):
        if primary_region:
            pos = self.find_image(template_path, region=primary_region, threshold=threshold, fast_mode=fast_mode)
            if pos:
                return pos

        if fallback_region:
            return self.find_image(template_path, region=fallback_region, threshold=threshold, fast_mode=fast_mode)

        return None
    def to_gray_image(self, img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    def to_edge_image(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        edge = cv2.Canny(blur, 50, 150)
        return edge
    def crop_center_ratio(self, img, ratio=0.6):
        h, w = img.shape[:2]
        ch = int(h * ratio)
        cw = int(w * ratio)
        y1 = max(0, (h - ch) // 2)
        x1 = max(0, (w - cw) // 2)
        return img[y1:y1 + ch, x1:x1 + cw]
    def find_image_gray(self, template_path, region=None, threshold=0.75, fast_mode=True):
        """UIï¼Œ"""
        if not self.is_running:
            return None
        try:
            screen_bgr = self.capture_region(region)
            screen_gray = cv2.cvtColor(screen_bgr, cv2.COLOR_BGR2GRAY)
            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)
            for scale in scales_to_try:
                tpl_gray = self.load_template_gray(template_path)
                if tpl_gray is None:
                    continue
                if scale != 1.0:
                    tpl_gray = cv2.resize(tpl_gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                h, w = tpl_gray.shape[:2]
                if h < 5 or w < 5 or h > screen_gray.shape[0] or w > screen_gray.shape[1]:
                    continue
                res = cv2.matchTemplate(screen_gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                if max_val >= threshold:
                    # ã€ã€‘ï¼š
                    self.log(f"[GrayMatch] : {template_path} | : {max_val:.3f} ( {threshold}) | : {scale:.3f}")
                    return (
                        max_loc[0] + w // 2 + (region[0] if region else 0),
                        max_loc[1] + h // 2 + (region[1] if region else 0),
                    )
            return None
        except Exception as e:
            self.log(f"find_image_gray exception: {e}")
            return None
    def find_any_image_gray(self, image_list, region=None, threshold=0.75, fast_mode=True):
        """ï¼Œ"""
        if not self.is_running:
            return None
        try:
            screen_bgr = self.capture_region(region)
            screen_gray = cv2.cvtColor(screen_bgr, cv2.COLOR_BGR2GRAY)
            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)
            
            for img_path in image_list:
                for scale in scales_to_try:
                    tpl_gray = self.load_template_gray(img_path)
                    if tpl_gray is None:
                        continue
                    if scale != 1.0:
                        tpl_gray = cv2.resize(tpl_gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                    h, w = tpl_gray.shape[:2]
                    if h < 5 or w < 5 or h > screen_gray.shape[0] or w > screen_gray.shape[1]:
                        continue
                    res = cv2.matchTemplate(screen_gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
                    _, max_val, _, max_loc = cv2.minMaxLoc(res)
                    if max_val >= threshold:
                        # ã€ã€‘ï¼š
                        self.log(f"[GrayMatchAny] : {img_path} | : {max_val:.3f} ( {threshold}) | : {scale:.3f}")
                        return (
                            max_loc[0] + w // 2 + (region[0] if region else 0),
                            max_loc[1] + h // 2 + (region[1] if region else 0),
                        )
            return None
        except Exception as e:
            self.log(f"find_any_image_gray exception: {e}")
            return None

    def wait_for_any_image_gray(self, image_list, region=None, threshold=0.75, timeout=30, interval=0.3, fast_mode=True):
        """ï¼ˆ fast_mode ï¼‰"""
        start = time.time()
        while self.is_running and time.time() - start < timeout:
            pos = self.find_any_image_gray(image_list, region=region, threshold=threshold, fast_mode=fast_mode)
            if pos:
                return pos
            
            # ï¼Œ
            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)
        return None
    def wait_for_image_gray(self, template_path, region=None, threshold=0.75, timeout=30, interval=0.3, fast_mode=True):
        """ï¼ˆ fast_mode ï¼‰"""
        start = time.time()
        while self.is_running and time.time() - start < timeout:
            pos = self.find_image_gray(template_path, region=region, threshold=threshold, fast_mode=fast_mode)
            if pos:
                return pos
            
            # 
            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)
        return None

    def find_any_image_transparent(self, image_list, region=None, threshold=0.70, fast_mode=True):
        """"""
        if not self.is_running:
            return None
        try:
            screen_bgr = self.capture_region(region)
            scales_to_try = self.get_scales_to_try(fast_mode=fast_mode)

            for template_path in image_list:
                tpl_bgra = self.load_template_transparent(template_path)
                if tpl_bgra is None:
                    continue
                
                # ï¼Œ
                if tpl_bgra.shape[2] != 4:
                    pos = self.find_image_in_screen(screen_bgr, template_path, region, threshold, fast_mode)
                    if pos: return pos
                    continue

                for scale in scales_to_try:
                    if scale == 1.0:
                        tpl_scaled = tpl_bgra.copy()
                    else:
                        tpl_scaled = cv2.resize(tpl_bgra, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

                    h, w = tpl_scaled.shape[:2]
                    if h < 5 or w < 5 or h > screen_bgr.shape[0] or w > screen_bgr.shape[1]:
                        continue

                    tpl_bgr = tpl_scaled[:, :, :3]
                    alpha_mask = tpl_scaled[:, :, 3]

                    res = cv2.matchTemplate(screen_bgr, tpl_bgr, cv2.TM_CCOEFF_NORMED, mask=alpha_mask)
                    _, max_val, _, max_loc = cv2.minMaxLoc(res)

                    if max_val >= threshold:
                        # ã€ã€‘ï¼š
                        self.log(f"[AlphaMatchAny] (): {template_path} | : {max_val:.3f} ( {threshold}) | : {scale:.3f}")
                        return (
                            max_loc[0] + w // 2 + (region[0] if region else 0),
                            max_loc[1] + h // 2 + (region[1] if region else 0),
                        )
            return None
        except Exception as e:
            self.log(f"find_any_image_transparent exception: {e}")
            return None

    def wait_for_any_image_transparent(self, image_list, region=None, threshold=0.70, timeout=30, interval=0.4, fast_mode=True):
        """"""
        start = time.time()
        while self.is_running and time.time() - start < timeout:
            pos = self.find_any_image_transparent(image_list, region, threshold, fast_mode)
            if pos:
                return pos
            
            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)
        return None
    def wait_for_any_image(self, image_list, region=None, threshold=0.75, timeout=30, interval=0.4, fast_mode=True, log_text=None):
        start = time.time()

        while self.is_running and time.time() - start < timeout:
            try:
                screen_bgr = self.capture_region(region)
                for img_path in image_list:
                    pos = self.find_image_in_screen(
                        screen_bgr,
                        img_path,
                        region=region,
                        threshold=threshold,
                        fast_mode=fast_mode
                    )
                    if pos:
                        return pos
            except Exception as e:
                self.log(f"wait_for_any_image exception: {e}")

            if log_text:
                self.log(log_text)

            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)

        return None

    def wait_for_image(self, template_path, region=None, threshold=0.75, timeout=30, interval=0.4, fast_mode=True, log_text=None):
        return self.wait_for_any_image(
            [template_path],
            region=region,
            threshold=threshold,
            timeout=timeout,
            interval=interval,
            fast_mode=fast_mode,
            log_text=log_text
        )

    def wait_for_image_with_element(self, main_path, sub_path, region=None, threshold=0.85, timeout=30, interval=0.4, fast_mode=True):
        start = time.time()

        while self.is_running and time.time() - start < timeout:
            pos = self.find_image_with_element(
                main_path,
                sub_path,
                region=region,
                threshold=threshold,
                fast_mode=fast_mode
            )
            if pos:
                return pos

            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)

        return None

    def match_template_score(self, src, tpl):
        try:
            if tpl is None or src is None:
                return 0.0
            th, tw = tpl.shape[:2]
            sh, sw = src.shape[:2]
            if th < 5 or tw < 5 or th > sh or tw > sw:
                return 0.0
            res = cv2.matchTemplate(src, tpl, cv2.TM_CCOEFF_NORMED)
            return cv2.minMaxLoc(res)[1]
        except Exception:
            return 0.0
    # ==========================================
    # --- OCR ---
    # ==========================================

    def find_text(self, target_texts, region=None):
        """
         OCR 
        """
        if not self.is_running or not getattr(self, "use_ocr", False) or not hasattr(self, "reader"):
            return None
        try:
            screen_bgr = self.capture_region(region)
            proc = self.preprocess_ocr_image(screen_bgr)
            cache_key = (str(region), self.get_region_hash(proc))
            now = time.time()
            if cache_key in self.ocr_cache:
                ts, results = self.ocr_cache[cache_key]
                if now - ts < self.ocr_cache_ttl:
                    return self.match_ocr_results(results, target_texts, region, original_bgr=screen_bgr)
            results = self.reader.readtext(proc, detail=1)
            self.ocr_cache[cache_key] = (now, results)
            return self.match_ocr_results(results, target_texts, region, original_bgr=screen_bgr)
        except Exception as e:
            self.log(f"OCR : {e}")
            return None
    def wait_for_text(self, target_texts, region=None, timeout=30, interval=0.4):
        """"""
        start = time.time()
        while self.is_running and time.time() - start < timeout:
            pos = self.find_text(target_texts, region=region)
            if pos:
                return pos
            
            # ï¼Œ CPU 
            sleep_end = time.time() + interval
            while self.is_running and time.time() < sleep_end:
                time.sleep(0.05)
        return None
    def text_similar(self, a, b, threshold=0.68):
        return difflib.SequenceMatcher(None, a, b).ratio() >= threshold 
    def preprocess_ocr_image(self, screen_bgr):
        gray = cv2.cvtColor(screen_bgr, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        _, binary = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
        return binary    
    def get_region_hash(self, img):
        small = cv2.resize(img, (64, 64))
        return hash(small.tobytes())
    # ==========================================
    # --- ï¼š ---
    # ==========================================
    def logic_race(self, target_count):
        if self.race_counter >= target_count:
            return True

        self.update_running_ui("", self.race_counter, target_count)

        self.log("Verifying / entering menu...")
        if not self.enter_menu():
            return False

        self.log("Switching to Creative Hub...")
        for _ in range(4):
            self.hw_press("pagedown", delay=0.15)
            time.sleep(0.3)

        time.sleep(0.8)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_el = self.wait_for_text(self.get_ocr_target("eventlab"), region=self.regions["full_screen"], timeout=5, interval=0.25)
        else:
            pos_el = self.wait_for_image_gray(
                "eventlab.png",
                region=self.regions["full_screen"],
                threshold=0.7,
                timeout=5,
                interval=0.25,
                fast_mode=True
            )
        
        if not pos_el:
            self.log("EventLab not found")
            return False

        self.game_click(pos_el)
        time.sleep(1.2)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_yg = self.wait_for_text(
                self.get_ocr_target("play_event"),
                region=self.regions["center"],
                timeout=40,
                interval=0.3
            )
        else:
            pos_yg = self.wait_for_image_gray(
                "playenent.png",
                region=self.regions["center"],
                threshold=0.75,
                timeout=40,
                interval=0.3,
                fast_mode=True
            )
        if not pos_yg:
            self.log("Play Event not found")
            return False

        self.game_click(pos_yg)
        time.sleep(1.5)

        self.hw_press("backspace")
        time.sleep(0.8)
        self.hw_press("up")
        time.sleep(0.4)
        self.hw_press("enter")
        time.sleep(0.8)

        code_text = "".join(c for c in self.entry_share.get() if c.isdigit())
        for char in code_text:
            if not self.is_running:
                return False
            if char in DIK_CODES:
                self.hw_press(char, delay=0.05)
                time.sleep(0.05)

        time.sleep(0.4)
        self.hw_press("enter")
        time.sleep(0.8)
        self.hw_press("down")
        time.sleep(0.3)
        self.hw_press("enter")
        time.sleep(1.5)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_ck = self.wait_for_text(self.get_ocr_target("view_event_info"), region=self.regions["bottom"], timeout=5, interval=0.25)
        else:
            pos_ck = self.wait_for_image_gray(
                "VEI.png",
                region=self.regions["bottom"],
                threshold=0.75,
                timeout=100,
                interval=1.0,
                fast_mode=True
            )
        if not pos_ck:
            self.log("Link timed out")
            return False

        self.hw_press("enter")
        time.sleep(1.5)
        self.hw_press("enter")
        time.sleep(2.0)

        pos_target = self.wait_for_image_with_element_multi(
            "skillcar.png",
            "liketag.png",
            region=self.regions["full_screen"],
            fast_mode=True,
            main_threshold=0.75,
            like_threshold=0.7,
            final_threshold=0.7,
            timeout=2,
            interval=0.25
        )

        if not pos_target:
            self.log("Target car with like-tag not found - reselecting brand...")
            self.hw_press("backspace")
            time.sleep(1.2)

            found_brand = False
            for _ in range(3):
                if not self.is_running:
                    return False
                if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                    #  config ï¼Œ
                    pos_brand = self.wait_for_text(self.config.get("skillcarbrand"), region=self.regions["full_screen"], timeout=1.2, interval=0.2)
                else:
                    pos_brand = self.wait_for_image_gray("skillcarbrand.png", region=self.regions["full_screen"], threshold=0.8, timeout=1.2, interval=0.2, fast_mode=True)
                if pos_brand:
                    self.game_click(pos_brand)
                    time.sleep(1.2)
                    found_brand = True
                    break

                self.hw_press("up")
                time.sleep(0.4)

            if not found_brand:
                self.log("Failed to find race car brand after 3 attempts.")
                return False

            for _ in range(200):
                if not self.is_running:
                    return False

                pos_target = self.wait_for_image_with_element_multi(
                    "skillcar.png",
                    "liketag.png",
                    region=self.regions["full_screen"],
                    main_threshold=0.75,
                    like_threshold=0.7,
                    final_threshold=0.7,
                    timeout=2,
                    interval=0.25,
                    fast_mode=True
                )
                if pos_target:
                    break

                for _ in range(4):
                    self.hw_press("right", delay=0.08)
                    time.sleep(0.08)
                time.sleep(0.4)

        if not pos_target:
            self.log("Could not find race car with like-tag after paging!")
            return False

        self.game_click(pos_target)
        time.sleep(0.5)
        self.hw_press("enter")
        time.sleep(4.0)

        self.log("Setup complete - starting race loop!")

        while self.race_counter < target_count:
            if not self.is_running:
                return False

            self.log(f"Race {self.race_counter + 1}/{target_count}: looking for race start point...")

            pos = None
            for _ in range(1500):
                if not self.is_running:
                    return False

                if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                    target_list = self.get_ocr_target("start_event") or ["", "", "", "Start Event"]
                    pos = self.wait_for_text(target_list, region=self.regions["bottom_left"], timeout=0.7, interval=0.2)
                else:
                    pos = self.wait_for_any_image_gray(
                        ["start.png", "startw.png"],
                        region=self.regions["bottom_left"],
                        threshold=0.75,
                        timeout=0.7,
                        interval=0.2,
                        fast_mode=True
                    )
                if pos:
                    break

                self.hw_press("down")
                time.sleep(0.25)

            if not pos:
                self.log("Race start point not found - exiting race loop.")
                return False

            self.game_click(pos)
            time.sleep(4.0)
            self.hw_key_down("w")
            self.hw_key_down("up") 
            start_w = time.time()
            last_like_chk = time.time()
            e_pressed = 0
            last_chk = 0
            finished = False

            while self.is_running:
                now = time.time()
                
                # ã€ã€‘ï¼š3 likeauthor.png
                if now - last_like_chk >= 3.0:
                    if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                        #  OCRï¼Œâ€œ/â€
                        target_list = self.get_ocr_target("like_author") or ["", "", "Like", "like"]
                        pos_like = self.find_text(target_list, region=self.regions["full_screen"])
                    else:
                        # ï¼Œ likeauthor.png
                        pos_like = self.find_image_gray("likeauthor.png", region=self.regions["full_screen"], threshold=0.70, fast_mode=True)
                    
                    if pos_like:
                        self.log("Rate-event screen (likeauthor) detected - pressing Enter to confirm!")
                        self.hw_press("enter")
                        
                    last_like_chk = now
                # ã€ã€‘ï¼š1
                if now - last_chk >= 1.0:
                    if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                        target_list = self.get_ocr_target("restart") or ["", "", "Restart"]
                        found_restart = self.find_text(target_list, region=self.regions["bottom"])
                    else:
                        found_restart = self.find_image_gray("restart.png", region=self.regions["bottom"], threshold=0.75, fast_mode=True)
                    
                    if found_restart:
                        finished = True
                        break
                    last_chk = now
                time.sleep(0.3)
            self.hw_key_up("w")
            self.hw_key_up("up")

            if not finished or not self.is_running:
                return False

            if self.race_counter == target_count - 1:
                self.hw_press("enter")
                time.sleep(2.0)
            else:
                self.hw_press("x")
                time.sleep(0.8)
                self.hw_press("enter")
                time.sleep(2.0)

            self.race_counter += 1
            self.update_running_ui("", self.race_counter, target_count)

        return True

    # ==========================================
    # --- ï¼š ---
    # ==========================================
    def logic_buy_car(self, target_count):
        if self.car_counter >= target_count:
            return True

        self.update_running_ui("", self.car_counter, target_count)

        self.log("Verifying / entering menu...")
        if not self.enter_menu():
            return False
        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_collectionjournal = self.find_text(self.get_ocr_target("menu_anchor"), region=self.regions["left"])
        else:
            pos_collectionjournal = self.wait_for_image_transparent(
                "collectionjournal.png",
                region=self.regions["left"],
                threshold=0.7,
                timeout=30,
                interval=0.4,
                fast_mode=True
            )
        if not pos_collectionjournal:
            self.log("Collection Journal not found")
            return False

        self.game_click(pos_collectionjournal, double=True)
        time.sleep(1.0)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_masterexplorer = self.find_text(self.get_ocr_target("master_explorer"), region=self.regions["full_screen"])
        else:
            pos_masterexplorer = self.wait_for_image(
                "masterexplorer.png",
                region=self.regions["full_screen"],
                threshold=0.75,
                timeout=30,
                interval=0.4,
                fast_mode=True
            )
        if not pos_masterexplorer:
            self.log("Explore not found")
            return False

        self.game_click(pos_masterexplorer, double=True)
        time.sleep(0.6)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_carcollection = self.find_text(self.get_ocr_target("car_collection"), region=self.regions["full_screen"])
        else:
            pos_carcollection = self.wait_for_image_transparent(
                "carcollection.png",
                region=self.regions["full_screen"],
                threshold=0.75,
                timeout=30,
                interval=0.3,
                fast_mode=True
            )
        if not pos_carcollection:
            self.log("Car Collection not found")
            return False

        self.game_click(pos_carcollection, double=True)
        time.sleep(1.0)

        self.hw_press("backspace")
        time.sleep(0.5)

        brand_pos = None
        for _ in range(5):
            if not self.is_running:
                return False
                
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                brand_pos = self.wait_for_text([self.config.get("consumablecarbrand", "")], region=self.regions["full_screen"], timeout=0.8, interval=0.2)
            else:
                brand_pos = self.wait_for_any_image_gray(
                    ["CCbrand.png"],
                    region=self.regions["full_screen"],
                    threshold=0.75,
                    timeout=0.8,
                    interval=0.2,
                    fast_mode=True
                )
            if brand_pos:
                break

            self.hw_press("up")
            time.sleep(0.25)

        if not brand_pos:
            self.log("Brand not found")
            return False

        self.game_click(brand_pos)
        time.sleep(0.8)
        self.hw_press("down")
        time.sleep(0.4)

        pos_22b = self.wait_for_image(
            "consumablecar.png",
            region=self.regions["full_screen"],
            threshold=0.90,
            timeout=8,
            interval=0.3,
            fast_mode=False
        )
        if not pos_22b:
            self.log("Consumable car not found")
            return False

        self.game_click(pos_22b, double=True)
        time.sleep(1.0)

        while self.car_counter < target_count:
            if not self.is_running:
                return False
            
            self.hw_press("space")
            time.sleep(0.6)
            self.move_to_game_coord(5, 5)
            self.hw_press("down")
            time.sleep(0.2)
            self.move_to_game_coord(5, 5)
            self.hw_press("enter")
            time.sleep(0.6)
            self.move_to_game_coord(5, 5)
            self.hw_press("enter")
            time.sleep(0.6)
            self.move_to_game_coord(5, 5)
            self.hw_press("enter")
            time.sleep(0.7)

            self.car_counter += 1
            self.update_running_ui("", self.car_counter, target_count)

        for _ in range(5):
            if not self.is_running:
                return False
            self.hw_press("esc")
            time.sleep(0.8)

        return True
    # ==========================================
    # --- ï¼š ---
    # ==========================================
    def logic_super_wheelspin(self, target_count):
        if self.cj_counter >= target_count:
            return True

        self.update_running_ui("", self.cj_counter, target_count)
        # ã€ã€‘ï¼š
        if not hasattr(self, 'memory_car_page'):
            self.memory_car_page = 0
        self.log("Verifying / entering menu...")
        if not self.enter_menu():
            return False

        self.log("Entering Cars & Collections...")
        self.hw_press("pagedown", delay=0.15)
        time.sleep(1.0)
        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_buycar = self.wait_for_text(self.get_ocr_target("buy_new_and_used"), region=self.regions["left"], timeout=15, interval=0.3)
        else:
            pos_buycar = self.wait_for_image(
                "BNandUC.png",
                region=self.regions["left"],
                threshold=0.70,
                timeout=15,
                interval=0.3,
                fast_mode=True
            )
        if not pos_buycar:
            self.log("Buy New & Used Cars screen not recognised")
            return False

        self.game_click(pos_buycar)
        time.sleep(0.8)
        self.hw_press("enter")
        time.sleep(5)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_bs = self.wait_for_text(self.get_ocr_target("buy_and_sell"), region=self.regions["left"], timeout=60, interval=0.5)
        else:
            pos_bs = self.wait_for_any_image_gray(
                ["buyandsell-w.png", "buyandsell-b.png"],
                region=self.regions["left"],
                threshold=0.75,
                timeout=60,
                interval=0.5,
                fast_mode=True
            )
        if not pos_bs:
            self.log("Buy & Sell not found")
            return False

        self.game_click(pos_bs)
        time.sleep(1.0)
        self.hw_press("pagedown", delay=0.15)
        self.log("Entering car screen...")
        time.sleep(0.5)

        while self.cj_counter < target_count:
            if not self.is_running:
                return False
            self.log("Entering My Cars.")
            self.hw_press("enter")
            time.sleep(2.0)
            self.hw_press("backspace")
            time.sleep(1.0)

            brand_pos = None
            for _ in range(30):
                if not self.is_running:
                    return False

                brand_pos = self.wait_for_any_image_gray(
                    ["CCbrand.png"],
                    region=self.regions["full_screen"],
                    threshold=0.75,
                    timeout=0.8,
                    interval=0.2,
                    fast_mode=True
                )
                if brand_pos:
                    break

                self.hw_press("up")
                time.sleep(0.25)

            if not brand_pos:
                self.log("Brand selection failed")
                return False

            self.game_click(brand_pos)
            time.sleep(1.0)
            jump_pages = max(0, self.memory_car_page - 1)
            
            if jump_pages > 0:
                self.log(f"Smart page memory: fast-skipping first {jump_pages} pages...")
                for _ in range(jump_pages):
                    if not self.is_running: return False
                    for _ in range(4):
                        self.hw_press("right", delay=0.06)
                        time.sleep(0.1)
                    time.sleep(0.15) # 
            pos_target = None
            found_car = False
            current_page = jump_pages # 
            
            # 
            for _ in range(85 - jump_pages):
                if not self.is_running:
                    return False
                pos_target = self.wait_for_image_with_element_multi(
                    "newCC.png",
                    "newcartag.png",
                    region=self.regions["full_screen"],
                    main_threshold=0.75,   # HDRï¼š
                    like_threshold=0.70,
                    final_threshold=0.70,
                    timeout=1.5,
                    interval=0.2,
                    fast_mode=True
                )
                
                if pos_target:
                    self.game_click(pos_target)
                    found_car = True
                    # 
                    self.memory_car_page = current_page 
                    self.log(f"Target car locked! Recorded current page: {current_page}")
                    break
                    
                # 
                for _ in range(4):
                    self.hw_press("right", delay=0.06)
                    time.sleep(0.1)
                time.sleep(0.4)
                current_page += 1
            if not found_car:
                self.log("Target car not found in list - resetting remembered page.")
                self.memory_car_page = 0 # ï¼Œ
                return False
            time.sleep(1.2)
            self.log("''...")
            pos_rc = None
            
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                #  OCRï¼Œ get_in_car ( ""  "")
                target_list = self.get_ocr_target("get_in_car") or ["", "Get in car"]
                pos_rc = self.wait_for_text(target_list, region=self.regions["full_screen"], timeout=2.5, interval=0.2)
            else:
                # ï¼Œ rc.png
                pos_rc = self.wait_for_image_gray("rc.png", region=self.regions["full_screen"], threshold=0.70, timeout=2.5, interval=0.2, fast_mode=True)
                
            if pos_rc:
                self.log("Clicking Get In Car")
                self.game_click(pos_rc)
                time.sleep(2.0)  # 
            else:
                self.log("Pressing Enter to get in car")
                self.hw_press("enter")
                time.sleep(1.0)
                self.hw_press("enter")
                time.sleep(1.0)


            pos_sjy = None
            for _ in range(60):
                if not self.is_running:
                    return False

                if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                    pos_sjy = self.find_text(self.get_ocr_target("upgrades_and_tuning"), region=self.regions["bottom_left"])
                else:
                    pos_sjy = self.find_any_image_gray(["UandT-w.png", "UandT-b.png"], region=self.regions["bottom_left"], threshold=0.70)
                if pos_sjy:
                    break

                self.hw_press("esc")
                time.sleep(0.5)

            if not pos_sjy:
                self.log("Upgrades page not found")
                return False

            self.game_click(pos_sjy)
            time.sleep(0.5)
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                pos_cls = self.wait_for_text(self.get_ocr_target("car_mastery"), region=self.regions["bottom_left"], timeout=20, interval=0.5)
            else:
                pos_cls = self.wait_for_any_image_gray(["clsldcnw.png", "clsldcnb.png"], region=self.regions["bottom_left"], threshold=0.70, timeout=20)
            self.game_click(pos_cls)
            time.sleep(1.5)

            pos_exp = self.wait_for_any_image(
                ["EXPwU.png"],
                region=self.regions["left"],
                threshold=0.75,
                timeout=1.5,
                interval=0.3,
                fast_mode=True
            )

            if pos_exp:
                self.log("Car mastery already spent on this car - skipping count")
            else:
                time.sleep(1.0)
                self.hw_press("enter")
                time.sleep(1.5)

                for dk in self.config["skill_dirs"]:
                    if not self.is_running:
                        return False
                    self.hw_press(dk)
                    time.sleep(0.2)
                    self.hw_press("enter")
                    time.sleep(1.2)
                if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                    spne_found = self.find_text(self.get_ocr_target("not_enough_sp"), region=self.regions["full_screen"])
                else:
                    spne_found = self.find_image_gray("SPNE.png", region=self.regions["full_screen"], threshold=0.70)
                
                if spne_found:
                    self.log("No skill points remaining or mastery complete - ending spin early!")
                    time.sleep(1.0)
                    self.hw_press("enter")
                    time.sleep(0.8)
                    self.hw_press("esc")
                    time.sleep(1.0)
                    self.hw_press("esc")
                    time.sleep(1.0)
                    self.hw_press("esc")
                    time.sleep(1.0)
                    return True
                self.cj_counter += 1
                self.update_running_ui("", self.cj_counter, target_count)

            self.hw_press("esc")
            time.sleep(1.2)
            self.hw_press("esc")
            time.sleep(0.8)
            self.hw_press("up", delay=0.15)
            time.sleep(0.8)
        self.hw_press("esc")
        time.sleep(1.2)
        self.hw_press("esc")
        time.sleep(1.2)
        return True
    # ==========================================
    # --- ï¼š ---
    # ==========================================
    def sell_consumable_car(self, target_count):
        if self.sc_count >= target_count:
            return True

        self.update_running_ui("", self.sc_count, target_count)

        self.log("Verifying / entering menu!!! Manually confirm that car removal is working correctly before running automated removal.")
        if not self.enter_menu():
            return False

        self.log("Entering Cars & Collections!!! Manually confirm that car removal is working correctly before running automated removal.")
        self.hw_press("pagedown", delay=0.15)
        time.sleep(1.0)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_buycar = self.wait_for_text(self.get_ocr_target("buy_new_and_used"), region=self.regions["left"], timeout=12, interval=0.3)
        else:
            pos_buycar = self.wait_for_image("BNandUC.png", region=self.regions["left"], threshold=0.70, timeout=12, interval=0.3, fast_mode=True)
        if not pos_buycar:
            self.log("Buy New & Used Cars screen not recognised")
            return False

        self.game_click(pos_buycar)
        time.sleep(0.8)
        self.hw_press("enter")
        time.sleep(5)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_bs = self.wait_for_text(self.get_ocr_target("buy_and_sell"), region=self.regions["top"], timeout=40, interval=0.5)
        else:
            pos_bs = self.wait_for_any_image(["buyandsell-w.png", "buyandsell-b.png"], region=self.regions["top"], threshold=0.75, timeout=40, interval=0.5, fast_mode=True)
        if not pos_bs:
            self.log("Buy & Sell not found")
            return False

        self.game_click(pos_bs)
        time.sleep(1.0)

        self.hw_press("pagedown", delay=0.15)
        time.sleep(1.0)

        self.hw_press("enter")  # 
        time.sleep(2.0)
        #
        self.hw_press("y") 
        time.sleep(1.0)
        self.hw_press("enter")
        time.sleep(0.8)
        self.hw_press("esc") 
        time.sleep(1.5)
        #
        self.hw_press("enter")
        time.sleep(0.8)
        self.move_to_game_coord(5, 5)
        time.sleep(0.2)
        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos = self.wait_for_text(self.get_ocr_target("get_in_car"), region=self.regions["full_screen"], timeout=5, interval=0.2)
        else:
            pos = self.wait_for_image("rc.png", region=self.regions["full_screen"], threshold=0.65, timeout=5, interval=0.2, fast_mode=True)
        if pos:
            self.log("Get In Car found - clicking")
            self.game_click(pos) # ã€ã€‘ï¼š self.safe_click ï¼Œ
            time.sleep(2.0)
        else:
            self.log("Car already being driven, or image not found - pressing ESC twice")
            self.hw_press("esc")
            time.sleep(1.5)
            self.hw_press("esc")
        time.sleep(2.0)

        found = False
        for i in range(60):
            if not self.is_running:
                return False
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                pos = self.wait_for_text(self.get_ocr_target("buy_and_sell"), region=self.regions["top"], timeout=0.8, interval=0.2)
            else:
                pos = self.wait_for_any_image(["buyandsell-b.png", "buyandsell-w.png"], region=self.regions["top"], threshold=0.70, timeout=0.8, interval=0.2, fast_mode=True)
            if pos:
                self.log(f"Attempt {i + 1}: Buy & Sell detected - entering car screen")
                self.hw_press("enter")
                found = True
                break
            self.log(f"Attempt {i + 1}: Buy & Sell not detected - waiting and retrying")
            time.sleep(1.0)
        if not found:
            self.log("60Buy & Sell not found")
            return False
        
        time.sleep(1.5)
        # ï¼š
        self.hw_press("x")
        time.sleep(0.5)
        #
        self.move_to_game_coord(5, 5)
        #
        self.log("Switching sort order to Recently Acquired...")
        for _ in range(6):
            if not self.is_running:
                return False
            self.hw_press("down")
            time.sleep(0.25)
        time.sleep(0.2)
        self.hw_press("enter")
        time.sleep(1.2)
        self.log("Returning to the first item in Recently Acquired")
        # 
        self.hw_press("backspace")
        time.sleep(0.8)
        self.hw_press("enter")
        time.sleep(1.5)

        self.log("Starting to delete recently acquired cars!!! Please manually confirm removal is correct.")

        while self.sc_count < target_count:
            self.log(f"is_running = {self.is_running}")
            if not self.is_running:
                return False
            # 
            self.hw_press("enter")
            time.sleep(1.2)
            #
            for _ in range(6):
                if not self.is_running:
                    return False
                self.hw_press("down")
                time.sleep(0.2)
            self.hw_press("enter")
            time.sleep(0.5)
            #â€œâ€
            self.hw_press("down")
            time.sleep(0.3)
            #â€œâ€
            self.hw_press("enter")
            time.sleep(0.8)
            self.sc_count += 1
            self.log(f"Attempted to remove car {self.sc_count}/{target_count}")

        for _ in range(3):
            if not self.is_running:
                return False
            self.hw_press("esc")
            time.sleep(1.0)

        return True
    
    def find_and_remove_consumable_car_(self, target_count):
        if self.sc_count >= target_count:
            return True

        self.update_running_ui("", self.sc_count, target_count)

        self.log("Verifying / entering menu!!! Manually confirm that car removal is working correctly before running automated removal.")
        if not self.enter_menu():
            return False

        self.log("Entering Cars & Collections!!! Manually confirm that car removal is working correctly before running automated removal.")
        self.hw_press("pagedown", delay=0.15)
        time.sleep(1.0)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_buycar = self.wait_for_text(self.get_ocr_target("buy_new_and_used"), region=self.regions["left"], timeout=12, interval=0.3)
        else:
            pos_buycar = self.wait_for_image("BNandUC.png", region=self.regions["left"], threshold=0.70, timeout=12, interval=0.3, fast_mode=True)
        if not pos_buycar:
            self.log("Buy New & Used Cars screen not recognised")
            return False

        self.game_click(pos_buycar)
        time.sleep(0.8)
        self.hw_press("enter")
        time.sleep(5)

        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos_bs = self.wait_for_text(self.get_ocr_target("buy_and_sell"), region=self.regions["top"], timeout=40, interval=0.5)
        else:
            pos_bs = self.wait_for_any_image(["buyandsell-w.png", "buyandsell-b.png"], region=self.regions["top"], threshold=0.75, timeout=40, interval=0.5, fast_mode=True)
        if not pos_bs:
            self.log("Buy & Sell not found")
            return False

        self.game_click(pos_bs)
        time.sleep(1.0)

        self.hw_press("pagedown", delay=0.15)
        time.sleep(1.0)

        self.hw_press("enter")  # 
        time.sleep(2.0)
        #
        self.hw_press("y") 
        time.sleep(1.0)
        self.hw_press("enter")
        time.sleep(0.8)
        self.hw_press("esc") 
        time.sleep(1.5)
        #
        self.hw_press("enter")
        time.sleep(0.8)
        self.move_to_game_coord(5, 5)
        time.sleep(0.2)
        if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
            pos = self.wait_for_text(self.get_ocr_target("get_in_car"), region=self.regions["full_screen"], timeout=5, interval=0.2)
        else:
            pos = self.wait_for_image("rc.png", region=self.regions["full_screen"], threshold=0.65, timeout=5, interval=0.2, fast_mode=True)
        if pos:
            self.log("Get In Car found - clicking")
            self.game_click(pos) # ã€ã€‘ï¼š self.safe_click ï¼Œ
            time.sleep(2.0)
        else:
            self.log("Car already being driven, or image not found - pressing ESC twice")
            self.hw_press("esc")
            time.sleep(1.5)
            self.hw_press("esc")
        time.sleep(2.0)

        found = False
        for i in range(60):
            if not self.is_running:
                return False
            if getattr(self, "use_ocr", False) and hasattr(self, "reader"):
                pos = self.wait_for_text(self.get_ocr_target("buy_and_sell"), region=self.regions["top"], timeout=0.8, interval=0.2)
            else:
                pos = self.wait_for_any_image(["buyandsell-b.png", "buyandsell-w.png"], region=self.regions["top"], threshold=0.70, timeout=0.8, interval=0.2, fast_mode=True)
            if pos:
                self.log(f"Attempt {i + 1}: Buy & Sell detected - entering car screen")
                self.hw_press("enter")
                found = True
                break
            self.log(f"Attempt {i + 1}: Buy & Sell not detected - waiting and retrying")
            time.sleep(1.0)
        if not found:
            self.log("60Buy & Sell not found")
            return False
        
        time.sleep(1.5)
        # ï¼š
        self.hw_press("x")
        time.sleep(0.5)
        #
        self.move_to_game_coord(5, 5)
        #
        self.log("Switching sort order to Recently Acquired...")
        for _ in range(6):
            if not self.is_running:
                return False
            self.hw_press("down")
            time.sleep(0.25)
        time.sleep(0.2)
        self.hw_press("enter")
        time.sleep(1.2)
        self.log("Returning to the first item in Recently Acquired")
        # 
        self.hw_press("backspace")
        time.sleep(0.8)
        self.hw_press("enter")
        time.sleep(1.5)

        self.log("Starting to delete recently acquired cars!!! Please manually confirm removal is correct.")

        while self.sc_count < target_count:
            self.log(f"is_running = {self.is_running}")
            if not self.is_running:
                return False
            # 
            self.hw_press("enter")
            time.sleep(1.2)
            #
            for _ in range(6):
                if not self.is_running:
                    return False
                self.hw_press("down")
                time.sleep(0.2)
            self.hw_press("enter")
            time.sleep(0.5)
            #â€œâ€
            self.hw_press("down")
            time.sleep(0.3)
            #â€œâ€
            self.hw_press("enter")
            time.sleep(0.8)
            self.sc_count += 1
            self.log(f"Attempted to remove car {self.sc_count}/{target_count}")

        for _ in range(3):
            if not self.is_running:
                return False
            self.hw_press("esc")
            time.sleep(1.0)

        return True
    
    #===============================
    #--------
    #===============================
if __name__ == "__main__":
    app = FH_UltimateBot()
    app.mainloop()
