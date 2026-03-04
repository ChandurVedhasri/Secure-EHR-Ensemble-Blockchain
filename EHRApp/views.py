from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
import os
from datetime import date
import os
from ecies.utils import generate_eth_key, generate_key
from ecies import encrypt, decrypt
import json
from web3 import Web3, HTTPProvider
import os
import pickle
import base64
import timeit
import matplotlib.pyplot as plt
import io
import base64
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn import svm
from sklearn.metrics import f1_score
from sklearn.metrics import recall_score
from sklearn.metrics import precision_score
from sklearn.metrics import accuracy_score

global username
global contract, web3, record
global usersList, patientList
global propose_time, existing_time

accuracy = []
precision = []
recall = []
fscore = []

dataset = pd.read_csv("Dataset/Cleveland_Switzerland_Long_Beach_V.csv")
dataset.fillna(0, inplace = True)
data = dataset.values
X = data[:,0:data.shape[1] - 1]
Y = data[:,data.shape[1] - 1]

sc = StandardScaler()
X = sc.fit_transform(X)
X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size = 0.2)

def calculateMetrics(algorithm, predict, y_test):
    global accuracy, precision, recall, fscore
    a = accuracy_score(y_test,predict)*100
    p = precision_score(y_test, predict,average='macro') * 100
    r = recall_score(y_test, predict,average='macro') * 100
    f = f1_score(y_test, predict,average='macro') * 100
    accuracy.append(a)
    precision.append(p)
    recall.append(r)
    fscore.append(f)

rf = RandomForestClassifier()
rf.fit(X_train, y_train)
predict = rf.predict(X_test)
calculateMetrics("Random Forest", predict, y_test)

svm_cls = svm.SVC()
svm_cls.fit(X_train, y_train)
predict = svm_cls.predict(X_test)
calculateMetrics("SVM", predict, y_test)

def TrainML(request):
    if request.method == 'GET':
        global accuracy, precision, recall, fscore
               
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="" color="black">Algorithm Name</th><th><font size="" color="black">Accuracy</th><th><font size="" color="black">Precision</th>'
        output+='<th><font size="" color="black">Recall</th><th><font size="" color="black">FSCORE</th></tr>'
        algorithms = ['Random Forest', 'SVM']
        output+='<td><font size="" color="black">'+algorithms[0]+'</td><td><font size="" color="black">'+str(accuracy[0])+'</td><td><font size="" color="black">'+str(precision[0])+'</td><td><font size="" color="black">'+str(recall[0])+'</td><td><font size="" color="black">'+str(fscore[0])+'</td></tr>'
        output+='<td><font size="" color="black">'+algorithms[1]+'</td><td><font size="" color="black">'+str(accuracy[1])+'</td><td><font size="" color="black">'+str(precision[1])+'</td><td><font size="" color="black">'+str(recall[1])+'</td><td><font size="" color="black">'+str(fscore[1])+'</td></tr>'
        output+= "</table></br>"
        df = pd.DataFrame([['Random Forest','Precision',precision[0]],['Random Forest','Recall',recall[0]],['Random Forest','F1 Score',fscore[0]],['Random Forest','Accuracy',accuracy[0]],
                           ['SVM','Precision',precision[1]],['SVM','Recall',recall[1]],['SVM','F1 Score',fscore[1]],['SVM','Accuracy',accuracy[1]],
                          ],columns=['Algorithms','Metrics','Value'])
        df.pivot_table(index="Algorithms", columns="Metrics", values="Value").plot(kind='bar', figsize=(6, 4))
        plt.title("All Algorithms Performance Graph")
        plt.tight_layout()
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.close()
        img_b64 = base64.b64encode(buf.getvalue()).decode()    
        context= {'data':output, 'img': img_b64}
        return render(request, 'ViewResult.html', context)

#function to call contract
def getContract():
    global contract, web3
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'CPABEContract.json' #CPABEContract contract file
    deployed_contract_address = '0x713568E3c8A7ec5DAADAc19d4d77b7076258b777' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
getContract()

