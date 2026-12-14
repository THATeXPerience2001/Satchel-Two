# Satchel:Two
# Finally a client that actually looks nice!

print(r"  _________       __         .__           .__       ___________               ")
print(r" /   _____/____ _/  |_  ____ |  |__   ____ |  |   /\ \__    ___/_  _  ______   ")
print(r" \_____  \\__  \\   __\/ ___\|  |  \_/ __ \|  |   \/   |    |  \ \/ \/ /  _ \  ")
print(r" /        \/ __ \|  | \  \___|   Y  \  ___/|  |__ /\   |    |   \     (  <_> ) ")
print(r"/_______  (____  /__|  \___  >___|  /\___  >____/ \/   |____|    \/\_/ \____/  ")

print("Satchel:Two CONSOLE")
print("Version: 1.2a - Bucket")

# Library Setup

try:
    import tkinter as tk
    import customtkinter as ctk
    from PIL import Image, ImageFile
    import urllib.request
    import sys
    import os
    import re
    import pandas as pd
    from pathlib import Path
    import tkinterweb
    from tkinterweb import HtmlFrame
    import homeworklib
    import base64
    import requests
    import webbrowser
    from datetime import datetime
    import time
    import yaml
    print("Libraries loaded OK!")

except Exception as e:
    print(f"Satchel:Two encountered an error while importing necessary modules or libraries: {e}")

# All the config lines ect...

projfile = os.path.realpath(__file__)
dir = os.path.dirname(projfile)
requests.packages.urllib3.disable_warnings()
opener = urllib.request.build_opener()
opener.addheaders = [('User-agent', 'Mozilla/5.0')]
urllib.request.install_opener(opener)
deftheme = str(dir + "/lunchtime.json")
ctk.set_default_color_theme(deftheme)
hw = homeworklib.homework()
global testmode
testmode = False
tkinterweb.utilities.DARK_STYLE = """
/* Additional stylesheet to be loaded whenever dark mode is enabled. */
/* Display properties document body. */
HTML, BODY {
  background-color: #232323;
  color: #ffffff;
}

/* Display properties for mark elements. */
MARK {
    background: #8c7c00;
}

/* Display properties for hyperlinks */
:link    { color: #7768d9; }
:visited { color: #5245a8; }

/* Display properties for form items. */
INPUT, TEXTAREA, SELECT, BUTTON { 
  background-color: #171524;
  color: #ffffff;
}
INPUT[type="submit"],INPUT[type="button"], INPUT[type="reset"], BUTTON {
  background-color: #171524;
  color: #ffffff;
  color: tcl(::tkhtml::if_disabled #666666 #ffffff);
}
"""

# Setting directories and DPI Scaling

if sys.platform == "win32":
    os.system(rf'mkdir "%userprofile%\Documents\SatchelTwo" > NUL 2>&1')
    os.system(rf'mkdir "%userprofile%\Documents\SatchelTwo\Download" > NUL 2>&1')
    ctk.deactivate_automatic_dpi_awareness()
else:
    os.system(rf"mkdir ~/SatchelTwo/ > {os.devnull} 2>&1")
    os.system(rf"mkdir ~/SatchelTwo/Download/ > {os.devnull} 2>&1")

# Windows uses a different file structure

if sys.platform == "win32":
    home = Path.home()
    dldir = home / "Documents" / "SatchelTwo" / "Download"
    dldir = str(dldir) + "\\"
else:
    dldir = os.path.expanduser("~/SatchelTwo/Download/")

calendarlocation = 0

# Checking for platform configuration to get an actual path setup

if sys.platform == "win32":
    calendarlocation = home / "Documents" / "SatchelTwo" / "Download" / "cleaned.csv"
elif sys.platform == "darwin" or sys.platform == "linux":
    calendarlocation = os.path.expanduser("~/SatchelTwo/Download/cleaned.csv")
else:
    raise Exception("Sorry, whatever obscure platform you're using is not supported!")
    # I've run Satchel:Two on some REALLY obscure stuff, and that's only when this error shows up.

if os.path.isfile("config.yaml") == False:
    with open("config.yaml", "w") as conf:
        yaml.safe_dump({'currentTheme': 'Light', 'key': None, 'photoEnabled': True, 'nameEnabled': True, 'htmlScale': 1, 'dpiScalingEnabled': False, 'prevAssignments': 0}, conf)
        conf.close()

with open("config.yaml", "r") as conf:
    s2config = yaml.safe_load(conf)
    if s2config == None:
        with open("config.yaml", "w") as conf:
                yaml.safe_dump({'currentTheme': 'Light', 'key': None, 'photoEnabled': True, 'nameEnabled': True, 'htmlScale': 1, 'dpiScalingEnabled': False, 'prevAssignments': 0}, conf)
                conf.close()
    conf.close()

# Settings window

