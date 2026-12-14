# HomeworkLib - A library written for connecting to the Satchel:One API
# "You know what this needs? Even more subscripts." - Aaron McCormick, 2026

# Library setup 

"""HomeworkLib

This library is used for performing various data exchanges
with the API for Satchel:One, a popular homework platform.
It also serves as the backend for Satchel:Two.
"""

import sys
import os
import ssl
from pathlib import Path
import requests
import re
import urllib.request
import pandas as pd
import csv
from icalendar import Calendar
from datetime import datetime, date
import base64

ssl._create_default_https_context = ssl._create_unverified_context
requests.packages.urllib3.disable_warnings()

class homework:

    # FINALLY a method of showing attachments in Satchel:Two
    def getAttachments(self, attachmentID, myprinthwurl):

        """HomeworkLib - getAttachments

        Function used to fetch attachments for a specific assignment.
        
        attachmentID (String, required):
        The specified attachmentID given by the Satchel:One API.

        myprinthwurl (String, required):
        URL for downloading an assignment as a PDF document, used
        for extracting the user's authentication token.
        """

        # Splicing up strings...
        attachmentID = str(attachmentID)
        printurl = str(myprinthwurl)
        auth = str((printurl.split("smhw_token=", 1)[1]))

        url = ("https://api.satchelone.com/api/attachments/" + attachmentID)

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
        response = requests.get(url, headers=headers, verify=False)
        
        global data

        # Parse the JSON response from the Satchel:One API
        if str(response) != "<Response [404]>":
            data = response.json()
            strdata = str(data)
        else:
            data = None
            strdata = None
            print(" HomeworkLib WARNING: Something went wrong downloading attachments!")

        global attachmentinfo

        # Grab the info from the json        
        if strdata == None:
            attachmentinfo = None
        else:
            attachmentinfo = data.get("attachment", [{}])

        attachmentName = attachmentinfo.get("filename")
        attachmentUrl = attachmentinfo.get("file_url")

        # Return it as a list
        return [attachmentName, attachmentUrl]

    # Homework now tests for variants of the assignment
    def getHomework(self, homeworkId, myprinthwurl, saveLocation, variant):

        """HomeworkLib - getHomework

        Function used to download and save assignments as
        HTML5 documents.

        homeworkId (String, required)
        The ID of the homework that is to be downloaded

        myprinthwurl (String, required):
        URL for downloading an assignment as a PDF document, used
        for extracting the user's authentication token.

        saveLocation (String or pathlib.WindowsPath, required):
        Location for saving the downloaded HTML file to.

        variant (string, required):
        The variant of the assignemtn being downloaded.
        """
        
        homeworkId = str(homeworkId)
        printurl = str(myprinthwurl)
        auth = str((printurl.split("smhw_token=", 1)[1]))
        global selfAssignment
        selfAssignment = False
        existsDir = str(saveLocation + homeworkId + ".html")

        # Don't bother to download the assignment if it already exists!
        if os.path.isfile(existsDir) == True:
            return "PRESENT"
        
        else:
            # Whole bunch of URL stuff to send for specific headers using the token and response

            #If it's incompatible with the homeworks prefix, then use a fallback
            if variant == "quizzes":
                url = ("https://api.satchelone.com/api/quizzes/" + homeworkId) # Fallback for quizzes that aren't yet implemented
            elif variant == "class_tests":
                url = ("https://api.satchelone.com/api/class_tests/" + homeworkId) # Fallback for class tests
            elif variant == "self":
                url = None
                selfAssignment = True
            else:
                url = ("https://api.satchelone.com/api/homeworks/" + homeworkId)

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
            if selfAssignment != True:
                response = requests.get(url, headers=headers, verify=False)

                global data

                # Parse the JSON response from the Satchel:One API
                if str(response) != "<Response [404]>":
                    data = response.json()
                    strdata = str(data)
                else:
                    data = None
                    strdata = None
                    print(" HomeworkLib WARNING: Something went wrong downloading this assignment!")
                
            else:
                strdata = "SELFMADE_ASSIGNMENT"

            global homeworkinfo
            homeworkinfo = ""

            # Getting that info from the response JSON
            if strdata == None:
                homeworkinfo = None
            elif "'classwork':" in strdata:
                homeworkinfo = data.get("classwork", [{}])
            elif "'homework':" in strdata:
                homeworkinfo = data.get("homework", [{}])
            elif "'flexible_task':" in strdata:
                homeworkinfo = data.get("flexible_task", [{}])
            elif "'quiz':" in strdata:
                homeworkinfo = data.get("quiz", [{}])
            elif "'class_test':" in strdata:
                homeworkinfo = data.get("class_test", [{}])
            elif strdata == "SELFMADE_ASSIGNMENT":
                homeworkinfo = "SELFMADE_ASSIGNMENT"
            else:
                raise Exception("ERROR WITH RESPONSE DATA!")

            if homeworkinfo != None and homeworkinfo != "SELFMADE_ASSIGNMENT":
                advanced_hwid = homeworkinfo.get("id")
                title = homeworkinfo.get("title")
                subject = homeworkinfo.get("subject")
                duedate = homeworkinfo.get("due_on")
                advanced_issued = homeworkinfo.get("issued_at")
                advanced_published = homeworkinfo.get("published_at")
                advanced_created = homeworkinfo.get("created_at")
                advanced_updated = homeworkinfo.get("updated_at")
                classgroup = homeworkinfo.get("class_group_name")
                teachername = homeworkinfo.get("teacher_name")
                rawdescription = homeworkinfo.get("description")
                weblink = homeworkinfo.get("web_links", [{}])
                attachment = homeworkinfo.get("attachment_ids", [{}])

            # Fetching weblinks for URLs
            weblinks = []

            global attachmentstring
            attachmentstring = "<br><h5> Attachments: "

            if homeworkinfo != None and homeworkinfo != "SELFMADE_ASSIGNMENT":
                if weblink != []:
                    for x in weblink:
                        weblinks.append(x.get("url"))
                if attachment != []:
                    for y in attachment:
                        tempattachment = self.getAttachments(y, printurl)
                        attachmentstring = attachmentstring + ("<br><a href='" + tempattachment[1] + "'>" + tempattachment[0] + "</a>") 
                    attachmentstring = attachmentstring + ("<br></h5>")        

            if variant == "quiz": #If it's a quiz, add a special text to say that this isn't implemented yet.
                description = ("<!DOCTYPE html><body><h1>" + title + "</h1><br><h3>Homework set by " + teachername + ", due on " + duedate + "</h3><br><h5>Last Updated: " + advanced_updated + "</h5>" + rawdescription + "<br><h5>This assignment is a Quiz, and has not yet been implemented.</h5><h5>Please use the Satchel:One button and do the Quiz online.</h5><h5>Sorry for any inconveniences!</h5>" + "</body>")
            elif weblinks != []:
                description = ("<!DOCTYPE html><body><h1>" + title + "</h1><br><h3>Homework set by " + teachername + ", due on " + duedate + "</h3><br><h5>Last Updated: " + advanced_updated + "</h5>" + rawdescription + "<br><h5>Web links: " + str(weblinks) + "</h5></body>")
            elif weblinks != [] and attachmentstring != "<br><h5> Attachments: ":
                description = ("<!DOCTYPE html><body><h1>" + title + "</h1><br><h3>Homework set by " + teachername + ", due on " + duedate + "</h3><br><h5>Last Updated: " + advanced_updated + "</h5>" + rawdescription + "<br><h5>Web links: " + str(weblinks) + "</h5>" + attachmentstring + "</body>")
            elif attachmentstring != "<br><h5> Attachments: ":
                description = ("<!DOCTYPE html><body><h1>" + title + "</h1><br><h3>Homework set by " + teachername + ", due on " + duedate + "</h3><br><h5>Last Updated: " + advanced_updated + "</h5>" + rawdescription + "<br>" + attachmentstring + "</body>")
            elif homeworkinfo == None: # If it's empty, return a null assignment
                description = ("<!DOCTYPE html><body><h1>This assignment is not functional and was likely deleted by a teacher.</h1></body>")
            elif homeworkinfo == "SELFMADE_ASSIGNMENT":
                description = ""
            else:
                description = ("<!DOCTYPE html><body><h1>" + title + "</h1><br><h3>Homework set by " + teachername + ", due on " + duedate + "</h3><br><h5>Last Updated: " + advanced_updated + "</h5>" + rawdescription + "<br></body>")

            def removeStyle(html): #Remove that HTML style!
                style = re.compile(r' style\=.*?\".*?\"')    
                html = re.sub(style, '', html)

                return(html)
            
            description = removeStyle(description)

            if homeworkinfo != None and homeworkinfo != "SELFMADE_ASSIGNMENT":
                hwinfodat = [title, subject, teachername, classgroup, duedate, advanced_hwid, advanced_created, advanced_issued, advanced_published, advanced_updated]
            elif homeworkinfo == "SELFMADE_ASSIGNMENT":
                hwinfodat = "SELFMADE"
                return hwinfodat
            else:
                hwinfodat = ["INVALID ASSIGNMENT", "NULL", "NULL", "NULL", "NULL", "00000000", "NULL", "NULL", "NULL", "NULL"]

            # Write the homework to a HTML and save it
            if homeworkinfo != None and homeworkinfo != "SELFMADE_ASSIGNMENT":
                try:
                    with open((saveLocation + str(advanced_hwid) + ".html"), "w+", encoding="utf-8") as file:
                        file.write(description)
                        file.close()
                except FileExistsError:
                    with open((saveLocation + str(advanced_hwid) + ".html"), "w", encoding="utf-8") as file:
                        file.write(description)
                        file.close()
                return hwinfodat
            else: # If it's a null assignment, save it EXACTLY like this
                try:
                    with open((saveLocation + str("00000000") + ".html"), "w+", encoding="utf-8") as file:
                        file.write(description)
                        file.close()
                except FileExistsError:
                    with open((saveLocation + str("00000000") + ".html"), "w", encoding="utf-8") as file:
                        file.write(description)
                        file.close()
                return hwinfodat

    def getTodos(self, myprinthwurl, taskid):

        """HomeworkLib - getTodos

        Function used to fetch the status of an assignment.

        myprinthwurl (String, required):
        URL for downloading an assignment as a PDF document, used
        for extracting the user's authentication token.

        taskid (String, required):
        the class task ID of the assignment, used to determine
        submission status
        """

        #homeworkId = str(homeworkId)
        printurl = str(myprinthwurl)
        auth = str((printurl.split("smhw_token=", 1)[1]))
    
        # Same bunch of stuff but the todo version this time
        
        url = ("https://api.satchelone.com/api/todos")
        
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
        
        response = requests.get(url, headers=headers, verify=False)
        
        # Raise an exception for HTTP errors
        response.raise_for_status()
        
        # Parse the JSON response from the Satchel:One API
        jsontodo = response.json()
        todoraw = jsontodo.get("todos", [{}])

        for x in todoraw:
            if str(x.get("class_task_id")) == str(taskid):
                idoftask = x.get("id")
                statusoftask = x.get("completed")
                status = [idoftask, statusoftask]
                return status
        return None


    def handIn(self, classtaskid, myprinthwurl, status):

        """HomeworkLib - handIn

        Function responsible for sending POST's to the
        Satchel:One API to hand in or withdraw an assignment

        myprinthwurl (String, required):
        URL for downloading an assignment as a PDF document, used
        for extracting the user's authentication token.

        classtaskid (String, required):
        The class task ID of the assignment, used to determine
        submission status

        status (Boolean, required)
        The last checked status of the assignment.
        """

        # This is how we hand in assignments
        printurl = str(myprinthwurl)
        auth = str((printurl.split("smhw_token=", 1)[1]))
        
        # If the assignment IS NOT handed in, hand it in.
        if status == False:
            response = requests.put(
            ("https://api.satchelone.com/api/todos/" + str(classtaskid)),
            headers={
                "Accept": "application/smhw.v2021.5+json",
                "Authorization": ("Bearer" + auth),
                "Prefer": "safe",
                "x-platform": "web",
            },
            json={"todo": {"completed": True}},
            verify=False,
            )

            response.raise_for_status()
            return True
        else: #If the assignmnet IS handed in, withdraw it.
            response = requests.put(
            ("https://api.satchelone.com/api/todos/" + str(classtaskid)),
            headers={
                "Accept": "application/smhw.v2021.5+json",
                "Authorization": ("Bearer" + auth),
                "Prefer": "safe",
                "x-platform": "web",
            },
            json={"todo": {"completed": False}},
            verify=False,
            )

            response.raise_for_status()
            return False
        
    def getCalendar(self, apiurl=""):

        """HomeworkLib - getCalendar

        Originally know as FetchLib, this function is responsible
        for downloading the iCal file containing all the user's
        most recent assignments.

        apiurl (String, required):
        URL for downloading an assignment as a PDF document, used
        for extracting the user's authentication token.
        """

        if sys.platform == "win32":
            home = Path.home()
            os.system(rf'mkdir "%userprofile%\Documents\SatchelTwo" > NUL 2>&1')
            os.system(rf'mkdir "%userprofile%\Documents\SatchelTwo\Download" > NUL 2>&1')
            downloadlocation = home / "Documents" / "SatchelTwo" / "Download" / "icalendars.ics"
            calendarlocation = home / "Documents" / "SatchelTwo" / "Download" / "icalendars.csv"
            cleanedlocation = home / "Documents" / "SatchelTwo" / "Download" / "cleaned.csv"
        elif sys.platform == "darwin" or sys.platform ==  "linux":
            os.system(rf"mkdir ~/SatchelTwo/ > {os.devnull} 2>&1")
            os.system(rf"mkdir ~/SatchelTwo/Download/ > {os.devnull} 2>&1")
            downloadlocation = os.path.expanduser("~/SatchelTwo/Download/icalendars.ics")
            calendarlocation = os.path.expanduser("~/SatchelTwo/Download/icalendars.csv")
            cleanedlocation = os.path.expanduser("~/SatchelTwo/Download/cleaned.csv")
        else:
            raise Exception("Sorry, whatever obscure platform you're using is not supported!") #Throwing an error for those who try running SatchelTwo on their... idk... Wii U?

        destination = downloadlocation
        urllib.request.urlretrieve(apiurl, destination)

        filename = downloadlocation
        file_extension = str("ics")
        headers = ('Summary', 'UID', 'Description', 'Location', 'Start Time', 'End Time', 'URL')

        class CalendarEvent:
            """Calendar event class"""
            summary = ''
            uid = ''
            description = ''
            location = ''
            start = ''
            end = ''
            url = ''

            def __init__(self, name):
                self.name = name
                
        events = []

        def open_cal():
            if os.path.isfile(filename):
                if file_extension == 'ics':
                    f = open(downloadlocation, 'rb')
                    gcal = Calendar.from_ical(f.read())

                    for component in gcal.walk():
                        event = CalendarEvent("event")
                        if component.get('TRANSP') == 'TRANSPARENT': continue #skip event that have not been accepted
                        if component.get('SUMMARY') == None: continue #skip blank items
                        event.summary = component.get('SUMMARY')
                        event.uid = component.get('UID')
                        if component.get('DESCRIPTION') == None: continue #skip blank items
                        event.description = component.get('DESCRIPTION')
                        event.location = component.get('LOCATION')
                        if hasattr(component.get('dtstart'), 'dt'):
                            event.start = component.get('dtstart').dt
                            if isinstance(event.start, date):
                                event.start = datetime.combine(event.start, datetime.min.time())
                        if hasattr(component.get('dtend'), 'dt'):
                            event.end = component.get('dtend').dt
                            if isinstance(event.end, date):
                                event.end = datetime.combine(event.end, datetime.min.time())


                        event.url = component.get('URL')
                        events.append(event)
                    f.close()
                else:
                    print("You entered ", filename, ". ")
                    print(file_extension.upper(), " is not a valid file format. Looking for an ICS file.")
                    exit(0)
            else:
                print("I can't find the file ", filename, ".")
                print("Please enter an ics file located in the same folder as this script.")
                exit(0)

        # Writing the ical data to the CSV

        def csv_write(icsfile):
            if sys.platform == "win32":
                csvfile = calendarlocation
            else:
                csvfile = icsfile[:-3] + "csv"
            try:
                with open(csvfile, 'w', encoding="utf-8") as myfile:
                    wr = csv.writer(myfile, quoting=csv.QUOTE_ALL)
                    wr.writerow(headers)
                    for event in sortedevents:
                        values = (event.summary.encode('utf-8').decode(), event.uid, event.description.encode('utf-8').decode(), event.location, event.start, event.end, event.url)
                        wr.writerow(values)
            except IOError:
                print("Could not open file! Is the file open?")
                exit(0)
        
        open_cal() #Deprecated but runs anyways -\('_')/-
        sortedevents=sorted(events, key=lambda obj: obj.start)
        csv_write(filename)

        calendarlocation_str = str(calendarlocation)
        input_csv = calendarlocation_str
        output_csv = cleanedlocation

        df = pd.read_csv(input_csv, encoding="utf-8")


        # Prepare new columns
        new_columns = [
            "Name",
            "Class Name",
            "Homework Title",
            "Set By",
            "Set On",
            "Due On"
        ]

        for col in new_columns:
            df[col] = None

        # Parsing the whole thing to remove the leftover newlines from ical format

        def parse_description(desc):
            if pd.isna(desc):
                return [None] * 6

            # Normalize newlines and split
            parts = (
                desc.replace("\\n", "\n")
                    .replace("\r\n", "\n")
                    .split("\n")
            )

            # Pad or trim to exactly 6 elements
            parts = (parts + [None] * 6)[:6]

            cleaned = []
            for i, part in enumerate(parts):
                if part is None:
                    cleaned.append(None)
                elif ":" in part and i != 0:
                    cleaned.append(part.split(":", 1)[1].strip())
                else:
                    cleaned.append(part.strip())

            return cleaned

        # Apply parsing so it looks nice and tidy
        df[new_columns] = df["Description"].apply(
            lambda x: pd.Series(parse_description(x))
        )

        # Dropping the original Description column
        df = df.drop(columns=["Description"])

        df.to_csv(output_csv, index=False)

        print("Assignment CSV Created!")

        return "FetchLib: OK!"

    def getInfo(self, myprinthwurl=""):

        """HomeworkLib - getInfo

        Originally known as InfoLib, this function is
        responsible for downloading some of the user's info and their
        profile photo.

        myprinthwurl (String, required):
        URL for downloading an assignment as a PDF document, used
        for extracting the user's authentication token.
        """
    
        printurl = myprinthwurl
        auth = auth = str((printurl.split("smhw_token=", 1)[1]))
        decoded = str(base64.b64decode(auth))
        sdttkn = re.search(r'(?<=user_id=)(.*?)(?=&)', decoded)
        if sdttkn:
            studenttoken = sdttkn.group(1)

        # Whole bunch of URL stuff to send for specific headers using the token and response

        url = ("https://api.satchelone.com/api/students/" + studenttoken)
        params = {
            "include": "package"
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

        response = requests.get(url, headers=headers, params=params, verify=False)

        # Raise an exception for HTTP errors
        response.raise_for_status()

        # Parse the JSON response from the Satchel:One API
        data = response.json()

        # Getting that info from the response JSON
        studentinfo = data.get("student", [{}])

        forename = studentinfo.get("forename")
        surname = studentinfo.get("surname")
        avatarurl = str(studentinfo.get("avatar"))

        details = [forename, surname, avatarurl]
        
        return details

    

if __name__ == '__main__':
    print("HOMEWORKLIB TEST MODE")
    phwurl = str(input("Enter Print Homework URL for auth: "))
    ano = str(input("Enter Assignment ID: "))
    save = str(input("Enter save location: "))
    hw = homework()
    assignment = (hw.getHomework(ano, phwurl, save))
    #hw = homework()
    #todos = homework.getTodos(None, myprinthwurl=phwurl, taskid=None)
    #print(todos)
    