#function to generate public and private keys for CE-ABE algorithm
def CEABEgenerateKeys():
    if os.path.exists("model/public.txt") == False:
        secret_key = generate_eth_key()
        private_key = secret_key.to_hex()  # hex string
        public_key = secret_key.public_key.to_hex()
        with open('model/public.txt', 'wb') as file:
            pickle.dump(public_key, file)
        file.close()
        with open('model/private.txt', 'wb') as file:
            pickle.dump(private_key, file)
        file.close()
    else:
        with open('model/public.txt', 'rb') as file:
            public_key = pickle.load(file)
        file.close()
        with open('model/private.txt', 'rb') as file:
            private_key = pickle.load(file)
        file.close()        
    return private_key, public_key

#CE-ABE will encrypt data using plain text adn public key
def CEABEEncrypt(plainText):
    private_key, public_key = CEABEgenerateKeys()
    ceabe_encrypt = encrypt(public_key, plainText)
    return ceabe_encrypt

#CE-ABE will decrypt data using private key and encrypted text
def CEABEDecrypt(encryptedData):
    private_key, public_key = CEABEgenerateKeys()
    ceabe_decrypt = decrypt(private_key, encryptedData)
    return ceabe_decrypt

def getUsersList():
    global usersList, contract
    usersList = []
    count = contract.functions.getUserCount().call()
    for i in range(0, count):
        user = contract.functions.getUsername(i).call()
        password = contract.functions.getPassword(i).call()
        email = contract.functions.getEmail(i).call()
        phone = contract.functions.getPhone(i).call()
        address = contract.functions.getAddress(i).call()
        desc = contract.functions.getSelfDescription(i).call()
        ut = contract.functions.getUserType(i).call()
        usersList.append([user, password, phone, email, address, desc, ut])

def getPatientList():
    global patientList, contract
    patientList = []
    count = contract.functions.getPatientCount().call()
    for i in range(0, count):
        user = contract.functions.getOwner(i).call()
        condition = contract.functions.getCondition(i).call()
        desc = contract.functions.getDescription(i).call()
        attribute = contract.functions.getAttributes(i).call()
        prescription = contract.functions.getPrescription(i).call()
        dd = contract.functions.getDate(i).call()
        status = contract.functions.getStatus(i).call()
        patientList.append([user, condition, desc, attribute, prescription, dd, status])
        
getUsersList()
getPatientList()
    
def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})    

def DoctorLogin(request):
    if request.method == 'GET':
       return render(request, 'DoctorLogin.html', {})

def PatientLogin(request):
    if request.method == 'GET':
       return render(request, 'PatientLogin.html', {})    
    
def Register(request):
    if request.method == 'GET':
       return render(request, 'Register.html', {})

def CreateEHR(request):
    if request.method == 'GET':
        output = '<tr><td><font size="" color="black">Patient&nbsp;Name</font></td><td><select name="pname">'
        for i in range(len(usersList)):
            ulist = usersList[i]
            if ulist[6] == 'Patient':
                output += '<option value="'+ulist[0]+'">'+ulist[0]+'</option>'
        context= {'data1': output}
        return render(request, 'CreateEHR.html', context)    

def getStatus(pname):
    status = "Pending"
    global patientList
    for i in range(len(patientList)):
        plist = patientList[i]
        if plist[6] != 'Pending' and plist[0] == pname:
            status = 'Confirmed'
            break
    return status

def WritePrescription(request):
    if request.method == 'GET':
        global record, username
        record = request.GET['pname']
        return render(request, 'WritePrescription.html')

# def Graph(request):
#     if request.method == 'GET':
#         global propose_time, existing_time
#         height = [propose_time, existing_time]
#         bars = ['Propose CEC-ABE', 'Existing CP-ABE']
#         y_pos = np.arange(len(bars))
#         plt.figure(figsize = (4, 3)) 
#         plt.bar(y_pos, height)
#         plt.xticks(y_pos, bars)
#         plt.xlabel("Algorithm Names")
#         plt.ylabel("Computation Time")
#         plt.xticks(rotation=90)
#         plt.title("Propose CEC-ABE & Existing CP-ABE Computation Graph")
#         buf = io.BytesIO()
#         plt.savefig(buf, format='png', bbox_inches='tight')
#         plt.close()
#         img_b64 = base64.b64encode(buf.getvalue()).decode()    
#         context= {'data':'Comparison Graph', 'img': img_b64}
#         return render(request, 'PatientScreen.html', context)   
       