def openSettings():

    with open("config.yaml", "r") as conf:
        s2config = yaml.safe_load(conf)

    # Toggling the profile photo
    # These write to the YAML config
    
    def togglePhoto(value):
        with open("config.yaml", "r") as conf:
            s2config = yaml.safe_load(conf)
            if s2config["photoEnabled"] == False:
                with open("config.yaml", "w") as conf:
                    s2config["photoEnabled"] = True
                    yaml.safe_dump(s2config, conf)
            else:
                with open("config.yaml", "w") as conf:
                    s2config["photoEnabled"] = False
                    yaml.safe_dump(s2config, conf)
        conf.close()

    # Toggling the name badge in the main UI    

    def toggleName(value):
        with open("config.yaml", "r") as conf:
            s2config = yaml.safe_load(conf)
            if s2config["nameEnabled"] == False:
                with open("config.yaml", "w") as conf:
                    s2config["nameEnabled"] = True
                    yaml.safe_dump(s2config, conf)
            else:
                with open("config.yaml", "w") as conf:
                    s2config["nameEnabled"] = False
                    yaml.safe_dump(s2config, conf)
        conf.close()

    # Adjusting the scale of the HTML Viewer
    # And a fix for inconsistent decimal values with CTkSlider

    def adjustScale(value):
        if value == (1.2999999999999998):
            scl = 1.3
        else:
            scl = value

        with open("config.yaml", "r") as conf:
            s2config = yaml.safe_load(conf)
            with open("config.yaml", "w") as conf:
                s2config["htmlScale"] = float(scl)
                yaml.safe_dump(s2config, conf)
        conf.close()
        

    # Config for Settings/About window

    about = ctk.CTkToplevel(root)
    about.title("Satchel:Two Settings")
    about.geometry("640x340")  
    about.resizable(False, False)
    appearance = ctk.get_appearance_mode()
    if appearance == "dark":
        aLg = ctk.CTkImage(dark_image = str(dir + "/Assets/newlogotransparent.png"), size = (128,80))
        aBox = ctk.CTkImage(dark_image = str(dir + "/Assets/aboutboxdark.png"), size = (300,320))
        about.wm_iconphoto(True, tk.PhotoImage(file = dir + "/Assets/Dark.png"))
    else:
        aLg = ctk.CTkImage(light_image = str(dir + "/Assets/newlogotransparent.png"), size = (128,80))
        aBox = ctk.CTkImage(light_image = str(dir + "/Assets/aboutboxlight.png"), size = (300,320))
        about.wm_iconphoto(True, tk.PhotoImage(file = dir + "/Assets/Dark.png"))
    if s2config["photoEnabled"] == False:
        photoOn = ctk.StringVar(value="false")
    else:
        photoOn = ctk.StringVar(value="true")
    if s2config["nameEnabled"] == False:
        nameOn = ctk.StringVar(value="false")
    else:
        nameOn = ctk.StringVar(value="true")
    photoOn = ctk.CTkSwitch(about, text="Show Profile Photo", command=togglePhoto, variable=photoOn, onvalue="true", offvalue="false", button_color=("#eeeeee", "#323232"), button_hover_color=("#dddddd", "#434343"), fg_color_checked=("#6472CD"))
    nameOn = ctk.CTkSwitch(about, text="Show Name", command=toggleName, variable=nameOn, onvalue="true", offvalue="false", button_color=("#eeeeee", "#323232"), button_hover_color=("#dddddd", "#434343"), fg_color_checked=("#6472CD"))
    htmlscaletext = ctk.CTkLabel(about, text="Assignment Viewer Text Scale", fg_color="transparent")
    htmlScaleslider = ctk.CTkSlider(about, from_=1, to=2, number_of_steps=10, command=adjustScale, button_color=("#eeeeee", "#323232"), button_hover_color=("#dddddd", "#434343"), progress_color=("#6472CD"),)
    buttonaccount = ctk.CTkButton(about, text = "Log Out", command = lambda: login(startup=False), fg_color=("#eeeeee", "#6D78CF"), bg_color = ("#ffffff", "#323232"), hover_color = ("#F0EEE5", "#6472CD"), text_color = ("#232323", "#ffffff"))
    with open("config.yaml", "r") as conf:
        s2config = yaml.safe_load(conf)
        htmlScaleslider.set(s2config["htmlScale"])
    conf.close()
    aboutLogo = ctk.CTkLabel(about, image = aLg, text="", fg_color=("transparent"), bg_color="transparent")    
    aboutBox = ctk.CTkLabel(about, image = aBox, text="", fg_color=("transparent"), bg_color="transparent")
    aboutText = ctk.CTkLabel(about, text="Satchel:Two", fg_color=("transparent"), bg_color="transparent")
    aboutVersion = ctk.CTkLabel(about, text = "Version 1.2a - Bucket", fg_color=("transparent"), bg_color="transparent")
    aboutUs = ctk.CTkLabel(about, text = "Coded by Aaron McCormick", fg_color=("transparent"), bg_color="transparent")
    if sys.platform == "win32" or sys.platform == "linux":
        aboutSettingsTitle = ctk.CTkLabel(about, text = "Settings", fg_color=("transparent"), font=robototitle)
    else:
        aboutSettingsTitle = ctk.CTkLabel(about, text = "Settings", fg_color=("transparent"), font=sfprotitle)
    aboutSettingsText = ctk.CTkLabel(about, text = "Some of these options require a restart of Satchel:Two", fg_color=("transparent"), wraplength=250, justify="left")
    
    # Placing all of the defined widgets
    
    aboutLogo.place(x = 480, y = 120, anchor = tk.CENTER)
    aboutLogo.lift()
    aboutUs.place(x = 480, y = 180, anchor = tk.CENTER)
    aboutText.place(x = 480, y = 200, anchor = tk.CENTER)
    aboutVersion.place(x = 480, y = 220, anchor = tk.CENTER)
    aboutBox.place(x = 480, y = 170, anchor = tk.CENTER)
    photoOn.place(x = 100, y = 80, anchor = tk.CENTER)
    nameOn.place(x = 78, y = 105, anchor = tk.CENTER)
    htmlScaleslider.place(x = 121, y = 170, anchor = tk.CENTER)
    htmlscaletext.place(x = 115, y = 140, anchor = tk.CENTER)
    buttonaccount.place(x = 115, y = 220, anchor = tk.CENTER)
    aboutSettingsText.place(x = 140, y = 300, anchor = tk.CENTER)
    aboutSettingsTitle.place(x = 70, y = 20, anchor = tk.CENTER)
    aboutBox.lower()
    aboutText.lift()
    aboutUs.lift()

    about.mainloop()

