from rapidfuzz import fuzz  # pip install rapidfuzz (manual install from shell required)

# also see playPython/namesMatcher.py

## take a surname and a list of full names
## eg name:Smith, words:(['Morrison.DEREK.Mr', 'TOZER.Philip.Mr', 'PRENTICE.ANNA.Mrs', 'Smythe.Andrew'],)
## score smith as either fully contained. If not fully contained return best match name and score eg 'Smythe.Andrew', 80.0
## Rtn data structure;
##   {'subStringMatches': [] } where each list member is {'name': 'White. space.Ms', 'listPsn': 5}
##   {'fuzzyMatches': [] }     where easu list member is {'name': 'White. space.Ms', 'score': 100.0} - there is one element per element passed in.
def nameMatch(inputName, names):
  # print(f"nameMatch() with inputName:{inputName}, names:{names}")
  rtnDict = {}
  matches = []

  # 1. search for inputName being a substring of one of the names, rtn matches list ie names and list position within names
  cnt = 0
  for name in names:
    if inputName.lower() in name.lower():
      tmpDict = {"leadName":name,"originalPsn":cnt}
      matches.append(tmpDict)
    cnt += 1
  # matches = [name for name in names if inputName.lower() in name.lower()]
  rtnDict["subStringMatches"] = matches
  # print(f"matches:{matches}")

  # 2. Run a fuzzy match of inputName with each member of names
  # 2A - create list of surname from names
  surnames = []
  for name in names:
    surname = name.split('.')[0]
    surnames.append(surname)

  # 2B - run fuzzy match of inputName with each member of surnames
  fuzzyMatches = []; cnt = 0; maxValuePsn = 0
  for possName in surnames:
    # print(f"possName:{possName}")
    score = fuzz.partial_ratio(inputName.lower(), possName.lower())
    tmpDict = {"leadName":names[cnt],"score":score}
    fuzzyMatches.append(tmpDict)
    if cnt == 0:
      maxValuePsn = 0; maxValue = score
    else:
      if score > maxValue:
        maxValuePsn = cnt; maxValue = score

    cnt += 1
    # print(f"namesMatcher for possName:{possName} --> score:{score}");

  rtnDict["fuzzyMatches"] = fuzzyMatches
  rtnDict["fuzzyMatchesMaxPsn"] = maxValuePsn
  # breakpoint()
  return rtnDict

def testNameMatch():
  names = ['Morrison.DEREK.Mr', 'TOZER.Philip.Mr', 'Smythsonian.Fred', 'PRENTICE.ANNA.Mrs', 'Smythe.Andrew', 'White. space.Ms']
  res = nameMatch("Morris", names)
  print (f"res:{res}")


# testNameMatch()

## nameMatch() returns a fairly complex result, this returns a list which is sorted by likelihood and each is labelled as high, medium or low eg:
## [{'name': 'TOZER.Philip.Mr', 'originalPsn': 1, 'value': 'high'},
##  {'name': 'White. space.Ms', 'score': 57.14285714285714, 'originalPsn': 5, 'value': 'medium'},
##  {'name': 'Morrison.DEREK.Mr', 'score': 50.0, 'originalPsn': 0, 'value': 'medium'},
##  {'name': 'Smythe.Andrew', 'score': 50.0, 'originalPsn': 4, 'value': 'medium'},
##  {'name': 'PRENTICE.ANNA.Mrs', 'score': 44.44444444444444, 'originalPsn': 3, 'value': 'low'},
##  {'name': 'Smythsonian.Fred', 'score': 40.0, 'originalPsn': 2, 'value': 'low'}]
## Note that each element includes the original list position
def findBestMatch(matchResult):
  # print(f"findBestMatch called with {matchResult}")
  matchRtn = []

  # Add originalPsn value to each fuzzyMatch before sorting by score - do now as remove subStringMatch elements from this list next
  for i, item in enumerate(matchResult['fuzzyMatches']):
    item['originalPsn'] = i

  # if there are any subStringMatches, add these to the results list and remove that item from fuzzyMatch
  if len(matchResult['subStringMatches']) != 0:
    for match in matchResult['subStringMatches']:
      match["value"] = "high"
      matchRtn.append(match); # print(f"match;{match}")
      # print(f"delete {match['originalPsn']} from matchResult")
      del matchResult['fuzzyMatches'][match['originalPsn']]

  sortedFuzzyMatches = sorted(matchResult['fuzzyMatches'], key=lambda x: x['score'], reverse=True)
  for match in sortedFuzzyMatches:
    if match['score'] >= 80:
      match["value"] = "high"; matchRtn.append(match);
    elif match['score'] >= 50:
      match["value"] = "medium"; matchRtn.append(match);
    else:
      match["value"] = "low"; matchRtn.append(match);

  # breakpoint()
  return matchRtn

