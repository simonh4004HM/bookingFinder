import pinecone
from pinecone import Pinecone, ServerlessSpec
import datetime
from datetime import datetime
import os
import pdb
import pprint

from flask import Flask, render_template, request
from modules.nameMatch import nameMatch, findBestMatch, combineLists
from modules.supplierRefMatcher import supplierNameList, findSupRefIndex
# update to move from 3 dim vector to 2 dim vector

app = Flask(__name__)

baseDate = datetime(2010, 1, 1)
from modules.logger import GoogleLog
global googleLogTest
googleLogTest = GoogleLog(sheetName="logs", tabName="bookingFinder")
global googleLog2
googleLog2 = GoogleLog(sheetName="logs", tabName="supRefFinder")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/version')
def version():
    return "0.1"

@app.route('/find', methods=['GET','POST'])
def find():
    argBookingDate = request.form['bookingDate']
    argDeptDate = request.form['deptDate']
    leadName = request.form['leadName']
    print(f"argBookingDate:{argBookingDate}, argDeptDate:{argDeptDate}, leadName:{leadName} ")
    # 1. search index for most likley bookings base on bookingDate and deptDate
    bookingList = searchIndex(argBookingDate, argDeptDate); print(f"rtn from search index, bookingList:{bookingList}")
    
    # 2. create namesList from bookingList, then use nameMatch() and findBestMatch() to order by likleyhood
    namesList = []
    for booking in bookingList:
      namesList.append(booking['leadName'])
    print(f"namesList:{namesList}")

    matchNameList = nameMatch(leadName, namesList)
    print(f"matchNameList:{matchNameList}")
    bestMatchNameList = findBestMatch(matchNameList)
    print(f"bestMatchNameList:{bestMatchNameList}")
    combinedList = combineLists(bookingList, bestMatchNameList)
    print(f"combinedList:{combinedList}")
    
    googleLogTest.log(f"bookingFinder on bookingDate:{argBookingDate}, deptDate:{argDeptDate}, rtn:{combinedList}", sheetName="logs", tabName="bookingFinder")
    # breakpoint()
    return render_template("bookings.html", bookings = combinedList)
    

print("Run bookingFinderDev.py")
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

def searchIndex(bookingDate, deptDate):
    print(f"searchIndex called: {bookingDate}, {deptDate}")
    argBookingDate = bookingDate; argDeptDate = deptDate; # initial values reqd in log
    bookingFinderIndex = pc.Index("booking-finder")
    bookingDate  = float((datetime.strptime(f"{argBookingDate}", "%Y-%m-%d") - baseDate).days)
    deptDate     = float((datetime.strptime(f"{argDeptDate}", "%Y-%m-%d") - baseDate).days)
    numeric_features = [bookingDate, deptDate]
    vector = numeric_features; print(f"find: vector:{vector}")
    rtn = bookingFinderIndex.query(
        namespace="",
        vector=vector,
        filter={},
        top_k=3,
        include_values=True,
        include_metadata=True
    )
    # print(f"searchIndex.result {rtn}, \n")
    rtnList = []
    for booking in rtn['matches']:
        # print(f"booking:{booking['id']}, score:{booking['score']}, leadname:{booking['metadata']['leadName']} ")
        tmp = {'booking':booking['id'], 'score':booking['score'], 'leadName':booking['metadata']['leadName']}
        rtnList.append(tmp)
    # breakpoint()
    return rtnList

    googleLogTest.log(f"Ran bookingFinderDev on {argBookingDate}, {argDeptDate}, {leadName} ==> {rtn}", sheetName="logs", tabName="bookingFinder")


# findSupRef (second form on home page)
@app.route('/findSupRef', methods=['GET','POST'])
def findSupRef():
    argSupRef = request.form['supRef']
    print(f"argSupRef:{argSupRef} ")
    argTradeCode = request.form['tradeCode']
    argLeadName = request.form['leadName']
    argSupplierName = request.form['supplierName']
    argResCount = int(request.form['resCount'])
    print(f"argSupRef:{argSupRef}, argTradeCode:{argTradeCode}, argLeadName:{argLeadName}, argSupplierName:{argSupplierName}, argResCount:{argResCount}")
    rtn = findSupRefIndex(supRef = argSupRef, tradeCode = argTradeCode, resCount = argResCount, name = argLeadName, supplierName = argSupplierName)
    pprint.pprint(rtn)
    return render_template("supRefBookings.html", bookings = rtn)
    
if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000)