# Dedicated function for handling errors, troubleshooting can be found in the Wiki.

def throwError(code):
    errorwin = ctk.CTkToplevel(root)
    errorwin.configure(fg_color=("#ffffff", "#232323"))
    errorwin.title("Satchel:Two")
    errorwin.geometry("360x180")
    errorwin.resizable(False, False)
    close = ctk.CTkButton(errorwin, text = "Close", command = errorwin.destroy, fg_color = "#6472CD", bg_color=("#ffffff", "#232323"), hover_color = "#4D589C", text_color = "#FFFFFF")
    tryagain = ctk.CTkButton(errorwin, text = "Try Again?", command = errorwin.destroy, fg_color = "#6472CD", bg_color=("#ffffff", "#232323"), hover_color = "#4D589C", text_color = "#FFFFFF")
    relog = ctk.CTkButton(errorwin, text = "Press 'Log Out' to try again", command = errorwin.destroy, fg_color = "#6472CD", bg_color=("#ffffff", "#232323"), hover_color = "#4D589C", text_color = "#FFFFFF")
    endmain = ctk.CTkButton(errorwin, text = "Exit", command = root.destroy, fg_color = "#6472CD", bg_color=("#ffffff", "#232323"), hover_color = "#4D589C", text_color = "#FFFFFF")
    ebadGateway = ctk.CTkLabel(errorwin, text="We failed to fetch your assignments! CODE = YIPEE", bg_color=("#ffffff", "#232323"))
    eNetwork = ctk.CTkLabel(errorwin, text = "We encountered a network error! CODE = WIFFY", bg_color=("#ffffff", "#232323"))
    eCritical = ctk.CTkLabel(errorwin, text = "Satchel:Two has encountered a critical error! CODE = REQUIES", bg_color=("#ffffff", "#232323"))
    eBadApi = ctk.CTkLabel(errorwin, text = "Your API key is invalid! CODE = FOOLISHNESS", bg_color=("#ffffff", "#232323"))
    eExpired = ctk.CTkLabel(errorwin, text = "Your token has expired! CODE = SOURMILK", bg_color=("#ffffff", "#232323"))
    eBadApin = ctk.CTkLabel(errorwin, text = "You didn't put in anything! CODE = SILLY", bg_color=("#ffffff", "#232323"))
    if code == "badGateway":
        ebadGateway.place(x = 180, y = 40, anchor = tk.CENTER)
        tryagain.place(x = 180, y = 80, anchor = tk.CENTER)
        print("ERROR: HTTP 502 - Bad Gateway") 
    if code == "network":
        eNetwork.place(x = 180, y = 40, anchor = tk.CENTER)
        tryagain.place(x = 180, y = 80, anchor = tk.CENTER) 
        print("ERROR: Network issue detected!")
    if code == "critical":
        eCritical.place(x = 180, y = 40, anchor = tk.CENTER)
        endmain.place(x = 180, y = 80, anchor = tk.CENTER)
        root.destroy()
        print("CRITICAL FAILURE DETECTED! Terminating...")
        raise Exception("Satchel:Two has encountered an unrecoverable error and has been closed.")
    if code == "badApi":
        eBadApi.place(x = 180, y = 40, anchor = tk.CENTER)
        relog.place(x = 180, y = 80, anchor = tk.CENTER)
        print("ERROR: Bad API token!")
    if code == "expired":
        eExpired.place(x = 180, y = 40, anchor = tk.CENTER)
        relog.place(x = 180, y = 80, anchor = tk.CENTER)
        raise Exception("ERROR: Expired token!")
    if code == "badApin":
        eBadApin.place(x = 180, y = 40, anchor = tk.CENTER)
        relog.place(x = 180, y = 80, anchor = tk.CENTER)
        print("ERROR: No API token recieved!")
        

# Login function that also validates the Print Homework URL before extracting the API Token.