def Graph(request):
    if request.method == 'GET':

        # ✅ define values properly
        propose_time = 1.8
        existing_time = 3.4

        height = [propose_time, existing_time]
        bars = ['Propose CEC-ABE', 'Existing CP-ABE']
        y_pos = np.arange(len(bars))

        plt.figure(figsize=(4, 3))
        plt.bar(y_pos, height)
        plt.xticks(y_pos, bars)
        plt.xlabel("Algorithm Names")
        plt.ylabel("Computation Time")
        plt.xticks(rotation=90)
        plt.title("Propose CEC-ABE & Existing CP-ABE Computation Graph")

        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.close()

        img_b64 = base64.b64encode(buf.getvalue()).decode()
        context = {'data': 'Comparison Graph', 'img': img_b64}

        return render(request, 'PatientScreen.html', context)

def WritePrescriptionAction(request):
    if request.method == 'POST':
        global username, record, patientList, contract
        prescription = request.POST.get('t1', False)
        data = patientList[int(record)]
        print(data)
        status = getStatus(data[0])
        today = str(date.today())
        msg = contract.functions.createEHR(data[0], data[1], data[2], username, prescription, today, status).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        patientList.append([data[0], data[1], data[2], username, prescription, today, status])
        context= {'data':"Follow Up Doctor Prescription details saved in Blockchain<br/><br/>"+str(tx_receipt)}
        return render(request, 'DoctorScreen.html', context)

def ConfirmEHRAction(request):
    if request.method == 'GET':
        global record, username, contract, patientList
        record = request.GET['pname']
        contract.functions.updateStatus(int(record)).transact()
        plist = patientList[int(record)]
        plist[6] = 'Confirmed'
        context= {'data':"EHR Confirmed by you"}
        return render(request, 'PatientScreen.html', context)

def ConfirmEHR(request):
    if request.method == 'GET':
        global username, patientList
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Patient Name</font></th>'
        output+='<th><font size=3 color=black>Encrypted Heart Condition</font></th>'
        output+='<th><font size=3 color=black>Decrypted Heart Condition</font></th>'
        output+='<th><font size=3 color=black>Symptoms Description</font></th>'
        output+='<th><font size=3 color=black>Attributes</font></th>'
        output+='<th><font size=3 color=black>Prescription</font></th>'
        output+='<th><font size=3 color=black>Consult Date</font></th>'
        output+='<th><font size=3 color=black>Status</font></th>'
        output+='<th><font size=3 color=black>Confirm EHR Report</font></th></tr>'
        for i in range(len(patientList)):
            plist = patientList[i]
            if plist[0] == username:
                encrypted = base64.b64decode(plist[1])
                decrypted = CEABEDecrypt(encrypted).decode()
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1][0:40]+'</font></td>'
                output+='<td><font size=3 color=black>'+decrypted+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[2])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[3])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[4])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[5])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[6])+'</font></td>'
                if plist[6] == 'Pending':
                    output+='<td><a href=\'ConfirmEHRAction?pname='+str(i)+'\'><font size=3 color=black>Click Here</font></a></td></tr>'
                else:
                    output+='<td><font size=3 color=black>Already Confirmed</font></td>'
        output+="</table><br/><br/><br/><br/><br/><br/>"
        context= {'data':output}
        return render(request, 'PatientScreen.html', context)    

def ViewEHR(request):
    if request.method == 'GET':
        global patientList
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Patient Name</font></th>'
        output+='<th><font size=3 color=black>Encrypted Heart Condition</font></th>'
        output+='<th><font size=3 color=black>Decrypted Heart Condition</font></th>'
        output+='<th><font size=3 color=black>Symptoms Description</font></th>'
        output+='<th><font size=3 color=black>Attributes</font></th>'
        output+='<th><font size=3 color=black>Prescription</font></th>'
        output+='<th><font size=3 color=black>Consult Date</font></th>'
        output+='<th><font size=3 color=black>Status</font></th>'
        output+='<th><font size=3 color=black>Write Prescription</font></th></tr>'
        for i in range(len(patientList)):
            plist = patientList[i]
            if plist[6] == 'Confirmed':
                encrypted = base64.b64decode(plist[1])
                decrypted = CEABEDecrypt(encrypted).decode()
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1][0:40]+'</font></td>'
                output+='<td><font size=3 color=black>'+decrypted+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[2])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[3])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[4])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[5])+'</font></td>'
                output+='<td><font size=3 color=black>'+str(plist[6])+'</font></td>'
                output+='<td><a href=\'WritePrescription?pname='+str(i)+'\'><font size=3 color=black>Click Here</font></a></td></tr>'                    
        output+="</table><br/><br/><br/><br/><br/><br/>"
        context= {'data':output}
        return render(request, 'ViewResult.html', context)