def testFindBestMatch():
  print("testFindBestMatch()")

  # Test 1 - has a substrong match
  names = ['Morrison.DEREK.Mr', 'TOZER.Philip.Mr', 'Smythsonian.Fred', 'PRENTICE.ANNA.Mrs', 'Smythe.Andrew', 'White. space.Ms']
  res = nameMatch('Tozer', names)
  res2 = findBestMatch(res)
  # print (f"res:{res}")

  testPass = False
  lenTest = (len(res2) == len(names));
  firstName = res2[0]['name']; firstValue = res2[0]['value']; firstOrigPsn = res2[0]['originalPsn']
  if lenTest and firstName == 'TOZER.Philip.Mr' and firstValue == 'high' and firstOrigPsn == 1:
    testPass = True;
  print(f"test1A: 'Tozer' is substring match in psn1 of names: stringLenSame:{lenTest}, firstName:{firstName}, firstValue:{firstValue}, firstOrigPsn:{firstOrigPsn} ==> pass:{testPass}")
  # breakpoint()

  # check third element ie [2]
  testPass = False
  firstName = res2[2]['name']; firstValue = res2[2]['value']; firstOrigPsn = res2[2]['originalPsn']
  if firstName == 'Morrison.DEREK.Mr' and firstValue == 'medium' and firstOrigPsn == 0:
    testPass = True;
  print(f"test1B: value of Morrison in above search, firstName:{firstName}, firstValue:{firstValue}, firstOrigPsn:{firstOrigPsn} ==> pass:{testPass}")

  # Test 2 - no substring match
  res = nameMatch('Toser', names)
  res2 = findBestMatch(res)
  # print (f"res:{res}")

  testPass = False
  lenTest = (len(res2) == len(names));
  firstName = res2[0]['name']; firstValue = res2[0]['value']; firstOrigPsn = res2[0]['originalPsn']
  if lenTest and firstName == 'TOZER.Philip.Mr' and firstValue == 'high' and firstOrigPsn == 1:
    testPass = True;
  print(f"test2A: 'Toser' is substring match in psn1 of names: stringLenSame:{lenTest}, firstName:{firstName}, firstValue:{firstValue}, firstOrigPsn:{firstOrigPsn} ==> pass:{testPass}")

# testFindBestMatch()

# combineLists, take the two lists (example below) and booking reference to each member of bestMatchNameList
# bookingList:[{'booking': 'NWG-97021', 'score': 0.0, 'leadName': 'TOZER.Philip.Mr'}, {'booking': 'NWG-97145', 'score': 0.0, 'leadName': 'Morrison.DEREK.Mr'}, {'booking': 'NWG-96668', 'score': 24.0, 'leadName': 'PRENTICE.ANNA.Mrs'}]
# bestMatchNameList:[{'name': 'Morrison.DEREK.Mr', 'originalPsn': 1, 'value': 'high'}, {'name': 'TOZER.Philip.Mr', 'score': 50.0, 'originalPsn': 0, 'value': 'medium'}, {'name': 'PRENTICE.ANNA.Mrs', 'score': 33.333333333333336, 'originalPsn': 2, 'value': 'low'}]
def combineLists(bookingList, bestMatchNameList):
  for match in bestMatchNameList:
    pos = match['originalPsn']
    match['booking'] = bookingList[pos]['booking']
  # breakpoint()
  return bestMatchNameList