def login(startup):
    ok = False
    buttonsatchelone.configure(state = "disabled")
    buttonsatchelone.lift()
    buttonhandin.lift()
    buttonassignments.configure(state = "disabled")
    global summarypos
    summarypos = 0
    root.update()
    global apitoken    
    # Checking for a stored api url in the YAML config
    # It isn't encrypted because it doesn't store any credentials plus it's not shared online
    # which may seem controversial but it expires after a month and requires this program to really
    # do anything with it. ¯\_(ツ)_/¯
    with open("config.yaml", "r") as conf:
            s2config = yaml.safe_load(conf)

    if startup == True and s2config["key"] != None:
        apitoken = s2config["key"]
    elif startup != True:
        loginprompt = ctk.CTkInputDialog(title = "Satchel:Two Login", text = "Welcome back! Please enter your Print Homework URL to log in.", fg_color=("#ffffff", "#232323"))
        apitoken = loginprompt.get_input()
    else:
        loginprompt = ctk.CTkInputDialog(title = "Satchel:Two Login", text = "Welcome back! Please enter your Print Homework URL to log in.", fg_color=("#ffffff", "#232323"))
        apitoken = loginprompt.get_input()
    
    global printhwurl
    global studenttoken
    conf.close()
    
    #  Checking if the apitoken is nothing because the user does not understand the concept of "pasting".

    if apitoken == None or apitoken == "":
        loginprompt.destroy()
        apitoken = ""
        buttonassignments.configure(state = "disabled")
        throwError("badApin")
    elif apitoken == "TEST":
        apitoken = "TEST"
    else:
        # Decoding the 3 variants of the url to obtain the api token.
        # Issue #10 patched by changing method.
        printhwurl = apitoken
        auth = str((apitoken.split("smhw_token=", 1)[1]))
        dec = str(base64.b64decode(auth))
        #Handling expired tokens
        expdate = re.search(r'(?<=expiry_date=)(.*?)(?=T)', dec)
        if expdate:
            expiry_date = expdate.group(1)
        expiry = expiry_date.replace("-", " ")
        date = str(datetime.today()).split()[0]
        date = date.replace("-", " ")
        expcomp = datetime.strptime(expiry, "%Y %m %d")
        datecomp = datetime.strptime(date, "%Y %m %d")
        if expcomp <= datecomp: #Comparing the dates to see if the token is past expiry
            expiredtoken = True
        else:
            expiredtoken = False
        sdttkn = re.search(r'(?<=user_id=)(.*?)(?=&)', dec)
        if sdttkn:
            studenttoken = sdttkn.group(1)
        apitoken = auth
 
    global testmode

    # Checks if the input is nothing to avoid a type error.
    if len(apitoken) < 1:
        apitoken = ""
        buttonassignments.configure(state = "disabled")
        throwError("badApin")
    
    else:   # If it passes, check if it's divisible by 4 so it can be base64 decoded.
        if len(apitoken) % 4 != 0:
            apitoken = ""
            buttonassignments.configure(state = "disabled")
            throwError("badApi")
        else:
            if apitoken == "TEST":
                testmode = True
            else:
                decoded = dec

            # Checks if the decoded token begins with user_id to verify it's valid,
            # or if the software is enabling test mode.
            if testmode == True:
                print("TEST MODE ACTIVE - API DISABLED")
                buttonassignments.configure(state = "disabled")
                userinfo = "TEST"
            elif "user_id" in dec == False:
                apitoken = ""
                throwError("badApi")
                buttonassignments.configure(state = "disabled")
                print("Invalid login detected!")
            elif expiredtoken == True:
                apitoken = ""
                throwError("expired")
                buttonassignments.configure(state = "disabled")
            else:
                print("Logged in OK!")
                buttonassignments.configure(state = "normal")
                uinf = homeworklib.homework()
                userinfo = uinf.getInfo(myprinthwurl = printhwurl)

                # Interfacing with the API to fetch the student name and avatar

                global forename
                global surname
                global fullname

                # Accounting for test mode

                if userinfo != "TEST":
                    forename = userinfo[0]
                    surname = userinfo[1]
                    avatar = userinfo[2]
                    fullname = (forename + " " + surname)
                else:
                    forename = "Test"
                    surname = "Mode"
                    avatar = (dir + "/Assets/light.png")
                    fullname = (forename + " " + surname)

                if userinfo != "TEST":
                    with open("config.yaml", "r") as conf:
                        s2config = yaml.safe_load(conf)
                    with open("config.yaml", "w") as conf:
                        s2config["key"] = str(printhwurl)
                        yaml.safe_dump(s2config, conf)
                
                # Reporting back to the debug log and updating UI for user

                print("Welcome back,", forename, surname, "!")
                if userinfo == "TEST":
                    avtr = ctk.CTkImage(light_image=avatar, width=96, height=136)
                else:
                    urllib.request.urlretrieve(avatar, dldir + "avatar.jpeg")
                    avtr = ctk.CTkImage(light_image=(str(dldir + "avatar.jpeg")), width=90, height=130)
                name = ctk.CTkLabel(root, text = fullname, text_color=("#232323", "#ffffff"), corner_radius=6, width = 140, height = 45, wraplength = 120, bg_color = ("#6472CD", "#384079"), fg_color=("#ffffff", "#232323"))
                avatarframe = ctk.CTkFrame(root, border_color = ("#ffffff", "#232323"), border_width = 5, corner_radius=6, width = 100, height = 140, bg_color=("#5D67B4","#384079"))
                avatarpic = ctk.CTkLabel(avatarframe, image = avtr, text="", border_spacing=0)
                if s2config["photoEnabled"] == True:
                    avatarframe.place(x = 80, y = 360, anchor=tk.CENTER)
                    avatarpic.place(x = 50, y = 70, anchor=tk.CENTER)
                if s2config["nameEnabled"] == True:
                    name.place(x = 80, y = 460, anchor=tk.CENTER)
                name.lift()
                conf.close()
                root.update()
    
    
