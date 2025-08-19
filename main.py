import pinecone
from pinecone import Pinecone, ServerlessSpec
import datetime
from datetime import datetime
import os
import pdb
import pprint
import ast

from flask import Flask, render_template, request, jsonify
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

print("Run bookingFinderDev.py")
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

@app.route('/')
def index():
    return render_template('index.html')

# list all API routes:
# curl -sS 'https://77e2da05-a7f6-4f74-8e62-b496fe010fc8-00-4sdr0b271gnn.picard.replit.dev/__routes__' | jq
@app.route('/__routes__')
def __routes__():
    return jsonify(sorted([f"{r.rule}  {','.join(sorted(r.methods))}" for r in app.url_map.iter_rules()]))


# curl call into dev deployment: curl 'https://77e2da05-a7f6-4f74-8e62-b496fe010fc8-00-4sdr0b271gnn.picard.replit.dev/version' (url is under replit.dev on preview tab)
# for live: curl 'https://TangoBookingFinder.replit.app/version'
# Callable API
@app.route('/version')
def version():
    return "0.2"

# dev: curl 'https://77e2da05-a7f6-4f74-8e62-b496fe010fc8-00-4sdr0b271gnn.picard.replit.dev/bookingFinderTradeCodes'
# Callable API
@app.route('/bookingFinderTradeCodes')
def bookingFinderTradeCodes():
    bookingFinderIndex = pc.Index("booking-finder")
    stats = bookingFinderIndex.describe_index_stats()
    rtn = []
    # convert pinecone object to list of tradeCodes, which can then bt jsonified 
    for key in stats['namespaces'].keys():
        rtn.append(key)
    return jsonify(rtn)
    
# Pass in a list of names, the first is the name, the rest are names to search thru
# curl --data-binary '["Bernstein","Walker.Roy","Vas Nunes.Brenda","Bernstein.Maxine","Finlay.Harold","Finlay.Harold","Thomas.Colin","Williams.Edward","Carter.Freda","Plumtree.Elizabeth","Healey.John"]' https://77e2da05-a7f6-4f74-8e62-b496fe010fc8-00-4sdr0b271gnn.picard.replit.dev/namesToSearch -H 'Content-Type:application/json'
@app.route('/namesToSearch', methods=['GET','POST'])
def namesToSearch():
    namesList = request.get_json(silent=True)
    if not namesList:
        return jsonify({"error": "Missing data"}), 404
    # print(f"namesToSearch called with namesList:{namesList}")

    name = namesList.pop(0)    # so names now has the list to search thru.
    matchNameList = nameMatch(name, namesList);    # print(f"rtn matchNameList:{matchNameList}")

    #bestMatchNameList = findBestMatch(matchNameList)
    #print(f"bestMatchNameList:{bestMatchNameList}")
    
    rtn = { "status" : "OK", "matchNameList" : matchNameList };    print (f"rtn:{rtn}")
    return jsonify(rtn)

# dev:  curl 'https://77e2da05-a7f6-4f74-8e62-b496fe010fc8-00-4sdr0b271gnn.picard.replit.dev/findBookingOnDates?tradeCode=Q4938&bookingDate=2025-08-01&deptDate=2025-08-10'
# [{"id":"NWG-107007","score":1632.0},{"id":"NWG-106556","score":2192.0},{"id":"NWG-105897","score":3216.0}]
# live: curl 'https://TangoBookingFinder.replit.app/findBookingOnDates?tradeCode=Q4938&bookingDate=2025-08-01&deptDate=2025-08-10'
# same result as above
# Callable API eg called from Bjorn.findBooking::findBookingVectorOnDates()
@app.route('/findBookingOnDates', methods=['GET','POST'])
def findBookingOnDates():
    bookingDate = request.args.get("bookingDate")
    deptDate = request.args.get("deptDate")
    tradeCode = request.args.get("tradeCode")
    maxCount = request.args.get("maxCount")        # optional default within findBookingOnDates
    
    print(f"findAPI called with bookingDate:{bookingDate}, deptDate:{deptDate}, tradeCode:{tradeCode}")
    if not tradeCode or not bookingDate or not deptDate:
      return jsonify({"error": "Missing tradeCode, bookingDate or deptDate"}), 400

    
    result = ""
    if not maxCount:
      result = findBookingOnDates(tradeCode, bookingDate, deptDate)
    else:
      maxCount = int(maxCount);
      result = findBookingOnDates(tradeCode, bookingDate, deptDate, maxCount)
        
    # result is a pinecone object queryResponse, need to create list of relevant parts and return that.
    rtn = [];
    for match in result['matches']:
      rtn.append({'id':match['id'], 'score':match['score'], 'leadName':match['metadata']['leadName'], 'netinc':match['metadata']['netinc']})

    return jsonify(rtn)

## Callable API
@app.route("/uploadBooking", methods=['GET','POST','PUT'])
def uploadBooking():
    print ("uploadBooking API called")
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Missing data"}), 400

    # breakpoint()    
    # booking:{'bookingDate': '2020-02-11', 'bookingreference': 'NWG-09658', 'deptDate': '2020-02-02', 'id': 'NWG-09658.44824987', 'leadName': 'Bernstein.Maxine', 'netinc': '2871.96', 'paid': '0.00', 'tradeCode': 'Q8572'}
    bookingCnt = 0
    for booking in data:
        # print(f"booking:{booking}")
        booking_ts = float((datetime.strptime(booking['bookingDate'], "%Y-%m-%d") - baseDate).days)
        dept_ts = float((datetime.strptime(booking['deptDate'], "%Y-%m-%d") - baseDate).days)
        numeric_features = [booking_ts, dept_ts]
        vector = numeric_features                    # used to have other vector dimaensions!
        bookingFinderIndex = pc.Index("booking-finder")
        bookingFinderIndex.upsert([ 
            {
                "id": booking['id'],
                "values": vector,
                "metadata": {
                "leadName": booking['leadName'],
                "netinc": booking['netinc'],
                "bookingDate": booking['bookingDate'],
                "deptDate": booking['deptDate']
                  }
              }],
              namespace = booking['tradeCode']
            )
        print(f"upsert {booking['id']} for {booking['id']}, tradeCode:{booking['tradeCode']}")
        bookingCnt = bookingCnt + 1
        
    return jsonify({"rows_received": bookingCnt})

## HTML API, not used?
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
    

def findBookingOnDates(tradeCode, bookingDate, deptDate, maxCount = 10):
      print(f"call findBookingOnDates with {tradeCode}, {bookingDate}, {deptDate}")
      bookingFinderIndex = pc.Index("booking-finder")
      bookingDate  = float((datetime.strptime(f"{bookingDate}", "%Y-%m-%d") - baseDate).days)
      deptDate     = float((datetime.strptime(f"{deptDate}", "%Y-%m-%d") - baseDate).days)
      
      # print(f"find.1 with {tradeCode},{bookingDate},{deptDate}")
      numeric_features = [bookingDate, deptDate] # also had gross for 3 dim vector
      vector = numeric_features; # print(f"find: vector:{vector}")
      rtn = bookingFinderIndex.query(
        namespace=tradeCode,
        vector=vector,
        filter={},
        top_k=maxCount,
        include_values=True,
        include_metadata=True
      )
      # print(f"find.result {rtn}, \nexit now")
      return rtn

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

# HTML API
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