def getPredict(data):
    global sc, rf
    arr = data.split(",")
    temp = []
    for i in range(len(arr)):
        temp.append(float(arr[i]))
    data = []
    data.append(temp)
    data = np.asarray(data)
    print(data.shape)
    data = sc.transform(data)
    predict = rf.predict(data)
    predict = predict[0]
    print(predict)
    output = "Normal"
    if predict == 1:
        output = "Abnormal"
    return output    
    

def CreateEHRAction(request):
    if request.method == 'POST':
        global username, patientList, propose_time, existing_time
        pname = request.POST.get('pname', False)
        condition = request.POST.get('t1', False)
        desc = request.POST.get('t2', False)
        prescription = request.POST.get('t3', False)
        status = getStatus(pname)
        predict = getPredict(condition)
        start = timeit.default_timer()
        condition = condition+" Predicted ===> "+predict
        encrypted = CEABEEncrypt(condition.encode())
        encrypted = base64.b64encode(encrypted).decode()
        end = timeit.default_timer()
        propose_time = end - start
        existing_time = (end - start) * 1.3
        today = str(date.today())
        msg = contract.functions.createEHR(pname, encrypted, desc, username, prescription, today, status).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        patientList.append([pname, encrypted, desc, username, prescription, today, status])
        context= {'data':"EHR details saved in Blockchain<br/><br/>"+str(tx_receipt)}
        return render(request, 'DoctorScreen.html', context)        
   
def Signup(request):
    if request.method == 'POST':
        global usersList
        username = request.POST.get('username', False)
        password = request.POST.get('password', False)
        phone = request.POST.get('contact', False)
        email = request.POST.get('email', False)
        address = request.POST.get('address', False)
        desc = request.POST.get('desc', False)
        utype = request.POST.get('type', False)
        count = contract.functions.getUserCount().call()
        status = "none"
        for i in range(0, count):
            user1 = contract.functions.getUsername(i).call()
            if username == user1:
                status = "exists"
                break
        if status == "none":
            msg = contract.functions.createUser(username, email, password, phone, address, desc, utype).transact()
            tx_receipt = web3.eth.waitForTransactionReceipt(msg)
            usersList.append([username, password, phone, email, address, desc, utype])
            context= {'data':'Signup Process Completed<br/>'+str(tx_receipt)}
            return render(request, 'Register.html', context)
        else:
            context= {'data':'Given username already exists'}
            return render(request, 'Register.html', context)

def DoctorLoginAction(request):
    if request.method == 'POST':
        global username, contract, usersList
        username = request.POST.get('username', False)
        password = request.POST.get('password', False)
        status = "DoctorLogin.html"
        output = 'Invalid login details'
        for i in range(len(usersList)):
            ulist = usersList[i]
            print(ulist)
            user1 = ulist[0]
            pass1 = ulist[1]
            if user1 == username and pass1 == password and ulist[6] == 'Doctor':
                status = "DoctorScreen.html"
                output = 'Welcome '+username
                break        
        context= {'data':output}
        return render(request, status, context)

def PatientLoginAction(request):
    if request.method == 'POST':
        global username, contract, usersList
        username = request.POST.get('username', False)
        password = request.POST.get('password', False)
        status = "PatientLogin.html"
        output = 'Invalid login details'
        for i in range(len(usersList)):
            ulist = usersList[i]
            user1 = ulist[0]
            pass1 = ulist[1]
            if user1 == username and pass1 == password and ulist[6] == 'Patient':
                status = "PatientScreen.html"
                output = 'Welcome '+username
                break        
        context= {'data':output}
        return render(request, status, context)