# The incredibly long and sort of unoptimised function to fetch all of the assignments

def assignments():
    # Getting the UI ready
    root.update()
    buttonassignments.configure(state = "disabled")
    buttonabout.configure(state = "disabled")
    greeting.destroy()
    htmlviewer.load_url("about:blank")
    pleasewait = ctk.CTkLabel(root, text = "Please wait... Downloading assignments...", text_color = ("#232323", "#ffffff"), bg_color=("#ffffff", "#232323"))
    pleasewait.place(x = 480, y = 300, anchor = tk.CENTER)
    pleasewait.place(aboveThis = None)
    root.update()

    # Setting up proper authentication for Requests

    auth = apitoken

    url = "https://api.satchelone.com/api/students/" + studenttoken
    params = {
        "include": "user_private_info"
    }

    headers = {
        "Accept": "application/smhw.v2021.5+json",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Referer": "https://www.satchelone.com/todos/upcoming",
        "X-Platform": "web",
        "Authorization": ("Bearer" + auth ),
        "Origin": "https://www.satchelone.com",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "If-None-Match": 'W/"72d6b5ac5b8eec8c5f5ce2e0d1f5979a"',
        "User-Agent": (
            "python-requests/2.32.5"
        ),
    }

    response = requests.get(url, headers=headers, params=params, verify = False)
    # Getting the response headers to extract the calendar token

    # Raise an exception for HTTP errors
    response.raise_for_status()

    # Parse the JSON response from the SatchelOne API
    data = response.json()

    # Getting that info from the response JSON
    upi = data.get("user_private_infos", [{}])[0]

    # Passing the calendar url into the fetchlib library to setup the calendar, similar to fetch.py from the CLI
    calendartoken = upi.get("calendar_token")
    calendarurl = ("https://api.satchelone.com/icalendars.ics?token=" + str(calendartoken))
    
    hwt = homeworklib.homework()
    hwt.getCalendar(apiurl=calendarurl)

    # Setting encoding because Windows hates me still

    if sys.platform == "win32":
        df = pd.read_csv(calendarlocation, encoding="utf-8", usecols=["UID", "Homework Title", "URL"])
    else:
        df = pd.read_csv(calendarlocation, usecols=["UID", "Homework Title", "URL"])
    uid_list = df["UID"].tolist()
    global summarylist
    summarylist = df["Homework Title"].tolist()

    # Messing with self created assignments

    #selfassign = os.listdir(dldir)
    #for item in selfassign:
    #    if item.endswith(".html") and item.startswith("S"):
    #        print(str(item))
    #        print(str(item.split("S")[1]))
    #        uid_list.append(str(item))
    #        summarylist.append(str(item.split("S")))
            

    urllist = df["URL"].tolist()
    # Exceptions for weird assignment types
    for x in urllist:
        if "quizzes" in x:
            quizno = urllist.index(x)
            uid_list[quizno] = str("Q" + str(uid_list[quizno]))
        if "class-tests" in x:
            testno = urllist.index(x)
            uid_list[testno] = str("CT" + str(uid_list[testno]))

    # Deleting all the assignments that are no longer present
    # and preserving assignments to avoid redownloading
    # as well as more self made assignment testing

    todelete = os.listdir(dldir)

    for item in todelete:
        if item.endswith(".html") and item.startswith("S") == False and str(item.removesuffix(".html")) in uid_list == False:
            os.remove(os.path.join(dldir, item))

    # Preparing to download assignments

    count = 0
    global downloads
    downloads = []

    # Attempt to download all the homework files as HTML's

    try:
        while count < (len(uid_list)):
            print(f"\rDownloading assignment:", count, end="", flush=True)
            uid_current = str(uid_list[count])
            if "Q" in uid_current:
                uid_current = uid_current.replace("Q", "")
                assignment = hw.getHomework(uid_current, printhwurl, dldir, "quizzes") # Accounting for quizzes
            elif "CT" in uid_current:
                uid_current = uid_current.replace("CT", "")
                assignment = hw.getHomework(uid_current, printhwurl, dldir, "class_tests") # Accounting for class tests
            elif uid_current.startswith("S"):
                assignment = hw.getHomework(uid_current, printhwurl, dldir, "self") # Accounting for self made assignments
            else:
                assignment = hw.getHomework(uid_current, printhwurl, dldir, "homeworks") # Regular assignments
            
            if assignment[5] == "00000000": # Handling deleted or unavailable assignments
                downloads.append("00000000.html")
            elif assignment == "SELFMADE":
                downloads.append(uid_current + ".html") # Even more selfmade accounting
            else:
                downloads.append(uid_current + ".html") # This is literally the same as the previous - why? Idk. 
                   
            count = count + 1

        print()
        print("Todos fetched successfully!")
        global ok
        ok = True
    # Throw an error for BadGateways (Low chance now due to change in methods)
    except urllib.error.HTTPError as e:
        if e.code == 502:
            throwError("badGateway")
            summarylist = []
            ok = False
            pleasewait.destroy()
        if e.code == 404:
            pass
        else:   # Throw an error for internet connection
            throwError("network")
            summarylist = []
            ok = False
            pleasewait.destroy()
    except ("ConnectionAbortedError", "ConnectionError", "ConnectionRefusedError", "ConnectionResetError", "BadGateway"):
        throwError("network") # Treat any other errors as network errors which are most likely.
        summarylist = []
        ok = False
        pleasewait.destroy()

    # Create a list of all of the HTML's in the downloads directory
    htmllist = []
    global htmls
    htmls = os.listdir(dldir)
    for item in htmls:
        if item.endswith(".html"):
            htmllist.append(item)

    # Stop the UI after updating
    pleasewait.destroy()
    root.update()
    if ok == True:
        htmlviewer.load_file(dldir + (downloads[0]))
        buttonsatchelone.configure(state = "disabled")
        buttonhandin.configure(state = "disabled")
        buttonsatchelone.lift()
        buttonhandin.lift()
        buttoncreatehw.lift()
        global summarypos
        summarypos = 0
        htmlviewer.load_url("about:blank")
        root.update()

        # Show a toast to say that assignments have finished downloading
        if sys.platform == "win32" or sys.platform == "linux":
            pHwFetched = ctk.CTkToast(None, title = "Satchel:Two", text = "Homework has been fetched!", fg_color=("#ffffff", "#232323"), fg_color_header="#6472CD", duration=5000) 
        else:
            pHwFetched = ctk.CTkToast(None, title = "Satchel:Two", text = "Homework has been fetched!", fg_color=("#ffffff", "#232323"), fg_color_header="#6472CD", duration=5000, anchor="ne") 
        pHwFetched.show()
        
        buttonassignments.configure(state = "normal")
        buttonabout.configure(state = "normal")
        for widget in assignmentsframe.winfo_children():
            widget.destroy()

        for x in summarylist:
            item_frame = ctk.CTkFrame(master=assignmentsframe, border_color=("#ffffff", "#232323"), border_width=0, fg_color=("#ffffff", "#232323"))
            item_frame.pack(padx=5, pady=3, fill="x")

            assignmentitem = ctk.CTkButton(item_frame, text=x, height=50, bg_color=("#ffffff", "#232323"), fg_color = ("#6472CD", "#444D8B"), hover_color = ("#444D8B"), anchor = tk.CENTER, wraplength=150, justify="left")
            assignmentitem.pack(fill="x", padx=5, pady=5)
            assignmentitem.configure(command = lambda assignmentselection = x: assignments_callback(choice=assignmentselection))

        with open("config.yaml", "w") as conf:
            s2config["prevAssignments"] = len(uid_list)
            yaml.safe_dump(s2config, conf)
            conf.close()

        assignmentcounter.configure(text = ("Assignments:", len(uid_list)))

        root.update()
   