def testCombineLists():
  bookingList = [{'booking': 'NWG-97021', 'score': 0.0, 'leadName': 'TOZER.Philip.Mr'}, {'booking': 'NWG-97145', 'score': 0.0, 'leadName': 'Morrison.DEREK.Mr'}, {'booking': 'NWG-96668', 'score': 24.0, 'leadName': 'PRENTICE.ANNA.Mrs'}]
  bestMatchNameList = [{'name': 'Morrison.DEREK.Mr', 'originalPsn': 1, 'value': 'high'}, {'name': 'TOZER.Philip.Mr', 'score': 50.0, 'originalPsn': 0, 'value': 'medium'}, {'name': 'PRENTICE.ANNA.Mrs', 'score': 33.333333333333336, 'originalPsn': 2, 'value': 'low'}]
  res = combineLists(bookingList, bestMatchNameList)
  print(f"test testCombineLists, res:{res}")

# testCombineLists()

# combine the two list results to create the rtn list ie add elements to bestMatchNameList from bookingList
# bestMatchNameList:[{'name': 'Fisher.Michael.Dr', 'originalPsn': 3, 'value': 'high'},
# bookingList: [{'bookingreference': 'NWG-79418', 'deptDate': '2024-06-04', 'leadName': 'Richards.Peter.Mr', 'supplierName': 'Worldchoice Misc', 'id': 'SUNTRPK4516', 'score': 0.999999642, 'orignalPsn': 0}
def combineListsSupRef(bestMatchNameList, bookingList):
  if len(bookingList) != len(bestMatchNameList):
    print(f"utils::combineListsSupRef error, input lists should be same length, bestMatchNameList.len:{len(bestMatchNameList)} bookingList.len:{len(bookingList)}")
    return []

  for match in bestMatchNameList:
    pos = match['originalPsn']
    match['bookingreference'] = bookingList[pos]['bookingreference']
    match['deptDate'] = bookingList[pos]['deptDate']
    match['supplierName'] = bookingList[pos]['supplierName']
    match['id'] = bookingList[pos]['id']
    match['score'] = bookingList[pos]['score']
    match['orignalPsn'] = pos
  return bestMatchNameList

def testCombineListsSupRef():
  matchNameList = {'subStringMatches': [{'name': 'Richards.Peter.Mr', 'originalPsn': 0}], 'fuzzyMatches': [{'name': 'Richards.Peter.Mr', 'score': 100.0}, {'name': 'Harvey-Williams.Olivia.Miss', 'score': 54.54545454545454}, {'name': 'Fancourt.Julia.Miss', 'score': 33.333333333333336}, {'name': 'Fisher.Michael.Dr', 'score': 50.0}, {'name': 'Horrocks.Christopher.Mr', 'score': 46.15384615384615}], 'fuzzyMatchesMaxPsn': 0}
  bestMatchNameList = [{'name': 'Richards.Peter.Mr', 'originalPsn': 0, 'value': 'high'}, {'name': 'Harvey-Williams.Olivia.Miss', 'score': 54.54545454545454, 'originalPsn': 1, 'value': 'medium'}, {'name': 'Fisher.Michael.Dr', 'score': 50.0, 'originalPsn': 3, 'value': 'medium'}, {'name': 'Horrocks.Christopher.Mr', 'score': 46.15384615384615, 'originalPsn': 4, 'value': 'low'}, {'name': 'Fancourt.Julia.Miss', 'score': 33.333333333333336, 'originalPsn': 2, 'value': 'low'}]
  res = combineListSupRef(matchNameList, bestMatchNameList)
  print(f"test testCombineListSupRef: res:{res}")

# testCombineListsSupRef()
