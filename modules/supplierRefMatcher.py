import sys
import os
import pdb
import csv
#import json
import numpy as np
from datetime import datetime
import pickle
import string

from modules.nameMatch import nameMatch, findBestMatch, combineListsSupRef
# from googleLog import GoogleLog => use googleLog2 declared as global in main.py
# googleLog = GoogleLog(sheetName="logs", tabName="supRefFinder")

### from modules.nameMatch import nameMatch, findBestMatch, combineLists

from modules.indexUtils import embedCode

from pinecone import Pinecone, ServerlessSpec
pc2 = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

from modules.logger import GoogleLog
global googleLog2
googleLog2 = GoogleLog(sheetName="logs", tabName="supRefFinder")

## The supplier name in the payRequest row may not match the supplier name in elementSeqTT.
## This method creates a list of supplier names. It can be just the supplierName or
## one of more alternatives eg TBO.com ==> ['TBO.com','TBO']
## taken from indexUtils.py
def supplierNameList(supplierName):
  # NB key is payRequestSeqTT.supRef, additions are elementSeqTT.leadSupplier
  supplierNameAlternatives = {
    'TBO.com':                  ['TBO.com','TBO'],
    'Stuba (Getabed)':          ['Stuba (Getabed)', 'Stuba - Hotel'],
    'test':    ['test','test1','test2'],
  }

  if supplierName in supplierNameAlternatives:
    return supplierNameAlternatives[supplierName]
  else:
    return [supplierName]

def findSupRefIndex(supRef, tradeCode, resCount, name, supplierName):
  print(f"findSupRefIndex called with supRef:{supRef}, tradeCode:{tradeCode}, resCount:{resCount}, name:{name}, supplierName:{supplierName}")
  if tradeCode == "none":
    print(f"Need a tradeCode to search against, will exit")
    sys.exit()

  supplierFilterList = supplierNameList(supplierName)
  print(f"findSupRefIndex.supplierFilterList:{supplierFilterList}")

  # 1. get resCount results from pinecone matching on supRef within tradeCode
  supRefIndex = pc2.Index("sup-ref")
  vector = embedCode(code = supRef).tolist(); print(f"vector for:{supRef} --> vector:{vector}")
  rtn = supRefIndex.query(
    namespace=tradeCode,
    vector=vector,
    filter={ "supplierName": { "$in": supplierFilterList }},
    top_k=resCount,
    include_values=False,
    include_metadata=True
  )
  print(f"findSupRefIndex.supplierFilterList find.result {rtn}")
  # breakpoint()

  ## If the supplier name is different and not in the supplierFilterList, the above returns no matches.
  ## Therefore reRun with no filter, TBD should log this.
  if len(rtn['matches']) == 0:
    googleLog2.log(f"indexUtils vector query filter {supplierFilterList} no results found", sheetName="logs", tabName="supRefFinder")
    rtn = supRefIndex.query(
      namespace=tradeCode,
      vector=vector,
      filter={},
      top_k=resCount,
      include_values=False,
      include_metadata=True
    )
    # print(f"find.result {rtn}")
    # breakpoint()

  if len(rtn['matches']) == 0:
    return []

  # each match contains {'id': 'SUNTRPK4516', 'metadata': {'bookingreference': 'NWG-79418', 'deptDate': '2024-06-04', 'leadName': 'Richards.Peter.Mr','supplierName': 'Worldchoice Misc'}, 'score': 0.999999642, 'values[]}
  # create new list bookingList by adding all values in match (other than values) to booking, combine these in bookingList
  # bookingList:[{'bookingreference': 'NWG-79418', 'deptDate': '2024-06-04', 'leadName': 'Richards.Peter.Mr', 'supplierName': 'Worldchoice Misc', 'id': 'SUNTRPK4516', 'score': 0.999999642, 'orignalPsn': 0}, ...]
  # matchNames:['Richards.Peter.Mr', ...]
  # While you are looping, create matchNames list
  # final complexity - look for matches with supplier - if they exist, use this list rather than the full list

  # DEPRECATED - use filter argument in query call
  # filter based on supplier name
  # rtnForSuppliersList = []
  # for res in rtn['matches']:
  #   if res['metadata']['supplierName'] == supplierName:
  #     rtnForSuppliersList.append(res)
  # # print(f"rtn filter supplier only:{rtnForSuppliersList}")
  # if len(rtnForSuppliersList) != 0:
  #  rtn['matches'] = rtnForSuppliersList

  bookingList = []; matchNames = []
  psn = 0
  for match in rtn['matches']:
    booking = match['metadata']
    booking['id'] = match['id']
    booking['score'] = match['score']
    booking['orignalPsn'] = psn
    bookingList.append(booking)
    matchNames.append(match['metadata']['leadName'])
    psn += 1
  # print(f"bookingList:{bookingList}\nmatchNames:{matchNames} ")
  # breakpoint()

  ## 2. look for names within the result
  matchNames = []; supplierNames = [];
  for res in rtn['matches']:
    # print(f"res:{res['id']}")
    matchNames.append(res['metadata']['leadName'])
    supplierNames.append(res['metadata']['supplierName'])
  # print(f"indexUtils::findSupRefIndex() supplierNames:{supplierNames}")

  # match based on passengerName
  matchNameList = nameMatch(name, matchNames);                          # print(f"matchNameList:{matchNameList}")
  bestMatchNameList = findBestMatch(matchNameList);                     # print(f"bestMatchNameList:{bestMatchNameList}")
  combinedList = combineListsSupRef(bestMatchNameList, bookingList);    # print(f"combinedList:{combinedList}")
  # breakpoint();

  return combinedList