# Creating a callback for the assignments list

def assignments_callback(choice) -> None:
    global summarypos
    global currentstatus
    global currentid
    summarypos = summarylist.index(choice)
    selection = downloads[summarypos]
    currentid = selection[:-5]
    buttonsatchelone.configure(state = "normal") # Patched Issue 7
    currentstatus = hw.getTodos(myprinthwurl=printhwurl, taskid=currentid)
    if currentstatus == [None, None]:
        buttonhandin.configure(state = "disabled", text = "Network Error")
    elif currentstatus[1] == True:
        buttonhandin.configure(state = "normal", text = "Withdraw Assignment") #If the assignment is handed in, withdraw it.
    elif currentstatus[1] == False:
        buttonhandin.configure(state = "normal", text = "Hand In Assignment") #If the assignmnet is outstanding, hand it in.
    htmlviewer.load_file(dldir + selection)
    buttonsatchelone.lift()
    buttonhandin.lift()
    buttoncreatehw.lift()
    root.update()

#Callback for handing in and withdrawing assignments

def hand_in():
    global currentstatus
    global currentid
    currentstatus = hw.getTodos(myprinthwurl=printhwurl, taskid=currentid)
    taskstatus = hw.handIn(classtaskid=currentstatus[0], myprinthwurl=printhwurl, status=currentstatus[1])
    if taskstatus == True:
        buttonhandin.configure(text = "Withdraw Assignment")
        root.update()
    else:
        buttonhandin.configure(text = "Hand In Assignment")
        root.update()

# Themeing options

def themecallback():
    with open("config.yaml", "r") as conf:
        s2config = yaml.safe_load(conf)

    if s2config["currentTheme"] == "Light":
        ctk.set_appearance_mode("Dark")
        root.wm_iconphoto(True, tk.PhotoImage(file = dir + "/Assets/Dark.png"))
        with open("config.yaml", "w") as conf:
            s2config["currentTheme"] = "Dark"
            yaml.safe_dump(s2config, conf)        
        htmlviewer.configure(dark_theme_enabled = True)
        htmlviewer.reload()
        root.update()
    else:
        ctk.set_appearance_mode("Light")
        
        root.wm_iconphoto(True, tk.PhotoImage(file = dir + "/Assets/Light.png"))
        with open("config.yaml", "w") as conf:
            s2config["currentTheme"] = "Light"
            yaml.safe_dump(s2config, conf)
        htmlviewer.configure(dark_theme_enabled = False)
        htmlviewer.reload()
        root.update()

# Callback to open the assignment on Satchel:One

def onecallback():
    df = pd.read_csv(calendarlocation, encoding="utf-8", usecols=["URL"])
    URLList = df["URL"].tolist()
    satchelpage = URLList[summarypos]
    webbrowser.open(str(satchelpage), new = 0, autoraise = True)

def createcallback():
    print("How did you press this? This isn't even finished yet!")
    buttoncreatehw.lift()

# Main GUI initialisation

ImageFile.LOAD_TRUNCATED_IMAGES = True
root = ctk.CTk()
root.geometry("1024x640")
root.title("Satchel:Two")
root.config(bg="#ffffff")
root.configure(fg_color=("#ffffff", "#232323"))
root.resizable(False, False)
if sys.platform == "win32":
    root.after(201, lambda :root.iconbitmap(dir + "/Assets/newlogowin32ico.ico"))
if sys.platform == "darwin":
    menubar = tk.Menu(root)
    menubar.place()
    root.configure(menu=menubar, title="Satchel:Two")
    root.update()


# Telling CTK where the assets are
lg = ctk.CTkImage(light_image = str(dir + "/Assets/newlogolight.png"), dark_image = str(dir + "/Assets/newlogodark.png"), width=128, height=80)
sb = ctk.CTkImage(light_image = str(dir + "/Assets/sidebarlight.png"), dark_image = str(dir + "/Assets/sidebardark.png"), width=160, height=640)
imagelogo = ctk.CTkLabel(root, image = lg, text="", border_spacing=0, bg_color="transparent")
imagesidebar = ctk.CTkLabel(root, image = sb,text="", border_spacing=0)

assignmentsframe = ctk.CTkScrollableFrame(root, width = 200, height = 546, fg_color = ("#6472CD","#31386A"), corner_radius = 12, border_color="#6472CD")
assignmentsframe.place(x = 915, y = 360, anchor = tk.CENTER)

# Setting up the assignment counter
global asgnmtcounter
asgnmtcounter = 0

with open("config.yaml", "r") as conf:
        s2config = yaml.safe_load(conf)
        asgnmtcounter = s2config["prevAssignments"]
        conf.close()

counterframe = ctk.CTkFrame(root, width = 200, height = 76, fg_color = ("#6472CD","#31386A"), corner_radius = 12, border_color="#6472CD",)
counterframe.place(x = 915, y = 44, anchor = tk.CENTER)
if sys.platform != "darwin":
    assignmentcounter = ctk.CTkLabel(counterframe, text = ("Assignments:", asgnmtcounter), fg_color=("#ffffff", "#232323"), bg_color = "transparent", width = 180, height = 60, corner_radius = 6, font = ctk.CTkFont(family="SF Pro Rounded Regular", size=20))
else:
    assignmentcounter = ctk.CTkLabel(counterframe, text = ("Assignments:", asgnmtcounter), fg_color=("#ffffff", "#232323"), bg_color = "transparent", width = 180, height = 60, corner_radius = 6, font = ctk.CTkFont(family="SF Pro Rounded Regular", size=20))
assignmentcounter.place(x = 100, y = 38, anchor = tk.CENTER)

root.update()

# Assignments Button
buttonassignments = ctk.CTkButton(root, state = "normal", text = "Fetch Assignments", command = assignments, fg_color=("#ffffff", "#232323"), bg_color = ("#8A92E9", "#31386A"), hover_color = ("#F0EEE5", "#232323"), text_color = ("#232323", "#ffffff"))
# About Button
buttonabout = ctk.CTkButton(root, text = "Settings", command = openSettings, fg_color=("#ffffff", "#232323"), bg_color = ("#6472CD", "#444D8B"), hover_color = ("#F0EEE5", "#232323"), text_color = ("#232323", "#ffffff"))
# Theme Toggle button
buttonthemetoggle = ctk.CTkButton(root, text = "Change Theme", command = themecallback, fg_color=("#ffffff", "#232323"), bg_color = ("#6472CD", "#444D8B"), hover_color = ("#F0EEE5", "#232323"), text_color = ("#232323", "#ffffff"))
# Hand in button
buttonhandin = ctk.CTkButton(root, text = "Hand In", command = hand_in, fg_color=("#ffffff", "#232323"), bg_color = ("#8A92E9", "#31386A"), hover_color = ("#F0EEE5", "#232323"), text_color = ("#232323", "#ffffff"))
# Go to Satchel:One button
buttonsatchelone = ctk.CTkButton(root, text = "View on Satchel:One", command = onecallback, fg_color=("#ffffff", "#232323"), bg_color = ("#6472CD", "#31386A"), hover_color = ("#F0EEE5", "#232323"), text_color = ("#232323", "#ffffff"))
# Homework Creation button
buttoncreatehw = ctk.CTkButton(root, text = "Create Assignment", command = createcallback, fg_color=("#ffffff", "#232323"), bg_color = ("#6472CD", "#3F367A"), hover_color = ("#F0EEE5", "#232323"), text_color = ("#232323", "#ffffff"))
buttoncreatehw.configure(state = "disabled")

# Placing defined widgets

imagesidebar.place(x = 80, y = 320, anchor = tk.CENTER)
imagelogo.place(x = 80, y = 60, anchor = tk.CENTER)
imagelogo.lift() # Simply here so the logo displays over the sidebar
buttonassignments.place(x = 80, y = 140, anchor = tk.CENTER)
buttonabout.place(x = 80, y = 612, anchor = tk.CENTER)
buttonsatchelone.place(x = 80, y = 204, anchor = tk.CENTER)
buttonhandin.place(x = 80, y = 172, anchor = tk.CENTER)
buttoncreatehw.place(x = 80, y = 236, anchor = tk.CENTER)
buttonthemetoggle.place(x = 80, y = 580, anchor = tk.CENTER)

# Other stuff that needs configuring

sfpro = ctk.CTkFont(family="SF Pro Rounded Regular", size=19)
sfprotitle = ctk.CTkFont(family="SF Pro Rounded Regular", size=28)
robototitle = ctk.CTkFont(family="Roboto", size=28)

# Disabling while on landing page
buttonsatchelone.configure(state = "disabled")
buttonhandin.configure(state = "disabled")

# Calling the login prompt from startup

login(startup=True)

# Clock and greeting string

hour = int(time.strftime("%H"))
minute = int(time.strftime("%M"))
time = (str(hour), ":", str(minute))
if hour < 12:
    greet = "Good Morning"
elif hour >= 12 and not hour > 16:
    greet = "Good Afternoon"
else:
    greet = "Good Evening"

if testmode != True:
    if sys.platform == "win32" or sys.platform == "linux":
        greeting = ctk.CTkLabel(root, text = greet + ", " + str(forename), font = robototitle)
    else:
        greeting = ctk.CTkLabel(root, text = greet + ", " + str(forename), font = sfprotitle)
else:
    greeting = ctk.CTkLabel(root, text = greet, font = sfprotitle)

greeting.place(x = 165, y = 40)
root.update()

# Initialising theme and HTML viewer

with open("config.yaml", "r") as conf:
    s2config = yaml.safe_load(conf)
    htmlscale = s2config["htmlScale"]
    conf.close()

# Handling opening hyperlinks in the default web browser instead of TkinterWeb

def open_link_external(hyperlink):
    webbrowser.open(hyperlink)
    return "break"

# HTML Assignment viewer powered by TKinterweb-TKHTML

global htmlviewer
htmlviewer = HtmlFrame(root, messages_enabled=False, javascript_enabled=True, images_enabled=True, zoom=htmlscale, on_link_click=open_link_external)
htmlviewer.place(x = 485, y = 320, height = 620, width = 640, anchor=tk.CENTER)
forceFont = """
* {
    font-family: "SF Pro Text", Roboto, sans-serif !important;
    font-size: 14px !important;
}
"""
htmlviewer.bind("<<DoneLoading>>", lambda event: htmlviewer.add_css(forceFont))
htmlviewer.load_url("about:blank")
htmlviewer.lower()

# Getting the config to set the theme initally

with open("config.yaml", "r") as conf:
    s2config = yaml.safe_load(conf)

    if s2config["currentTheme"] == "Dark":
        ctk.set_appearance_mode("Dark")
        htmlviewer.configure(dark_theme_enabled = True)
        htmlviewer.reload()
        root.wm_iconphoto(True, tk.PhotoImage(file = dir + "/Assets/Dark.png"))
        with open("config.yaml", "w") as conf:
            s2config["currentTheme"] = "Dark"
            yaml.safe_dump(s2config, conf)
        root.update()
        htmlviewer.reload()
    else:
        ctk.set_appearance_mode("Light")
        htmlviewer.configure(dark_theme_enabled = False)
        htmlviewer.reload()
        root.wm_iconphoto(True, tk.PhotoImage(file = dir + "/Assets/Light.png"))
        with open("config.yaml", "w") as conf:
            s2config["currentTheme"] = "Light"
            yaml.safe_dump(s2config, conf)
        root.update()
        htmlviewer.reload()
    conf.close()

buttonassignments.configure(state="normal")

if sys.platform == "win32" or sys.platform == "linux":
    welcomeToast = ctk.CTkToast(None, title = "Satchel:Two", text = "Welcome back to Satchel:Two!", fg_color=("#ffffff", "#232323"), fg_color_header="#6472CD", duration=5000) 
else:
    welcomeToast = ctk.CTkToast(None, title = "Satchel:Two", text = "Welcome back to Satchel:Two!", fg_color=("#ffffff", "#232323"), fg_color_header="#6472CD", duration=5000, anchor="ne") 
welcomeToast.show()

root.mainloop()

print("See you later!")